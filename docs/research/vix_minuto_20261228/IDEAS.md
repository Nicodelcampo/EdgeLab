# VIX minuto a minuto: ideas y método, escritos antes de medir (2026-12-28)

**De dónde sale.** El agente local consiguió el VIX por minuto (CFD de Dukascopy, octubre de 2022 a septiembre de 2026) y vio una pista en DESC: si el VIX va al revés que el índice en los primeros 15 minutos, la continuación hasta las 15:55 es mayor (NQ +37,5 puntos contra +13,5). Nunca se midió si esa **diferencia** es creíble.
**Motivo.** Quien cubre cartera opera opciones: si el índice sube y el miedo no baja, la suba no convence. Va sólo como DESC; REP y HOLDOUT no se leen.

1. **La pista:** NQ, ES, RTY e YM, ventanas de 15 y 30 minutos desde las 9:30. Resultado a favor del movimiento desde el minuto siguiente hasta las 15:55, en rangos medios de 20 días. Se mide confirma contra desmiente.
2. **Control:** el VIX suele confirmar cuando el índice se movió mucho. Se sortea «confirma» dentro del mismo año y del mismo tercio de tamaño del movimiento, 2.000 veces.
3. **Como filtro de las reglas intradía:** al entrar, si el VIX se movió a favor de la operación desde las 9:30 y en los últimos 30 minutos. Diferencia neta por operación, regla por regla y todas juntas.
4. **Criterio:** la pista vive si la diferencia tiene p de 0,05 o menos en NQ y ES con el control y el mismo signo en las dos mitades. En las reglas, Benjamini-Hochberg al 10 % sobre todas las pruebas.
