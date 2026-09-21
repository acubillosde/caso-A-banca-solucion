"""Inferencia: carga un modelo ya entrenado y puntúa datos nuevos.

Esta es la función que consumirá el servicio de BentoML en el lab de
serving (`04-stack-tecnico`): recibe un DataFrame con las columnas
crudas de `curated_banca.creditos_features` (sin `default_90dias`, que
en producción todavía no existe) y devuelve la probabilidad de default.

Usa `features.build_features.construir_matriz_features` -- la MISMA
función que `models.train` usa para entrenar -- para que la
transformación de una fila nueva en producción sea exactamente la que
el modelo vio al entrenar. Esta es la garantía anti-*skew* central del
paquete: si `build_features` cambiara solo para scoring (o solo para
entrenamiento), un cliente podría recibir una probabilidad calculada
con una lógica distinta a la que el modelo aprendió.
"""
from __future__ import annotations

from typing import Any

import mlflow.sklearn
import pandas as pd

from banca.features.build_features import construir_matriz_features


def cargar_modelo(nombre_registro: str, alias_o_version: str = "campeon", tracking_uri: str | None = None):
    """Carga un modelo del MLflow Model Registry por alias (ej. "campeon") o versión.

    Acepta tanto un alias (`models:/<nombre>@<alias>`) como un número de
    versión (`models:/<nombre>/<version>`) -- útil para reproducir el
    scoring de una versión específica durante una auditoría.
    """
    if tracking_uri:
        mlflow.set_tracking_uri(tracking_uri)

    uri = (
        f"models:/{nombre_registro}/{alias_o_version}"
        if alias_o_version.isdigit()
        else f"models:/{nombre_registro}@{alias_o_version}"
    )
    return mlflow.sklearn.load_model(uri)


def predecir(modelo, data: pd.DataFrame, config: dict[str, Any]) -> pd.DataFrame:
    """Puntúa `data` con `modelo` y devuelve `cliente_id`/`periodo` + probabilidad.

    `data` debe traer las mismas columnas crudas que
    `curated_banca.creditos_features` (típicamente el resultado de
    `data.loader.cargar_creditos_features` sobre el periodo más reciente).
    """
    X, _ = construir_matriz_features(data, config)
    proba_default = modelo.predict_proba(X)[:, 1]

    resultado = data[["cliente_id", "periodo"]].copy()
    resultado["probabilidad_default"] = proba_default
    return resultado
