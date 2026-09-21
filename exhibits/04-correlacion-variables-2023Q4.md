# Exhibit 4 — Ranking de variables asociadas a `default_90dias` en 2023-Q4 (insumo del Sprint 1/2 y de la explicabilidad SHAP de la Estrategia B)

Fuente: `scoring_crediticio_banca.csv`, correlación de Pearson entre
cada variable numérica y `default_90dias`, calculada solo sobre
2023-Q4 (el periodo de shock, el que el modelo nuevo debe aprender a
explicar). Esto **no reemplaza** un análisis SHAP real sobre un modelo
entrenado — es el punto de partida exploratorio (EDA del Sprint 1) que
anticipa qué variables probablemente aparecerán como top drivers
cuando el equipo entrene el modelo de la Estrategia B.

| Variable | Correlación con `default_90dias` | Dirección |
|---|---:|---|
| `historial_pagos_atrasados_12m` | **+0.276** | Más pagos atrasados → más riesgo |
| `score_buro_credito` | **−0.255** | Score más alto → menos riesgo |
| `peor_mora_dias` | +0.174 | Peor mora histórica → más riesgo |
| `ratio_deuda_ingreso` | +0.073 | Más deuda relativa → más riesgo |
| `antiguedad_laboral_meses` | −0.038 | Más antigüedad laboral → menos riesgo |
| `edad` | +0.019 | Efecto casi nulo |
| `num_productos_bancarios` | +0.015 | Efecto casi nulo |
| `tasa_interes_anual` | −0.015 | Efecto casi nulo (la tasa es consecuencia del riesgo, no causa) |
| `num_creditos_activos` | +0.012 | Efecto casi nulo |
| `ingresos_mensuales` | −0.009 | Efecto casi nulo de forma lineal (ver nota) |
| `monto_solicitado` | +0.006 | Efecto casi nulo |
| `plazo_meses` | −0.003 | Efecto casi nulo |

## Lectura para el caso

- Las tres variables con mayor asociación —
  `historial_pagos_atrasados_12m`, `score_buro_credito` y
  `peor_mora_dias` — son exactamente el tipo de variables que un
  scorecard tradicional (Estrategia A) ya usa, y son fácilmente
  explicables a un solicitante ("tu score de buró y tu historial de
  pagos atrasados pesaron más en esta decisión").
- `tipo_empleo` no aparece en esta tabla porque es categórica (no se
  puede correlacionar directamente), pero el Exhibit 2 muestra que su
  efecto sobre el riesgo es tan fuerte como estas variables numéricas
  — y es precisamente la variable cuya *relación* con el default
  cambió más entre periodos (concept drift), no solo su distribución.
- `ingresos_mensuales` tiene una correlación lineal casi nula pese a
  ser una variable de capacidad de pago — una señal de que su relación
  con el riesgo probablemente no es lineal (ejemplo típico de por qué
  un modelo de árboles/gradient boosting, Estrategia B, puede capturar
  patrones que una regresión logística simple no ve).
