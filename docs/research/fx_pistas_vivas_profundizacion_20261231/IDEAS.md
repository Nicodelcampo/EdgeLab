# Pre-registro — Profundización en las 2 `PISTA_VIVA` de FX (`DESC` A5)

Fecha: `2026-12-31`
Rama: `gemini/ticks-forex-y-binarias-20261230`
Estado: `PRE-REGISTRADO` (antes de correr en Colab).
Ámbito estricto: **SÓLO `DESC` A5 (`< 2026-09-30T22:00:00Z`)**. **CERO `REP`, CERO `HOLDOUT`.**

## 1. Motivación
De las campañas FX Props (`Puntos 1–4`) y binarias en solape Londres–NY quedaron exactamente **2 `PISTA_VIVA`**:
1. **`A1_DN_EURJPY_GBPJPY_L20_H10`** (`F-FX-DN-EURJPY-GBPJPY-L20H10`, `n=75, WR 72,0%, +15,26 pb [2× +10,20], t=+3,27`).
2. **`WMR_1600UK EOM`** (`F-WMR1600-EOM-GBP-EUR-BIN` / `F-GBPUSD-LONDON-EOM-TICK`, `GBPUSD SHORT_FIX_1600 h=1800s: n=59, WR 69,5%, EV90 +32,0%, t=+2,31`; `EURUSD WR 65,0%, EV90 +23,5%`).

Antes de gastar una lectura de `REP` en cualquiera de las dos, auditamos **mecánica, costos reales y estabilidad** exclusivamente en `DESC`.

## 2. Bloque A — Auditoría profunda de `A1_DN_EURJPY_GBPJPY` (`2016–2026-09` M1 `DESC`)
1. **Sensibilidad a swap/carry asimétrico K33 (con triple swap de miércoles):**
   - Escenarios: `SWAP_0` (puro precio), `FLAT_05` (baseline original `0,5 pb/d`), `K33_1X` (`EURJPY` L `+0,25` / S `-1,25`, `GBPJPY` L `+0,40` / S `-1,45` pb/d, ponderado por `1/(1+|β|)`), `K33_15X`, `K33_2X`, `STRESS_FLAT_15` (`-1,5 pb/d` ambos lados).
2. **Descomposición por lado y pata:** `LONG_EJ_SHORT_GJ` vs `SHORT_EJ_LONG_GJ`, contribución bruta `EURJPY` vs `-β·GBPJPY`, correlación diaria del PnL de la regla con `EURGBP`, `USDJPY`, `EURUSD`, `GBPUSD`.
3. **Hora de ejecución (evitar spread de rollover):** `00:00 UTC` (baseline) vs `08:00 UTC` (Londres) vs `13:00 UTC` (solape LDN–NY) vs `16:00 UK`.
4. **Meseta de parámetros y vecinas de yen (control de generalización):**
   - `L ∈ {15, 20, 30, 40, 60}`, `H ∈ {5, 10, 15}`, `z_entry ∈ {1,75; 2,0; 2,25}`.
   - Cruces vecinos: `EURJPY vs AUDJPY`, `GBPJPY vs AUDJPY`, `EURJPY vs USDJPY` (verificar si el efecto vive sólo en `EUR/GBP` cubierto por yen o en todos los cruces JPY).
5. **Criterio de robustez `DESC`:** la regla base sobrevive **`K33_1X` y `08:00/13:00 UTC`** con `net > 0`, `t_net >= 2,5`, `ea/la > 0`, `ev/od > 0`, `ex5 > 0`, y ambos lados aportan o el lado ganador no depende de un único año.

## 3. Bloque B — Anatomía en ticks (`s1`/ticks) de `WMR_1600UK EOM` (`2018–2026-07` `DESC`)
- Símbolos: `GBPUSD`, `EURUSD`, `USDJPY`, `XAUUSD`.
- Curva minuto a minuto `15:30–16:45 Europe/London` (`mean_cum_bps`, `spread_bps`) comparando **`EOM`**, **`T-1 EOM`** (penúltimo día hábil) y **`NON_EOM`**.
- Grilla de entrada exacta (`15:55, 15:58, 15:59, 16:00, 16:01, 16:02 UK`) × horizonte (`300, 600, 900, 1800, 2700 s`) para `SHORT_FIX` y `FADE_PREFIX_15M` (con spread real de entrada y salida en `pb` para spot/prop y `WR / EV_80 / EV_90` para binarias).
- Canasta `GBPUSD + EURUSD` `EOM` vs `NON_EOM` (verifica si el efecto de familia sobrevive junto y en `T-1 EOM`).
