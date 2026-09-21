"""Pruebas de `banca.features.build_features`.

Cubren lo que la regla 1 del refactor exige explícitamente: que
`build_features` no tenga leakage temporal y que produzca exactamente
las columnas esperadas -- sin necesitar la bodega real.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from banca.features.build_features import (
    COLUMNAS_NO_FEATURE,
    columnas_features,
    construir_matriz_features,
    feature_engineering,
)


def test_feature_engineering_codifica_categoricas(df_periodo_train, config):
    procesado = feature_engineering(df_periodo_train, config)
    assert procesado["tipo_empleo_cod"].notna().all()
    assert procesado["nivel_educativo_cod"].notna().all()
    assert set(procesado["tipo_empleo_cod"].unique()) <= {0, 1, 2, 3}


def test_feature_engineering_imputa_ratio_deuda_ingreso(df_periodo_train, config):
    assert df_periodo_train["ratio_deuda_ingreso"].isna().any(), (
        "el fixture debe tener al menos un nulo real para que este test sea significativo"
    )
    procesado = feature_engineering(df_periodo_train, config)
    assert procesado["ratio_deuda_ingreso"].isna().sum() == 0
    valor_esperado = config["features"]["imputacion_ratio_deuda_ingreso"]
    filas_originalmente_nulas = df_periodo_train["ratio_deuda_ingreso"].isna()
    assert (procesado.loc[filas_originalmente_nulas, "ratio_deuda_ingreso"] == valor_esperado).all()


def test_construir_matriz_features_sin_nulos(df_periodo_train, config):
    X, y = construir_matriz_features(df_periodo_train, config)
    assert X.isna().sum().sum() == 0
    assert len(X) == len(y) == len(df_periodo_train)


def test_construir_matriz_features_columnas_esperadas(df_periodo_train, config):
    X, _ = construir_matriz_features(df_periodo_train, config)
    assert list(X.columns) == columnas_features(config)


def test_ninguna_columna_prohibida_es_feature(config):
    """Chequeo de leakage a nivel de definición: cliente_id, periodo y el
    target nunca deben aparecer en la lista de columnas de entrada."""
    assert not (COLUMNAS_NO_FEATURE & set(columnas_features(config)))


def test_feature_engineering_es_pura(df_periodo_train, config):
    """Misma entrada -> misma salida, sin mutar el DataFrame original --
    condición necesaria para poder llamarla igual en train y en predict
    sin efectos de orden."""
    original = df_periodo_train.copy(deep=True)
    _ = feature_engineering(df_periodo_train, config)
    pd.testing.assert_frame_equal(df_periodo_train, original)

    a = feature_engineering(df_periodo_train, config)
    b = feature_engineering(df_periodo_train, config)
    pd.testing.assert_frame_equal(a, b)


def test_categoria_desconocida_produce_error_explicito(df_periodo_train, config):
    """Una categoría de tipo_empleo/nivel_educativo no vista en config.yaml
    debe fallar con un mensaje claro, no colarse como NaN silencioso."""
    df_con_categoria_nueva = df_periodo_train.copy()
    df_con_categoria_nueva.loc[df_con_categoria_nueva.index[0], "tipo_empleo"] = "freelance_nuevo"
    with pytest.raises(ValueError, match="NaN después de feature_engineering"):
        construir_matriz_features(df_con_categoria_nueva, config)
