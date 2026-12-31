# Estructura temporal y diferenciales de los 11 índices CBOE de volatilidad — Pre-registro (`DESC` A5)

Estado: EXPLORACION (sólo `DESC` A5 `< 2026-10-01`; cero `REP`, cero `HOLDOUT`).
Frecuencia: swing diario/semanal (`~10–40` ops/año por señal, `swing_prop` / capital propio).

## Cambio respecto a falla previa
En `docs/research/avisos_a_la_canasta_20261230/EXPLORACION.md` se cerraron avisos aislados de miedo en días extremos (`F-AVISOS-DE-MIEDO-A-LA-CANASTA-NO`), porque compraban la misma apuesta de `IBS`/bolsa con miedo. Aquí usamos los **11 índices diarios oficiales de CBOE (`2006–2026-09`)** recién publicados en `edgelab-cboe-vol-11-diario-20261228` para probar **tres señales estructurales distintas** (contango/backwardation y estrés relativo entre clases/tamaños), midiendo explícitamente su **correlación contra `IBS_US2` y `PANICO`**:

1. **`TS_VIX9D_VIX` (`VIX9D / VIX`):**
   - `CONTANGO_RECOVER`: `VIX9D/VIX` subió `> 1,05` en los últimos 3 días (pánico agudo corto) y hoy cae `< 1,00` (desarme del pánico agudo) → largo `USA500` / `ES` por `h = 1, 3, 5` días (`lat = 1` apertura siguiente).
   - `BACKWARDATION_SHORT`: `VIX9D/VIX > 1,05` → largo `XAUUSD` (refugio) o corto `USA500` por `h = 1, 3, 5` días.
2. **`TS_VIX_VIX3M` (`VIX / VIX3M`):**
   - `REGIME_CONTANGO`: `VIX/VIX3M < 0,85` vs `STRESS > 1,00` → retorno condicional `1, 3, 5, 10` días en `ES`, `NQ`, `RTY`, `USTBOND`, `XAUUSD`.
   - `CROSS_CONTANGO_FLIP`: cruza de `> 1,00` a `< 0,95` → largo `ES`/`NQ` `5` y `10` días.
3. **`XS_VOL_SPREADS` (estrés relativo entre índices):**
   - `RVX_MINUS_VIX` (`small caps` vs `S&P`): cuando `z_score(RVX − VIX, 60d) > +1,5` → largo `RTY` (o relativo `RTY − ES` en `5` y `10` días).
   - `VXN_MINUS_VIX` (`tech` vs `S&P`): cuando `z_score(VXN − VIX, 60d) > +1,5` → largo `NQ` (o relativo `NQ − ES` en `5` y `10` días).
   - `GVZ_OVX_EXTREME`: `z_score(GVZ, 60d) > +2,0` → largo `XAUUSD` `5` días; `z_score(OVX, 60d) > +2,0` → largo `WTI` `5` días.

## Controles y vara
- `DESC` A5 estricto (`< 2026-10-01`, `entry` y `exit` `< 2026-10-01`, `entry` en mes `DESC`).
- Costos canónicos RT (`2 pb` futuros / `4–6 pb` spot; en pares relativos `2×`), `lat = 1` apertura siguiente.
- `t >= 2,5`, positivo en `early (2006–2016) / late (2017–2026)` (o `2016–2021 / 2022–2026` en spot), positivo en meses pares/impares, `ex-top-5 > 0`, y `corr_ibs / corr_panico` reportados para saber si suma algo nuevo o duplica la apuesta ya tenida.
