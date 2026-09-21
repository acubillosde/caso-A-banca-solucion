"""Pruebas de `banca.validation.checks`."""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from banca.features.build_features import construir_matriz_features
from banca.validation.checks import (
    calcular_psi,
    verificar_brecha_sesgo,
    verificar_orden_temporal,
    verificar_psi,
    verificar_sin_leakage,
)


def test_psi_es_cero_para_distribuciones_identicas():
    referencia = pd.Series(np.random.default_rng(1).normal(size=1000))
    assert calcular_psi(referencia, referencia.copy()) == pytest.approx(0.0, abs=1e-9)


def test_psi_maneja_nulos_sin_arruinar_el_calculo():
    """Regresión del bug real encontrado en la validación en vivo de este
    caso: sin dropna(), un breakpoint NaN de np.quantile producía PSI=0.0
    en silencio en vez del drift real."""
    rng = np.random.default_rng(2)
    referencia = pd.Series(rng.normal(0.32, 0.1, 1000))
    actual = pd.Series(rng.normal(0.45, 0.1, 1000))  # distribución claramente distinta
    referencia_con_nulos = referencia.copy()
    referencia_con_nulos.iloc[:50] = np.nan
    actual_con_nulos = actual.copy()
    actual_con_nulos.iloc[:30] = np.nan

    psi = calcular_psi(referencia_con_nulos, actual_con_nulos)
    assert psi > 0.1, "el drift real entre las dos distribuciones debe reflejarse en el PSI"


def test_verificar_psi_marca_alerta_cuando_hay_shock(df_periodo_train, df_periodo_eval, config):
    resultado = verificar_psi(df_periodo_train, df_periodo_eval, config)
    assert resultado["alerta_disparada"], (
        "el fixture de eval simula un shock deliberado -- debe disparar alerta de PSI"
    )
    assert not resultado["variables_en_alerta"].empty


def test_verificar_psi_no_alerta_para_el_mismo_periodo(df_periodo_train, config):
    resultado = verificar_psi(df_periodo_train, df_periodo_train, config)
    assert not resultado["alerta_disparada"]


def test_verificar_sin_leakage_pasa_con_columnas_correctas(config):
    from banca.features.build_features import columnas_features

    verificar_sin_leakage(columnas_features(config), config)  # no debe lanzar


def test_verificar_sin_leakage_falla_si_se_cuela_el_target(config):
    from banca.features.build_features import columnas_features

    columnas_contaminadas = columnas_features(config) + ["default_90dias"]
    with pytest.raises(AssertionError, match="ANTI-LEAKAGE"):
        verificar_sin_leakage(columnas_contaminadas, config)


def test_verificar_sin_leakage_falla_si_se_cuela_periodo(config):
    from banca.features.build_features import columnas_features

    with pytest.raises(AssertionError, match="ANTI-LEAKAGE"):
        verificar_sin_leakage(columnas_features(config) + ["periodo"], config)


def test_verificar_orden_temporal_pasa_en_orden_correcto():
    verificar_orden_temporal("2022-Q4", "2023-Q4")  # no debe lanzar


@pytest.mark.parametrize("train, eval_", [("2023-Q4", "2022-Q4"), ("2022-Q4", "2022-Q4")])
def test_verificar_orden_temporal_falla_si_no_es_posterior(train, eval_):
    with pytest.raises(AssertionError, match="VALIDACIÓN TEMPORAL"):
        verificar_orden_temporal(train, eval_)


def test_verificar_brecha_sesgo_detecta_brecha_grande(df_periodo_eval, config):
    """Un "modelo" que solo acierta para un segmento debe producir una
    brecha de recall detectable y marcada como inaceptable."""
    df = df_periodo_eval.copy()
    df["prediccion"] = np.where(df["tipo_empleo"] == "asalariado", df["default_90dias"], 0)

    resultado = verificar_brecha_sesgo(df, "default_90dias", "prediccion", config)
    assert resultado["brecha_recall"] > 0
    segmentos_no_asalariado_con_default = df[
        (df["tipo_empleo"] != "asalariado") & (df["default_90dias"] == 1)
    ]
    if not segmentos_no_asalariado_con_default.empty:
        assert not resultado["brecha_aceptable"]
