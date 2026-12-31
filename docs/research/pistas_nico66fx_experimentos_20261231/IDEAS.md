# Pre-registro exploratorio: `pistas_nico66fx_experimentos_20261231`

Estado: `PRE-REGISTRADO` (**sólo `DESC` A5**, `< 2026-09-30T22:00:00Z`; **cero `REP`, cero `HOLDOUT`, cero `HOLDOUT_SELLADO`**).
Fecha: `2026-12-31`
Encaje: cuenta=intradia_prop; ops_mes=12; ops_rep=250; potencia_rep=0.7; bruto_sd=0.25

> Pedido explícito de Nico (`2026-12-31`): *"si a el le funciona es porque esas variantes no las probamos. experimentá con las 3 pistas"*.

## 1. Tres pistas inspiradas en `nico66fx.com` (sin repetir tests muertos)
1. **Pista 1 — Vehículo de capital `Axi Select` (sin fee de challenge, sin límite diario retail):**
   - Modelar `AXI_SELECT_INCUBATION_20K` (`40 %` reparto, `-7 %` DD máx. / cuarentena, `\$0` fee) y `AXI_SELECT_ACCEL_100K` (`50 %` reparto, `-7 %` DD máx., `\$0` fee) en `config/propfirms/cuentas_saldo_fijo.json`.
   - Comparar contra `FTMO_DOS_PASOS` con `cuenta.evaluar` y `cuenta.estres_ejecucion` (`--estres-vivo`) sobre `PROP_B2_LIMPIA`, `PROP_PROPIAS_NQ`, `ORO_MADRUGADA_SOLA`, `PRIMA_QQQ_SOLA` y `SWING_DIVERSIFICADA_LIMPIA` (`DESC` A5).

2. **Pista 2 — `HELIOS H1` (5 mercados, 5 Long + 5 Short), `DAX` XETRA y `DUAL XAU/DAX` en `M1` Dukascopy real (`bid/ask`):**
   - Mercados exactos: `DEUIDXEUR` (reloj estricto UTC → `Europe/Berlin`, `F-DATO-M1DK-RELOJ-DAX-UTC`), `XAUUSD`, `BRENT`, `EURUSD`, `GBPJPY`.
   - **`T2A_DAX_XETRA_AUCTION`:** (i) cierre XETRA `17:30 CET` (`|ret 16:45→17:29| > rolling_60d_p75` causal `shift(1)`, `FADE` y `CONT` hasta `18:30`/`20:00 CET` vs placebo `15:00 CET`); (ii) absorción apertura XETRA `09:00–09:29 CET` (`> p75`, `FADE` hasta `11:30`/`13:30 CET` vs placebo `12:00 CET`).
   - **`T2B_HELIOS_5MKT_H1_LS`:** evaluación separada **Long** y **Short** + canasta equiponderada `5L+5S` (`SL/TP` en `ATR14` causal, `bid/ask` real Dukascopy) en 3 familias:
     1. *H1 Trend-Pullback:* `EMA200` causal + H1 `IBS < 0,20` (Long) / `IBS > 0,80` (Short), `SL = 1,5 ATR14`, `TP = 2,0 ATR14`, máx `24 h`.
     2. *H1 Range-Expansion (`DUAL XAU/DAX` intradía plano `<= 16:45 ET`):* ruptura de extremo de las `12 h` previas durante sesión líquida Londres/NY (`08:00–16:00 UK` / `08:00–15:00 NY`), `SL = 1,0 ATR14`, `TP = 2,0 ATR14`, cierre plano del día.
     3. *H1 Session-Close Reversion:* `FADE` de vela H1 extrema (`|ret| > rolling_60d_p75`) tras cierre Londres `16:00 UK` y cierre NY `16:00 NY` (`h = 2 h, 4 h`).
   - Multiplicidad: **`max_null` de `10 000` permutaciones `sign-flip` agrupadas por día** + correlación `Long` vs `Short`.

3. **Pista 3 — Tope de SL máximo (`RAW NASDAQ`) sobre `ORB_NQ` y `RUPTURA_PREVIA` (`DESC` A5, `2018–2026-09`):**
   - Ratio causal de stop: `stop / rolling_60_median_stop` (`shift(1)` estricto) y `stop / U`.
   - Techos `k in (1,25; 1,50; 1,75; 2,00)` evaluados con **selección dejando un año afuera (`LOYO`)**, **placebo `sign-flip`**, y comparación de cola `--estres-vivo` (`RAW` vs `CAPPED`).
