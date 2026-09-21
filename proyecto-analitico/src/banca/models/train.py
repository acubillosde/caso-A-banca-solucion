"""Entrenamiento de las tres estrategias del Sprint 2 (`caso.md`, Plan analítico técnico).

- **Estrategia A:** regresión logística -- baseline explicable (Sprint 1).
- **Estrategia B:** gradient boosting con validación temporal estricta
  (entrenar en `periodo_train`, evaluar en `periodo_eval` -- nunca mezclar
  periodos al azar).
- **Estrategia C:** gradient boosting segmentado por `tipo_empleo`, para
  comparar contra el modelo único (Sprint 2, Exhibit 2: ¿reduce o
  mantiene la brecha de desempeño entre segmentos?).

Cada llamada a `entrenar()` entrena UNA estrategia, la registra en MLflow
con sus métricas de holdout y de `periodo_eval`, y opcionalmente la deja
versionada en el Model Registry -- el mismo patrón de
`04-stack-tecnico/lab-nivel1-semiautomatizado/src/train.py`, pero
apuntando a la bodega real en vez de al CSV, y reutilizando
`features.build_features` en vez de tener su propia copia.

Esto es lo que invoca `cli.py train` y, con el mismo código, lo que
orquesta `pipelines/dag_reentrenamiento.py` -- ver la regla 3 del
refactor: el DAG no reentrena con lógica propia, llama a esta función.
"""
from __future__ import annotations

from typing import Any

import mlflow
import mlflow.sklearn
import pandas as pd
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import train_test_split

from banca.data.loader import cargar_creditos_features
from banca.features.build_features import construir_matriz_features

ESTRATEGIAS_VALIDAS = ("a", "b", "c")


class ModeloSegmentado:
    """Un modelo sklearn-compatible por valor de `columna_segmento` (Estrategia C).

    Expone `predict`/`predict_proba` como cualquier estimador de
    scikit-learn, enrutando cada fila de `X` al sub-modelo de su
    segmento -- así `models.predict` y `validation.checks` no necesitan
    saber si están hablando con un modelo único o segmentado.
    """

    def __init__(self, modelos_por_segmento: dict[Any, GradientBoostingClassifier], columna_segmento: str):
        self.modelos_por_segmento = modelos_por_segmento
        self.columna_segmento = columna_segmento

    def _predecir_por_segmento(self, X: pd.DataFrame, metodo: str):
        segmentos_desconocidos = set(X[self.columna_segmento].unique()) - set(
            self.modelos_por_segmento
        )
        if segmentos_desconocidos:
            raise ValueError(
                f"Segmentos sin modelo entrenado: {segmentos_desconocidos}. "
                "La Estrategia C no puede puntuar un segmento que no vio en entrenamiento."
            )
        piezas = []
        for valor_segmento, grupo in X.groupby(self.columna_segmento):
            modelo = self.modelos_por_segmento[valor_segmento]
            resultado = getattr(modelo, metodo)(grupo)
            if metodo == "predict_proba":
                piezas.append(pd.DataFrame(resultado, index=grupo.index))
            else:
                piezas.append(pd.Series(resultado, index=grupo.index))
        combinado = pd.concat(piezas).reindex(X.index)
        return combinado.values

    def predict(self, X: pd.DataFrame):
        return self._predecir_por_segmento(X, "predict")

    def predict_proba(self, X: pd.DataFrame):
        return self._predecir_por_segmento(X, "predict_proba")


def _entrenar_modelo(estrategia: str, X_train: pd.DataFrame, y_train: pd.Series, config: dict[str, Any]):
    modelos_cfg = config["modelos"]
    if estrategia == "a":
        params = modelos_cfg["estrategia_a"]["parametros"]
        modelo = LogisticRegression(**params)
        modelo.fit(X_train, y_train)
        return modelo

    if estrategia == "b":
        params = modelos_cfg["estrategia_b"]["parametros"]
        modelo = GradientBoostingClassifier(**params)
        modelo.fit(X_train, y_train)
        return modelo

    if estrategia == "c":
        cfg_c = modelos_cfg["estrategia_c_segmentada"]
        columna_segmento = cfg_c["columna_segmento"] + "_cod"
        params = cfg_c["parametros"]
        modelos_por_segmento = {}
        for valor_segmento, idx in X_train.groupby(columna_segmento).groups.items():
            sub_modelo = GradientBoostingClassifier(**params)
            sub_modelo.fit(X_train.loc[idx], y_train.loc[idx])
            modelos_por_segmento[valor_segmento] = sub_modelo
        return ModeloSegmentado(modelos_por_segmento, columna_segmento)

    raise ValueError(f"Estrategia desconocida: {estrategia!r}. Usa una de {ESTRATEGIAS_VALIDAS}.")


