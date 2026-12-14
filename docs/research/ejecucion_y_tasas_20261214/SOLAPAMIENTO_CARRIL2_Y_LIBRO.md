# §1.1 — Solapamiento `Carril2_Sell16` vs Núcleo 3P y Actualización del Libro de Evidencia (`2026-12-14`)

Estado: ANÁLISIS DESCRIPTIVO (`< 2026-10-01`, `TERMINAL` 100% sellado; 0 pruebas nuevas; `15.9s`).

## 1. Solapamiento y Correlaciones Medidas (`DESC+REP+HOLDOUT`)
| Par de Series | Corr Mensual | Corr Diaria | Corr Cola 20% | Solapamiento / Nota |
|---|---:|---:|---:|---|
| `CARRIL2` vs `IBS_US2 (YM+RTY)` | **+0.124** | +0.253 | +0.068 | En `25.1%` de los días con evento de Carril 2 hay posición IBS YM/RTY abierta |
| `CARRIL2` vs `TEMPORADA_INTL4` | **+0.080** | +0.120 | -0.098 | Ortogonalidad estructural (balances internacionales vs reversión US) |
| `IBS_US2` vs `TEMPORADA_INTL4` | **-0.010** | — | -0.099 | Base del bloque macro 2P |
| `CRIPTO_COMBO` vs `TEMPORADA_INTL4` (`51m DR`) | **+0.081** | — | — | Market-neutral cripto |
| `CRIPTO_COMBO` vs `IBS_US2` (`51m DR`) | **-0.128** | — | — | Descorrelación negativa en crisis |
| `CRIPTO_COMBO` vs `CARRIL2` (`51m DR`) | **+0.002** | — | — | — |

## 2. Comparativa en `HOLDOUT A5` con pesos ex-ante `1/SD` (`DESC+REP`)
| Cartera `HOLDOUT A5` | Meses | **`Sharpe` (`IC90`)** | `MDD (z)` | `% meses > 0` | `N_eff` |
|---|---:|---|---:|---:|---:|
| **Nucleo 3P (IBS_US2 + TEMP_INTL4 + CRIPTO) [HO 16m]** | 18 | **2.23** (`[+1.25, +3.55]`) | 0.60 | 78% | 2.89 |
| **Carril2 + TEMP_INTL4 + CRIPTO [HO 16m]** | 18 | **2.42** (`[+1.34, +3.79]`) | 0.67 | 72% | 2.67 |
| **Hibrida (0.5 C2 + 0.5 IBS) + TEMP_INTL4 + CRIPTO [HO 16m]** | 18 | **2.39** (`[+1.24, +3.97]`) | 0.48 | 61% | 3.46 |
| **Base 2P Macro (IBS_US2 + TEMP_INTL4) [HO 28m]** | 33 | **1.74** (`[+0.96, +2.64]`) | 1.12 | 67% | 1.99 |
| **Carril2 + TEMP_INTL4 [HO 28m]** | 33 | **1.79** (`[+0.87, +2.95]`) | 1.78 | 67% | 1.99 |

## 3. Cambios asentados en `LIBRO_EVIDENCIA.json` y `EDGES_PROBABLES.md`
- Añadidas **`TEMPORADA_INTL4`** (pre-muestra 1990–2005 + `HOLDOUT A5` `33m` `Sh=1,75`) e **`IBS_US2`** (`HOLDOUT A5` `63m` `Sh=1,10`) a las vías `A_SWING_PERSONAL`, `A0` y `E_TODO_CAPITAL_PROPIO`.
- Corregido `IBS_NQ` desde `C_PROP_INTRADIA` hacia `A_SWING_PERSONAL` (overnight incompatible con props intradía).
- Actualizada heterogeneidad de `PRIMAS_CANASTA` (`h=0.35`) tras la sensibilidad de cola `2020/2025/2026`.
- Actualizada la ejecución de `CRIPTO_COMBO` a `Lighter Post-Only (0 bps maker) / Binance USDT-M Post-Only`.
