# Proyecto analítico — Caso A: Aval360 (banca)

Resuelve el "Plan analítico técnico" (Sprint 1 y Sprint 2) de
[`caso.md`](../caso.md) como un paquete Python modular, no como un
notebook monolítico. Es la corrección directa de una inconsistencia
pedagógica del curso: el módulo
[`02-modelos-madurez`](../../curso-mlops/02-modelos-madurez/modelo-madurez-mlops.md)
enseña que el Nivel 0 ("todo en notebooks, data scientist héroe") es el
nivel que un equipo debe superar, pero el código de soporte de este
caso vivía completo dentro de un `.ipynb`. Aquí, el notebook
(`notebooks/01-eda-exploratorio.ipynb`) solo hace exploración y
comunicación de resultados; toda la lógica de negocio vive en `src/banca/`,
es testeada (`tests/`) e importable desde cualquier otro lugar del
curso (el notebook, la CLI, el DAG de Airflow, o un futuro servicio de
BentoML).

## Por qué esta estructura, no otra

La regla que organiza todo el proyecto: **el DAG de Airflow
(`pipelines/dag_reentrenamiento.py`) no tiene ninguna lógica que el
estudiante no pueda correr a mano con `cli.py`.** Cada tarea del DAG
importa una función de `cli.py` y la llama directamente -- no hay una
segunda implementación paralela del entrenamiento o la validación que
viva solo dentro del DAG. Esto es intencional: automatizar en el
Nivel 2 de madurez significa *orquestar* código que ya existe y ya se
probó a mano, no reescribirlo para el orquestador.

```mermaid
flowchart TD
    subgraph N1["Nivel 1 -- Semi-automatizado (tracking y versionado)"]
        DATA["src/banca/data/loader.py<br/>conexión a curated_banca (Postgres)"]
        FEAT["src/banca/features/build_features.py<br/>única función de feature engineering"]
        TRAIN["src/banca/models/train.py<br/>Estrategias A/B/C + MLflow tracking"]
        PRED["src/banca/models/predict.py<br/>inferencia (misma función de features)"]
    end

    subgraph N2["Nivel 2 -- CI/CD automatizado"]
        CLI["cli.py<br/>entrypoint único: cargar / entrenar / validar / monitorear-drift"]
        VALID["src/banca/validation/checks.py<br/>PSI, anti-leakage, orden temporal, sesgo"]
        TEST["tests/<br/>gate de CI antes de cualquier merge"]
    end

    subgraph N3["Nivel 3 -- CI/CD/CT con gobernanza"]
        DAG["pipelines/dag_reentrenamiento.py<br/>Airflow: llama a cli.py, no reimplementa nada"]
        DRIFT["src/banca/monitoring/drift.py<br/>Evidently -- puede disparar el DAG él mismo"]
        REG["MLflow Model Registry<br/>versionado + alias campeon"]
    end

    NB["notebooks/01-eda-exploratorio.ipynb<br/>SOLO exploración y narrativa (Sprint 1)<br/>-- importa de src/banca, no redefine nada"]

    DATA --> FEAT --> TRAIN --> PRED
    FEAT --> VALID
    TEST -.valida.-> FEAT
    TEST -.valida.-> VALID
    TEST -.valida.-> TRAIN
    CLI --> DATA
    CLI --> TRAIN
    CLI --> VALID
    CLI --> DRIFT
    DAG --> CLI
    DRIFT -. "share_of_drifted_columns >= umbral" .-> DAG
    TRAIN --> REG
    NB --> DATA
    NB --> FEAT
    NB --> VALID

    style NB fill:#fef3e0,stroke:#e0a02c
    style N1 fill:#eaf2fb,stroke:#2980b9
    style N2 fill:#eafaf1,stroke:#27ae60
    style N3 fill:#fbeaea,stroke:#c0392b
```

| Pieza | Nivel de madurez | Por qué |
|---|---|---|
| `data/loader.py`, `features/build_features.py`, `models/train.py`, `models/predict.py` | **Nivel 1** | Funciones extraídas, testeadas y versionadas -- ya no viven solo en una celda; MLflow deja cada corrida registrada, comparable y reproducible. |
| `cli.py`, `validation/checks.py`, `tests/` | **Nivel 2** | Un entrypoint único que un pipeline de CI puede invocar como gate antes de un merge o un despliegue; los chequeos de `validation.checks` son ese gate. |
| `pipelines/dag_reentrenamiento.py`, `monitoring/drift.py`, MLflow Model Registry | **Nivel 3** | Orquestación automática (Airflow) del mismo código de Nivel 1/2, con el monitoreo de drift (Evidently) como la señal que en un caso real dispararía el reentrenamiento sin intervención manual (CT: *continuous training*). |
| `notebooks/01-eda-exploratorio.ipynb` | **Nivel 0, delimitado a propósito** | Es la única pieza que se parece al Nivel 0 -- y por diseño: sirve para explorar y comunicar, no para producir el pipeline. La diferencia con un notebook de Nivel 0 real es que este no contiene ninguna lógica que no pueda reconstruirse fuera de él. |

