"""DAG de Airflow: data -> features -> train -> validate -> registrar en MLflow.

Orquesta, tarea por tarea, exactamente lo que un estudiante corre a mano
desde la terminal con `cli.py` (ver ese archivo). Este DAG **no** tiene
lógica de negocio propia -- cada tarea importa y llama a una función de
`cli.py`, la misma que ejecuta el comando de línea de comandos:

    validar_datos      -->  cli.cargar
    construir_features -->  (implícito en cli.entrenar/cli.validar,
                              vía banca.features.build_features)
    entrenar_modelo     -->  cli.entrenar
    validar_modelo      -->  cli.validar
    registrar_si_pasa   -->  cli.entrenar(..., registrar=True)

Esto es deliberado (ver `README.md`, sección de niveles de madurez):
automatizar en el Nivel 2 significa que Airflow dispara el MISMO código
que el estudiante ya construyó y probó a mano en el Nivel 1 -- no una
reimplementación paralela que puede divergir con el tiempo.

Cómo ponerlo a correr
----------------------
1. Instala el paquete en modo editable dentro del entorno de Airflow:

       pip install -e /opt/airflow/casos/caso-A-banca/proyecto-analitico

2. Copia (o symlink) este archivo dentro de `infra-curso-mlops/infra/docker/airflow/dags/`:

       ln -s $(pwd)/dag_reentrenamiento.py \
           ../../../infra-curso-mlops/infra/docker/airflow/dags/dag_reentrenamiento_banca.py

3. Levanta el stack (`cd infra-curso-mlops/infra/docker && docker compose up -d`), abre
   http://localhost:8080 y dispara `reentrenamiento_scoring_banca`.
Montaje en el contenedor: el `docker-compose.yml` de `infra-curso-mlops` monta este repositorio en `/opt/airflow/casos/<caso>` (la variante `estudiante`/`solucion` se elige con `CASO_VARIANTE` en su `.env`). Este repo debe estar en la rama `nivel-2-cicd` o posterior.
"""
from __future__ import annotations

import sys
from datetime import datetime
from pathlib import Path

from airflow.decorators import dag, task

RUTA_PROYECTO_EN_CONTENEDOR = (
    "/opt/airflow/casos/caso-A-banca/proyecto-analitico"
)
if RUTA_PROYECTO_EN_CONTENEDOR not in sys.path:
    sys.path.insert(0, RUTA_PROYECTO_EN_CONTENEDOR)

TRACKING_URI = "http://mlflow:5000"  # servicio `mlflow` del mismo docker-compose
ESTRATEGIA = "b"  # gradient boosting -- ver README.md para por qué es el default


@dag(
    dag_id="reentrenamiento_scoring_banca",
    description=(
        "Nivel 2/3: entrena la Estrategia B sobre curated_banca, corre los cuatro "
        "chequeos de validation.checks, y solo registra el modelo en el MLflow "
        "Model Registry si pasa todos. Cada tarea llama a la misma función que "
        "cli.py expone para uso manual."
    ),
    start_date=datetime(2024, 1, 1),
    schedule=None,  # disparo manual o por sensor de drift -- ver Nivel 3 en el README
    catchup=False,
    tags=["caso-A-banca", "proyecto-analitico"],
)
def reentrenamiento_scoring_banca():

    @task
    def validar_datos_disponibles() -> dict:
        """Reusa `cli.cargar`: si la bodega no tiene datos para el periodo, falla aquí
        en vez de fallar más adelante, a mitad del entrenamiento."""
        from banca.config import cargar_config
        from cli import cargar

        config = cargar_config()
        cargar(periodo=config["periodos"]["train"])
        cargar(periodo=config["periodos"]["eval"])
        return {"periodo_train": config["periodos"]["train"], "periodo_eval": config["periodos"]["eval"]}

    @task
    def entrenar_challenger(periodos: dict) -> dict:
        """Reusa `cli.entrenar` sin `--registrar` -- el modelo queda logueado en
        MLflow pero no reemplaza al campeón hasta pasar `validar_modelo`."""
        from cli import entrenar

        return entrenar(
            estrategia=ESTRATEGIA,
            periodo_train=periodos["periodo_train"],
            periodo_eval=periodos["periodo_eval"],
            tracking_uri=TRACKING_URI,
            registrar=False,
        )

    @task
    def validar_modelo(periodos: dict) -> dict:
        """Reusa `cli.validar` -- los cuatro chequeos de `validation.checks`."""
        from cli import validar

        return validar(
            periodo_train=periodos["periodo_train"],
            periodo_eval=periodos["periodo_eval"],
        )

    @task
    def registrar_si_pasa_validacion(resultado_challenger: dict, resultado_validacion: dict, periodos: dict) -> str:
        """Solo si los cuatro chequeos pasan, vuelve a entrenar (mismo periodo, misma
        semilla -> mismo modelo) con `--registrar` para dejarlo versionado.

        Reentrenar en vez de reusar el run anterior es una simplificación
        deliberada de este lab: mantiene `cli.entrenar` como el único lugar que
        sabe registrar un modelo, en vez de que el DAG manipule el Model
        Registry directamente.
        """
        from cli import entrenar

        if not (resultado_validacion["psi_alerta_disparada"] is False
                and resultado_validacion["brecha_recall_aceptable"]):
            return (
                f"NO PROMOVIDO -- validación falló: {resultado_validacion}. "
                f"Run sin registrar: {resultado_challenger['run_id']}"
            )

        resumen = entrenar(
            estrategia=ESTRATEGIA,
            periodo_train=periodos["periodo_train"],
            periodo_eval=periodos["periodo_eval"],
            tracking_uri=TRACKING_URI,
            registrar=True,
        )
        return f"PROMOVIDO -- run {resumen['run_id']} registrado en el Model Registry."

    periodos = validar_datos_disponibles()
    resultado_challenger = entrenar_challenger(periodos)
    resultado_validacion = validar_modelo(periodos)
    registrar_si_pasa_validacion(resultado_challenger, resultado_validacion, periodos)


reentrenamiento_scoring_banca()
