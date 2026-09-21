"""Wrapper de Evidently AI para el reporte de drift de `curated_banca.creditos_features`.

`validation.checks.verificar_psi` calcula PSI a mano -- es lo que un
data scientist corre en el notebook de Sprint 1 para *entender* el
drift, variable por variable. Este módulo envuelve la misma pregunta
("¿cambió la distribución de mi conjunto de entrada?") con Evidently
para producir un reporte estándar que:

- Un DAG de Airflow puede invocar sin depender de la implementación
  manual de PSI (Evidently trae sus propios tests estadísticos por tipo
  de columna).
- Se puede guardar como HTML/JSON para el "runbook de monitoreo de
  drift con umbral y responsable de acción" que el caso pide como
  entregable de Sprint 2.

Es la pieza de Nivel 3 (CI/CD/CT) del proyecto: Nivel 1 mide drift a
mano en un notebook cuando alguien se acuerda de correrlo; Nivel 3 lo
mide automáticamente en cada ciclo y puede disparar el reentrenamiento
él mismo (ver `pipelines/dag_reentrenamiento.py`).
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd
from evidently.metric_preset import DataDriftPreset
from evidently.report import Report

from banca.features.build_features import columnas_features, feature_engineering


def generar_reporte_drift(
    df_referencia: pd.DataFrame,
    df_actual: pd.DataFrame,
    config: dict[str, Any],
) -> Report:
    """Corre `DataDriftPreset` de Evidently sobre las columnas de features del modelo.

    Recibe los DataFrames crudos de `curated_banca` y aplica
    `feature_engineering` antes de comparar -- igual que `verificar_psi`
    -- para que la pregunta sea exactamente la misma que esa función
    responde a mano: ¿cambiaron las variables que el modelo usa como
    entrada?, no "cambió algo en la tabla" en general.
    """
    columnas = columnas_features(config)
    df_referencia_procesado = feature_engineering(df_referencia, config)
    df_actual_procesado = feature_engineering(df_actual, config)
    reporte = Report(metrics=[DataDriftPreset()])
    reporte.run(
        reference_data=df_referencia_procesado[columnas],
        current_data=df_actual_procesado[columnas],
    )
    return reporte


def evaluar_drift(
    df_referencia: pd.DataFrame,
    df_actual: pd.DataFrame,
    config: dict[str, Any],
) -> dict[str, Any]:
    """Corre el reporte y lo reduce a lo que el pipeline necesita para decidir.

    Devuelve la proporción de columnas con drift detectado
    (`share_of_drifted_columns`, tal como lo calcula Evidently) y si esa
    proporción supera `config["monitoreo"]["drift_share_umbral"]`.
    """
    reporte = generar_reporte_drift(df_referencia, df_actual, config)
    resultado = reporte.as_dict()
    metricas_drift = next(
        m["result"] for m in resultado["metrics"] if m["metric"] == "DatasetDriftMetric"
    )
    umbral = config["monitoreo"]["drift_share_umbral"]
    share = metricas_drift["share_of_drifted_columns"]

    return {
        "share_of_drifted_columns": share,
        "dataset_drift_detectado": metricas_drift["dataset_drift"],
        "umbral": umbral,
        "alerta_disparada": share >= umbral,
        "reporte": reporte,
    }


def guardar_reporte_html(reporte: Report, ruta_salida: str | Path) -> Path:
    """Guarda el reporte como HTML -- el artefacto que va al runbook de monitoreo."""
    ruta_salida = Path(ruta_salida)
    ruta_salida.parent.mkdir(parents=True, exist_ok=True)
    reporte.save_html(str(ruta_salida))
    return ruta_salida
