# Pre-registro: diez_mejores_rep_holdout_20261229 (`DIEZ_MEJORES_TRASLADO`, `1` prueba)

Estado: PRE-REGISTRO
Fecha: 2026-12-29
Etapa del embudo: EF4 (**una sola lectura conjunta de `REP` y `HOLDOUT`** de A5, bajo A6-2; `TERMINAL >= 2026-10-01` sellado). Autorizada por Nico el 2026-12-29: «Probá en rep y holdout las 10 mejores anteriores aunque no superaron el azar. Si sobreviven hay que replantearnos nueatra forma de medir».
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar TERMINAL; §3 costos canónicos `edgelab.costos`; §4/#11 lectura en dos preguntas y causalidad K61/K68).
Antecedentes: F-TRASLADO-LO-QUE-FALLA-EN-NQ-FALLA-AFUERA (NO_REPETIR); `traslado_nq_20261228`.
Cambio respecto a falla previa: no se propone una regla nueva. Se pone a prueba **el método**: diez reglas que la vara descartó (mayor t 2,90 contra 3,94 del azar) se leen igual en datos que no las eligieron.
Potencia previa: con los meses DESC remuestreados a 100 meses nuevos, tabla de abajo.

## Justificación económica y cómo podría refutarse
- **Justificación económica:** ninguna común. Son las mejores de 4.198 celdas; seis de las diez tienen un motivo escrito antes (rebalanceo, miedo, Fed, testimonio, opciones, volatilidad que baja).
- **Cómo podría refutarse (el método):** que las diez juntas ganen neto y le ganen a su placebo afuera. Entonces la vara descarta reglas que sirven y hay que cambiarla.

## Regla congelada (`PLAN.json`, `leer.py`; código en `SELLOS.json`)
- **Cuáles:** `elegir.py`, sólo con DESC. Orden por t de meses de `CELDAS.csv`; se saltea la que correlaciona más de 0,5 por día con una ya elegida, porque es la misma apuesta. Se saltearon 14.
- Las fichas van tal cual las dejó el traslado: horario, umbral, stop y costo.
- Cada operación se divide por el desvío que su regla tuvo en DESC; las diez pesan por operación.
- DESC: 1.861 operaciones, neto +0,158 desvíos, t 6,5 (inflado: se eligieron por eso).

## Decisión, escrita antes de leer
Deciden REP y HOLDOUT juntos y las diez juntas.
- `SOBREVIVEN`: ganan neto con p <= 0,05 (meses remuestreados) **y** le ganan con p <= 0,05 a los mismos lados en otras fechas de esos bloques.
- `NO_SOBREVIVEN`: no ganan neto, o conservan menos de 25 % de DESC sin cumplir lo anterior.
- `NO_CONCLUYE`: lo demás.
- **Descriptivo, no decide:** cada regla, REP y HOLDOUT por separado, desde 2020, y las familias nunca leídas contra las ya leídas. Una regla suelta no se rescata por ganar acá: entre diez sin ventaja, cinco ganan por suerte.
- No se ajusta nada después de leer.

| Si la verdad es que conservan | SOBREVIVEN | NO_CONCLUYE | NO_SOBREVIVEN |
|---|---|---|---|
| todo lo de DESC | 100% | 0% | 0% |
| la mitad | 84% | 7% | 9% |
| 30 %, lo que conservan las reglas con motivo | 51% | 10% | 39% |
| 5 %, lo que conserva lo genérico | 9% | 4% | 87% |
| nada | 7% | 3% | 90% |

## Qué ya se había visto
- Cinco familias ya se leyeron en REP u HOLDOUT con otra ficha o en otros mercados: sesgo de opciones, testimonio, previa de la Fed (dos), volatilidad que baja y caída fuerte. Para ésas es evidencia más débil; por eso se informan aparte. La elección fue mecánica y no usó esos resultados.
- Siete de las diez son en índices, que subieron en casi todo el período: por eso hace falta también el placebo.

## Avisos
- `leer.py desc` no abre nada sellado. Al leer se exige que DESC reproduzca las diez celdas y se niega a correr dos veces.
- Las operaciones quedan sólo en local; se publican totales.

K68: excluye — la sesión de un empalme roll_nt8 y la siguiente.
Diagnóstico de mecanismo: no aplica — fichas fijas, sin grilla en esta campaña.
Pregunta 1: neto por operación de las diez juntas.
Pregunta 2: diferencia contra los mismos lados en otras fechas de REP y HOLDOUT.
Encaje: cuenta=intradia_prop; ops_mes=13; ops_rep=1300; potencia_rep=0.51; bruto_sd=0.21
Frecuencia: unas 13 operaciones por mes entre las diez.
Lectura en dos preguntas: la primera es si las diez ganan neto; la segunda, si ganan por la señal o por estar compradas.
