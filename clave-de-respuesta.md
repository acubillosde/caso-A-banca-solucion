# Clave de respuesta — Caso A: Aval360 (banca)

**Uso exclusivo del equipo docente.** No compartir con estudiantes antes
de la discusión en clase (ver `curso-mlops/03-casos-harvard/_plantilla-estructura-caso.md`
y la sección "Cómo usar esto en clase" del README de este proyecto).

## Cómo calificar este caso

No existe una única letra "correcta" en el Acto V. Lo que se evalúa es
si el estudiante conecta la estrategia elegida con evidencia específica
de los exhibits (no con la sofisticación técnica en abstracto) y si
reconoce las implicaciones organizacionales, no solo las técnicas. Un
estudiante que elija la Estrategia B (gradient boosting) sin mencionar
el problema de que Cumplimiento necesita explicar el modelo a un
regulador que no sabe qué es SHAP está repitiendo, sin darse cuenta, el
error que causó el hallazgo de auditoría original: depender de una
persona (Mateo) para traducir el modelo.

## Recomendación: Estrategia C (híbrido por `tipo_empleo`), con matices

**Por qué C es la más defendible:**

- El Exhibit 2 muestra que el segmento `desempleado` pasó de 7.5% a
  28.6% de mora (+21 puntos) mientras `asalariado` subió solo 7.7
  puntos — un modelo único, calibrado sobre la mezcla de 2022, trata mal
  a ambos extremos por igual. Un híbrido por segmento ataca exactamente
  esa heterogeneidad.
- Conecta con la expansión regional (Acto I): los segmentos
  `informal`/`desempleado` son, precisamente, los que más está creciendo
  la expansión — invertir en tratarlos mejor no es solo higiene de
  riesgo, es la población que el negocio más necesita servir bien.

**Por qué no es una elección "obvia" — el matiz que un buen estudiante
debe reconocer:**

- La Estrategia C es la de mayor complejidad operativa y exige el RACI
  más claro de las tres — para una fintech que ya tuvo un hallazgo de
  auditoría por falta de disciplina de monitoreo, comprometerse a
  monitorear *varios* modelos en vez de uno es un riesgo real de
  repetir el mismo error a mayor escala si el Comité de Riesgo de
  Modelo no está listo.
- Una respuesta que elige **A** (scorecard) como *paso intermedio*
  explícito hacia C — "primero recuperamos la confianza del regulador
  con algo simple y auditable, luego construimos el híbrido" — es
  igual de defendible y, de hecho, es literalmente el camino que toma
  el Epílogo de Disonancia del caso. Premia a un estudiante que
  proponga esta secuencia en vez de "C desde el día uno" sin plan de
  transición.
- Una elección de **B** (gradient boosting solo) sin resolver el
  problema de explicabilidad para el regulador es la respuesta más
  débil posible dado el contexto regulatorio explícito del caso — no es
  incorrecta *técnicamente*, pero ignora la restricción central del
  Acto I (la visita de la Superintendencia).

## Decisión doble — resuelta

**Como Directora de Riesgo Crediticio (Renata):**
- Estrategia: **C**, con la Estrategia A como capa de explicabilidad
  obligatoria del reporte regulatorio (no se reemplaza, se usa junto a
  C — ver Epílogo de Disonancia).
- Umbral de aprobación: recalibrado sobre `2023-Q4` para el segmento
  `desempleado`/`informal` (Exhibit 3 muestra que la banda `<650` pasó
  de ser anecdótica a concentrar el 10.2% de la cartera con 31% de
  default — el umbral viejo ya no protege a este segmento).
- Mensaje a la Superintendencia: debe explicar (1) qué pasó (PSI de
  1.27-2.17, el modelo llevaba dos trimestres sin recalibrar), (2) qué
  se hizo (segmentación + scorecard explicable), y (3) qué garantiza que
  no vuelva a pasar (Comité de Riesgo de Modelo mensual con umbral de
  PSI accionable y dueño explícito).

**Como Head of Data Science (Mateo):**
- Modelo: segmentado (Estrategia C) para riesgo, con capa Estrategia A
  para el reporte regulatorio.
- Umbral de PSI accionable: un valor razonable a defender es 0.25 (el
  estándar de "cambio mayor" que ya usa el Exhibit 1) — pero lo que se
  evalúa no es el número exacto, es que el estudiante defina **quién
  actúa y en qué plazo** cuando se cruza (la lección explícita del Acto
  I: "lo vimos, pero no actuamos a tiempo").
- Política de reentrenamiento: trimestral **o** cuando el PSI cruce el
  umbral, lo primero que ocurra — una respuesta que elige solo una de
  las dos (solo calendario, o solo evento) no aprendió la lección del
  caso.

## Borrador de los 4 equipos

**Equipo 1 (Riesgo/Comercial):** un comunicado de 1 página a la junta
que (a) reconoce el hallazgo sin minimizarlo, (b) presenta la
Estrategia C con el Exhibit 2 como evidencia, (c) da un número concreto
de umbral de aprobación por segmento.

**Equipo 2 (Datos):** debe reproducir los cuatro exhibits (o al menos
citarlos con números exactos) y mostrar el ranking de variables del
Exhibit 4 como el conjunto de features que iría en la capa explicable.
Un entregable fuerte incluye el cálculo de PSI para al menos 2 variables
adicionales a las ya publicadas.

**Equipo 3 (Finanzas):** sensibilidad de provisiones a 6%/9%/12%/15% de
default — debe poder decir, aproximadamente, en qué escenario el costo
de provisiones iguala o supera el costo de invertir en la Estrategia C.

**Equipo 4 (Legal/Cumplimiento):** el reporte regulatorio debe tener
literalmente tres razones en lenguaje no técnico por decisión (no un
valor de SHAP crudo) y debe evaluar explícitamente si la Estrategia C
reduce o mantiene la brecha del Exhibit 2 — "reduce el sesgo" sin
evidencia numérica es una respuesta débil.

## Ver también

`solucion-tecnica.ipynb` (en la raíz de este repositorio) resuelve el
Sprint 1 y Sprint 2 del plan analítico contra el dataset real —
úsalo para contrastar los números que un equipo de Datos debería llegar
a reportar.
