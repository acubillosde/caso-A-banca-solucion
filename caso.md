# Aval360 — Una historia de riesgo, confianza y números que deciden por alguien

Caso narrativo extendido con dinámicas organizacionales y decisiones basadas en datos

*Caso A del curso · Sector: banca / scoring de crédito de consumo, fintech en expansión regional*

> **Exhibits de este caso:** las cifras del Acto II y del plan analítico
> están extraídas directamente de `datasets-sinteticos/scoring-crediticio-banca/scoring_crediticio_banca.csv`
> y documentadas en `exhibits/01-tablero-comite-riesgo.md`,
> `exhibits/02-default-por-segmento-tipo-empleo.md`,
> `exhibits/03-default-por-banda-score-buro.md` y
> `exhibits/04-correlacion-variables-2023Q4.md`.

---

## Acto I — El origen: una promesa

Renata Salcedo pasó nueve años en la división de riesgo de un banco
tradicional antes de convencerse de que la aprobación de crédito de
consumo en la región tardaba semanas por una razón que ya no tenía
excusa: nadie había invertido en un modelo que aprendiera rápido y
explicara mejor. Se llevó consigo a Mateo Lozano, el analista
cuantitativo más joven del equipo, el único que discutía con ella
sobre validación temporal en vez de solo sobre precisión. Juntos
fundaron Aval360 en 2021 con una promesa que sonaba casi imprudente en
el gremio: *«Aprobamos en minutos lo que el sistema tradicional tarda
semanas en evaluar — y podemos explicar cada aprobación, línea por
línea, a quien nos lo pida»*.

En el primer año, un scorecard simple bastó para crecer en Bogotá y
Medellín. En el segundo año, con la expansión a Barranquilla,
Bucaramanga y Cali ya en marcha, el consejo pidió duplicar el volumen
de aprobaciones sin duplicar la mora — y un inversionista lo dijo sin
rodeos en la reunión de junta: «Cualquier fintech puede crecer
regalando crédito. Ustedes prometieron crecer *y* seguir siendo
serios sobre el riesgo». Renata ponía el límite de negocio; Mateo
ponía el método. La tensión entre ambos límites, hasta ahora, se había
resuelto en privado. Estaba a punto de resolverse en público.

### Escena 1 — El correo que detona el trimestre

**Asunto: «Hallazgo de auditoría interna — el modelo lleva dos
trimestres aprobando con el umbral de 2022. Visita de la
Superintendencia confirmada para el 15»**

El correo lo mandó el área de Auditoría Interna a las 6:30 a.m., con
copia a toda la junta. El hallazgo era simple de enunciar y difícil de
digerir: el modelo de aprobación seguía calibrado con los datos y
umbrales de `2022-Q4`, sin que nadie hubiera activado una alerta de
recalibración cuando el mercado laboral regional empezó a deteriorarse.
La mora a 90 días de la cartera nueva había pasado de 2.1% a **12.1%**
en un año (Exhibit 1). Diego Nieto, VP Comercial, respondió al hilo en
minutos: «Llevamos dos trimestres cumpliendo la meta de aprobaciones
que la junta pidió. Si frenamos ahora, no cumplimos ni eso ni la meta
de crecimiento regional». Renata no le respondió a él primero. Miró a
Mateo, que ya estaba de pie en la puerta de su oficina. «¿Sabíamos
esto?». Mateo no evadió la pregunta: «El score de buró se degradó
tanto que el PSI está en 1.27 — fuera de cualquier rango que uno
llamaría "estable". Lo vimos en el dashboard de monitoreo hace semanas,
pero nadie definió qué umbral de PSI debía disparar una alerta
accionable. Lo vimos, pero no actuamos a tiempo».

## Acto II — El tablero político: métricas, egos y realidades

Sala de comité de riesgo, jueves 7:30 a.m., cuatro días antes de la
visita de la Superintendencia. Renata a la cabeza. A su derecha, Diego
y el equipo Comercial. A su izquierda, Mateo y el equipo de Datos. Al
fondo, Finanzas revisando provisiones recalculadas esa madrugada, y
Camila Ferro, Oficial de Cumplimiento Regulatorio, con el borrador de
la respuesta a la Superintendencia todavía sin cerrar.

