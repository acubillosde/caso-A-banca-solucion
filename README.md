# Aval360 (caso-A-banca) — progresión de madurez MLOps

> **Repositorio de solución — uso exclusivo del docente.** No compartir con estudiantes. Incluye `clave-de-respuesta.md` y `solucion-tecnica.ipynb` (en la raíz), además del proyecto resuelto en cada rama.

## Ramas (acumulativas -- cada una nace de la anterior)

- `nivel-0-manual` -- notebook único, sin ninguna herramienta de MLOps.
- `nivel-1-semiautomatizado` -- proyecto modular + MLflow + DVC.
- `nivel-2-cicd` -- + orquestación con Airflow y tests automatizados.
- `nivel-3-gobernanza` -- + monitoreo de drift (Evidently) y explicabilidad (SHAP).

Compara cualquier par con `git diff <rama-A> <rama-B>` para ver exactamente qué cambia al subir de nivel.

## Nivel 3 — Gobernanza total (agregado sobre Nivel 2)

Se agregaron dos piezas de gobernanza continua:

- `src/banca/monitoring/drift.py` -- envuelve Evidently AI (`DataDriftPreset`) para detectar cuándo la distribución de las variables de entrada cambió respecto al periodo de entrenamiento, con un umbral de alerta configurable (`config['monitoreo']['drift_share_umbral']`). Ahora `cli.py monitorear-drift` vuelve a estar disponible -- estaba deliberadamente recortado en los niveles 1 y 2, porque monitorear drift sin todavía tener el pipeline modular ni la orquestación automatizada no tenía con qué conectarse.
- `src/banca/monitoring/explicabilidad.py` -- reporte SHAP (Markdown) con los factores globales que más pesan en las decisiones del modelo vigente y las "tres razones por solicitud" para los casos de mayor riesgo. Este caso tiene una tensión regulatoria específica sobre explicabilidad (Acto II: "un reporte que un solicitante pueda entender") -- este módulo es la respuesta automatizada a esa exigencia, no un extra genérico de MLOps.

Con esto, el ciclo de gobernanza queda completo: monitoreo de drift (¿cambiaron los datos?) + explicabilidad (¿por qué decide lo que decide el modelo vigente?), ambos disparables desde `cli.py` o desde el DAG de Nivel 2.

> **Nota de extracción:** este repo asume `curso-mlops` e `infra-curso-mlops` clonados como hermanos (mismo directorio padre) -- ver sus propios READMEs para el detalle de cada dependencia externa (`datasets-sinteticos/`, el stack de Postgres/Airflow/MLflow).
