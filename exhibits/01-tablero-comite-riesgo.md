# Exhibit 1 — El tablero que se proyecta en el comité de riesgo (Acto II)

Fuente: `datasets-sinteticos/scoring-crediticio-banca/scoring_crediticio_banca.csv`
(10,000 solicitudes, 5,000 por periodo, semilla 42). Cifras calculadas
directamente sobre el CSV — no están inventadas.

## 1. La cifra que abre la reunión: tasa de default a 90 días

| Periodo | N solicitudes | Tasa de `default_90dias` |
|---|---:|---:|
| 2022-Q4 (línea base) | 5,000 | **2.10%** |
| 2023-Q4 (trimestre de shock) | 5,000 | **12.14%** |

La mora casi se **sextuplicó** entre un trimestre y el siguiente.

## 2. PSI (Population Stability Index) de las variables de entrada

El PSI mide qué tan distinta es la distribución de una variable entre
dos periodos. Como referencia de la industria: PSI < 0.1 = sin cambio
relevante; 0.1–0.25 = cambio moderado (vigilar); > 0.25 = cambio mayor
(el modelo probablemente ya no es confiable sin recalibrar).

| Variable | PSI (2022-Q4 → 2023-Q4) | Lectura |
|---|---:|---|
| `tasa_interes_anual` | **2.17** | Cambio extremo — política monetaria contractiva |
| `score_buro_credito` | **1.27** | Cambio extremo — el score externo se degradó de forma generalizada |
| `ratio_deuda_ingreso` | **0.43** | Cambio mayor |
| `ingresos_mensuales` | 0.04 | Sin cambio relevante en la distribución (aunque el promedio bajó, ver tabla 3) |

*(PSI de `historial_pagos_atrasados_12m` no es calculable con el método
estándar de deciles porque es una variable casi discreta con exceso de
ceros; ver su cambio de media en la Tabla 3.)*

## 3. Medias clave, lado a lado

| Variable | 2022-Q4 | 2023-Q4 | Cambio |
|---|---:|---:|---:|
| `score_buro_credito` (media) | 835.8 | 752.3 | −83.5 pts |
| `ratio_deuda_ingreso` (media) | 0.320 | 0.401 | +0.081 |
| `tasa_interes_anual` (media) | 13.98% | 19.49% | +5.51 pp |
| `historial_pagos_atrasados_12m` (media) | 0.61 | 1.30 | +0.69 |
| `peor_mora_dias` (media) | 41.4 | 65.8 | +24.4 días |
| `ingresos_mensuales` (media, USD equiv.) | 794.8 | 716.5 | −9.8% |
| `monto_solicitado` (media) | 5,381.1 | 4,771.9 | −11.3% |

## 4. La composición de la cartera cambió: `tipo_empleo`

| `tipo_empleo` | % cartera 2022-Q4 | % cartera 2023-Q4 |
|---|---:|---:|
| `asalariado` | 53.9% | 44.8% |
| `independiente` | 25.9% | 24.3% |
| `informal` | 15.1% | 22.2% |
| `desempleado` | 5.1% | 8.7% |

La proporción de solicitantes `informal` y `desempleado` juntos pasó de
**20.2% a 30.9%** de la cartera nueva — el tipo de solicitante que
históricamente el banco atendía menos cambió de peso relativo sin que
nadie ajustara el modelo.

## 5. Exposición del banco (si se hubiera aprobado el 100% de solicitudes)

| Periodo | Exposición total solicitada (USD) | Exposición que habría entrado en default (USD) |
|---|---:|---:|
| 2022-Q4 | 26,905,548 | 594,070 |
| 2023-Q4 | 23,859,334 | 2,931,126 |

La exposición total bajó (menos solicitudes de alto monto), pero la
pérdida esperada implícita casi se **quintuplicó**.

## 6. Control de paridad por género (no es el foco de sesgo en este caso)

| Periodo | Default `F` | Default `M` |
|---|---:|---:|
| 2022-Q4 | 2.28% | 1.91% |
| 2023-Q4 | 12.13% | 12.15% |

Prácticamente idéntico entre géneros en ambos periodos — este dataset
no está diseñado para ilustrar sesgo de género (ver Caso D — Salud para
esa discusión). El sesgo relevante en este caso está en `tipo_empleo`
(Exhibit 2).
