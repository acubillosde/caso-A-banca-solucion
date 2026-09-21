# Exhibit 3 — Default por banda de `score_buro_credito` (base de la Estrategia A: scorecard)

Fuente: `scoring_crediticio_banca.csv`. Esta tabla es la evidencia que
justificaría un scorecard simple basado en bandas de score de buró —
el argumento de Estrategia A ("rápido y explicable").

## 2022-Q4 (línea base)

| Banda de score | N | Tasa de default |
|---|---:|---:|
| < 650 | 29 | 17.24% |
| 650–750 | 464 | 5.82% |
| 750–850 | 2,318 | 2.20% |
| 850–950 | 2,189 | 1.01% |

## 2023-Q4 (trimestre de shock)

| Banda de score | N | Tasa de default |
|---|---:|---:|
| < 650 | 512 | **31.05%** |
| 650–750 | 1,811 | 15.52% |
| 750–850 | 2,216 | 6.86% |
| 850–950 | 461 | 3.25% |

## Lectura para el caso

- La relación entre banda de score y default sigue siendo monótona
  (a menor score, mayor default) en **ambos** periodos — esto es lo
  que hace defendible un scorecard simple ante el regulador: la
  relación es intuitiva y estable en su *dirección*.
- Pero la banda `< 650` pasó de representar 29 solicitudes (0.6% de la
  cartera) a 512 solicitudes (10.2% de la cartera) — el score de buró
  externo se degradó tanto que una banda que antes era casi anecdótica
  ahora concentra una décima parte del volumen, con más de 31% de
  default.
- Un scorecard calibrado con los puntos de corte de 2022-Q4 seguiría
  aprobando en 2023-Q4 como si `< 650` fuera un caso raro — cuando ya
  no lo es. **Esto es exactamente el incidente de drift no detectado
  que dispara la Escena 1 del caso**: el umbral de aprobación nunca se
  recalibró.
