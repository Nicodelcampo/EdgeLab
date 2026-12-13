# Dimensionamiento Monte Carlo y Plan Operativo — Cartera 4 Pilares

Estado: SÍNTESIS OPERATIVA (`5.000` simulaciones block-bootstrap, bloque `3m`, horizonte `12m`). Calibrado en `DESC+REP` (`51m`, `TERMINAL` sellado). Tiempo: `10.2s`.

## 1. Barrido de volatilidad mensual objetivo (Base `DESC+REP` vs Estrés `-50% edge`)

| Escenario | Vol mes (`anual`) | Ret 12m `P10 / P50 / P90` | `P(12m > 0)` | `MDD P50 / P90` | `P(MDD > 15%)` | Prop `$50k` (`Pass / Ruin`) |
|---|---:|---|---:|---|---:|---|
| **Base** | 1.0% (3.5%) | +2.7% / **+6.3%** / +9.9% | 98% | 1.5% / 2.8% | 0.0% | 61% / 0.2% |
| Estrés -50% | 1.0% (3.5%) | -0.7% / **+3.1%** / +6.7% | 86% | 2.1% / 3.7% | 0.0% | 20% / 2.3% |
| **Base** | 1.5% (5.2%) | +4.1% / **+9.6%** / +14.9% | 98% | 2.6% / 4.3% | 0.0% | 86% / 2.5% |
| Estrés -50% | 1.5% (5.2%) | -0.8% / **+4.7%** / +10.0% | 87% | 3.2% / 5.5% | 0.0% | 49% / 16.2% |
| **Base** | 2.0% (6.9%) | +5.4% / **+12.7%** / +19.9% | 98% | 3.7% / 5.7% | 0.0% | 88% / 8.2% |
| Estrés -50% | 2.0% (6.9%) | -0.9% / **+6.5%** / +13.6% | 88% | 4.2% / 7.3% | 0.1% | 64% / 20.4% |
| **Base** | 2.5% (8.7%) | +6.5% / **+15.9%** / +24.7% | 98% | 4.4% / 7.1% | 0.1% | 89% / 9.6% |
| Estrés -50% | 2.5% (8.7%) | -1.2% / **+8.0%** / +17.0% | 87% | 5.3% / 9.2% | 0.8% | 64% / 32.5% |
| **Base** | 3.0% (10.4%) | +8.0% / **+19.0%** / +29.7% | 98% | 5.0% / 8.5% | 0.3% | 84% / 15.8% |
| Estrés -50% | 3.0% (10.4%) | -1.6% / **+9.6%** / +20.1% | 87% | 6.3% / 11.0% | 2.6% | 68% / 29.9% |

## 2. Riesgo concreto en USD por `1 R` (1 ATR20 diario)

| Pilar | `SD mensual DESC+REP` | Cuenta Broker `$10.000` (`vol 2,0%/m`) | Prop Firm `$50.000` (`vol 1,5%/m`) |
|---|---:|---:|---:|
| **IBS_US (`YM`, `RTY`)** | `1.120 R/m` | **$36 / R** por activo | **$134 / R** por activo |
| **TEMPORADA_US (`4` idx)** | `1.756 R/m` | **$11 / R** por activo | **$43 / R** por activo |
| **TEMPORADA_INTL4 (`4` M1)** | `1.658 R/m` | **$12 / R** por activo | **$45 / R** por activo |
| **CRIPTO_COMBO (`1D+4H`)** | `$817/m` | factor **`0.10x`** sobre cap `$10k` | factor **`0.37x`** sobre cap `$10k` |

## 3. Protocolo e-proceso para seguimiento en vivo (`PLAN_FORWARD_CARTERA.json`)
- Referencia conservadora (50% edge `DESC+REP` a vol 2,0%/m): `mu_ref = +0.53%/mes`, `sd_ref = 2.00%/mes`, `lambda_half_kelly = 6.59`.
- Horizonte esperado a `E >= 20` (confirmación secuencial): **`115.1 meses`**; freno automático si `E <= 0,25`.

Frecuencia: combinación continua de ~15–20 ops/mes en acciones/índices + diario en cripto (~30+ eventos/mes totales).
Lectura en dos preguntas: calibrado enteramente en `DESC+REP`; bajo estrés `-50% edge` con vol `2,0%/mes` mantiene retorno mediano positivo y `MDD P90` controlado para cuenta broker y prop.