def evaluar(modelo, X: pd.DataFrame, y: pd.Series) -> dict[str, float]:
    """Evalúa cualquier modelo (único o `ModeloSegmentado`) con la misma vara."""
    y_pred = modelo.predict(X)
    y_proba = modelo.predict_proba(X)[:, 1]
    return {
        "accuracy": accuracy_score(y, y_pred),
        "precision": precision_score(y, y_pred, zero_division=0),
        "recall": recall_score(y, y_pred, zero_division=0),
        "roc_auc": roc_auc_score(y, y_proba),
    }


def entrenar(
    config: dict[str, Any],
    estrategia: str = "b",
    tracking_uri: str | None = None,
    periodo_train: str | None = None,
    periodo_eval: str | None = None,
    registrar: bool = False,
    engine=None,
) -> dict[str, Any]:
    """Entrena una estrategia, la loguea en MLflow y opcionalmente la registra.

    Parameters
    ----------
    estrategia: "a" (logística), "b" (gradient boosting) o "c" (segmentada).
    tracking_uri, periodo_train, periodo_eval: si no se dan, se toman de `config`.
    registrar: si True, deja el modelo versionado en el Model Registry de
        MLflow bajo `config["modelos"]["nombre_registro_mlflow"]`.
    engine: engine de SQLAlchemy ya construido (para tests); si no se da,
        `cargar_creditos_features` construye uno nuevo.
    """
    if estrategia not in ESTRATEGIAS_VALIDAS:
        raise ValueError(f"Estrategia desconocida: {estrategia!r}. Usa una de {ESTRATEGIAS_VALIDAS}.")

    modelos_cfg = config["modelos"]
    periodo_train = periodo_train or config["periodos"]["train"]
    periodo_eval = periodo_eval or config["periodos"]["eval"]
    tracking_uri = tracking_uri or modelos_cfg["tracking_uri_default"]

    mlflow.set_tracking_uri(tracking_uri)
    mlflow.set_experiment(modelos_cfg["experimento_mlflow"])

    df_train_completo = cargar_creditos_features(config, periodo=periodo_train, engine=engine)
    df_eval = cargar_creditos_features(config, periodo=periodo_eval, engine=engine)

    X_completo, y_completo = construir_matriz_features(df_train_completo, config)
    X_train, X_holdout, y_train, y_holdout = train_test_split(
        X_completo, y_completo, test_size=0.25, random_state=42, stratify=y_completo
    )
    X_eval, y_eval = construir_matriz_features(df_eval, config)

    sufijo_train = periodo_train.replace("-", "")
    sufijo_eval = periodo_eval.replace("-", "")

    with mlflow.start_run(run_name=f"estrategia-{estrategia}-{periodo_train}") as run:
        mlflow.log_param("estrategia", estrategia)
        mlflow.log_param("periodo_train", periodo_train)
        mlflow.log_param("periodo_eval_produccion", periodo_eval)
        mlflow.log_param("n_features", len(X_completo.columns))

        modelo = _entrenar_modelo(estrategia, X_train, y_train, config)

        metricas_holdout = evaluar(modelo, X_holdout, y_holdout)
        for k, v in metricas_holdout.items():
            mlflow.log_metric(f"holdout_{sufijo_train}_{k}", v)

        metricas_produccion = evaluar(modelo, X_eval, y_eval)
        for k, v in metricas_produccion.items():
            mlflow.log_metric(f"produccion_{sufijo_eval}_{k}", v)
            mlflow.log_metric(f"degradacion_{k}", metricas_holdout[k] - v)

        nombre_registro = modelos_cfg["nombre_registro_mlflow"] if registrar else None
        mlflow.sklearn.log_model(
            modelo,
            name="modelo",
            serialization_format="cloudpickle",
            registered_model_name=nombre_registro,
        )

        resumen = {
            "run_id": run.info.run_id,
            "estrategia": estrategia,
            "metricas_holdout": metricas_holdout,
            "metricas_produccion": metricas_produccion,
        }
        print(f"Run ID: {run.info.run_id}")
        print(f"Estrategia {estrategia} -- holdout ({periodo_train}): {metricas_holdout}")
        print(f"Estrategia {estrategia} -- producción ({periodo_eval}): {metricas_produccion}")
        return resumen
