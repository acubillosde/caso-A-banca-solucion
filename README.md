# Aval360 (caso-A-banca) — progresión de madurez MLOps

> **Repositorio de solución — uso exclusivo del docente.** No compartir con estudiantes. Incluye `clave-de-respuesta.md` y `solucion-tecnica.ipynb` (en la raíz), además del proyecto resuelto en cada rama.

## Ramas (acumulativas -- cada una nace de la anterior)

- `nivel-0-manual` -- notebook único, sin ninguna herramienta de MLOps.
- `nivel-1-semiautomatizado` -- proyecto modular + MLflow + DVC.
- `nivel-2-cicd` -- + orquestación con Airflow y tests automatizados.
- `nivel-3-gobernanza` -- + monitoreo de drift (Evidently) y explicabilidad (SHAP).

Compara cualquier par con `git diff <rama-A> <rama-B>` para ver exactamente qué cambia al subir de nivel.

## Nivel 0 — Manual

Este es el **Nivel 0** del modelo de madurez de MLOps. Todo vive en un solo notebook: `proyecto-analitico/notebooks/00-analisis-manual.ipynb` carga los datos, construye features, entrena, evalúa y "despliega" el modelo guardando un `.pkl` -- sin tracking, sin versionado, sin orquestación, deliberadamente.

Compara esta rama con `nivel-1-semiautomatizado` (`git diff nivel-0-manual nivel-1-semiautomatizado`) para ver exactamente qué cambia al subir de nivel.

> **Nota de extracción:** este repo asume `curso-mlops` e `infra-curso-mlops` clonados como hermanos (mismo directorio padre) -- ver sus propios READMEs para el detalle de cada dependencia externa (`datasets-sinteticos/`, el stack de Postgres/Airflow/MLflow).