El tablero — reproducido completo en `exhibits/01-tablero-comite-riesgo.md`
— mostraba lo que ya todos sospechaban, ahora con números difíciles de
discutir: la mora había subido de 2.1% a 12.1%; el PSI de
`tasa_interes_anual` estaba en 2.17 y el de `score_buro_credito` en
1.27, ambos muy por encima de cualquier umbral de alerta razonable; la
proporción de solicitantes `informal` y `desempleado` juntos había
subido de 20.2% a 30.9% de la cartera nueva; y la pérdida esperada
implícita de la cartera casi se había quintuplicado.

— «Nos traen una auditoría que dice que fallamos, cuando el negocio
cumplió lo que se le pidió», dijo Diego. — «Les traigo evidencia de
que "cumplir la meta" con un modelo ciego a un mercado que ya cambió no
es gestionar riesgo, es aplazarlo», respondió Mateo. Camila, sin
levantar el tono, cerró la primera ronda: «Lo que la Superintendencia
va a preguntar el día 15 no es solo cuánto subió la mora. Va a
preguntar por qué no lo vimos venir, y por qué cada aprobación no tiene
una razón que un solicitante pueda entender». Renata zanjó: «Decisión
mañana viernes. Y quiero un modelo que podamos defender ante el
regulador sin depender de que Mateo esté en la sala para traducirlo».

### Competidores (y por qué duelen)

**Aprova** — neobanco 100% digital de expansión regional agresiva, con
aprobación en segundos y una campaña que dice «cero papeleo, cero
excusas». Le duele a Aval360 porque compite por el mismo cliente joven
y urbano en las mismas cinco ciudades, y —por ahora— no carga con el
peso de una auditoría regulatoria activa que exhibir.

**Banco Regional Andino** — banco tradicional con marca de décadas y
sucursal física en cada una de las ciudades donde Aval360 se está
expandiendo. Lento para aprobar, pero cuando un cliente se asusta con
una tasa de interés que no entiende, vuelve al banco tradicional
«porque ahí hay alguien que se lo explica en persona».

**ScoreBureau** — proveedor de datos alternativos y *scoring-as-a-service*
que ofrece a cualquier fintech de la región un modelo "ya entrenado y
listo para conectar por API". Le duele a Aval360 porque amenaza con
convertir su ventaja competitiva — un motor de riesgo propio, validado
y explicable — en un commodity que cualquier competidor nuevo puede
alquilar por suscripción, sin la disciplina de monitoreo que a Aval360
le costó un hallazgo de auditoría aprender.

Aval360 no podía competir por presupuesto de expansión con Aprova ni
por confianza heredada con Banco Regional Andino, pero sí por
**disciplina de monitoreo y explicabilidad demostrada** — si lograba
convertir este hallazgo en el motivo por el que nunca más le volviera a
pasar.

## Acto III — Dos caminos, dos roles (el estudiante decide)

Este caso te invita a vivir la historia desde dos perspectivas
simultáneas que chocan y se complementan.

**Rol A — Directora de Riesgo Crediticio (Renata):** debes responder a
la Superintendencia con un plan creíble, sostener la meta de expansión
regional sin repetir el hallazgo de auditoría, y decidir qué tan rápido
la organización está dispuesta a frenar aprobaciones mientras se
recalibra el modelo.

**Rol B — Head of Data Science (Mateo):** debes construir, en dos
sprints, evidencia de que el nuevo modelo detecta el drift que el
anterior no vio, prevenir *leakage* (usar información que en el momento
de la decisión no estaría disponible), entregar explicabilidad que un
no técnico pueda defender ante el regulador, y definir el umbral de PSI
que debió haber disparado una alerta meses atrás.

### La fricción sana (y necesaria) entre Riesgo y Datos

Diego (Comercial) quiere seguir aprobando al ritmo que la meta de
expansión regional exige, y le preocupa que "recalibrar" signifique
"frenar" justo cuando la junta mide crecimiento. Mateo quiere que
ningún modelo vuelva a producción sin un umbral de monitoreo con dueño
y con acción definida, no solo un dashboard que alguien mira a veces.
Finanzas exige ver el efecto de cualquier ajuste de umbral en
provisiones dentro del trimestre. Camila (Cumplimiento) pesa en esta
fricción casi tanto como el propio Mateo: sin su aprobación de que el
reporte de explicabilidad es defendible ante el regulador, ninguna
estrategia sale de piloto. La junta quiere una frase simple: *«¿Por qué
deberíamos confiar en este modelo ahora, después de lo que pasó?»*

## Acto IV — El buró también tiene memoria: contexto y sesgo

