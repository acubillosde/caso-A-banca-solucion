# Exhibit 2 — Default por segmento de `tipo_empleo` (base del Acto IV y la Estrategia C)

Fuente: `scoring_crediticio_banca.csv`. Esta tabla es la evidencia detrás
de por qué el modelo único empieza a fallar de forma desigual entre
segmentos, y por qué la Estrategia C (híbrido por segmento de riesgo)
existe como alternativa.

## Tasa de default por `tipo_empleo`, comparando los dos periodos

| `tipo_empleo` | Default 2022-Q4 | N 2022-Q4 | Default 2023-Q4 | N 2023-Q4 | Cambio (puntos) |
|---|---:|---:|---:|---:|---:|
| `asalariado` | 1.67% | 2,697 | 9.33% | 2,241 | +7.66 pp |
| `independiente` | 1.24% | 1,293 | 10.27% | 1,217 | +9.03 pp |
| `informal` | 3.30% | 757 | 13.44% | 1,109 | +10.14 pp |
| `desempleado` | 7.51% | 253 | **28.64%** | 433 | **+21.13 pp** |

## Lectura para el caso

- El segmento `desempleado` no solo tiene el default más alto en ambos
  periodos — es también el que más se deterioró: de 7.5% a 28.6%, casi
  4 veces.
- El segmento `informal`, que además creció en participación de
  cartera (Exhibit 1, tabla 4), pasó de una mora manejable (3.3%) a una
  mora que un modelo entrenado solo con datos de 2022-Q4 nunca
  aprendió a anticipar (13.4%).
- Un único score global, calibrado sobre la mezcla de 2022-Q4,
  sistemáticamente **subestima el riesgo real** de `informal` y
  `desempleado` en el periodo de shock — no porque el modelo esté mal
  construido, sino porque la relación entre las variables y el default
  cambió de forma distinta según el segmento (esto es *concept drift*,
  no solo *data drift*).
- Esta es la evidencia concreta que un modelo por segmento (Estrategia
  C) podría capturar mejor que un único scorecard global (Estrategia
  A) o un único modelo de alto desempeño sin segmentar (Estrategia B).
