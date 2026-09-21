# Lab Nivel 1 — Tracking y versionado (semi-automatizado)

> **Nota de extracción:** este repo necesita DOS repos hermanos (mismo directorio padre): `curso-mlops` (de donde viene `datasets-sinteticos/`) e [`infra-curso-mlops`](https://github.com/TU-ORG/infra-curso-mlops) (Postgres, Airflow, MLflow -- salió de `curso-mlops` a su propio repo porque es un stack compartido por los 5 casos, no partible por caso). Las rutas de código ya están ajustadas para ese layout. **Excepción sin resolver:** el DAG de Airflow (`dags/dag_reentrenamiento_scoring.py`, si existe en esta rama) todavía asume que `proyecto-analitico` cuelga de `/opt/airflow/curso-mlops/03-casos-harvard/caso-A-banca/...` dentro del contenedor -- eso requiere actualizar el volumen de `infra-curso-mlops/infra/docker/docker-compose.yml` para montar también este repo, algo que esta extracción NO hizo todavía (toca infraestructura compartida por los 5 casos).

Lab técnico correspondiente al **Nivel 1** de
`02-modelos-madurez/modelo-madurez-mlops.md`. Toma el mismo problema de
`01-fundamentos-tecnicos/lab-01-pipeline-manual` (scoring crediticio,
dataset `datasets-sinteticos/scoring-crediticio-banca`) y resuelve sus
tres puntos de fricción con herramientas open source, sin infraestructura
cloud paga obligatoria:

| Fricción del Nivel 0 | Herramienta de este lab |
|---|---|
| Ningún registro de qué parámetros/métricas produjo cada corrida | **MLflow Tracking** |
| El modelo final es un `.pkl` suelto sin estado ni historial | **MLflow Model Registry** |
| El dataset no está versionado — no se puede reconstruir qué datos exactos entrenaron un modelo | **DVC** |
| El código de features vive en celdas sueltas, sin pruebas | Módulo `src/features.py` + `pytest` |
| Nadie valida el código antes de que llegue a `main` | **GitHub Actions** (CI básico) |

## Estructura

```
lab-nivel1-semiautomatizado/
├── lab-nivel1-semiautomatizado.ipynb   Notebook guiado (empieza aquí)
├── src/
│   ├── features.py                     Reexporta banca.features.build_features (ver nota abajo)
│   └── train.py                        Entrenamiento + tracking MLflow + registro
├── tests/
│   └── test_features.py                Pruebas unitarias (pytest)
└── README.md
```

**Nota:** `src/features.py` reexporta
[`banca.features.build_features`](../../caso-A-banca/proyecto-analitico/)
en vez de tener su propia copia -- la copia anterior usaba `genero` como
feature de entrada, algo que `curated_banca.creditos_features` excluye
por gobierno de datos (ver `infra-curso-mlops/infra/gobernanza-accesos.md`). `src/train.py`
sigue leyendo el CSV de `datasets-sinteticos/` sin cambios: este lab
sigue siendo, a propósito, la versión sin bodega que precede a
`lab-nivel2-cicd`. Requiere:

```bash
pip install -e ../proyecto-analitico
```

El workflow de CI vive en
`.github/workflows/ci-lab-nivel1-semiautomatizado.yml` (GitHub solo
ejecuta workflows ubicados en esa ruta del repo; ver
`infra-curso-mlops/infra/github-actions/README.md`).

## Cómo ejecutarlo

Requiere las dependencias de `infra-curso-mlops/infra/docker/requirements.txt` (incluye
`mlflow`, `dvc`, `pytest`, `flake8`, `jupyterlab`).

### 1. Verificar el código antes de tocar el notebook

```bash
cd 04-stack-tecnico/lab-nivel1-semiautomatizado
pytest tests/ -v
flake8 src/ tests/ --max-line-length=100
```

### 2. Notebook guiado (tracking + Model Registry)

```bash
jupyter lab lab-nivel1-semiautomatizado.ipynb
```

Por defecto, el notebook y `src/train.py` usan
`sqlite:///mlflow.db` como tracking URI: un archivo local en esta misma
carpeta, sin necesidad de levantar ningún servidor. Si prefieres la UI
completa de MLflow (recomendado para explorar comparaciones entre
corridas visualmente), levanta el stack local del curso:

```bash
cd ../../../infra-curso-mlops/infra/docker
cp .env.example .env   # solo la primera vez
docker compose up -d
# MLflow UI en http://localhost:5000
```

Y pasa `--tracking-uri http://localhost:5000` al script, o cambia
`TRACKING_URI` en la primera celda de código del notebook.

### 3. Entrenar desde la línea de comandos (sin notebook)

```bash
python -m src.train --c 1.0                 # una corrida
python -m src.train --c 0.5 --registrar      # registra el modelo en el Model Registry
```

### 4. Versionar el dataset con DVC

El notebook (Sección 3) documenta los comandos exactos, pero **no los
ejecuta automáticamente** — a diferencia de MLflow (que solo escribe en
un archivo local ya excluido de Git), `dvc init` y `dvc add` modifican el
estado de Git de todo el repositorio del curso. Ejecuta esos comandos tú
mismo, desde la raíz de `curso-mlops/`, cuando llegues a esa sección.

El lab usa un **remoto local** (una carpeta cualquiera fuera del repo,
o un disco compartido en equipo) como destino de `dvc push`/`dvc pull` —
no se requiere ninguna cuenta cloud (S3, Azure Blob) para completar el
lab. Si tu organización real usa un remoto cloud, el único cambio es la
URL que le das a `dvc remote add`; el resto del flujo es idéntico.

## Qué vas a poder responder al terminar

Las mismas preguntas que quedaron abiertas al final de
`lab-01-pipeline-manual`, pero ahora con evidencia, no con memoria:

- ¿Qué parámetros y qué métricas produjo cada corrida que probaste?
- ¿Qué modelo específico está marcado como el "campeón" ahora mismo, y
  con qué evidencia se promovió?
- ¿Qué versión exacta del dataset entrenó ese modelo?

Lo que **todavía no** vas a poder responder — y que motiva el siguiente
lab — es *"esto ocurrió sin que nadie lo ejecutara a mano"*. Promover el
alias `campeon` en este lab lo hiciste tú, con una línea de código, en un
notebook. En `04-stack-tecnico/lab-nivel2-cicd` esa comparación y esa
promoción las hace un pipeline orquestado, disparado automáticamente.
