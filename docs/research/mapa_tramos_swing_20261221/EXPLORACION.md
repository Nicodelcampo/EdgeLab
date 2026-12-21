# ¿En qué tramo del día se paga cada ventaja swing? (2026-12-21)

Estado: EXPLORACION (sólo DESC; nada confirmado). Medido con `python -m edgelab explorar mapa_tramos_swing_20261221`; tabla completa en `TABLA.md`.

- **Qué se miró:** 57 variantes (7 señales swing vivas más IBS el mismo día × 8 ventanas), universos completos, compra sin stop, R = 1 ATR de 20 días, 1 R por día repartido entre mercados. Tres de PRE_FOMC no tienen operaciones porque la salida sería posterior al anuncio.
- **Respuesta: recortar el día no crea ventaja.** Ningún tramo suelto pasa (todos con q = 1,00). El bruto se reparte por toda la sesión y cada tramo paga el costo entero: en IBS los siete tramos suman +0,18 R brutos, de 0,01 a 0,05 R cada uno, contra 0,04 R de costo.
- **Lo que queda en pie es la sesión CME entera** (18:05–16:35): IBS +0,138 R netos por operación, Sharpe 0,82, p 0,002 (q 0,086), 4/4 mercados. Desde 2022 baja a +0,025 R. Es la misma apuesta que `F-IBS-SESION-CME` (REP ya leído, a favor: Sharpe 0,86): no es una pata nueva.
- **Corrige el atlas de Antigravity** (`externo_antigravity_20261220`): sus tramos «que pasan» salían de elegir mercado y tramo sueltos; con el universo completo y sin K73 no se sostienen.
- **Pistas menores:** PRE_FOMC en Asia (+0,043 R netos, 4/4, p 0,069, 0,6 días por mes) y descompresión de VIX9D a la mañana y en Asia (4/4, p 0,11 a 0,22, 1 día por mes).
- **Sin medir:** ID10 (falta VVIX en los datos locales), TEMPORADA_INTL4 (no es CME; el atlas dio 0 de 8 con CFD) y las carteras lentas (CARRIL2 completo, PRIMAS, MOTOR_V2, MACRO_RP, MVC1).
- **Qué sigue:** no buscar más tramos horarios para estas señales. Sumar señales sobre la sesión entera: `potenciar_sesion_20261221`.
