"""Feature engineering -- reexporta `banca.features.build_features`.

Hasta esta actualización, este módulo tenía su propia copia de
`feature_engineering`/`construir_matriz_features` que usaba `genero`
como feature de entrada -- una variable que
`curated_banca.creditos_features` excluye explícitamente por gobierno
de datos (ver `infra-curso-mlops/infra/gobernanza-accesos.md`) precisamente por ser un eje
de discriminación. Ese uso incorrecto sobrevivió porque este lab (y su
antecesor, `01-fundamentos-tecnicos/lab-01-pipeline-manual`) nació antes
de que existiera la bodega gobernada. Se reexporta desde
`caso-A-banca/proyecto-analitico` -- la definición
canónica del caso -- en vez de mantener una segunda copia que pueda
volver a divergir.

Esto NO cambia el resto del lab: `RUTA_DATASET` en `src/train.py` sigue
apuntando al CSV de `datasets-sinteticos/` (este lab es, a propósito, la
versión "sin bodega" que precede a
`04-stack-tecnico/lab-nivel2-cicd`) -- lo único que cambia es que la
función de features ya no reinventa qué es una columna válida.

Requiere tener instalado el paquete `banca` en modo editable:

    pip install -e ../proyecto-analitico
"""
from __future__ import annotations

from banca.config import cargar_config
from banca.features.build_features import (
    TARGET,
    columnas_features,
    construir_matriz_features as _construir_matriz_features_pkg,
    feature_engineering as _feature_engineering_pkg,
)

_CONFIG = cargar_config()

FEATURES = columnas_features(_CONFIG)


def feature_engineering(data):
    return _feature_engineering_pkg(data, _CONFIG)


def construir_matriz_features(data):
    return _construir_matriz_features_pkg(data, _CONFIG)
