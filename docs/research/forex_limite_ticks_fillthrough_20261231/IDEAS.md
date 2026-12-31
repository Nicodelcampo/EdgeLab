# Pre-registro — Punto 4: Órdenes límite pasivas (`fill-through`) en ticks reales FX y oro (`DESC` A5)

Fecha: `2026-12-31`
Rama: `gemini/ticks-forex-y-binarias-20261230`
Estado: `PRE-REGISTRADO` (antes de correr en Colab).
Ámbito estricto: **SÓLO `DESC` A5 (`2018-01-01 .. 2026-09-30`, `time_utc_ns < 2026-09-30T22:00:00Z`)**. **CERO `REP`, CERO `HOLDOUT`.**

## 1. Motivación
- En EdgeLab ya vimos que las reversiones cortas en FX (`F-MONEDA-FUERTE-CONTRA-DEBIL-NO`, `ASIA_SWEEP_LDN`) tienen bruto positivo pero mueren al **pagar el spread entrando a mercado**.
- Los ticks reales `2018–2026-09` permiten responder la única pregunta honesta: **¿entrar con orden límite pasiva (exigiendo *fill-through* estricto) rescata ventaja neta, o la selección adversa se come el ahorro del spread?**

## 2. Datos (`8,75` años `DESC`, 1 símbolo en RAM por vez)
- `EURUSD`, `GBPUSD`, `XAUUSD`: `nicolasbuttaro/edgelab-forex-s1-20261230` v3 + ticks `2022/2023–2026-09`.
- `USDJPY`: `nicolasbuttaro/edgelab-dukascopy-usdjpy-2016-2022` (`2018..2022`) + `edgelab-dukascopy-6j-usdjpy` (`2023–2026-09`).

## 3. Regla honesta de llenado pasivo (`FILL-THROUGH`, cero fantasía)
- **BUY LIMIT en `P_lim`:** se llena únicamente en el primer segundo `s ∈ [t0 + lat, t0 + ttl]` donde **`ask[s] < P_lim`** (atraviesa la punta contraria; nunca por toque `==` ni por `bid`).
- **SELL LIMIT en `P_lim`:** se llena únicamente en el primer segundo `s ∈ [t0 + lat, t0 + ttl]` donde **`bid[s] > P_lim`**.
- **Salida:** orden a mercado en `t_fill + h` (pagando media punta de salida: `bid` para largo, `ask` para corto) + comisión ECN prop **`0,6 pb` RT** (`2× = 1,2 pb` RT).
- **Contabilidad obligatoria de selección adversa (en cada celda):**
  - `MKT_ALL`: entrar a mercado (`t0 + lat`) en todas las señales (`100 %` fill).
  - `LIM_FILLED`: únicamente las llenadas por límite (`fill_rate %`, `net_bps`, `net2x_bps`, `t_net`).
  - `MKT_ON_UNFILLED`: qué habría rendido entrar a mercado en las señales que el límite **NO** llenó (mide directamente si el límite sólo atrapa perdedoras y pierde las mejores reversiones).

## 4. Gatillos intradía congelados (`07:00–16:00 UTC`, `lat = 5 s`)
1. **`EXTREME_M15_FADE`:** barra M15 con `|ret_15m| >= 2,0 × sd_rolling_20d_m15`. Límite en contra a `close ± k × bar_range` (`k ∈ {0,0; 0,25; 0,50}`), `ttl = 300 s`, `h ∈ {300, 900, 1800} s`.
2. **`EXTREME_H1_FADE`:** barra H1 con `|ret_60m| >= 2,0 × sd_rolling_20d_h1`. Límite en contra a `close ± k × bar_range` (`k ∈ {0,0; 0,25}`), `ttl = 600 s`, `h ∈ {900, 1800, 3600} s`.
3. **`ASIA_SWEEP_LDN_LIM`:** gatillo causal `SWEEP_BOTH_FADE` y `SWEEP_LO_FADE` de `binarias_solape_y_fixes_20261231` (velas M5 `07:00–09:30 UTC` barriendo rango Asia `00:00–06:59 UTC`), límite en contra a `bar_close ± k × bar_range` (`k ∈ {0,0; 0,25}`), `ttl = 300 s`, `h ∈ {900, 1800} s`.

## 5. Vara de supervivencia (`PISTA_VIVA` en `DESC`)
1. `n_filled >= 60` y `fill_rate >= 20 %`.
2. `net_bps > 0` y **`net_2x_bps > 0`** (neto de salida real `bid/ask` + comisión ECN).
3. `t_net >= 2,2`.
4. `ea > 0` (`2018–2022`) y `la > 0` (`2023–2026`); `ev > 0` y `od > 0`.
5. **`LIM_FILLED` supera estrictamente a `MKT_ALL` en `net_bps`**.
