# Pre-registro: bonos_miedo_rep_holdout_20261228 (`BONOS_MANDAN_CON_MIEDO`, `1` prueba)

Estado: PRE-REGISTRO
Fecha: 2026-12-28
Etapa del embudo: EF4 (**una sola lectura conjunta de `REP` y `HOLDOUT`** de A5, bajo A6-2; `TERMINAL >= 2026-10-01` sellado). Autorizada por Nico el 2026-12-28: «Si y pásame la curva entera» a «¿Leo REP y HOLDOUT una sola vez para la regla de bonos con miedo?».
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar TERMINAL; §3 costos canónicos `edgelab.costos`; §4/#11 lectura en dos preguntas y causalidad K61/K68).
Antecedentes: F-BONOS-MANDAN-CON-MIEDO (PISTA_VIVA); `factores_que_se_potencian_20261228`.
Cambio respecto a falla previa: ninguna falla previa de esta regla; es su primera lectura fuera de DESC.
Potencia previa: remuestreo de los meses DESC a 105 meses nuevos con la regla de decisión de abajo: 0,67 con el efecto medido, 0,30 con la mitad, 0,05 sin efecto. (El 81 % y 42 % informados antes salen de `edgelab potencia`, con un corte menos exigente.)

## Justificación económica y cómo podría refutarse

- **Justificación económica:** con miedo, la plata grande pasa de acciones a bonos. Si ayer el índice subió y hoy los bonos también suben, la suba quedó sin quien la siga pagando; al revés con las bajas.
- **Cómo podría refutarse:** que pierda neto, o que operar sólo contra los bonos, cuando ayer no acompañó, rinda igual o más (entonces el par no potencia nada).

## Regla congelada (`PLAN.json` y `leer.py`; código y datos en `SELLOS.json`)

- VIX de la víspera por encima de dos tercios de sus últimos 250 cierres.
- A las 10:00, ZN se movió más de 0,2 rangos medios (ATR) desde las 16:00 de ayer, para el mismo lado en que el índice se movió ayer (más de 0,25 ATR, de cierre a cierre de 16:00).
- Se opera el índice al revés: entra 10:01, sale 15:55, stop 1 ATR. ES, NQ, YM y RTY, los que cumplan. Costo de hoy por hora.
- **Unidad: la operación en ATR** (1 ATR = 1 R), con el error agrupado por día.
- En DESC: 790 operaciones, 284 días, bruto 0,114, neto +0,088 (t 2,45), adverso +0,080.

## Decisión declarada antes de leer

- Deciden REP y HOLDOUT juntos. `A_FAVOR` si gana neto con p <= 0,05 (meses enteros remuestreados) **y** t >= 1,645, sigue ganando con costo adverso y rinde más que ir contra los bonos cuando ayer no acompañó. `EN_CONTRA` si el neto es <= 0. `NO_CONCLUYE` en el resto.
- **Descriptivo, no decide:** REP y HOLDOUT por separado, por índice, por año, antes y desde 2020, sin los cinco mejores días, caída, y la curva entera.
- No se ajusta nada después de leer ni se leen vecinos (otra hora, otro corte de VIX, ZB, otro stop).
- Lo esperado: unos 207 días.

## Lo que hay que saber para auditarla

- **Selección:** salió de 390 pares en índices (p 0,095 contra el mejor al azar) y las 10:00 fue la mejor de siete horas; su efecto está inflado.
- Los precios de REP y HOLDOUT de estos índices ya se usaron en otras reglas; esta combinación no se calculó nunca ahí.
- `leer.py ensayo` opera sólo DESC. Al leer se exige que DESC reproduzca las 790 operaciones.
- **Verificación en DESC:** resultado rehecho desde velas crudas, 790 de 790 iguales. La señal rehecha sin ajustar contratos coincide salvo en 8 operaciones de cuatro días, por el salto de contrato y un feriado.
- La cuenta prop ya dijo que no sirve sola ni al lado de ORB_NQ si conserva 30 %: `A_FAVOR` no habilita dinero real por sí solo.

K68: ajusta — precios sin el salto de contrato; la sesión del empalme roll_nt8 y la siguiente no se operan.
Diagnóstico de mecanismo: no aplica — una regla fija, sin grilla en esta campaña.
Pregunta 1: neto por operación en REP y HOLDOUT juntos, con costo adverso.
Pregunta 2: diferencia contra ir contra los bonos cuando ayer no acompañó, y la misma regla sin miedo.
Encaje: cuenta=intradia_prop; ops_mes=5.5; ops_rep=576; potencia_rep=0.67; bruto_sd=0.15
Frecuencia: ~2,0 días por mes, ~5,5 operaciones por mes entre los cuatro índices.
