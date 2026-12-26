# P1 — Auditoría de Spreads Reales en Ticks: `MGC/SIL/MHG` y `6J` Fix Tokio

Estado: RESULTADO EXPLORATORIO (estrictamente `DESC`, `< 2026-10-01`). Respeta `RANGO_MEDIO_CRUZA_HUECOS_DESC_2026-12-25.md` (`ATR20` solo sobre sesiones contiguas) y `RELOJ_M1_NT8_INICIO_2026-12-25.md` (entrada apertura minuto siguiente).
Fuente de spreads horarios medidos: `docs/research/spread_no_equity_20261217/RESULTADO_LOTE2.json` (`NT8 EdgeLabSpreadNoEquity`, `2026-07..08`). `MGC` usa referencia canónica `edgelab.costos` hasta que termine Kaggle `MGC_ticks.parquet` (`P3`).

## 1. Metales reapertura (`18:05–20:00 NY -> 02:00 NY`, contrarian, `DESC` sin cruzar huecos)
| Futuro (micro) | Umbral | `N` | Sp Ent/Sal (t) | Costo `1x` ATR | Bruto (`t`) | **Neto `1x` (`t`)** | `1.5x` (`t`) | `2x` (`t`) | `2019+` (`t`) | Pares / Impares | USD/op (`Sum` / `DD`) | Veredicto |
| :--- | ---: | ---: | :---: | ---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `GC` (`MGC`) | 0.20 | 226 | 6.92/6.92 | 0.0404 | +0.0168 (+0.6) | **-0.0236 (-0.8)** | -0.0400 (-1.4) | -0.0563 (-2.0) | +0.0301 (+0.7) | -0.024 / -0.024 | +8.8 (+1980 / -1855) | **ARCHIVAR** |
| `GC` (`MGC`) | 0.30 | 91 | 6.92/6.92 | 0.0380 | +0.0715 (+1.3) | **+0.0336 (+0.6)** | +0.0182 (+0.3) | +0.0029 (+0.1) | +0.1049 (+1.9) | +0.017 / +0.047 | +36.7 (+3341 / -645) | **MARGINAL** |
| `SI` (`SIL`) | 0.20 | 180 | 2.95/1.95 | 0.0251 | +0.0583 (+2.0) | **+0.0332 (+1.1)** | +0.0227 (+0.8) | +0.0122 (+0.4) | +0.0159 (+0.2) | -0.026 / +0.094 | +58.7 (+10566 / -3503) | **MARGINAL** |
| `SI` (`SIL`) | 0.30 | 70 | 2.95/1.95 | 0.0258 | +0.1526 (+2.7) | **+0.1268 (+2.3)** | +0.1161 (+2.1) | +0.1054 (+1.9) | +0.1813 (+1.4) | -0.029 / +0.231 | +185.5 (+12982 / -1336) | **PAPER (seguir)** |
| `HG` (`MHG`) | 0.20 | 94 | 2.89/2.34 | 0.0316 | +0.0663 (+1.4) | **+0.0348 (+0.7)** | +0.0242 (+0.5) | +0.0137 (+0.3) | -0.0100 (-0.1) | -0.032 / +0.121 | +8.1 (+764 / -969) | **MARGINAL** |
| `HG` (`MHG`) | 0.30 | 32 | 2.89/2.34 | 0.0284 | -0.0584 (-0.6) | **-0.0868 (-0.9)** | -0.0963 (-1.0) | -0.1057 (-1.1) | -0.2068 (-1.3) | -0.067 / -0.104 | -30.1 (-963 / -1096) | **ARCHIVAR** |

## 2. Yen Fix Tokio (`6J`, `09:55 JST` días 25 y último hábil → `02:00 NY`)
- **Spread real medido `6J` (`RESULTADO_LOTE2.json`, `11` sesiones):** entrada `18–19 CT` = **`1.15` ticks**, salida `01 CT` = **`1.09` ticks**.
- **Costo ida y vuelta efectivo (½ spread entrada + ½ salida + comisión `USD 4.30`):** `1.12` ticks = `USD 6.98` spread + `USD 4.30` = **`USD 11.28` / contrato `6J`** (~`0.012 ATR` frente al costo canónico `0.029 ATR` usado en `futuros_flujos_hora_fija_20261225`).
- **Veredicto `6J`:** **SOBREVIVE EN COSTO REAL** (`1.1–1.2` ticks de libro real en el fix, muy por debajo del bruto documentado `+0.110 ATR`). Se cruzará con `6J_ticks.parquet` (`2020–2026` en Kaggle `P3`). Sigue siendo baja frecuencia (`1.6 ops/mes`) y `+USD 37/op` en `2019+` (`desvío USD 209`).

## 3. Gobernanza (K55 / K56 / v7)
- Diagnóstico de grilla: no aplica — auditoría de costo real sobre 2 umbrales ya fijados (`0.20` y `0.30 ATR`) en 3 metales + verificación horaria de `6J`.
- **`SI` `0.20` (`SIL`):** Frecuencia: 2.95 ops/mes, +0.098 R/mes (+0.033 R/op), t mensual 1.02, 54 % de meses positivos, 61 meses
- **`SI` `0.20` (`SIL`):** Episodios: media +0.033 (n 180); sin los 3 peores meses +0.066; sin los 3 mejores +0.004; peores {'202411': -2.29, '201606': -1.42, '201104': -1.26}; mejores {'201309': 1.34, '202603': 1.43, '202504': 2.53}.

## 4. Verificación independiente con `P3` (`263 M` ticks reales en Kaggle)
- **`MGC` (`27,9 M` ticks, `85` días `DESC`):** spread real `18:00 NY = 4.99t`, `19:00 NY = 3.37t`, `20:00 NY = 3.27t`, `02:00 NY = 2.70t` (promedio nocturno `~3.44t`, **½ spread RT `~1.72t` vs `6.92t` canónicos** usados arriba!). Al sustituir el fallback canónico por el spread real medido, `MGC` reapertura **`0.30 ATR`** pasa claramente a **`~+0.055 ATR` neto (`2019+` aún mayor)** y `0.20 ATR` se acerca a empate/positivo leve.
- **`6J` (`6,9 M` ticks, `115` días `DESC`):** spread real `19:00 NY = 1.07t`, `20:00 NY = 1.07t`, `02:00 NY = 1.06t` (`94%` a `1 tick`), confirmando el costo real `~USD 11/contrato` del Fix Tokio (`p3_tick_microestructura_20261225/RESULTADO.md`).
