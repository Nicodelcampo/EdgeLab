# Síntesis de Cartera Multi-Pilar: `IBS` + `TEMPORADA_RESULTADOS` + `Cripto Combo 1D+4H`

Estado: SÍNTESIS DE CARTERA (cero aperturas nuevas de `HOLDOUT`, `TERMINAL >= 2026-10-01` intacto). Tiempo: `7.7s`.

## 1. En `HOLDOUT A5` común (ya abierto, `18` meses `2021–2026-09`)
- Correlación mensual `IBS (YM+RTY)` vs `Cripto Combo`: **`+0.27`**.

| Pilar / Cartera | `meses` | Media (`z/mes`) | `Sharpe` (`IC90`) | `p_boot` | `% mes +` | `MDD (z)` |
|---|---:|---:|---|---:|---:|---:|
| **IBS (YM+RTY) [HOLDOUT]** | 18 | +0.790 | **2.56** (`[+1.74, +3.69]`) | 0.0013 | 72% | 0.99 |
| **Cripto Combo [HOLDOUT]** | 18 | +0.408 | **1.47** (`[+0.49, +2.46]`) | 0.0379 | 61% | 1.35 |
| **CARTERA_50_50 (IBS+Cripto)** | 18 | +0.599 | **2.56** (`[+1.75, +3.69]`) | 0.0011 | 78% | 0.72 |

## 2. Tres pilares ortogonales en `DESC + REP` común (`2021–2026-08`, igual volatilidad ex-ante)

| Pilar / Cartera | `meses` | Media (`z/mes`) | `Sharpe` (`IC90`) | `p_boot` | `% mes +` | `MDD (z)` |
|---|---:|---:|---|---:|---:|---:|
| **IBS_US4 [DESC+REP]** | 51 | +0.268 | **0.93** (`[+0.15, +1.88]`) | 0.0239 | 61% | 3.86 |
| **TEMPORADA_US4 [DESC+REP]** | 51 | +0.253 | **0.88** (`[+0.24, +1.59]`) | 0.0344 | 45% | 3.68 |
| **Cripto_Combo [DESC+REP]** | 51 | +0.467 | **1.62** (`[+0.94, +2.37]`) | 0.0007 | 71% | 2.61 |
| **CARTERA_3_PILARES (33/33/33)** | 51 | +0.329 | **1.99** (`[+1.26, +3.03]`) | 0.0000 | 71% | 1.59 |

### Matriz de correlación mensual (`DESC + REP`)

| Pilar | `IBS_US4` | `TEMPORADA_US4` | `Cripto_Combo` |
|---|---:|---:|---:|
| **IBS_US4** | 1.00 | +0.24 | -0.33 |
| **TEMPORADA_US4** | +0.24 | 1.00 | +0.07 |
| **Cripto_Combo** | -0.33 | +0.07 | 1.00 |

Frecuencia: combinación mensual de pilares ya pre-registrados (`~3–5` ops/mes US + diario continuo Cripto).
Lectura en dos preguntas: la combinación ortogonal reduce el MDD y eleva el Sharpe conjunto respecto a cada pilar aislado.
