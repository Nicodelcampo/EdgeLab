# §1.4 — Frente Defensivo / No-Equity (`TOM_DURACION_4` y `PRE_FOMC_NO_EQUITY_6`, `DESC + REP`)

Estado: RESULTADO EF2/EF3 (`DESC` y `REP` únicamente; `HOLDOUT` y `TERMINAL >= 2026-10-01` 100% sellados). Pre-registro: `PREREGISTRO.md`. Tiempo: `50.9s`.

> **AFECTADO por K73 (2026-12-21)**: las columnas FOMC de us_market_events_calendar_2006_2026.parquet traen reuniones no programadas (5 en is_fomc_day, 18 en is_fomc_statement_day), falta 2012-08-01 en is_fomc_day y 8 anuncios de 2011–2012 salieron a las 12:30, antes de la salida de 13:55; se conocía desde el 2026-11-28 y sólo se había corregido en tools/pre_fomc_limpio_20261127.py. Las cifras de abajo no sostienen evidencia ni ejecución mientras la carpeta figure en `config/errores_afectados.json`. Resuelto: 2026-12-21: fuente única edgelab/calendario_fomc.py; sdk.datos.cargar_calendario_eventos corrige las columnas; tests/test_calendario_fomc.py impide leer la columna cruda. (Aviso generado por `python tools/grafo_integridad.py avisos --write`.)

Base Núcleo 3P en `51m DESC+REP` comunes: `Sharpe = 2.15`, `N_eff = 2.71`.

## 1. Resultados por Canasta (`2` pruebas BH `q = 0,10`)
| Canasta | `ops` DR (`ops/m`) | `DESC R` (`Sh`) | `REP R` (`Sh`) | **DR Neto `R`** | Adv `R` | **`DR Sh` (`IC90`)** | `p_boot` (`q_BH`) | Placebo | **Δ Sh / Δ N_eff / Cola 20% IBS** |
|---|---:|---|---|---:|---:|---|---:|---|---|
| **TOM_DURACION_4** | 250 (1.3) | +0.086 (0.14) | +0.819 (0.61) | **+0.109** | +0.042 | **0.16** (`[-0.23, +0.54]`) | 0.2600 (`0.260`) | pm=-0.068 (p=0.01) | **+0.095** / +0.96 / `-0.30` |
| **PRE_FOMC_NO_EQUITY_6** **BH** | 667 (3.6) | +0.096 (0.73) | +0.039 (0.29) | **+0.086** | +0.072 | **0.64** (`[+0.27, +0.99]`) | 0.0062 (`0.012`) | pm=-0.035 (p=0.00) | **-0.033** / +0.91 / `-0.09` |

## 2. Desglose por Activo (`DESC + REP`)
| Canasta | Activo | `n` | Neto `R/op` | Adv `R/op` | `Sharpe` |
|---|---|---:|---:|---:|---:|
| TOM_DURACION_4 | **IEF** | 80 | +0.099 | -0.006 | 0.14 |
| TOM_DURACION_4 | **TLT** | 80 | +0.120 | +0.072 | 0.18 |
| TOM_DURACION_4 | **ZB** | 41 | +0.117 | +0.067 | 0.15 |
| TOM_DURACION_4 | **ZN** | 49 | +0.101 | +0.049 | 0.12 |
| PRE_FOMC_NO_EQUITY_6 | **6B** | 125 | +0.113 | +0.095 | 0.63 |
| PRE_FOMC_NO_EQUITY_6 | **6E** | 131 | +0.123 | +0.111 | 0.74 |
| PRE_FOMC_NO_EQUITY_6 | **CL** | 105 | +0.078 | +0.068 | 0.36 |
| PRE_FOMC_NO_EQUITY_6 | **GC** | 106 | +0.047 | +0.038 | 0.22 |
| PRE_FOMC_NO_EQUITY_6 | **HG** | 88 | +0.089 | +0.073 | 0.41 |
| PRE_FOMC_NO_EQUITY_6 | **SI** | 112 | +0.053 | +0.033 | 0.26 |

Lectura en dos preguntas: `TOM_DURACION_4`: neto +0.109 R (p=0.2600, q=0.260), placebo p=0.01 -> PISTA_VIVA_NO_CONCLUYENTE; `PRE_FOMC_NO_EQUITY_6`: neto +0.086 R (p=0.0062, q=0.012), placebo p=0.00 -> GANA_BH.
Frecuencia: 917 ops combinadas (1.3 + 3.6 ops/mes) en 190 meses DESC+REP.
Episodios: Episodios: media +0.109 (n 250); sin los 3 peores meses +0.251; sin los 3 mejores -0.026; peores {'201706': -11.72, '201504': -10.55, '201106': -10.13}; mejores {'201107': 10.05, '202507': 10.95, '202401': 12.51}. (TOM_DURACION_4); Episodios: media +0.086 (n 667); sin los 3 peores meses +0.107; sin los 3 mejores +0.060; peores {'201103': -4.88, '201705': -4.3, '201008': -3.13}; mejores {'201301': 4.21, '202411': 5.91, '202003': 8.89}. (PRE_FOMC_NO_EQUITY_6).
