"""Chequeos de calidad que un pipeline de CI/CD/CT debe poder correr en segundos.

Cuatro garantías, cada una mapeada a un requisito explícito del "Plan
analítico técnico" de `caso.md`:

1. `calcular_psi` / `verificar_psi` -- diagnóstico de drift de Sprint 1
   ("calcular PSI de cada variable de entrada y fijar, por escrito, qué
   valor de PSI dispara una alerta accionable").
2. `verificar_sin_leakage` -- política anti-leakage explícita de
   Sprint 2 ("ninguna variable posterior a la decisión de crédito puede
   usarse como feature de entrada").
3. `verificar_orden_temporal` -- validación temporal estricta de
   Sprint 2 ("entrenar en 2022-Q4, validar en 2023-Q4 -- nunca mezclar
   periodos al azar").
4. `verificar_brecha_sesgo` -- análisis de sesgo de Sprint 2, Exhibit 2
   (desempeño por `tipo_empleo`, no solo agregado).

Estos chequeos son los que `pipelines/dag_reentrenamiento.py` corre
antes de promover un modelo, y los que `tests/test_validation.py`
prueba con datos sintéticos pequeños (sin necesitar la bodega real).
"""
from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from sklearn.metrics import recall_score

from banca.features.build_features import COLUMNAS_NO_FEATURE, columnas_features, feature_engineering


def calcular_psi(referencia: pd.Series, actual: pd.Series, bins: int = 10) -> float:
    """Population Stability Index entre dos distribuciones de una misma variable.

    dropna() explícito: `curated_banca` puede traer nulos reales en
    variables como `ratio_deuda_ingreso` (ver
    `gobernanza-accesos.md`) -- sin este dropna, `np.quantile` puede
    devolver NaN como breakpoint y arruinar el cálculo completo de PSI
    en silencio (bug real encontrado y corregido durante la validación
    en vivo de este caso contra la bodega -- ver `tests/test_validation.py`
    para la regresión que lo cubre).
    """
    referencia = referencia.dropna()
    actual = actual.dropna()

    breakpoints = np.quantile(referencia, np.linspace(0, 1, bins + 1))
    breakpoints = np.unique(breakpoints)
    breakpoints[0] = -np.inf
    breakpoints[-1] = np.inf

    e_perc = pd.cut(referencia, breakpoints).value_counts(normalize=True, sort=False)
    a_perc = pd.cut(actual, breakpoints).value_counts(normalize=True, sort=False)
    e_perc = e_perc.replace(0, 1e-4)
    a_perc = a_perc.reindex(e_perc.index, fill_value=0).replace(0, 1e-4)

    return float(np.sum((a_perc - e_perc) * np.log(a_perc / e_perc)))


def calcular_psi_variables(
    df_referencia_procesado: pd.DataFrame, df_actual_procesado: pd.DataFrame, config: dict[str, Any]
) -> pd.Series:
    """PSI de cada variable de entrada del modelo, ordenado de mayor a menor drift.

    Recibe los DataFrames YA pasados por `feature_engineering` (no los
    crudos de `curated_banca`): las variables de entrada del modelo
    incluyen columnas codificadas (`tipo_empleo_cod`, `nivel_educativo_cod`)
    que no existen antes de esa transformación. `verificar_psi` hace esa
    conversión antes de llamar a esta función.
    """
    variables = columnas_features(config)
    valores = {
        v: calcular_psi(df_referencia_procesado[v], df_actual_procesado[v]) for v in variables
    }
    return pd.Series(valores).sort_values(ascending=False)


