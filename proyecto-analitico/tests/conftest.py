"""Fixtures compartidas: config real del proyecto + un DataFrame sintético
con la forma exacta de `curated_banca.creditos_features`, para poder
probar `features`/`validation`/`models` sin una base de datos real."""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from banca.config import cargar_config


@pytest.fixture
def config():
    return cargar_config()


def _generar_periodo(rng: np.random.Generator, periodo: str, n: int, shock: float = 0.0) -> pd.DataFrame:
    return pd.DataFrame(
        {
            "cliente_id": [f"CLI-{periodo}-{i:04d}" for i in range(n)],
            "periodo": periodo,
            "edad": rng.integers(20, 70, n),
            "nivel_educativo": rng.choice(
                ["secundaria", "tecnico", "pregrado", "posgrado"], n
            ),
            "tipo_empleo": rng.choice(
                ["asalariado", "independiente", "informal", "desempleado"], n
            ),
            "antiguedad_laboral_meses": rng.integers(0, 240, n),
            "ingresos_mensuales": rng.normal(3_000_000, 800_000, n).clip(min=0),
            "gastos_mensuales_estimados": rng.normal(1_500_000, 500_000, n).clip(min=0),
            "ratio_deuda_ingreso": np.where(
                rng.random(n) < 0.01, np.nan, rng.normal(0.32 + shock, 0.1, n).clip(0, 1)
            ),
            "num_creditos_activos": rng.integers(0, 6, n),
            "num_productos_bancarios": rng.integers(1, 5, n),
            "historial_pagos_atrasados_12m": rng.integers(0, 5, n),
            "peor_mora_dias": rng.integers(0, 120, n),
            "score_buro_credito": rng.integers(300, 850, n),
            "monto_solicitado": rng.normal(10_000_000, 4_000_000, n).clip(min=500_000),
            "plazo_meses": rng.choice([12, 24, 36, 48, 60], n),
            "tasa_interes_anual": rng.normal(0.22 + shock, 0.05, n).clip(0.05, 0.6),
            "proposito_credito": rng.choice(["vehiculo", "libre_inversion", "vivienda"], n),
            "default_90dias": rng.binomial(1, 0.08 + shock, n),
        }
    )


@pytest.fixture
def df_periodo_train() -> pd.DataFrame:
    return _generar_periodo(np.random.default_rng(42), "2022-Q4", 500)


@pytest.fixture
def df_periodo_eval() -> pd.DataFrame:
    # shock positivo: simula el deterioro macro del Acto II del caso --
    # mismo generador, distribución desplazada, para que PSI/drift no den
    # trivialmente cero al comparar contra df_periodo_train.
    return _generar_periodo(np.random.default_rng(43), "2023-Q4", 500, shock=0.06)
