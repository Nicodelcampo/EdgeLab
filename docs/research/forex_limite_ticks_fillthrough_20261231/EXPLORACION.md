# Exploración — Punto 4: Órdenes límite pasivas (`fill-through`) en ticks reales FX y oro (`DESC` A5)

Fecha: `2026-12-31`
Rama: `gemini/ticks-forex-y-binarias-20261230`
Pre-registro: [IDEAS.md](IDEAS.md)
Resultados crudos: [RESULTADOS.json](RESULTADOS.json) (`92,255 B`, `339.3 s` en Colab)
Ámbito estricto: **SÓLO `DESC` A5 (`2018-01-02 .. 2026-07-31`, `< 2026-09-30T22:00:00Z`)**. **CERO `REP`, CERO `HOLDOUT`.**
Alertas de fuga (`python -m edgelab cerrar-desc forex_limite_ticks_fillthrough_20261231`): **`0`**.

## 1. Cobertura y regla de llenado
- Símbolos y días `DESC`: `EURUSD` (`1,302`), `GBPUSD` (`1,302`), `XAUUSD` (`1,296`), `USDJPY` (`1,302`).
- Regla estricta **`fill-through`** (cero fantasía por toque):
  - `BUY LIMIT`: primer segundo `s ∈ [t0 + 5s, t0 + ttl]` con `ask[s] < P_lim`.
  - `SELL LIMIT`: primer segundo `s ∈ [t0 + 5s, t0 + ttl]` con `bid[s] > P_lim`.
  - Salida a mercado en `t_fill + h` pagando punta contraria real (`bid`/`ask`) + comisión ECN prop **`0.6 pb` RT** (`2× = 1.2 pb` RT).
- Total evaluado: **`92` celdas** (`EXTREME_M15_FADE`, `EXTREME_H1_FADE`, `ASIA_SWEEP_BOTH_LIM`, `ASIA_SWEEP_LO_LIM`).

## 2. Resultado global: la selección adversa domina el ahorro del spread
- **Sobrevivientes que pasan la vara pre-registrada:** **`0 / 92`**.
- **Celdas positivas que pasan BH-FDR (`q <= 0.10`):** **`0 / 92`**.
- **Selección adversa sistemática (`MKT_ON_UNFILLED > LIM_FILLED`):** **`85 / 92` celdas (`92.4 %`)**.
- **Medianas sobre las `92` celdas:**
  - `LIM_FILLED net_bps`: **`-1.12 pb`**
  - `MKT_ALL net_bps`: **`-0.935 pb`**
  - `MKT_ON_UNFILLED net_bps`: **`+1.635 pb`**
  - `delta(LIM - MKT)`: **`-0.335 pb`** (`LIM > MKT` sólo en `32 / 92` celdas)
- Celdas con `LIM_FILLED net_bps > 0`: `6 / 92`; con **`net_2x_bps > 0`**: `4 / 92` (todas con `fill_rate` entre `5.1 %` y `17.9 %`, por debajo del piso pre-registrado de `20 %`, y `t <= +1.01`).

## 3. Ejemplos representativos
| Símbolo | Gatillo | `k` | `h (s)` | Fill % (`n_fill/n_sig`) | `LIM_FILLED` | `2×` | `t_LIM` | `MKT_ALL` | `MKT_ON_UNFILLED` (`t`) | `LIM − MKT` |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `XAUUSD` | `EXTREME_M15_FADE` | `0.50` | `1800` | `7.7 %` (`185/2399`) | `+2.56 pb` | `+1.96 pb` | `+1.01` | `-2.08 pb` | `-0.68 pb` (`-1.10`) | `+4.64 pb` |
| `GBPUSD` | `EXTREME_M15_FADE` | `0.50` | `1800` | `5.1 %` (`113/2212`) | `+1.61 pb` | `+1.01 pb` | `+0.91` | `-0.42 pb` | `+0.09 pb` (`+0.30`) | `+2.03 pb` |
| `XAUUSD` | `EXTREME_H1_FADE` | `0.25` | `3600` | `17.9 %` (`117/653`) | `+2.74 pb` | `+2.14 pb` | `+0.74` | `-4.51 pb` | `-1.48 pb` (`-0.82`) | `+7.25 pb` |
| `EURUSD` | `EXTREME_M15_FADE` | `0.00` | `300` | `87.5 %` (`1884/2152`) | `-1.15 pb` | `-1.75 pb` | `-8.60` | `-0.65 pb` | **`+3.38 pb` (`WR 86.94 %`, `+14.36`)** | `-0.50 pb` |
| `EURUSD` | `ASIA_SWEEP_LO_LIM` | `0.25` | `1800` | `56.8 %` (`281/495`) | `-0.29 pb` | `-0.89 pb` | `-0.61` | `+0.17 pb` | **`+2.46 pb` (`+4.42`)** | `-0.46 pb` |
| `USDJPY` | `ASIA_SWEEP_BOTH_LIM` | `0.25` | `1800` | `50.8 %` (`376/740`) | `-0.75 pb` | `-1.35 pb` | `-1.89` | `-0.33 pb` | **`+1.64 pb` (`+4.27`)** | `-0.42 pb` |
| `EURUSD` | `ASIA_SWEEP_BOTH_LIM` | `0.00` | `1800` | `86.5 %` (`852/985`) | `-0.66 pb` | `-1.26 pb` | `-2.27` | `-0.30 pb` | **`+2.75 pb` (`+4.12`)** | `-0.36 pb` |

## 4. Auditoría BH-FDR (`cerrar-desc`)
- Top 1 por `t_net`: `XAUUSD · EXTREME_M15_FADE · h=1800s · k=0.5` (`+2.56 pb`, `t=+1.006`, `q_BH=0.4526`, `n=185`, `fill=7.7 %`).
- Top 2: `GBPUSD · EXTREME_M15_FADE · h=1800s · k=0.5` (`+1.61 pb`, `t=+0.914`, `q_BH=0.4952`, `n=113`, `fill=5.1 %`).
- Top 3: `XAUUSD · EXTREME_H1_FADE · h=3600s · k=0.25` (`+2.74 pb`, `t=+0.740`, `q_BH=0.5951`, `n=117`, `fill=17.9 %`).

## 5. Veredicto y factor
- **`NO_REPETIR` (`F-FX-LIMITE-PASIVO-SELECCION-ADVERSA-NO`):** las órdenes límite pasivas en reversiones intradía cortas de FX/oro **no rescatan ventaja neta** porque el llenado *fill-through* selecciona los eventos que siguen en contra y deja escapar las mejores reversiones.
- **No abrir `REP` ni `HOLDOUT`.**
- El ahorro aparente del spread sólo aparece al simular llenado por toque optimista; bajo `fill-through` estricto con contabilidad de no-llenadas, la mediana empeora `-0.335 pb` frente a entrar a mercado.
