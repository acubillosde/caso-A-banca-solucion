"""Feature engineering de `curated_banca.creditos_features`.

Esta es la ÚNICA definición de `feature_engineering`/`construir_matriz_features`
del proyecto. La usan, sin reimplementarla:

- `models.train` para construir (X, y) de entrenamiento y evaluación.
- `models.predict` para construir X sobre datos nuevos antes de puntuar.
- `notebooks/01-eda-exploratorio.ipynb` para el EDA de Sprint 1.
- `validation.checks` para el chequeo de leakage (verifica que ninguna
  columna fuera de `FEATURES` se haya colado).

Que entrenamiento y scoring llamen literalmente a la misma función es lo
que evita el tipo de *training/serving skew* más común en producción: un
notebook que "recuerda" transformar una columna al entrenar pero un
servicio de scoring que la olvida (o la transforma distinto) porque la
lógica vive duplicada en dos lugares. Ver `validation/checks.py` para la
verificación explícita de esta garantía.
"""
from __future__ import annotations

from typing import Any

import pandas as pd

TARGET = "default_90dias"

# Identificador y periodo nunca son features -- son claves, no señales
# predictivas. Se excluyen explícitamente (además de no aparecer en
# FEATURES) para que `validation.checks.verificar_sin_leakage` tenga
# algo concreto contra qué comparar.
COLUMNAS_NO_FEATURE = {"cliente_id", "periodo", TARGET}


def feature_engineering(data: pd.DataFrame, config: dict[str, Any]) -> pd.DataFrame:
    """Aplica la codificación e imputación estándar sobre `curated_banca.creditos_features`.

    Determinista y sin estado: la misma entrada produce siempre la misma
    salida, y no aprende nada de los datos (los mapas de codificación y
    el valor de imputación vienen de `config`, no se recalculan aquí).
    Eso es lo que permite llamarla igual en entrenamiento y en scoring
    de una sola fila nueva.
    """
    fc = config["features"]
    d = data.copy()

    mapa_tipo_empleo = fc["columnas_categoricas"]["tipo_empleo"]
    mapa_nivel_educativo = fc["columnas_categoricas"]["nivel_educativo"]

    d["tipo_empleo_cod"] = d["tipo_empleo"].map(mapa_tipo_empleo)
    d["nivel_educativo_cod"] = d["nivel_educativo"].map(mapa_nivel_educativo)
    d["ratio_deuda_ingreso"] = d["ratio_deuda_ingreso"].fillna(
        fc["imputacion_ratio_deuda_ingreso"]
    )
    return d


def columnas_features(config: dict[str, Any]) -> list[str]:
    """Lista de columnas de entrada del modelo -- explícita para poder
    importarla desde `validation.checks` y desde los tests sin duplicarla."""
    return [
        "edad",
        "nivel_educativo_cod",
        "tipo_empleo_cod",
        "antiguedad_laboral_meses",
        "ingresos_mensuales",
        "gastos_mensuales_estimados",
        "ratio_deuda_ingreso",
        "num_creditos_activos",
        "num_productos_bancarios",
        "historial_pagos_atrasados_12m",
        "peor_mora_dias",
        "score_buro_credito",
        "monto_solicitado",
        "plazo_meses",
        "tasa_interes_anual",
    ]


def construir_matriz_features(
    data: pd.DataFrame, config: dict[str, Any]
) -> tuple[pd.DataFrame, pd.Series]:
    """Devuelve (X, y) listos para entrenar/evaluar/puntuar, a partir del dataset curado.

    Usada tanto por `models.train.entrenar` (con `y` real, para ajustar
    el modelo) como por `models.predict.predecir` (donde `y` se ignora,
    porque en producción no existe todavía) -- por eso siempre devuelve
    ambos, en vez de tener una función separada para cada caso que
    pudiera divergir con el tiempo.
    """
    procesado = feature_engineering(data, config)
    features = columnas_features(config)

    faltantes = [c for c in features if procesado[c].isna().any()]
    if faltantes:
        raise ValueError(
            f"Las columnas {faltantes} tienen NaN después de feature_engineering. "
            "Esto suele indicar una categoría no vista en los mapas de "
            "codificación de config.yaml (tipo_empleo/nivel_educativo): "
            "revisa si el dataset de producción trae valores nuevos."
        )

    target = TARGET if TARGET in procesado.columns else None
    y = procesado[target] if target else pd.Series(dtype="float64")
    return procesado[features], y
