# Pre-registro — Prioridad 2: Relojes institucionales de settlement/fixing sin explorar (`DESC` A5, GPU `max_null`)

Estado: `PRE-REGISTRADO` (sólo `DESC` A5, `2006–2026-09`, `< 2026-09-30T22:00:00Z`, sin `K76`; **cero `REP`, cero `HOLDOUT`**).
Fecha: `2026-12-31`
Rama: `gemini/ticks-forex-y-binarias-20261230`

## 1. Exclusión explícita de flujos ya cerrados (`NO_REPETIR`)
No se re-prueban: `F-SUBASTA-TESORO-24H`, `F-SUBASTAS-TESORO-CICLO`, `F-EIA-GOLPE-1036-NO`, `F-NG-EIA-CONTINUACION`, `F-FIXES-ECB-LBMA-Y-SWEEP-CONT-NO`, ni Goldman Roll (`F-SOFTS-COMMODITIES-CFD-NO`).

## 2. Cuatro relojes de settlement/fixing no probados en `20` años de `M1` CME
Todos evaluados con fricción canónica `1×` y `2×`, contra **`max_null` GPU (`100 000` permutaciones sign-flip preservando correlación)** y reportando correlación diaria contra `ORB_NQ` y `RUPTURA_PREVIA`:
1. **`S1_CL_NYMEX_SETTLE_1430`:** `CL` pre-settlement (`14:00→14:30 NY`) y post-settlement (`14:31→15:55` y `14:31→16:45 NY`), direccional y fade del tramo `09:00→14:25 NY` (`|ret| >= 0,5 ATR20_prev`), separando lunes–jueves vs viernes.
2. **`S2_GC_COMEX_SETTLE_1330`:** `GC` pre-settlement (`13:00→13:30 NY`) y post-settlement (`13:31→15:55` y `13:31→16:45 NY`), direccional y fade del tramo `08:20→13:25 NY` (`|ret| >= 0,5 ATR20_prev`), separando `EOM` vs `NON_EOM`.
3. **`S3_CBOT_BONDS_SETTLE_1500`:** `ZN` y `ZB` pre-settlement (`14:30→15:00 NY`) y post-settlement (`15:01→16:45 NY`), direccional y fade del tramo `08:20→14:55 NY`, separando explícitamente **`NON_EOM`** vs **`EOM`** (conforme a `F-SUBASTA-TESORO-24H`).
4. **`S4_CME_FX_WMR1600UK_20Y`:** `6B` y `6E` (`2006–2026-09 DESC`, reportando **`2006–2017` independiente pre-Dukascopy** separado de `2018–2026`!) a las `16:00 UK` (`Europe/London` DST exacto, `16:01→16:31 UK`), `SHORT_FIX_1600` y `FADE_PREFIX_15M` en `EOM` vs `NON_EOM` vs `T-1 EOM`.

## 3. Vara de supervivencia (`DESC` → candidato a pre-registro `REP`)
- `n >= 100` (o `n >= 60` para eventos `EOM` en `20` años), `net_1x > 0`, `net_2x > 0`, `p_maxnull <= 0,05` (two-sided/one-sided FWER `<= 5 %` sobre toda la matriz), `ea > 0` y `la > 0`, `ev > 0` y `od > 0`, `ex5 > 0`.
- Si algún flujo pasa, **no** se lee `REP` automáticamente: se cierra `DESC` y se deja `PREREGISTRO_REP.md` para autorización de Nico.
