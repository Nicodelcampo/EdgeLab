# Pre-registro — Materias primas y softs sin explorar en Kaggle (`DESC` A5)

Estado: `PRE-REGISTRADO` (sólo `DESC` A5 `2016-01-01 .. 2026-09-30`, `< 2026-09-30T22:00:00Z`; **cero `REP`, cero `HOLDOUT`**).
Fecha: `2026-12-31`
Rama: `gemini/ticks-forex-y-binarias-20261230`

## 1. Motivación (radar de símbolos con `0` menciones en `FACTORES.jsonl`)
En `nicolasbuttaro/edgelab-dukascopy-m1-20261222` ya tenemos **`10,7` años de velas `M1` con bid/ask real (`2016–2026-09`)** para `6` activos con **`0` pruebas registradas** (`COCOA`, `COFFEE`, `COTTON`, `SUGAR`, `XPT`, `XPD`) más `COPPER` y `BRENT` (sin correlación con `ORB_NQ` ni `RUPTURA_PREVIA`).

## 2. Dos mecanismos de flujo obligado / transferencia de riesgo (medidos **en conjunto por clase**, nunca eligiendo un solo activo a dedo)
1. **`M1_SOFTS_INVENTORY_IBS` (transferencia de riesgo de inventario de productores/hedgers):**
   - *Motivo:* los comerciales que cubren inventario venden/compran sin sensibilidad al precio cerca del cierre de NY, dejando cierres extremos (`IBS <= 0,15` o `IBS >= 0,85` con rango diario `>= 1,0 × ATR20_prev`). Quien provee liquidez del cierre a `+1/+2` días cobra esa prima de riesgo.
   - *Medición pooled:* (a) `SOFTS_4 = COCOA + COFFEE + COTTON + SUGAR`, (b) `METALES_3 = XPT + XPD + COPPER`, (c) `ALL_8` (sumando `BRENT`). Costo real bid/ask Dukascopy `1×` y `2×` + swap estimado. Control: días sin extremo (`0,3 <= IBS <= 0,7`).
2. **`M2_GSCI_ROLL_WINDOW` (rolleo obligado de índices de materias primas `Goldman Roll`, días hábiles `5–9` del mes):**
   - *Motivo:* los fondos indexados al S&P GSCI/BCOM están obligados por mandato a rolar contratos entre el día hábil `5` y el `9` de cada mes, generando presión mecánica frente a días no-roll.
   - *Medición pooled:* comparar retorno medio y reversión intradía/interdía (largo y fade del día previo) en días hábiles `5..9` vs placebo (días hábiles `15..19`) sobre `ALL_8` y por subgrupo (`SOFTS_4`, `METALES_3`, `BRENT`).

## 3. Vara de supervivencia (`PISTA_VIVA` en `DESC`)
- `n_pooled >= 120`, `net_1x > 0` y **`net_2x > 0`** (neto de spread real bid/ask Dukascopy + swap), **`t_net >= 2,5`**, `ea > 0` (`2016–2021`) y `la > 0` (`2022–2026`), `ev > 0` y `od > 0`, `ex5 > 0`, y `>= 60 %` de los activos del grupo con el mismo signo.
- Cualquier signo flojo se cierra en una línea (`NO_REPETIR`) sin pulir parámetros por activo individual.
