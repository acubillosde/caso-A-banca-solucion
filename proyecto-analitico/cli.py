"""CLI del proyecto analítico del Caso A -- el mismo punto de entrada que usa el DAG.

`pipelines/dag_reentrenamiento.py` no reimplementa ninguno de estos
pasos: importa las funciones `cargar`, `entrenar`, `validar` y
`monitorear_drift` definidas aquí mismo y las llama directamente. Eso es
intencional (ver regla 3 del refactor): "automatizar" en el Nivel 2 de
madurez significa orquestar el mismo código que el estudiante ya corrió
a mano, no reescribirlo para el orquestador.

Uso:
    pip install -e .
    python cli.py cargar --periodo 2022-Q4
    python cli.py entrenar --estrategia b --registrar
    python cli.py validar --periodo-train 2022-Q4 --periodo-eval 2023-Q4
    python cli.py monitorear-drift --periodo-referencia 2022-Q4 --periodo-actual 2023-Q4
"""
from __future__ import annotations

from pathlib import Path
from typing import Optional

import typer

from banca.config import RUTA_CONFIG_DEFAULT, cargar_config
from banca.data.loader import cargar_creditos_features
from banca.features.build_features import columnas_features, construir_matriz_features
from banca.models.train import entrenar as entrenar_modelo
from banca.monitoring.drift import evaluar_drift, guardar_reporte_html
from banca.validation.checks import (
    verificar_brecha_sesgo,
    verificar_orden_temporal,
    verificar_psi,
    verificar_sin_leakage,
)

app = typer.Typer(help=__doc__)


@app.command()
def cargar(
    periodo: Optional[str] = typer.Option(None, help="Ej. 2022-Q4. Si se omite, trae todos los periodos."),
    config_path: Path = typer.Option(RUTA_CONFIG_DEFAULT, "--config"),
) -> None:
    """Lee `curated_banca.creditos_features` y muestra un resumen -- valida la conexión."""
    config = cargar_config(config_path)
    df = cargar_creditos_features(config, periodo=periodo)
    typer.echo(f"{len(df)} filas leídas de curated_banca.creditos_features (periodo={periodo or 'todos'})")
    typer.echo(str(df.dtypes))


@app.command()
def entrenar(
    estrategia: str = typer.Option("b", help="a (logística), b (gradient boosting) o c (segmentada)"),
    periodo_train: Optional[str] = typer.Option(None),
    periodo_eval: Optional[str] = typer.Option(None),
    tracking_uri: Optional[str] = typer.Option(None),
    registrar: bool = typer.Option(False, help="Registra el modelo en el MLflow Model Registry"),
    config_path: Path = typer.Option(RUTA_CONFIG_DEFAULT, "--config"),
) -> dict:
    """Entrena una estrategia y la loguea (opcionalmente la registra) en MLflow."""
    config = cargar_config(config_path)
    resumen = entrenar_modelo(
        config,
        estrategia=estrategia,
        tracking_uri=tracking_uri,
        periodo_train=periodo_train,
        periodo_eval=periodo_eval,
        registrar=registrar,
    )
    typer.echo(resumen)
    return resumen


@app.command()
def validar(
    periodo_train: Optional[str] = typer.Option(None),
    periodo_eval: Optional[str] = typer.Option(None),
    config_path: Path = typer.Option(RUTA_CONFIG_DEFAULT, "--config"),
) -> dict:
    """Corre los cuatro chequeos de `validation.checks` sobre periodo_train vs. periodo_eval.

    Este es el "gate" que un pipeline de CI/CD/CT debe pasar antes de
    promover un modelo -- ver `pipelines/dag_reentrenamiento.py`.
    """
    config = cargar_config(config_path)
    periodo_train = periodo_train or config["periodos"]["train"]
    periodo_eval = periodo_eval or config["periodos"]["eval"]

    verificar_orden_temporal(periodo_train, periodo_eval)
    verificar_sin_leakage(columnas_features(config), config)

    df_train = cargar_creditos_features(config, periodo=periodo_train)
    df_eval = cargar_creditos_features(config, periodo=periodo_eval)

    resultado_psi = verificar_psi(df_train, df_eval, config)
    typer.echo(f"PSI por variable (umbral={resultado_psi['umbral']}):")
    typer.echo(str(resultado_psi["psi_por_variable"]))
    if resultado_psi["alerta_disparada"]:
        typer.echo(
            f"ALERTA DE DRIFT -- dueño de la acción: {resultado_psi['dueno_accion']}. "
            f"Variables sobre el umbral: {list(resultado_psi['variables_en_alerta'].index)}"
        )

    from sklearn.linear_model import LogisticRegression

    X_train, y_train = construir_matriz_features(df_train, config)
    X_eval, y_eval = construir_matriz_features(df_eval, config)
    modelo_referencia = LogisticRegression(max_iter=5000).fit(X_train, y_train)
    df_eval_con_prediccion = df_eval.copy()
    df_eval_con_prediccion["prediccion"] = modelo_referencia.predict(X_eval)

    resultado_sesgo = verificar_brecha_sesgo(
        df_eval_con_prediccion, "default_90dias", "prediccion", config
    )
    typer.echo(f"Recall por segmento (tipo_empleo): {dict(resultado_sesgo['recall_por_segmento'])}")
    typer.echo(
        f"Brecha de recall: {resultado_sesgo['brecha_recall']:.4f} "
        f"(máxima aceptable: {resultado_sesgo['brecha_maxima_aceptable']})"
    )

    resultado = {
        "psi_alerta_disparada": resultado_psi["alerta_disparada"],
        "brecha_recall_aceptable": resultado_sesgo["brecha_aceptable"],
    }
    typer.echo(f"Validación completa: {resultado}")
    return resultado


@app.command("monitorear-drift")
def monitorear_drift(
    periodo_referencia: Optional[str] = typer.Option(None),
    periodo_actual: Optional[str] = typer.Option(None),
    guardar_html: Optional[Path] = typer.Option(None, help="Ruta donde guardar el reporte HTML de Evidently"),
    config_path: Path = typer.Option(RUTA_CONFIG_DEFAULT, "--config"),
) -> dict:
    """Corre el reporte de Evidently sobre periodo_referencia vs. periodo_actual."""
    config = cargar_config(config_path)
    periodo_referencia = periodo_referencia or config["periodos"]["train"]
    periodo_actual = periodo_actual or config["periodos"]["eval"]

    df_referencia = cargar_creditos_features(config, periodo=periodo_referencia)
    df_actual = cargar_creditos_features(config, periodo=periodo_actual)

    resultado = evaluar_drift(df_referencia, df_actual, config)
    if guardar_html:
        ruta = guardar_reporte_html(resultado["reporte"], guardar_html)
        typer.echo(f"Reporte guardado en {ruta}")

    resumen = {
        "share_of_drifted_columns": resultado["share_of_drifted_columns"],
        "dataset_drift_detectado": resultado["dataset_drift_detectado"],
        "alerta_disparada": resultado["alerta_disparada"],
    }
    typer.echo(resumen)
    return resumen


if __name__ == "__main__":
    app()
