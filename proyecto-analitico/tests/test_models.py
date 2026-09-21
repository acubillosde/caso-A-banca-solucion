"""Pruebas de `banca.models.train`/`predict` -- sin bodega ni servidor MLflow real.

`entrenar()` se prueba de punta a punta contra un tracking URI SQLite en
un directorio temporal (MLflow local, sin red) y con
`cargar_creditos_features` reemplazada por los fixtures sintéticos, para
que la prueba sea rápida y determinista.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from banca.features.build_features import construir_matriz_features
from banca.models.predict import predecir
from banca.models.train import ModeloSegmentado, entrenar, evaluar


@pytest.fixture(autouse=True)
def _mockear_carga_de_datos(monkeypatch, df_periodo_train, df_periodo_eval):
    datos_por_periodo = {"2022-Q4": df_periodo_train, "2023-Q4": df_periodo_eval}

    def _fake_cargar(config, periodo=None, engine=None):
        return datos_por_periodo[periodo]

    monkeypatch.setattr("banca.models.train.cargar_creditos_features", _fake_cargar)


@pytest.fixture
def tracking_uri_local(tmp_path):
    return f"sqlite:///{tmp_path / 'mlflow.db'}"


def test_entrenar_estrategia_a(config, tracking_uri_local):
    resumen = entrenar(config, estrategia="a", tracking_uri=tracking_uri_local)
    assert resumen["estrategia"] == "a"
    assert set(resumen["metricas_holdout"]) == {"accuracy", "precision", "recall", "roc_auc"}
    assert 0.0 <= resumen["metricas_produccion"]["roc_auc"] <= 1.0


def test_entrenar_estrategia_b(config, tracking_uri_local):
    resumen = entrenar(config, estrategia="b", tracking_uri=tracking_uri_local)
    assert resumen["estrategia"] == "b"
    assert 0.0 <= resumen["metricas_holdout"]["roc_auc"] <= 1.0


def test_entrenar_estrategia_c_segmentada(config, tracking_uri_local):
    resumen = entrenar(config, estrategia="c", tracking_uri=tracking_uri_local)
    assert resumen["estrategia"] == "c"
    assert 0.0 <= resumen["metricas_produccion"]["roc_auc"] <= 1.0


def test_entrenar_estrategia_invalida_falla(config, tracking_uri_local):
    with pytest.raises(ValueError, match="Estrategia desconocida"):
        entrenar(config, estrategia="z", tracking_uri=tracking_uri_local)


def test_modelo_segmentado_enruta_por_segmento(df_periodo_train, config):
    """Cada fila debe ser puntuada por el sub-modelo de SU propio segmento,
    no por un promedio ni por el del primer segmento encontrado."""
    X, y = construir_matriz_features(df_periodo_train, config)
    columna_segmento = "tipo_empleo_cod"

    from sklearn.ensemble import GradientBoostingClassifier

    modelos = {}
    for valor, idx in X.groupby(columna_segmento).groups.items():
        modelos[valor] = GradientBoostingClassifier(random_state=42).fit(X.loc[idx], y.loc[idx])

    modelo_segmentado = ModeloSegmentado(modelos, columna_segmento)
    predicciones = modelo_segmentado.predict(X)
    proba = modelo_segmentado.predict_proba(X)

    assert len(predicciones) == len(X)
    assert proba.shape == (len(X), 2)

    for valor, idx in X.groupby(columna_segmento).groups.items():
        esperado = modelos[valor].predict(X.loc[idx])
        posiciones = X.index.get_indexer(idx)
        np.testing.assert_array_equal(predicciones[posiciones], esperado)


def test_modelo_segmentado_falla_con_segmento_no_visto(df_periodo_train, config):
    X, y = construir_matriz_features(df_periodo_train, config)
    columna_segmento = "tipo_empleo_cod"
    valores_presentes = X[columna_segmento].unique()

    from sklearn.ensemble import GradientBoostingClassifier

    modelos = {
        v: GradientBoostingClassifier(random_state=42).fit(
            X[X[columna_segmento] == v], y[X[columna_segmento] == v]
        )
        for v in valores_presentes[:-1]  # deja el último segmento sin modelo
    }
    modelo_segmentado = ModeloSegmentado(modelos, columna_segmento)

    with pytest.raises(ValueError, match="Segmentos sin modelo entrenado"):
        modelo_segmentado.predict(X)


def test_predecir_usa_las_mismas_features_que_entrenamiento(df_periodo_train, config):
    """Garantía anti-skew: predecir() debe apoyarse en construir_matriz_features,
    no en una transformación paralela."""
    from sklearn.linear_model import LogisticRegression

    X, y = construir_matriz_features(df_periodo_train, config)
    modelo = LogisticRegression(max_iter=2000).fit(X, y)

    resultado = predecir(modelo, df_periodo_train, config)
    assert list(resultado.columns) == ["cliente_id", "periodo", "probabilidad_default"]
    assert len(resultado) == len(df_periodo_train)
    assert resultado["probabilidad_default"].between(0, 1).all()


def test_evaluar_devuelve_las_cuatro_metricas(df_periodo_train, config):
    from sklearn.linear_model import LogisticRegression

    X, y = construir_matriz_features(df_periodo_train, config)
    modelo = LogisticRegression(max_iter=2000).fit(X, y)
    metricas = evaluar(modelo, X, y)
    assert set(metricas) == {"accuracy", "precision", "recall", "roc_auc"}
