# ¿Los avisos de miedo de pocas operaciones suman a la canasta? (plan, 2026-12-30)

Estado: PLAN escrito antes de medir. Sólo DESC.

**Pregunta:** cada aviso opera pocas veces y solo no alcanza. ¿Alguno agrega algo que la canasta de hoy no tiene?

**Motivo:** el que necesita sacarse el riesgo con miedo alto vende barato, y quien compra cobra por aguantarlo. Si es el mismo vendedor que ya pagan PÁNICO, IBS y las de opciones, no suma. El domingo a las 18:20 es distinto: vende el que estuvo dos días sin poder salir, cuando casi no hay compradores.

**Lo que ya se sabía (no se vuelve a probar):**
- Contar cuántos avisos coinciden y agrandar por eso: refutado fuera de DESC (`F-AVISOS-NOCTURNOS-REP-HOLDOUT-NO`).
- Las compras tras una caída son una sola apuesta (`F-COMPRAS-TRAS-CAIDA-SON-UNA-APUESTA`). Espero que tres de las cinco caigan ahí.

**Las cinco candidatas, fijas, en ES, NQ, YM y RTY:**
1. `DOMINGO`: hueco del domingo al revés con VIX de 20 o más, 18:20 a 09:25. Compra y venta, como se midió. La versión de sólo compras se vio mejor **después** de medir: va como descripción, no decide.
2. `REFUGIO_SIN_IBS`: caída fuerte de acciones contra bonos, sin IBS.
3. `IBS_Y_REFUGIO`: las dos a la vez.
4. `IBS_Y_ESTRES`: IBS y estrés del VIX.
5. `VIX9D`: el miedo de corto plazo afloja.

**Contra qué:** las ocho familias de `docs/estrategias` por mes, netas y con el mismo riesgo, más la bolsa (ES). **Control:** la misma cantidad de operaciones, con los mismos lados, en otras sesiones con VIX de 20 o más; para el domingo, otros domingos. Así se separa el aviso de comprar con miedo cualquier día.

**Pasa si** `aporte.suma_a_canasta` da PASA: gana, mejora la canasta en dos de tres tercios, t propio de 2 o más y control menor que 0,10. Son cinco pruebas: además el control tiene que quedar bajo 0,02 para no ser la mejor de cinco por suerte. También se mira al lado de ORB_NQ en una cuenta prop, con 30 % de lo ganado.