El mapa de la cartera de Aval360 contaba una historia que el score, por
sí solo, no contaba bien (Exhibit 2). Los solicitantes con
`tipo_empleo` `informal` y `desempleado` no solo tenían el default más
alto en ambos periodos — eran también los que más se habían
deteriorado: el segmento `desempleado` pasó de 7.5% a 28.6% de mora,
casi cuadruplicándose, mientras `asalariado` subió de forma mucho más
moderada (1.7% a 9.3%). Un modelo único, calibrado sobre la mezcla de
2022, aprendía a desconfiar de la ausencia de historial formal —no del
riesgo real de cada solicitante— y ese sesgo se agravó exactamente
cuando la proporción de `informal`/`desempleado` en la cartera creció.
(Como control, la disparidad por género es prácticamente nula en ambos
periodos — Exhibit 1, tabla 6 — así que el sesgo relevante en este caso
no está ahí, sino en el tipo de empleo.)

«Recalibremos con evidencia, sí», dijo Renata en el cierre del Acto II,
ya solo con Mateo en la sala. «Pero si el modelo nuevo solo aprende a
desconfiar todavía más de quien no tiene un empleo formal, no vamos a
resolver el hallazgo de auditoría — vamos a hacerlo más preciso en
excluir, precisamente, a la población que dijimos que queríamos servir
mejor que la banca tradicional».

## Acto V — Tres estrategias y sus consecuencias internas

El memo de alternativas, con copia a Camila para su revisión
regulatoria, llegó el jueves en la tarde. Elegir no era solo un
ejercicio técnico: tocaba qué tan rápido Comercial podía seguir
aprobando, y qué tan defendible era cada opción frente a la
Superintendencia el día 15.

**A) Rápido y explicable (regresión logística con scorecard)**
Score basado en variables tradicionales con alta asociación al default
(Exhibit 4): `historial_pagos_atrasados_12m`, `score_buro_credito`,
`peor_mora_dias`, `ratio_deuda_ingreso`; coeficientes interpretables
uno a uno, bandas de score con puntos de corte recalibrados sobre
2023-Q4 (Exhibit 3).
*Entrega:* tabla de puntaje con razones de aprobación/rechazo en
lenguaje simple, lista para el reporte a la Superintendencia.
*Implicación organizacional:* adopción casi inmediata de Comercial y
Cumplimiento; el poder predictivo es el más modesto de las tres
opciones y probablemente insuficiente para capturar bien la
interacción entre `tipo_empleo` y el nuevo patrón de riesgo.

**B) Alto desempeño (gradient boosting con SHAP)**
Modelo no lineal (tipo XGBoost/LightGBM) sobre el conjunto completo de
variables, con una capa de explicabilidad por predicción (SHAP) que
genera los "top-3 motivos" de cada decisión.
*Entrega:* score de mayor poder discriminante + reporte de motivos por
solicitante.
*Implicación organizacional:* mayor esfuerzo de MLOps (monitoreo de
PSI/drift con umbral y dueño explícito, reentrenamiento gobernado —
Nivel 3 de madurez); Cumplimiento necesita "traductores" que puedan
explicar un valor SHAP a un auditor que no es científico de datos, y
ese es exactamente el tipo de dependencia de persona que causó el
hallazgo de auditoría.

**C) Híbrido por segmento de riesgo (`tipo_empleo`)**
Modelos o calibraciones separadas para segmentos con dinámica de
riesgo distinta — al menos `asalariado`/`independiente` por un lado y
`informal`/`desempleado` por otro (Exhibit 2 muestra por qué un único
modelo los trata mal a ambos).
*Entrega:* mejor desempeño específicamente en los segmentos que hoy el
modelo único subestima más — que son, además, los que más está
creciendo la expansión regional.
*Implicación organizacional:* mayor complejidad operativa —
monitorear, recalibrar y auditar varios modelos en vez de uno—; exige
un RACI más claro que las otras dos opciones, con un umbral de PSI
propio por segmento para que el hallazgo de auditoría no se repita en
uno de ellos sin que nadie lo note.

## Dinámicas organizacionales: roles, incentivos y RACI

El boceto acordado, con la fecha de la visita regulatoria como ancla,
para los 90 días del piloto:

| Rol | Dueño de qué |
|---|---|
| Renata — Directora de Riesgo Crediticio | Dueña del resultado de negocio: mora, crecimiento de cartera y respuesta al regulador. |
| Mateo — Head of Data Science | Dueño del método: validación, monitoreo de drift con umbral accionable, explicabilidad. |
| Diego — VP Comercial | Dueño de la adopción: ritmo de aprobaciones y meta de expansión regional. |
| Finanzas | Dueña de provisiones, ROI y sensibilidad de capital. |
| Camila — Oficial de Cumplimiento Regulatorio | Dueña del reporte a la Superintendencia y del riesgo reputacional/legal. |

**RACI del piloto (resumen):**

| Actividad | Responsable (R) | Aprobador (A) | Consultado (C) | Informado (I) |
|---|---|---|---|---|
| Recomendar estrategia A/B/C | Mateo (Datos) | Renata (Riesgo) | Diego, Finanzas | Junta |
| Definir umbral de PSI que dispara alerta accionable | Mateo | Renata | Camila | Diego |
| Reporte de explicabilidad a la Superintendencia | Mateo | **Camila (Cumplimiento)** | Renata | Junta |
| Monitoreo y reentreno | Mateo | Renata | — | Diego, Camila |

A diferencia de un caso de retail o manufactura, aquí Cumplimiento no
solo se entera — **aprueba** el reporte de explicabilidad que se
presenta al regulador, y ninguna estrategia pasa de piloto a
producción real sin esa firma.

## Cultura: seguridad psicológica y comité de riesgo de modelo

Renata impuso dos reglas el mismo viernes de la decisión: *(1) «Una
alerta de drift que nadie actúa es lo mismo que no tener alerta —
reportar sin definir quién actúa y cuándo no cuenta como monitoreo» y
(2) «El hallazgo de auditoría se revisa para aprender, no para
encontrar a quién culpar — pero la próxima vez que veamos un PSI así,
alguien tiene que decidir en 48 horas, no en dos trimestres»*. Aval360
instauró un **Comité de Riesgo de Modelo** el primer lunes de cada mes,
con revisión obligatoria de PSI por variable y por segmento, acta
firmada por Cumplimiento — el mismo ritual que un hallazgo de auditoría
debió activar mucho antes.

## Microescenas: correos, chats y notas internas

— **Correo de Finanzas:** «Si la mora de la cartera nueva vuelve a 6%
con el modelo recalibrado, el costo de provisiones baja cerca de 45%
frente al trimestre actual. Adjunto sensibilidad a 6%, 9% y 12% de
default, y su efecto en el capital regulatorio».

— **Nota de Camila (Cumplimiento):** «Para el reporte a la
Superintendencia necesitamos, por cada rechazo, al menos tres razones
en lenguaje no técnico y evidencia de que el modelo se monitorea de
forma continua. Un valor de SHAP no es una razón si nadie en la sala
del regulador sabe qué es SHAP».

— **Chat de Diego (Comercial):** «Perdimos la alianza con la
concesionaria de Barranquilla porque el nuevo umbral rechazó a 6 de 10
compradores preaprobados de la campaña regional. Necesito poder
explicarles el por qué antes de que se vayan con Aprova».

— **Nota de un analista de call center:** «Los solicitantes rechazados
ya no preguntan solo `¿por qué me rechazaron?` — preguntan `¿qué
tendría que cambiar en mi situación laboral para que me aprueben?`.
Hoy no tenemos cómo responder eso con el reporte actual».

## Plan analítico técnico (rol de Datos): dos sprints

**Sprint 1 (2 semanas): baseline explicable + diagnóstico del drift**
- *EDA:* comparar `score_buro_credito`, `tipo_empleo`,
  `ratio_deuda_ingreso` y `tasa_interes_anual` entre `2022-Q4` y
  `2023-Q4` (Exhibit 1); calcular PSI de cada variable de entrada y
  fijar, por escrito, qué valor de PSI dispara una alerta accionable y
  quién actúa sobre ella.
- *Features:* codificación de `tipo_empleo` y `nivel_educativo`;
  tratamiento de `ratio_deuda_ingreso` y `peor_mora_dias`.
- *Modelo:* regresión logística / scorecard como baseline (Estrategia
  A), con bandas recalibradas sobre `2023-Q4` (Exhibit 3).
- *Métricas:* AUC, KS, y PSI de las variables de entrada por periodo.
- *Entrega:* reporte de score con top-3 motivos por decisión + tabla de
  PSI por variable, lista como insumo del reporte regulatorio.