def verificar_psi(
    df_referencia: pd.DataFrame, df_actual: pd.DataFrame, config: dict[str, Any]
) -> dict[str, Any]:
    """Compara el PSI de cada variable contra el umbral de `config["validacion"]`.

    Recibe los DataFrames crudos de `curated_banca.creditos_features`
    (los mismos que devuelve `data.loader`) y aplica `feature_engineering`
    internamente -- así el pipeline no tiene que acordarse de codificar
    antes de llamar a este chequeo.

    Devuelve qué variables superan el umbral -- el pipeline decide qué
    hacer con eso (alertar, bloquear la promoción, disparar
    reentrenamiento); esta función solo mide y compara, no actúa.
    """
    vc = config["validacion"]
    umbral = vc["psi_umbral_alerta"]
    df_referencia_procesado = feature_engineering(df_referencia, config)
    df_actual_procesado = feature_engineering(df_actual, config)
    psi_por_variable = calcular_psi_variables(df_referencia_procesado, df_actual_procesado, config)
    variables_en_alerta = psi_por_variable[psi_por_variable >= umbral]

    return {
        "psi_por_variable": psi_por_variable,
        "umbral": umbral,
        "dueno_accion": vc["psi_dueno"],
        "variables_en_alerta": variables_en_alerta,
        "alerta_disparada": not variables_en_alerta.empty,
    }


def verificar_sin_leakage(columnas_modelo: list[str], config: dict[str, Any]) -> None:
    """Falla si alguna columna prohibida (`COLUMNAS_NO_FEATURE`) se coló en el modelo.

    `COLUMNAS_NO_FEATURE` incluye el identificador, el periodo y el
    target -- ninguno debe ser una feature de entrada. Los datos
    verdaderamente sensibles al leakage temporal (comportamiento del
    crédito ya otorgado) ni siquiera existen en `curated_banca.creditos_features`
    (ver `04-curated.sql`), así que esta función verifica lo que SÍ
    puede fallar por error de código: que alguien agregue por accidente
    `cliente_id`, `periodo` o `default_90dias` a `columnas_features`.
    """
    coladas = COLUMNAS_NO_FEATURE & set(columnas_modelo)
    if coladas:
        raise AssertionError(
            f"VIOLACIÓN DE LA POLÍTICA ANTI-LEAKAGE: {coladas} no puede(n) "
            "usarse como feature de entrada (ver caso.md, Sprint 2)."
        )


def verificar_orden_temporal(periodo_train: str, periodo_eval: str) -> None:
    """Falla si `periodo_eval` no es estrictamente posterior a `periodo_train`.

    Asume el formato `"YYYY-Q#"` usado en todo el caso. Existe para que
    un error de configuración (invertir train/eval, o evaluarlos sobre
    el mismo periodo) falle de forma ruidosa en CI en vez de producir
    una métrica de validación temporal que en realidad no lo es.
    """

    def _clave_ordenable(periodo: str) -> tuple[int, int]:
        anio, trimestre = periodo.split("-Q")
        return int(anio), int(trimestre)

    if _clave_ordenable(periodo_eval) <= _clave_ordenable(periodo_train):
        raise AssertionError(
            f"VIOLACIÓN DE VALIDACIÓN TEMPORAL: periodo_eval ({periodo_eval}) debe ser "
            f"posterior a periodo_train ({periodo_train}) -- nunca mezclar periodos al "
            "azar (ver caso.md, Sprint 2)."
        )


def verificar_brecha_sesgo(
    df_eval_con_prediccion: pd.DataFrame,
    columna_target: str,
    columna_prediccion: str,
    config: dict[str, Any],
) -> dict[str, Any]:
    """Compara el recall por segmento (`tipo_empleo`) contra la brecha máxima aceptable.

    Responde exactamente lo que el Exhibit 2 de Sprint 2 pide: ¿el
    modelo evaluado mantiene o reduce la brecha de desempeño entre
    segmentos, no solo el desempeño agregado?
    """
    vc = config["validacion"]
    columna_segmento = vc["columna_segmento_sesgo"]

    recall_por_segmento = df_eval_con_prediccion.groupby(columna_segmento).apply(
        lambda g: recall_score(g[columna_target], g[columna_prediccion], zero_division=0),
        include_groups=False,
    )
    brecha = recall_por_segmento.max() - recall_por_segmento.min()

    return {
        "recall_por_segmento": recall_por_segmento,
        "brecha_recall": brecha,
        "brecha_maxima_aceptable": vc["brecha_recall_maxima_aceptable"],
        "brecha_aceptable": brecha <= vc["brecha_recall_maxima_aceptable"],
    }
