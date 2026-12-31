# Pre-registro — Opción B: Barrido masivo en GPU (`100.000` permutaciones `max_null`) en `14+1` futuros CME M1 (`DESC` A5)

Fecha: `2026-12-31`
Rama: `gemini/ticks-forex-y-binarias-20261230`
Estado: `PRE-REGISTRADO` (antes de correr en Colab GPU `G4` → fallback `L4`/`T4`).
Ámbito estricto: **SÓLO `DESC` A5 (`2006–2026-09`, `< 2026-09-30T22:00:00Z`)**. **CERO `REP`, CERO `HOLDOUT`.**

## 1. Motivación
- Aprovechar **Colab Pro GPU (`G4` 96 GB VRAM, fallback `L4`/`T4`)** para correr **`100.000` permutaciones `max_null`** (`discovery.max_null.sign_flip.v2`, con **paridad CPU/GPU `< 1e-3` verificada antes de aceptar resultados**) sobre `D ≈ 3.000` sesiones `DESC` y `15` futuros CME (`ES, NQ, YM, RTY, EMD, GC, SI, HG, CL, NG, ZN, ZB, 6E, 6B, 6J`).
- Costos canónicos RT de hoy (`config/costos/costos_canonicos.json`), en unidades `R` (bruto, `1×` y `2×`).

## 2. Tres mecanismos intradía no repetidos (estrictamente causales, excluyendo K76 `2020-10-19..23` y rollos)
1. **`M1_COMP_BO` (Compresión de volatilidad intradía → ruptura):**
   - Ventana previa de `30m` o `60m` antes de transiciones de liquidez (`08:30`, `09:30`, `10:00`, `13:00` NY).
   - Señal causal: `rango_prev / ATR20_prev <= q15` o `q25` (cuantil causal rodante `250 d`, sin futuro).
   - Ruptura de la banda alta/baja en los siguientes `60m` → stop amplio `0,50 / 0,75 / 1,00 × ATR20_prev`, salida a `15:55 NY` (o `+180m`).
2. **`M2_MOC_IMB` (Desequilibrio institucional tardío `14:30–15:50 NY`):**
   - Retorno direccional `14:30 → 15:00 NY` o `15:00 → 15:30 NY` con `|ret| >= 0,25 / 0,40 × ATR20_prev` y `vol_rel >= 1,5×` mediana rodante `60 d`.
   - Evalúa **continuación** y **fade** en `15:00/15:30 → 15:55 NY` y en el **overnight `18:05 → 09:30 NY`** (no solapado).
3. **`M3_PAIR_RS` (Spread intradía dólar-neutral dentro de clase):**
   - Pares: `NQ−ES`, `RTY−ES`, `YM−ES`, `GC−SI`, `CL−NG`, `ZB−ZN`, `6E−6B`, `6E−6J`.
   - `z`-score causal rodante (`60 d`) del spread de retorno `09:30 → T` (`T ∈ {10:00, 11:00, 13:30}` NY), `|z| >= 1,5 / 2,0` → reversión y continuación hasta `15:55 NY` (ambas patas pagan costo canónico RT).

## 3. Vara de supervivencia (`PISTA_VIVA` en `DESC`)
1. Paridad CPU vs GPU en `max_null` (`2.048` sims): **`max_abs_diff < 1e-3`** (abortar si falla).
2. **`p_max_gpu <= 0,05`** frente al nulo familiar de **`100.000` permutaciones** (o `q_bh <= 0,05` con meseta en parámetros vecinos).
3. `n >= 80`, `net_1x > 0`, **`net_2x > 0`**, **`friccion / R <= 0,08`**.
4. `ea > 0` (`2006–2016`) y `la > 0` (`2017–2026`); `ev > 0` y `od > 0`; `ex5 > 0`.
5. Decorrelación: **`|corr(ORB_NQ)| < 0,35`** y **`|corr(RUPTURA_PREVIA)| < 0,35`**.
