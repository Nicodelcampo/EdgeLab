# MINI_BUILDER_STOP_V4: resultado (DESC A5, 2026-12-05)

Estado: RESULTADO — EF2 (sólo meses **DESC** de A5, `2008-01-02 → 2025-07-31`; `REP`, `HOLDOUT A5` y `TERMINAL` sin leer). Pre-registro [PREREGISTRO.md](PREREGISTRO.md) (`2` pruebas BH `q <= 0,10`, contadas en `TRIAL_REGISTRY_GLOBAL.jsonl`). Herramienta: `tools/run_mini_builder_stop_v4.py`.

## Veredicto: NO_LANZAR (0/2 pasan BH ni compuerta económica)

| Variante | Estrategias (`pasan edge ≤ 0,07`) | `ops/mes` sel. (`univ.`) | Sharpe OOS (`t`) | Orígenes `+` | Placebo (mediana / rango) | `p` (`q_BH`) | Compuerta |
|---|---:|---:|---:|---:|---|---:|---|
| **`P1_V4_PROP`** (`sin_overnight`, `16h`) | `144` (`32`) | `20,0` (`2.423`) | **−1,189** (`−2,35`) | `1/7` (`14%`) | `−1,16` (`−2,20`..`−0,18`) | `0,524` (`0,524`) | `NO_LANZAR` |
| **`P2_V4_SWING`** (roll K68, `24h`) | `164` (`160`) | `127,3` (`2.295`) | **−1,945** (`−5,89`) | `0/16` (`0%`) | `−2,38` (`−3,29`..`−1,35`) | `0,191` (`0,381`) | `NO_LANZAR` |

## Lectura económica y mecanismo de la falla
1. **Las órdenes STOP H1 genéricas en futuros CME pierden neto en 100 % de los regímenes evaluados:**
   - En `P2_V4_SWING`, aunque `160/164` estrategias cumplen `edge_requerido <= 0,07` (`SL = 2 ATR`, `TP = 4 ATR`) y mantienen `127,3 ops/mes`, los **`16/16` orígenes anuales (`2010–2025`)** dan Sharpe negativo (`−5,17` en `2025`, `−3,84` en `2024`).
   - El proceso real queda en percentil `0,85` respecto a sus `20` placebos de dirección (`−1,945` vs mediana nula `−2,38`): las entradas `STOP` reducen levemente la pérdida frente a entradas al azar en `P2`, pero tanto real como placebo se hunden bajo la fricción acumulada por alta rotación (`~127` ops/mes) y reversiones de falsos quiebres H1 en horarios nocturnos CME.
2. **En modo prop (`P1_V4_PROP`):**
   - `6/7` orígenes activos (`2019–2025`, sólo `2024` positivo `+1,371`) dan negativos, y el real es indistinguible del placebo (`p = 0,524`).
   - Selección `2026` colapsó a sólo `2` estrategias (`MACD_DIR` + `STOP_HIGH_LOW_ATR` en `RTY`).

Diagnóstico de grilla: `144` estrategias (`P1`) y `164` (`P2`) en `6` futuros (`ES, NQ, YM, RTY, GC, 6E`), `300.433` y `284.522` ops totales en `DESC`. Curva por antigüedad negativa en todos los años (`0..15`). `REP` y `HOLDOUT A5` quedan íntegros y sin abrir.

## Siguiente
- **Cerrar el frente de generadores H1 genéricos de alta rotación en futuros CME** (`NO_REPETIR` como fábrica: tanto a mercado en `METASIMU_FUTUROS`/`PROCESO_GENERADOR_VIABLE` como con órdenes `STOP` en `MINI_BUILDER_STOP_V4` pierden neto con potencia alta).
- **No mandar nada de esta línea a forward.**
- Concentrar cualquier nuevo desarrollo en: (1) cierre de `SQX MOTOR_BUILDER` en **FX/Oro** (`EURUSD`, `USDJPY`, `XAUUSD`), (2) frente ortogonal **Cripto no-OHLC (`OI + Top-Trader L/S`)**, y (3) las 4 vías ya `PROBABLE` (`CARRIL2`, `OFI`, `CM4`, `MACRO_RP`).
