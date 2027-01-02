# Pre-registro: rupturas_indice_debil_rep_holdout_20261226 (`RUPTURAS_INDICE_DEBIL`, `1` prueba)

Estado: PRE-REGISTRO
Fecha: 2026-12-26
Etapa del embudo: EF4 (**una sola lectura conjunta de `REP` y `HOLDOUT`** de A5, bajo A6-2; `TERMINAL >= 2026-10-01` sellado). Autorizada por Nico el 2026-12-26: «Si» a «¿leo una sola vez REP y HOLDOUT de ORB y RUPTURA con el filtro congelado?».
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar TERMINAL; §3 costos canónicos `edgelab.costos`; §4/#11 lectura en dos preguntas y causalidad K61/K68).
Antecedentes: `orb_contexto_nq_holdout_20261226`, `ruptura_previa_nq_rep_20261226` y `ruptura_previa_nq_holdout_20261226` (las dos reglas sin filtro, ya leídas); `gamma_filtro_20261226` y `filtro_indice_debil_20261226` (de donde sale el filtro, sólo DESC).
Cambio respecto a falla previa: las reglas sin filtro ya se leyeron acá y ganaban, flojas desde 2025. Se prueba sólo si el filtro separa días buenos de malos.
Potencia previa: remuestreo de los días DESC a 804 días nuevos, p <= 0,05: 0,85 con el efecto medido, 0,40 con la mitad, 0,06 sin efecto.

## Justificación económica y cómo podría refutarse

- **Justificación económica:** con el índice muy arriba de su media, los que vendieron opciones están cubiertos comprando bajas y vendiendo subas, y frenan el movimiento; abajo de su media se cubren al revés y lo empujan. Una ruptura necesita que el día siga.
- **Cómo podría refutarse:** que en los meses nuevos los días que el filtro saca rindan igual o más que los que deja.

## Regla congelada (`FICHAS.json`; código y datos en `SELLOS.json`)

- NQ. ORB_NQ desde 2018 y RUPTURA_PREVIA desde 2020, tal como están en `config/estrategias.json`, con sus costos.
- **Filtro:** no se opera si la víspera, a las 15:55, el precio contra su media de 20 sesiones (en rangos medios, sin saltos de contrato) quedó en el tercio más alto de su último año.
- **Unidad: el día de cada regla.** 1 R por operación.
- En DESC: 696 días que deja rinden 0,336 R y 327 que saca 0,017 R; diferencia 0,320 (p 0,002 contra filtros corridos). Caída 18,9 → 12,1 R con el mismo total.

## Decisión declarada antes de leer

- Decide REP y HOLDOUT juntos, las dos reglas juntas: neto por día de los días que deja menos el de los que saca. p contra el mismo filtro corrido en el calendario.
- `A_FAVOR` si la diferencia > 0, p <= 0,05 y lo que deja gana neto con costo adverso; `NO_CONCLUYE` si la diferencia > 0 sin llegar; `EN_CONTRA` si es <= 0.
- **`A_FAVOR` habla del filtro, no de las reglas:** estos días ya se leyeron sin filtro. No habilita dinero real por sí solo.
- **Descriptivo, no decide:** total, R por mes y peor caída sin y con filtro; REP y HOLDOUT por separado; cada regla; 2020-2024 y 2025-2026; años.
- No se ajusta nada después de leer ni se leen vecinos (otro corte, otra media, gamma). El nivel de LORD++ se publica aparte.

## Lo que hay que saber para auditarla

- **Selección:** el filtro salió de unas 35 medidas comparadas en DESC y se aplicó en cuatro versiones; se lee sólo ésta.
- **Los meses no son vírgenes:** se conoce lo que ganaron las dos reglas en ellos, no cómo se reparte según el filtro. Nada de eso se calculó antes de registrar.
- La caída se mide sobre los días leídos puestos en orden, que son meses salteados: sirve para comparar, no como caída vivida.
- Las dos reglas se parecen (correlación 0,5): 804 días no son 804 datos independientes.
- **Verificación en DESC:** el filtro rehecho desde los minutos toma la misma decisión en 1.023 de 1.023 días.

K68: excluye — la sesión con cambio de contrato no opera; el filtro usa precios sin esos saltos.
Diagnóstico de mecanismo: no aplica — una regla fija, sin grilla en esta campaña.
Pregunta 1: neto por operación y por mes de las dos reglas con filtro, en REP y HOLDOUT juntos.
Pregunta 2: días que deja contra días que saca, y contra filtros corridos en el tiempo.
Encaje: cuenta=intradia_prop; ops_mes=11.9; ops_rep=547; potencia_rep=0.85; bruto_sd=0.21
Frecuencia: ~11,9 días por mes desde 2020 (sin filtro, 16,9).