**Sprint 2 (3 semanas): desempeño, segmentación y estabilidad**
- *Modelo:* gradient boosting con validación **temporal estricta**
  (entrenar en `2022-Q4`, validar en `2023-Q4` — nunca mezclar periodos
  al azar) más una versión segmentada por `tipo_empleo` para comparar
  contra el modelo único (Estrategia B vs. C).
- *Explicabilidad:* SHAP top-3 por predicción, y una capa de traducción
  a lenguaje no técnico validada por Camila antes de considerarse
  entregable.
- *Política anti-leakage:* ninguna variable posterior a la decisión de
  crédito (comportamiento de pago del crédito ya otorgado) puede usarse
  como *feature* de entrada.
- *Análisis de sesgo:* desempeño (recall, tasa de aprobación) por
  `tipo_empleo`, no solo agregado (Exhibit 2), verificando si la
  Estrategia C reduce o mantiene la brecha entre segmentos.
- *Entrega:* tablero técnico (AUC, PSI, recall por segmento) + runbook
  de monitoreo de drift con umbral y responsable de acción, para el
  Comité de Riesgo de Modelo.

## Tu decisión (doble): negocio y técnica

**Como Directora de Riesgo Crediticio:** elige la estrategia A/B/C,
define el nuevo umbral de aprobación para cada segmento afectado por el
shock, y redacta el mensaje que Camila lleva a la Superintendencia el
día 15 explicando qué cambió y por qué no volverá a pasar.

**Como Head of Data Science:** selecciona el modelo baseline frente al
avanzado (o segmentado) según la evidencia del Sprint 1, fija el umbral
de PSI que disparará una alerta accionable —con dueño y plazo de
respuesta definidos—, y define la política de reentrenamiento (¿cada
trimestre? ¿cuando el PSI cruce el umbral? ¿ambas?).

## Epílogo — dos futuros probables

**A) Convergencia:** la estrategia híbrida por segmento reduce la mora
proyectada sin frenar la expansión regional; el reporte de
explicabilidad convence a la Superintendencia en la visita del día 15
sin observaciones mayores; Diego recupera la alianza con la
concesionaria de Barranquilla mostrando las razones de cada decisión
en lenguaje simple. El comité de riesgo de modelo se convierte en el
argumento comercial de Aval360 frente a Aprova: «nosotros sí lo vimos
venir la segunda vez».

**B) Disonancia:** el modelo B (gradient boosting) mejora el AUC de
forma notable en las pruebas de Mateo — pero Camila no logra convertir
la capa de explicabilidad SHAP, técnicamente correcta, en un reporte
que un funcionario de la Superintendencia pueda leer sin apoyo técnico
en la sala. La visita regulatoria termina con un plazo adicional exigido,
no con una sanción, pero sí con la instrucción explícita de simplificar
el modelo de producción. Se activa la Estrategia A como capa
explicable obligatoria del reporte, con el modelo B relegado a análisis
interno, y se redefine el RACI para que Cumplimiento participe desde el
diseño del modelo, no solo en su aprobación final.

## Material para clase (trabajo en equipo)

**Equipo 1 (Riesgo/Comercial):** redacta el comunicado que Renata
presenta a la junta justificando la estrategia elegida y el nuevo
umbral de aprobación por segmento.

**Equipo 2 (Datos):** presenta el EDA comparativo entre periodos
(Exhibit 1), el baseline (Exhibit 3) y el análisis de PSI/drift por
variable y por segmento (Exhibit 2).

**Equipo 3 (Finanzas):** construye la sensibilidad de provisiones y
capital regulatorio del piloto a distintas tasas de default (6%, 9%,
12%, 15%).

**Equipo 4 (Legal/Cumplimiento):** redacta el reporte regulatorio de
explicabilidad (las "tres razones en lenguaje no técnico" por decisión)
y evalúa el riesgo de sesgo por `tipo_empleo` usando el Exhibit 2.

## Guía de evaluación

1. Coherencia entre la decisión de negocio (estrategia elegida, nuevo
   umbral) y la evidencia técnica que la respalda, citando los
   exhibits correspondientes.
2. Manejo del riesgo (sesgo por `tipo_empleo`, leakage) y claridad de
   las explicaciones entregadas a Cumplimiento y al regulador.
3. Diseño del piloto: métricas, plan de monitoreo de drift con umbral
   y dueño explícitos, y criterio claro de cuándo reentrenar.
4. Narrativa: ¿puede un solicitante de crédito entender, en un párrafo,
   por qué fue aprobado o rechazado?
