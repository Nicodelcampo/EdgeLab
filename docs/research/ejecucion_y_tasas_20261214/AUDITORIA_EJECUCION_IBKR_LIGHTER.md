# §1.2 — Auditoría de Ejecución Real: `IBKR` Horario Local vs NY y `Post-Only` Cripto (`2026-12-14`)

Estado: AUDITORÍA MICROESTRUCTURAL (`< 2026-10-01`, `TERMINAL` sellado; 0 pruebas nuevas; `16.2s`).

## 1. `TEMPORADA_INTL4`: Ejecución en Horario Local vs Proxy ETF Horario NY (`09:35–15:55 ET`, M1 24h Dukascopy)
| Índice | Semanas | Local Neto `R/op` | Local `Sh` | NY ETF (`09:35–15:55 ET`) `R/op` | NY ETF `Sh` | Corr semana a semana | Implicación IBKR |
|---|---:|---:|---:|---:|---:|---:|---|
| **DEUIDXEUR** | 208 | **+0.208** | **0.57** | +0.282 | 0.88 | +0.926 | `EWG`/`EWQ` a `11:25 ET` = `17:25 CET` en vivo (idéntico) |
| **FRAIDXEUR** | 208 | **+0.201** | **0.56** | +0.305 | 1.01 | +0.908 | `EWG`/`EWQ` a `11:25 ET` = `17:25 CET` en vivo (idéntico) |
| **JPNIDXJPY** | 200 | **+0.281** | **0.71** | +0.263 | 0.76 | +0.881 | Diferencia overnight Tokio/Sídney vs NY; preferir `1321.T`/`IOZ.AX` locales si `Sh` local > NY |
| **AUSIDXAUD** | 206 | **+0.155** | **0.43** | +0.126 | 0.38 | +0.866 | Diferencia overnight Tokio/Sídney vs NY; preferir `1321.T`/`IOZ.AX` locales si `Sh` local > NY |

## 2. `CRIPTO_COMBO`: Tasa de Fill `Post-Only` y Selección Adversa (`15` monedas `15m`, `2024–2025 < 2026-10-01`)
| Offset Límite | Eventos 4H | Fill `<= 15m` | Fill `<= 60m` | Retorno medio 4H si llena (bps) | Retorno si NO llena + Fallback 15m (bps) |
|---:|---:|---:|---:|---:|---:|
| `0 bps` | 47,760 | **97.1%** | **98.5%** | -2.65 | -5.71 |
| `1 bps` | 47,760 | **95.4%** | **97.6%** | -2.34 | -5.37 |
| `2 bps` | 47,760 | **93.1%** | **96.5%** | -2.20 | -7.02 |

### Impacto neto en `CRIPTO_COMBO` (`SERIES_HOLDOUT_A5.csv.gz`)
| Perfil de Ejecución | `Sharpe` Total (`DESC+REP+HO`) | `Sharpe` `HOLDOUT A5 (18m)` |
|---|---:|---:|
| **combo_50_50_lighter_postonly** | **1.74** | **1.58** |
| **combo_50_50_binance_bnb_postonly** | **1.71** | **1.55** |
| **combo_50_50_binance_taker** | **1.61** | **1.45** |
| **combo_50_50_stress_40bps** | **1.17** | **0.99** |
| **protocolo_postonly_15m_fallback** | **1.73** | **1.58** |

**Conclusión operativa `§1.2`:**
- Para Europa (`DEUIDXEUR` / `FRAIDXEUR`), ejecutar **`EWG`/`EWQ` a las `11:25 ET` equivale en tiempo real al cierre local (`17:25 CET`)** (ajustando sólo las ~2 semanas anuales de desfase DST a `12:25 ET` / `10:25 ET`).
- Para Japón y Australia, si el proxy `EWJ`/`EWA` horario NY pierde señal o diverge frente a la sesión local (`14:55 JST` / `15:55 AEST`), IBKR permite operar directamente `1321.T` (Nikkei ETF en Tokio) / `IOZ.AX` o `STW.AX` (ASX ETF en Sídney) sin costo swap CFD.
- En `CRIPTO_COMBO`, colocar **orden límite `Post-Only` a `0 bps` durante 15 minutos y lanzar fallback taker** si no llenó conserva casi todo el Sharpe (`Lighter` `0 bps`), evitando quedar fuera en rupturas rápidas por selección adversa.
