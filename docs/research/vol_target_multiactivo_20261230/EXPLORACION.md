# Volatility Targeting multiactivo (Carver / Moreira–Muir) — `DESC` `2016–2026-09`

Estado: EXPLORACION (sólo `DESC` A5 `< 2026-10-01`; cero `REP`, cero `HOLDOUT`).
Frecuencia: cartera diaria de `18` mercados (`turnover` `4,4–17,7×`/año); overlay sobre estrategias swing (`swing_prop` / capital propio).
Lectura en dos preguntas:
- **Pregunta 1 (¿sirve `VOL_TARGET` como fábrica de tendencia multiactivo `EMA 16/64` o `32/128`?):** **NO.** En la canasta de `18` mercados Dukascopy (`2016–2026-09`), **todas** las `18` variantes de tendencia diaria (`FIXED`, `VT20`, `VT60`, `VT20_DB20`, `SIGN`, `TANH`, `c1x`, `c2x`) pierden neto (`-0,63 %` a `-1,50 %/año`, Sharpe `-0,116` a `-0,249`). Sólo `equity` gana (`+4,20 %/año`, Sharpe `+0,535`, DD `-11,19 %`); `bonds (-3,54 %)`, `fx (-2,52 %)` y `metals (-2,25 %)` restan.
- **Pregunta 2 (¿sirve `VOL_TARGET_20D` como capa de riesgo sobre señales positivas de índices y `S3`?):** **SÍ, claramente.** En **`USATECH` (`Buy&Hold`)** sube Sharpe `+0,655 → +0,819 (+0,164)` y recorta MaxDD `-27,8 % → -21,7 % (-22 %)`. En **`USA500` (`Buy&Hold`)** sube retorno `+6,33 % → +7,95 %`, Sharpe `+0,352 → +0,447` y recorta DD `-29,4 % → -23,1 %` (`2020: -8,5 % → +0,2 %`). En **`SCHERMAN_S3` (`USA500` y `USATECH`)** sube Sharpe **`+0,168 a +0,203`** y recorta DD **`-20 % a -28 %`**. **Excepción honesta:** en `IBS < 0,20` sobre índices (y `XAUUSD` pasivo), escalar a la baja en volatilidad alta **no** ayuda porque los rebotes de `IBS` ocurren justamente con volatilidad alta.

Variantes miradas: `18` configuraciones de cartera (`Exp 1`) + `5` desgloses por clase + `24` pares `FIXED` vs `VT20` (`Exp 2`). Colab CPU `--high-mem`: `67,6 s`, `0` sesiones activas.

---

## 1. Experimento 1 — Tendencia diaria `18` mercados Dukascopy (`DESC`)

| Configuración | Ret/año | Vol/año | Sharpe | MaxDD | Turnover | `early / late` | `pares / impares` |
|---|---:|---:|---:|---:|---:|---|---|
| `EMA16_64_SIGN_FIXED_c1x` | `-1,32 %` | `8,70 %` | `-0,151` | `-16,60 %` | `9,44×` | `-0,20 / -0,09` | `+0,11 / -0,32` |
| `EMA16_64_SIGN_VT20_DB20_c1x` | `-0,99 %` | `5,13 %` | `-0,193` | `-10,64 %` | `13,11×` | `-0,26 / -0,10` | `-0,08 / -0,28` |
| `EMA32_128_SIGN_FIXED_c1x` | `-0,95 %` | `8,15 %` | `-0,116` | `-24,25 %` | `4,42×` | `-0,06 / -0,20` | `+0,44 / -0,48` |
| `EMA32_128_SIGN_VT60_c1x` | `-0,69 %` | `4,60 %` | `-0,151` | `-14,58 %` | `7,31×` | `+0,20 / -0,63` | `+0,04 / -0,31` |
| `EMA16_64_TANH_FIXED_c1x` | `-0,84 %` | `6,79 %` | `-0,124` | `-15,71 %` | `8,18×` | `-0,03 / -0,27` | `+0,20 / -0,32` |
| `EMA16_64_TANH_VT20_DB20_c1x` | `-0,72 %` | `3,79 %` | `-0,190` | `-9,34 %` | `8,82×` | `-0,10 / -0,34` | `+0,02 / -0,34` |

