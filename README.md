# Aval360 (caso-A-banca) — progresión de madurez MLOps

> **Repositorio de solución — uso exclusivo del docente.** No compartir con estudiantes. Incluye `clave-de-respuesta.md` y `solucion-tecnica.ipynb` (en la raíz), además del proyecto resuelto en cada rama.

## Ramas (acumulativas -- cada una nace de la anterior)

- `nivel-0-manual` -- notebook único, sin ninguna herramienta de MLOps.
- `nivel-1-semiautomatizado` -- proyecto modular + MLflow + DVC.
- `nivel-2-cicd` -- + orquestación con Airflow y tests automatizados.
- `nivel-3-gobernanza` -- + monitoreo de drift (Evidently) y explicabilidad (SHAP).

Compara cualquier par con `git diff <rama-A> <rama-B>` para ver exactamente qué cambia al subir de nivel.

## Nivel 1 — Semi-automatizado (agregado sobre Nivel 0)

La lógica del notebook manual se migró a un paquete modular (`proyecto-analitico/src/banca/{features,models,validation}/`), instalable e importable desde cualquier lado -- ya no vive solo dentro de las celdas de un notebook.

Se agregó `lab-nivel1-semiautomatizado/` con tracking de experimentos (MLflow) y versionado de datos (DVC). La razón no es solo técnica: **versionar es una decisión de gobernanza** -- poder reconstruir, meses después, con qué código, qué datos y qué hiperparámetros exactos se entrenó el modelo que tomó una decisión de crédito específica (ver `02-modelos-madurez/modulo-02-versionado.md` en el monorepo del curso). Un notebook manual no puede responder esa pregunta; un experimento trackeado en MLflow, sí.

> **Nota de extracción:** este repo asume `curso-mlops` e `infra-curso-mlops` clonados como hermanos (mismo directorio padre) -- ver sus propios READMEs para el detalle de cada dependencia externa (`datasets-sinteticos/`, el stack de Postgres/Airflow/MLflow).
