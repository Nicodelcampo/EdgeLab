# Caja Amarilla Macro y VWAP Lejos en `H1 / H4` multiactivo — `DESC` `2016–2026-09`

Estado: EXPLORACION (sólo `DESC` A5 `< 2026-10-01`; cero `REP`, cero `HOLDOUT`).
Frecuencia: `~10–40` ops/mes en `H1`, `~5–8` ops/mes en `H4` (`intradia_prop` / `swing_prop`).
Lectura en dos preguntas:
- **Pregunta 1 (¿`EL-CAJA-AMARILLA-MACRO` en `H1/H4` supera costos y a su control sin extensión?):** **NO.** **`0 / 48`** celdas de `EL_CAJA_AMARILLA` son positivas netas después de costos canónicos. La mejor (`USA30 H4 CAJA_AMARILLA`) queda en **`-0,13 pb`** (`t = -0,05`, `2× = -4,13 pb`, `early/late +2,14 / -2,91 pb`). En `H1`, tanto `CAJA_AMARILLA` como `CTRL_NO_EXT` pierden entre `-2,2` y `-13,0 pb` (`t = -8,3` a `-13,6`).
- **Pregunta 2 (¿`EL-VWAP-LEJOS` en `H1` —volver hacia el VWAP desde `>= 1,0 / 1,5 σ`— supera costos y al control opuesto?):** **NO.** **`0 / 12`** celdas `TOWARD_VWAP` son positivas netas; la mejor (`USATECH H1 TOWARD_VWAP`) queda en **`-2,89 pb`** (`t = -1,11`, `2× = -6,89 pb`). Las únicas `2 / 24` celdas positivas netas del bloque son del **control opuesto** (`CTRL_AWAY`: `XAUUSD H1 +1,44 pb, t=+0,58`; `USA30 H1 +1,88 pb, t=+0,56`), y ambas pasan a negativo con costos `2×` (`-2,56` y `-2,12 pb`).

Variantes miradas: `72` celdas (`48` `EL_CAJA_AMARILLA` + `24` `EL_VWAP_LEJOS` en `USA500`, `USATECH`, `USA30`, `XAUUSD`, `WTI`, `EURUSD`, `H1/H4`). Colab CPU estándar: `46,4 s`, `0` sesiones activas. *(Nota: en el script de resumen `even_m_bps / odd_m_bps` quedaron en `0,00` por parseo de mes; no afecta `n`, `net_bps`, `net2x_bps`, `t_net`, ni `early/late`, y con `t_net <= +0,58` en las 72 celdas el descarte es concluyente sin relanzar.)*

---

## 1. Resumen por familia

| Familia | Celdas | Positivas netas | Mejor `net_bps` | Peor `net_bps` | Máx `t_net` |
|---|---:|---:|---:|---:|---:|
| `EL_CAJA_AMARILLA` (`H1` / `H4` + `CTRL_NO_EXT`) | `48` | **`0 / 48`** | `-0,13 pb` | `-12,98 pb` | `-0,05` |
| `EL_VWAP_LEJOS` (`TOWARD_VWAP` + `CTRL_AWAY`) | `24` | `2 / 24` *(ambas `CTRL_AWAY`)* | `+1,88 pb` | `-7,33 pb` | `+0,58` |

## 2. Mejores celdas (top 10 por `t_net`, sobre `72`)

| Activo | TF | Familia | Variante | `n` | `net_bps` | `net2x_bps` | `t_net` | `early / late` |
|---|---|---|---|---:|---:|---:|---:|---|
| `XAUUSD` | `H1` | `EL_VWAP_LEJOS` | `CTRL_AWAY` | `1.470` | `+1,44` | `-2,56` | `+0,58` | `-0,39 / +3,75` |
| `USA30` | `H1` | `EL_VWAP_LEJOS` | `CTRL_AWAY` | `1.511` | `+1,88` | `-2,12` | `+0,56` | `+0,70 / +3,26` |
| `USA30` | `H4` | `EL_CAJA_AMARILLA` | `CAJA_AMARILLA` | `648` | `-0,13` | `-4,13` | `-0,05` | `+2,14 / -2,91` |
| `WTI` | `H1` | `EL_VWAP_LEJOS` | `CTRL_AWAY` | `1.526` | `-0,66` | `-6,66` | `-0,09` | `-3,93 / +3,74` |
| `WTI` | `H1` | `EL_VWAP_LEJOS` | `CTRL_AWAY` | `2.842` | `-2,11` | `-8,11` | `-0,41` | `+0,27 / -5,26` |
| `XAUUSD` | `H1` | `EL_VWAP_LEJOS` | `CTRL_AWAY` | `2.775` | `-0,95` | `-4,95` | `-0,53` | `-1,75 / +0,08` |
| `USA30` | `H1` | `EL_VWAP_LEJOS` | `CTRL_AWAY` | `2.672` | `-1,58` | `-5,58` | `-0,66` | `-1,69 / -1,45` |
| `USA500` | `H1` | `EL_VWAP_LEJOS` | `CTRL_AWAY` | `1.631` | `-2,26` | `-6,26` | `-0,72` | `-4,31 / -0,13` |
| `USATECH` | `H1` | `EL_VWAP_LEJOS` | `CTRL_AWAY` | `1.553` | `-2,96` | `-6,96` | `-0,85` | `-10,19 / +4,89` |
| `XAUUSD` | `H4` | `EL_CAJA_AMARILLA` | `CAJA_AMARILLA` | `591` | `-2,12` | `-6,12` | `-0,87` | `-3,22 / -0,67` |

*(Mejor `TOWARD_VWAP`: `USATECH H1`, `n=1.553`, `-2,89 pb`, `2× = -6,89 pb`, `t = -1,11`, `early/late +2,40 / -8,64 pb`.)*

## 3. Conclusión
- **`NO_REPETIR`:** `EL-CAJA-AMARILLA-MACRO` (`H1/H4`) y `EL-VWAP-LEJOS` (`H1`) en `USA500`, `USATECH`, `USA30`, `XAUUSD`, `WTI` y `EURUSD` (`2016–2026-09` `DESC`). No hay edge ni antes ni después de costos `2×`; el cierre de `H1` con precio alejado del VWAP no revierte hacia él con ventaja neta.
- Coherente con `F-VWAP-BANDA3-REVERSION` (`NO_REPETIR` en CFD) y con `F-AMARILLA-DESPUES-VWAP-LEJOS` (el efecto de la caja amarilla, si existe, era específico de `M1` reciente en `NQ`, no de una regla macro `H1/H4` multiactivo).