Desglose por clase (`EMA16_64_TANH_VT20_DB20_c1x`):
- **`equity`:** **`+4,20 %/año`**, `vol 7,85 %`, **Sharpe `+0,535`**, `DD -11,19 %` (`ea/la +0,441 / +0,669`).
- `energy`: `+0,57 %`, Sharpe `+0,055`, `DD -15,14 %`.
- `metals`: `-2,25 %`, Sharpe `-0,323`, `DD -21,60 %`.
- `fx`: `-2,52 %`, Sharpe `-0,514`, `DD -17,70 %`.
- `bonds`: `-3,54 %`, Sharpe `-0,607`, `DD -23,02 %`.

## 2. Experimento 2 — `VOL_TARGET_20D` como capa de riesgo (`FIXED` vs `VT20`)

*(Nota metodológica: `Exp 2` usa barras diarias de 24 h con ejecución `open[t+2]/open[t+1]` para comparar `FIXED` vs `VT20` en igualdad de condiciones; la versión RTH exacta de `SCHERMAN_S3` está en `docs/research/ivan_scherman_20261230/EXPLORACION.md`.)*

| Activo / Estrategia | `FIXED` ret / Sh / DD | `VT20` ret / Sh / DD | ΔSharpe | ΔMaxDD (rel.) | `2020` (`FIXED → VT20`) |
|---|---|---|---:|---:|---|
| **`USATECH BUY_HOLD`** | `+14,76 %` / `+0,655` / `-27,78 %` | `+14,63 %` / **`+0,819`** / **`-21,72 %`** | **`+0,164`** | **`-22 %`** | `+6,8 % → +9,8 %` |
| **`USA500 BUY_HOLD`** | `+6,33 %` / `+0,352` / `-29,42 %` | **`+7,95 %`** / **`+0,447`** / **`-23,06 %`** | **`+0,095`** | **`-22 %`** | **`-8,5 % → +0,2 %`** |
| **`USA500 SCHERMAN_S3`** | `+0,83 %` / `+0,086` / `-21,89 %` | **`+2,42 %`** / **`+0,289`** / **`-17,55 %`** | **`+0,203`** | **`-20 %`** | **`-13,7 % → -5,6 %`** |
| **`USATECH SCHERMAN_S3`** | `-0,01 %` / `-0,001` / `-25,62 %` | **`+1,21 %`** / **`+0,167`** / **`-18,50 %`** | **`+0,168`** | **`-28 %`** | **`-17,9 % → -8,8 %`** |
| `WTI IBS_LT02` | `+8,88 %` / `+0,405` / `-42,20 %` | `+6,95 %` / **`+0,447`** / **`-23,35 %`** | `+0,042` | **`-45 %`** | `-17,7 % → -7,0 %` |
| `USA500 IBS_LT02` | `-1,53 %` / `-0,151` / `-27,97 %` | `-2,49 %` / `-0,289` / `-26,13 %` | `-0,138` | `-7 %` | `+0,7 % → +1,7 %` |
| `XAUUSD BUY_HOLD` | `+11,13 %` / `+0,708` / `-18,91 %` | `+11,30 %` / `+0,674` / `-24,57 %` | `-0,034` | `+30 %` | `+2,4 % → +3,0 %` |

## 3. Conclusión y paso siguiente
- **`NO_REPETIR`:** tendencia diaria `EMA 16/64` o `32/128` sobre bonos, FX y metales en `2016–2026`.
- **`PALANCA_DE_DISENO`:** `VOL_TARGET_20D` (tope `[0,25×, 2,0×]`) **sí** mejora `BUY_HOLD` de índices US y **`SCHERMAN_S3`** (`ΔSharpe +0,16 a +0,20`, `DD -20 % a -28 %`), pero **no** debe ponerse encima de `IBS < 0,20` en índices ni de oro pasivo.
