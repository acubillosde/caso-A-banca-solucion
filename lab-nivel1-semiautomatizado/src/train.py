"""Entrenamiento con tracking de experimentos (Nivel 1 de madurez).

Diferencia central frente a `01-fundamentos-tecnicos/lab-01-pipeline-manual`:
cada corrida de este script queda registrada en MLflow con sus parámetros,
sus métricas (incluyendo la degradación 2022-Q4 -> 2023-Q4 que en el lab
manual solo se veía una vez, en una celda, sin quedar guardada en ningún
lado) y, opcionalmente, el modelo mismo queda versionado en el Model
Registry con un estado de ciclo de vida (`None` / `Staging` / `Production`).

Uso:
    cd 04-stack-tecnico/lab-nivel1-semiautomatizado
    python -m src.train                            # tracking a ./mlflow.db (SQLite local)
    python -m src.train --tracking-uri http://localhost:5000  # MLflow del docker-compose
    python -m src.train --registrar                # además registra el modelo en el Model Registry
"""
from __future__ import annotations

import argparse
import hashlib
from pathlib import Path

import mlflow
import mlflow.sklearn
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split

from src.features import construir_matriz_features

RUTA_DATASET = (
    Path(__file__).resolve().parents[3]
    / "curso-mlops"
    / "datasets-sinteticos"
    / "scoring-crediticio-banca"
    / "scoring_crediticio_banca.csv"
)
NOMBRE_EXPERIMENTO = "scoring-crediticio-banca-nivel1"
NOMBRE_MODELO_REGISTRO = "scoring-crediticio-banca"


def hash_dataset(ruta: Path) -> str:
    """Hash de contenido del CSV -- el mismo principio que usa DVC internamente.

    Sirve para dejar, como parámetro de MLflow, una huella verificable de
    *exactamente* qué versión de datos produjo esta corrida, sin necesitar
    todavía que DVC esté configurado (ver README de este lab, sección 3,
    para el versionado completo con DVC).
    """
    return hashlib.sha256(ruta.read_bytes()).hexdigest()[:12]


def evaluar(modelo: LogisticRegression, X: pd.DataFrame, y: pd.Series) -> dict[str, float]:
    y_pred = modelo.predict(X)
    y_proba = modelo.predict_proba(X)[:, 1]
    return {
        "accuracy": accuracy_score(y, y_pred),
        "precision": precision_score(y, y_pred, zero_division=0),
        "recall": recall_score(y, y_pred, zero_division=0),
        "roc_auc": roc_auc_score(y, y_proba),
    }


def entrenar(
    c: float = 1.0,
    periodo_train: str = "2022-Q4",
    periodo_eval: str = "2023-Q4",
    tracking_uri: str = "sqlite:///mlflow.db",
    registrar: bool = False,
) -> str:
    mlflow.set_tracking_uri(tracking_uri)
    mlflow.set_experiment(NOMBRE_EXPERIMENTO)

    df = pd.read_csv(RUTA_DATASET)
    df_train = df[df["periodo"] == periodo_train].copy()
    df_eval = df[df["periodo"] == periodo_eval].copy()

    X, y = construir_matriz_features(df_train)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=42, stratify=y
    )

    # MLflow permite guiones en nombres de métrica, pero el parser de
    # `order_by` de search_runs los interpreta como operador de resta si no
    # van entre backticks -- por eso se usa un sufijo sin guiones aquí
    # (ej. "2022Q4") solo para las claves de métrica, no para los params.
    sufijo_train = periodo_train.replace("-", "")
    sufijo_eval = periodo_eval.replace("-", "")

    with mlflow.start_run(run_name=f"logreg-C{c}-{periodo_train}") as run:
        mlflow.log_param("modelo", "LogisticRegression")
        mlflow.log_param("C", c)
        mlflow.log_param("periodo_train", periodo_train)
        mlflow.log_param("periodo_eval_produccion", periodo_eval)
        mlflow.log_param("n_features", len(X.columns))
        mlflow.set_tag("dataset_sha256_12", hash_dataset(RUTA_DATASET))
        mlflow.set_tag(
            "nota",
            "Nivel 1: tracking automático. Compara esta corrida con otras en "
            "la UI de MLflow -- eso es lo que el Nivel 0 no permitía hacer.",
        )

        modelo = LogisticRegression(C=c, max_iter=2000)
        modelo.fit(X_train, y_train)

        metricas_holdout = evaluar(modelo, X_test, y_test)
        for k, v in metricas_holdout.items():
            mlflow.log_metric(f"holdout_{sufijo_train}_{k}", v)

        X_eval, y_eval = construir_matriz_features(df_eval)
        metricas_produccion = evaluar(modelo, X_eval, y_eval)
        for k, v in metricas_produccion.items():
            mlflow.log_metric(f"produccion_{sufijo_eval}_{k}", v)
            mlflow.log_metric(
                f"degradacion_{k}", metricas_holdout[k] - v
            )

        mlflow.sklearn.log_model(
            modelo,
            artifact_path="modelo",
            serialization_format="cloudpickle",
            registered_model_name=NOMBRE_MODELO_REGISTRO if registrar else None,
        )

        print(f"Run ID: {run.info.run_id}")
        print(f"Métricas holdout ({periodo_train}): {metricas_holdout}")
        print(f"Métricas producción ({periodo_eval}): {metricas_produccion}")
        return run.info.run_id


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--c", type=float, default=1.0, help="Regularización C de LogisticRegression"
    )
    parser.add_argument("--periodo-train", default="2022-Q4")
    parser.add_argument("--periodo-eval", default="2023-Q4")
    parser.add_argument(
        "--tracking-uri",
        default="sqlite:///mlflow.db",
        help="Ej: http://localhost:5000 si el docker-compose de infra-curso-mlops/infra/docker está arriba",
    )
    parser.add_argument(
        "--registrar",
        action="store_true",
        help="Registra el modelo en el MLflow Model Registry",
    )
    args = parser.parse_args()
    entrenar(
        c=args.c,
        periodo_train=args.periodo_train,
        periodo_eval=args.periodo_eval,
        tracking_uri=args.tracking_uri,
        registrar=args.registrar,
    )


if __name__ == "__main__":
    main()