## Instalación

```bash
cd proyecto-analitico
python -m venv .venv && source .venv/bin/activate   # opcional pero recomendado
pip install -e ".[dev]"
```

## Antes de ejecutar: la bodega debe estar arriba y poblada

Este proyecto lee de `curated_banca.creditos_features` en Postgres, con
el rol `data_scientist_banca` (ver
[`gobernanza-accesos.md`](../../infra-curso-mlops/infra/gobernanza-accesos.md)). No lee
ningún CSV directamente.

```bash
cd ../../infra-curso-mlops/infra/docker
cp .env.example .env      # solo la primera vez
docker compose up -d
# esperar a que el healthcheck de "warehouse" quede OK

cd ../../../curso-mlops/datasets-sinteticos/scoring-crediticio-banca
export $(grep -v '^#' ../../../infra-curso-mlops/infra/docker/.env | xargs)
python generar_dataset_scoring_crediticio.py
psql "postgresql://data_steward_banca:$DATA_STEWARD_BANCA_PASSWORD@localhost:5433/dw_curso_mlops" \
    -f ../../../infra-curso-mlops/infra/etl-raw-a-curated/banca.sql
```

## Cómo ejecutar

```bash
# Explorar (Sprint 1) -- el único notebook permitido:
jupyter lab notebooks/01-eda-exploratorio.ipynb

# Todo lo demás, desde la CLI -- el mismo entrypoint que usa el DAG de Airflow:
python cli.py cargar --periodo 2022-Q4
python cli.py entrenar --estrategia b --tracking-uri sqlite:///mlflow.db
python cli.py validar --periodo-train 2022-Q4 --periodo-eval 2023-Q4
python cli.py monitorear-drift --guardar-html reportes/drift_2023q4.html
```

`--estrategia` acepta `a` (regresión logística, baseline), `b` (gradient
boosting, validación temporal estricta) o `c` (gradient boosting
segmentado por `tipo_empleo`) -- las tres estrategias del Sprint 2 de
`caso.md`. La elección de cuál promover a producción es, deliberadamente,
la "Decisión doble" técnica del caso (ver `clave-de-respuesta.md` en el
proyecto de soluciones del docente) -- este paquete las deja igual de
fáciles de entrenar y comparar, no elige por ti.

## Cómo testear

```bash
pytest tests/ -v
```

Los tests **no** requieren la bodega real: usan fixtures sintéticos con
la misma forma que `curated_banca.creditos_features` (ver
`tests/conftest.py`), y `entrenar()` corre contra un MLflow local en
SQLite dentro de un directorio temporal. Cubren, explícitamente:

- `test_features.py`: que `build_features` no tenga leakage temporal
  (`cliente_id`/`periodo`/`default_90dias` nunca son features), sea
  pura (misma entrada → misma salida, sin mutar el DataFrame), y falle
  con un error claro ante una categoría no vista.
- `test_validation.py`: el cálculo de PSI (incluida la regresión del
  bug real de nulos encontrado al validar este caso contra la bodega en
  vivo), la política anti-leakage, el orden temporal y la brecha de
  sesgo por segmento.
- `test_models.py`: las tres estrategias entrenan y producen las
  cuatro métricas esperadas; `ModeloSegmentado` enruta cada fila al
  sub-modelo de su propio segmento (y falla explícitamente ante un
  segmento nunca visto); `predict.predecir` usa la misma función de
  features que `train`, no una copia.

## Orquestación con Airflow (Nivel 2/3)

```bash
pip install -e ".[airflow]"
ln -s $(pwd)/pipelines/dag_reentrenamiento.py \
    ../../infra-curso-mlops/infra/docker/airflow/dags/dag_reentrenamiento_banca.py
cd ../../infra-curso-mlops/infra/docker && docker compose up -d
# http://localhost:8080 (admin/admin) -> activar y disparar
# "reentrenamiento_scoring_banca"
```

El DAG entrena la Estrategia B, corre los cuatro chequeos de
`validation.checks`, y solo registra el modelo en el MLflow Model
Registry si todos pasan -- ver el docstring de
`pipelines/dag_reentrenamiento.py` para el detalle tarea por tarea.

## Relación con `04-stack-tecnico`

Los labs de `04-stack-tecnico/lab-nivel1-semiautomatizado` y
`lab-nivel2-cicd` enseñan, de forma genérica, cómo se ve cada nivel de
madurez -- y usan el dataset de banca como ejemplo corriendo, con su
propia copia (deliberada) de `features.py`/`train.py` para que un
estudiante pueda comparar el diff entre niveles sin salir de un solo
lab. Este proyecto es distinto: es la solución real del Sprint 1/Sprint 2
de **este caso concreto**, y es lo que `lab-nivel2-cicd` ahora consume
para su tarea de entrenamiento en vez de mantener su propia copia (ver
`lab-nivel2-cicd/src/pipeline.py` y su README).
