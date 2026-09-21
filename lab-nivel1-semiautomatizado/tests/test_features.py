"""Pruebas unitarias del módulo de feature engineering (Nivel 1).

Esto es exactamente lo que el Nivel 0 no tenía: una prueba automática que
se ejecuta en cada commit (ver `.github/workflows/ci-lab-nivel1-semiautomatizado.yml`)
y que falla el pipeline si alguien rompe la lógica de features sin darse
cuenta -- por ejemplo, si cambia un mapa de codificación y olvida
actualizar el otro lado del pipeline.
"""
import numpy as np
import pandas as pd
import pytest

from src.features import (
    FEATURES,
    TARGET,
    construir_matriz_features,
    feature_engineering,
)


@pytest.fixture
def datos_ejemplo() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "edad": [23, 45],
            "genero": ["F", "M"],
            "nivel_educativo": ["tecnico", "posgrado"],
            "tipo_empleo": ["independiente", "asalariado"],
            "antiguedad_laboral_meses": [8, 120],
            "ingresos_mensuales": [900.0, 3200.0],
            "gastos_mensuales_estimados": [500.0, 1200.0],
            "ratio_deuda_ingreso": [0.163, np.nan],
            "num_creditos_activos": [2, 1],
            "num_productos_bancarios": [1, 3],
            "historial_pagos_atrasados_12m": [0, 0],
            "peor_mora_dias": [0, 0],
            "score_buro_credito": [942, 880],
            "monto_solicitado": [8844.53, 15000.0],
            "plazo_meses": [24, 36],
            "tasa_interes_anual": [16.33, 11.2],
            "default_90dias": [0, 0],
        }
    )


def test_feature_engineering_codifica_categoricas(datos_ejemplo):
    resultado = feature_engineering(datos_ejemplo)
    assert resultado.loc[0, "tipo_empleo_cod"] == 1  # independiente -> 1
    assert resultado.loc[1, "nivel_educativo_cod"] == 3  # posgrado -> 3


def test_genero_no_es_feature(datos_ejemplo):
    """`genero` está en el dataset crudo (viene de curated_banca... en
    realidad no: está excluido ahí, pero el CSV legacy de este lab sí lo
    trae) -- pero nunca debe convertirse en una columna de entrada del
    modelo. Ver `infra-curso-mlops/infra/gobernanza-accesos.md`: es un eje de
    discriminación excluido por gobierno de datos."""
    resultado = feature_engineering(datos_ejemplo)
    assert "genero_cod" not in resultado.columns
    assert "genero" not in FEATURES


def test_feature_engineering_imputa_ratio_deuda_ingreso(datos_ejemplo):
    resultado = feature_engineering(datos_ejemplo)
    assert not resultado["ratio_deuda_ingreso"].isna().any()
    assert resultado.loc[1, "ratio_deuda_ingreso"] == pytest.approx(0.319)


def test_construir_matriz_features_devuelve_columnas_esperadas(datos_ejemplo):
    X, y = construir_matriz_features(datos_ejemplo)
    assert list(X.columns) == FEATURES
    assert y.name == TARGET
    assert not X.isna().any().any()


def test_construir_matriz_features_falla_con_categoria_desconocida(datos_ejemplo):
    datos_ejemplo.loc[0, "tipo_empleo"] = "categoria_que_no_existe"
    with pytest.raises(ValueError, match="categoría no vista"):
        construir_matriz_features(datos_ejemplo)
