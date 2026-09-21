"""Conexión a la bodega de datos y lectura de `curated_banca.creditos_features`.

Se conecta siempre con el rol `data_scientist_banca` (ver
`curso-mlops/infra/gobernanza-accesos.md`): lectura completa de
`curated_banca`, sin acceso a `raw_banca` ni a la columna `genero` de
`staging_banca`. Esa restricción de gobierno de datos no se modela aquí
-- ya la impone la base de datos -- este módulo simplemente no puede
leer lo que el rol no puede leer.

Es la ÚNICA función del paquete que abre una conexión a Postgres.
`features`, `models` y `validation` reciben siempre un DataFrame ya
cargado, nunca abren su propia conexión -- así se pueden probar con
`pytest` (`tests/`) sin necesitar una base de datos real.
"""
from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import Engine

RUTA_ENV_DEFAULT = (
    Path(__file__).resolve().parents[5] / "infra-curso-mlops" / "infra" / "docker" / ".env"
)


def construir_engine(config: dict[str, Any], ruta_env: str | Path = RUTA_ENV_DEFAULT) -> Engine:
    """Construye el engine de SQLAlchemy hacia la bodega, como `data_scientist_banca`.

    Lee host/puerto/base/contraseña de variables de entorno (cargadas
    desde `infra-curso-mlops/infra/docker/.env` si existe) según los nombres declarados en
    `config["warehouse"]` -- nunca hardcodeados en este módulo.
    """
    if Path(ruta_env).exists():
        load_dotenv(ruta_env)

    wh = config["warehouse"]
    host = os.environ.get(wh["host_env"], wh["host_default"])
    port = os.environ.get(wh["port_env"], wh["port_default"])
    db = os.environ.get(wh["db_env"], wh["db_default"])
    password = os.environ.get(wh["password_env"])

    if not password:
        raise RuntimeError(
            f"No se encontró la variable de entorno {wh['password_env']}. "
            f"Revisa que {ruta_env} exista y la defina (ver .env.example en "
            "esa misma carpeta)."
        )

    usuario = wh["usuario"]
    return create_engine(f"postgresql+psycopg2://{usuario}:{password}@{host}:{port}/{db}")


def cargar_creditos_features(
    config: dict[str, Any],
    periodo: str | None = None,
    engine: Engine | None = None,
) -> pd.DataFrame:
    """Lee `curated_banca.creditos_features`, opcionalmente filtrado por `periodo`.

    Parameters
    ----------
    config:
        Diccionario de configuración (ver `banca.config.cargar_config`).
    periodo:
        Si se da (ej. "2022-Q4"), filtra por esa columna en el WHERE de
        la consulta en vez de traer todo y filtrar en pandas -- con
        ~10k filas por periodo no es una diferencia de rendimiento
        crítica en este caso, pero es el patrón correcto contra una
        bodega real que sí puede crecer.
    engine:
        Permite inyectar un engine ya construido (para tests o para
        reusar conexión entre llamadas). Si no se da, se construye uno
        nuevo con `construir_engine`.
    """
    wh = config["warehouse"]
    engine = engine or construir_engine(config)

    tabla_completa = f"{wh['esquema']}.{wh['tabla']}"
    if periodo is not None:
        query = f"SELECT * FROM {tabla_completa} WHERE periodo = %(periodo)s"
        params = {"periodo": periodo}
    else:
        query = f"SELECT * FROM {tabla_completa}"
        params = None

    df = pd.read_sql(query, engine, params=params)
    if periodo is not None and df.empty:
        raise ValueError(
            f"No se encontraron filas en {tabla_completa} para periodo='{periodo}'. "
            "Revisa que el generador y el ETL de banca ya hayan corrido "
            "(ver README.md de este proyecto)."
        )
    return df
