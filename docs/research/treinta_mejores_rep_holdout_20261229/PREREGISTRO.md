# Pre-registro: treinta_mejores_rep_holdout_20261229 (`TREINTA_MEJORES`, `1` prueba)

Estado: PRE-REGISTRO
Fecha: 2026-12-29
Etapa del embudo: EF4 (**una sola lectura conjunta de `REP` y `HOLDOUT`** de A5, bajo A6-2; `TERMINAL >= 2026-10-01` sellado). Autorizada por Nico el 2026-12-29: «no solamente sobre las corridas anteriores, sino sobre todas las de semanas o incluso meses anteriores que esto no se haya hecho. Abrí rep y holdout de las 30 mejores que no superaron al azar».
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar TERMINAL; §3 costos canónicos `edgelab.costos`; §4/#11 lectura en dos preguntas y causalidad K61/K68).
Antecedentes: F-DIEZ-MEJORES-BAJO-EL-AZAR-CONSERVAN-UN-TERCIO (EN_SEGUIMIENTO); F-TRASLADO-LO-QUE-FALLA-EN-NQ-FALLA-AFUERA (NO_REPETIR).
Cambio respecto a falla previa: no se propone una regla nueva. Se pone a prueba **el método**, con el triple de reglas que en la lectura de las diez, que no alcanzó a concluir.
Potencia previa: tabla de abajo, meses DESC remuestreados a 104 meses nuevos.

## Justificación económica y cómo podría refutarse
- **Justificación económica:** ninguna común; varias tienen un motivo escrito en su tanda (fin de mes, banco europeo, miedo, previa de un dato).
- **Cómo podría refutarse (el método):** que las treinta juntas ganen neto y le ganen a su placebo afuera. Entonces la vara tira reglas que como grupo sirven.

## Regla congelada (`PLAN.json`, `leer.py`; código en `SELLOS.json`)
- **De dónde salen (`universo.py`, `medir_todo.py`):** todas las reglas que el repo guardó como ficha (809 distintas, de 32 tandas), las 200 mejores celdas del traslado, las 30 reglas de momentum con motivo y fin de mes en divisas. Se rehicieron todas con el motor de hoy, sólo en DESC.
- **Cuáles (`elegir.py`):** 920 con 30 operaciones o más, por t de meses con todos sus mercados juntos. Se salteó la que correlaciona más de 0,5 por día con una ya leída (182) o con una ya elegida (36), y la previa de la Fed, que ya se abrió en HOLDOUT en índices y en seis mercados más (9).
- Cada operación va en desvíos de su regla en DESC y pesa 1/raíz(n): así ninguna de mucha frecuencia tapa a las otras.
- DESC: 16.132 operaciones, neto +0,112 desvíos, t 8,3 (inflado: se eligieron por eso).

## Decisión, escrita antes de leer
Deciden REP y HOLDOUT juntos y las treinta juntas.
- `SOBREVIVEN`: ganan neto con p <= 0,05 (meses remuestreados) **y** le ganan con p <= 0,05 a los mismos lados en otras fechas de esos bloques.
- `NO_SOBREVIVEN`: no ganan neto, o conservan menos de 25 % de DESC sin cumplir lo anterior.
- `NO_CONCLUYE`: lo demás.
- **Qué se hace con cada respuesta.** Si sobreviven, la vara «una regla o nada» se reemplaza por una que mida grupos y estime cuánto queda de cada una. Si no, la vara queda. En ningún caso se rescata una regla suelta por ganar acá: de treinta sin ventaja, muchas ganan por suerte.
- **Descriptivo, no decide:** cada regla, REP y HOLDOUT por separado, desde 2020, familias nunca leídas (13) contra ya leídas con otra ficha o mercado (17), las primeras 15 contra las últimas 15, índices contra el resto, y sin fin de mes en divisas (la única que en DESC sí le ganaba al azar de su tanda, cerrada por gastarse desde 2014).
- No se ajusta nada después de leer.

| Si la verdad es que conservan | SOBREVIVEN | NO_CONCLUYE | NO_SOBREVIVEN |
|---|---|---|---|
| todo lo de DESC | 100% | 0% | 0% |
| la mitad | 96% | 0% | 4% |
| 30 %, lo que conservan las reglas con motivo | 71% | 0% | 29% |
| 15 % | 29% | 1% | 70% |
| 5 %, lo que conserva lo genérico | 9% | 0% | 91% |
| nada | 4% | 0% | 96% |

## Qué no entra y por qué
- Tandas con programa propio que no guardaron la regla como ficha (acciones, cripto, picos, metales de noche, VIX por minuto y otras): sus mejores ya se leyeron, o usan otros datos y otra partición. Quedan listadas como pendiente, no como descartadas.
- 122 de las 809 fichas necesitan las opciones de QQQ u otros archivos que no están en esta copia: no se pudieron rehacer.

## Avisos
- `leer.py desc` no abre nada sellado. Al leer se exige que DESC reproduzca las treinta y se niega a correr dos veces.
- El placebo sólo cubre las reglas de fichas; las cuatro con motor propio no guardan días sin señal.
- Las operaciones quedan sólo en local; se publican totales.

K68: excluye — la sesión de un empalme roll_nt8 y la siguiente.
Diagnóstico de mecanismo: no aplica — reglas fijas, sin grilla en esta campaña.
Pregunta 1: neto por operación de las treinta juntas.
Pregunta 2: diferencia contra los mismos lados en otras fechas de REP y HOLDOUT.
Encaje: cuenta=intradia_prop; ops_mes=112; ops_rep=11000; potencia_rep=0.71; bruto_sd=0.18
Frecuencia: unas 112 operaciones por mes entre las treinta y todos sus mercados.
Lectura en dos preguntas: la primera es si las treinta ganan neto; la segunda, si ganan por la señal o por estar compradas.
