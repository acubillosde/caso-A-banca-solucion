# Aval360 (caso-A-banca) — progresión de madurez MLOps

> **Repositorio de solución — uso exclusivo del docente.** No compartir con estudiantes. Incluye `clave-de-respuesta.md` y `solucion-tecnica.ipynb` (en la raíz), además del proyecto resuelto en cada rama.

## Ramas (acumulativas -- cada una nace de la anterior)

- `nivel-0-manual` -- notebook único, sin ninguna herramienta de MLOps.
- `nivel-1-semiautomatizado` -- proyecto modular + MLflow + DVC.
- `nivel-2-cicd` -- + orquestación con Airflow y tests automatizados.
- `nivel-3-gobernanza` -- + monitoreo de drift (Evidently) y explicabilidad (SHAP).

Compara cualquier par con `git diff <rama-A> <rama-B>` para ver exactamente qué cambia al subir de nivel.

## Nivel 2 — CI/CD automatizado (agregado sobre Nivel 1)

Se agregó `proyecto-analitico/pipelines/dag_reentrenamiento.py`: un DAG de Airflow que orquesta el mismo pipeline modular del Nivel 1 -- no reimplementa nada, importa y llama las funciones de `cli.py` (`cargar`, `entrenar`, `validar`) tal como las correrías a mano. Antes de promover un modelo nuevo, el DAG corre la validación completa (`validation/checks.py`, los cuatro chequeos contra el campeón vigente) -- automatiza el reentrenamiento, pero no se salta la prueba contra el modelo campeón antes de reemplazarlo.

`proyecto-analitico/tests/` (pytest) ya viene del Nivel 1 y sigue siendo lo que valida `validation/checks.py` -- este nivel no duplica esas pruebas, las vuelve parte del gate automatizado.

> **Nota de extracción:** este repo asume `curso-mlops` e `infra-curso-mlops` clonados como hermanos (mismo directorio padre) -- ver sus propios READMEs para el detalle de cada dependencia externa (`datasets-sinteticos/`, el stack de Postgres/Airflow/MLflow).
