# P2 — Auditoría Intrahora HyroTrader (`10%/12%/15%` vol) y Frontera *Maker* (`0–5 bps`)

Estado: RESULTADO EXPLORATORIO (estrictamente `DESC`, `< 2026-09-30 22:00 UTC`). Datos: `8` perpetuos mayores Binance `1h` OHLCV (`BTC, ETH, SOL, BNB, XRP, DOGE, AVAX, LINK`).

## 1. Estrés intrahora HyroTrader 1-step (límite diario `-4,0%`, drawdown total `-8,0%`)
Peor excursión **simultánea adversa `High`/`Low`** dentro de cada hora sobre proxy dollar-neutral `50% 1D + 50% 4H` (`DESC`, sin filtrar días extremos):
| Vol objetivo | Apalancamiento | `Sh` bruto | `MaxDD` cierre | Peor día cierre | **Peor excursión intrahora** | Días `<= -3,5%` intrahora | Días `<= -4,0%` intrahora | Días `<= -4,0%` cierre |
| ---: | ---: | ---: | ---: | ---: | :---: | ---: | ---: | ---: |
| **10%** | 0.39x | +0.75 | -12.16% | -4.71% | **-5.75%** | 4 | **3** | 1 |
| **12%** | 0.47x | +0.75 | -14.59% | -5.66% | **-6.90%** | 6 | **6** | 1 |
| **15%** | 0.58x | +0.75 | -18.24% | -7.07% | **-8.63%** | 12 | **9** | 2 |

## 2. Frontera *Maker Post-Only* (`0/2/5 bps`/lado) vs *Taker* (`20 bps` RT) en reversión `4H` transversal
- **Baseline bruto:** `Sh = +0.38`, bruto por unidad de turnover = **`0.44 bps`** (turnover `1.32x`/barra `4H`).
- **Baseline *Taker* `20 bps` RT:** `Sh = -8.32` (inviable).

| Maker bps/lado | Fill rate | Sel. adversa bps | Costo efectivo RT (bps) | Retorno anual neto | **`Sh` neto** |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 60% | 0 | 8.0 | -103.2% | **-3.10** |
| 0 | 60% | 2 | 10.4 | -138.0% | **-4.14** |
| 0 | 60% | 5 | 14.0 | -190.1% | **-5.71** |
| 0 | 80% | 0 | 4.0 | -45.3% | **-1.36** |
| 0 | 80% | 2 | 7.2 | -91.6% | **-2.75** |
| 0 | 80% | 5 | 12.0 | -161.1% | **-4.84** |
| 0 | 100% | 0 | 0.0 | +12.6% | **+0.38** |
| 0 | 100% | 2 | 4.0 | -45.3% | **-1.36** |
| 0 | 100% | 5 | 10.0 | -132.2% | **-3.97** |
| 2 | 60% | 0 | 10.4 | -138.0% | **-4.14** |
| 2 | 60% | 2 | 12.8 | -172.7% | **-5.19** |
| 2 | 60% | 5 | 16.4 | -224.9% | **-6.75** |
| 2 | 80% | 0 | 7.2 | -91.6% | **-2.75** |
| 2 | 80% | 2 | 10.4 | -138.0% | **-4.14** |
| 2 | 80% | 5 | 15.2 | -207.5% | **-6.23** |
| 2 | 100% | 0 | 4.0 | -45.3% | **-1.36** |
| 2 | 100% | 2 | 8.0 | -103.2% | **-3.10** |
| 2 | 100% | 5 | 14.0 | -190.1% | **-5.71** |
| 5 | 60% | 0 | 14.0 | -190.1% | **-5.71** |
| 5 | 60% | 2 | 16.4 | -224.9% | **-6.75** |
| 5 | 60% | 5 | 20.0 | -277.0% | **-8.32** |
| 5 | 80% | 0 | 12.0 | -161.1% | **-4.84** |
| 5 | 80% | 2 | 15.2 | -207.5% | **-6.23** |
| 5 | 80% | 5 | 20.0 | -277.0% | **-8.32** |
| 5 | 100% | 0 | 10.0 | -132.2% | **-3.97** |
| 5 | 100% | 2 | 14.0 | -190.1% | **-5.71** |
| 5 | 100% | 5 | 20.0 | -277.0% | **-8.32** |

## 3. Gobernanza (K55 / K56 / v7)
- Diagnóstico de grilla: no aplica — matriz fija de estrés de riesgo (`3` niveles de vol) y sensibilidad de costo (`maker`, `fill_rate`, selección adversa).
- **Proxy `12%` vol (`1D`):** Frecuencia: 30.42 ops/mes, +0.007 R/mes (+0.000 R/op), t mensual 1.99, 55 % de meses positivos, 73 meses
- **Proxy `12%` vol (`1D`):** Episodios: media +0.000 (n 2221); sin los 3 peores meses +0.000; sin los 3 mejores +0.000; peores {'202010': -0.05, '202407': -0.03, '202103': -0.03}; mejores {'202101': 0.1, '202108': 0.1, '202102': 0.11}.

## 4. Lectura honesta
- El estrés `High`/`Low` simultáneo es **cota superior conservadora** (asume que el mínimo de las patas *long* y el máximo de las *short* ocurren en el mismo segundo). Sirve para confirmar qué nivel de volatilidad deja margen cómodo frente al `-4%` diario de HyroTrader.
- La tabla *maker* muestra exactamente cuántos bps de ahorro neto (y qué *fill rate*) requiere la reversión `4H` antes de pagar *paper trading* L1/L2 en Lighter/Binance.
