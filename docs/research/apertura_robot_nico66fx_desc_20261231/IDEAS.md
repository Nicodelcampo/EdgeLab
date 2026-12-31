# Pre-registro DESC: `apertura_robot_nico66fx_desc_20261231`

Estado: `PREREGISTRO_DESC` (**sólo `DESC` A5**, `< 2026-09-30T22:00:00Z`; **cero `REP`, cero `HOLDOUT`, cero `HOLDOUT_SELLADO`**).
Fecha: `2026-12-31`
Encaje: cuenta=intradia_prop; ops_mes=18.0; ops_rep=500; potencia_rep=0.80; bruto_sd=0.15
Fuente: captura MT5 de `APERTURA_ROBOT_nico66fx.ex5` subida por Nico (`2026-12-31`, `USATECH`, *Parámetros de entrada* exactos). **No se descompila el `.ex5`.**

---

## 1. Parámetros exactos de `APERTURA_ROBOT_nico66fx.ex5` (captura MT5)

| Grupo | Parámetro | Valor por defecto |
|---|---|---|
| Regla (hora NY) | `Empieza el rango` → `Acaba el rango` | `09:00` → `09:30` (`30 min` pre-apertura) |
| Regla (hora NY) | `Ultima hora para entrar` | `12:00 NY` |
| Regla (hora NY) | `Cierra lo que siga abierto` | `16:00 NY` |
| Regla | `Permitir compras` / `Permitir ventas` | `true` / `true` |
| Calendario | `Operar en festivos y medias sesiones de EE. UU.` | `false` |
| Stop y objetivo | `Stop en % del precio` | `false` (`Stop en puntos del Nasdaq = 90.0`) / `true` (`Stop en % = 0.33`) |
| Stop y objetivo | `Objetivo, veces el stop` | `3.0` (`RR = 3.0`) |

*(Nota de escala: `90.0 / 0.0033 = 27.273` pts; por eso `0.33 %` es la versión estacionaria `2006–2026` y transferible a otros mercados.)*

---

## 2. Hipótesis económica y diferencia vs estrategias existentes en EdgeLab

- **Hipótesis:** la ruptura del rango pre-apertura `09:00–09:30 NY` (últimos 30 min antes del toque de campana cash NYSE) seguida por entrada direccional hasta `12:00 NY` con riesgo acotado (`SL = 0.33 %` o `90 pts`) y objetivo asimétrico (`TP = 3 R`, cierre `16:00 NY`) captura la expansión direccional matinal causada por desbalances de apertura y ejecución institucional.
- **Diferencia explícita frente a EdgeLab:**
  - `RUPTURA_PREVIA`: rango `09:00–09:15`, vela `M15`, **filtro `2/3` contextos (`CONTEXTO_RUPTURA`)**, salida `VWAP` o `15:55`, `SL = 0.15 U`.
  - `ORB_NQ`: rango `09:30–09:45` o `09:30–10:30` (post-apertura), vela `M5`, **filtro `2/3` contextos**, salida `VWAP` o `15:55`, `SL = 0.40 U`.
  - `APERTURA_ROBOT_nico66fx`: rango `09:00–09:30`, **sin filtro de contexto**, **sin salida VWAP**, **`TP` fijo `3 R`**, cierre `16:00 NY`, sin festivos ni medias sesiones.

---

## 3. Grilla congelada (`DESC` A5, `< 2026-09-30T22:00:00Z`)

1. **Bloque A — Réplica exacta y mecanismos de disparo** (`NQ` 2006–2026-09, `NQ` 2020–2026-09, `USATECHIDXUSD` 2023–2026-09 bid/ask real):
   - `SL_FIX_90` y `SL_PCT_033`, `RR = 3.0`, `09:00–09:30`, `12:00`, `16:00` × 5 mecanismos:
     - `STOP_TOUCH_1` (OCO 1 op/día),
     - `STOP_TOUCH_2` (hasta 2 intentos / flip opuesto antes de `12:00`),
     - `CLOSE_M1` (cierre M1 fuera de rango, entra open siguiente),
     - `CLOSE_M5` (cierre M5 fuera de rango),
     - `CLOSE_M15` (cierre M15 fuera de rango).
2. **Bloque B — Variantes estructurales en `NQ`** (`STOP_TOUCH_1` y `CLOSE_M5`, `DESC` completo + eras `2006–2019`, `2020–2026`, `2023–2026`):
   - **Stop:** `SL_PCT_025`, `SL_PCT_033`, `SL_PCT_050`, `SL_PCT_075`, `SL_ATR20_020`, `SL_ATR20_030`, `SL_RANGE_MID`, `SL_RANGE_OPP`.
   - **Objetivo:** `RR_15`, `RR_20`, `RR_30`, `RR_40`, `RR_EOD` (sin TP, cierre `16:00`).
   - **Ventana de rango:** `09:00–09:30`, `09:15–09:30`, `08:30–09:30`, `09:30–09:45`.
   - **Dirección y corte:** `LONG_ONLY`, `SHORT_ONLY`, `BOTH`; `EXIT_1200` vs `EXIT_1600`.
   - **Placebos horarios:** misma regla (`SL_PCT_033`, `RR_30`, rango 30 min) en `11:00–11:30 → 14:00/16:00 NY` y `13:00–13:30 → 16:00 NY`.
3. **Bloque C — Transferibilidad cross-market** (`SL_PCT_033`, `RR_30`, `STOP_TOUCH_1` + `CLOSE_M5`):
   - `ES`, `YM`, `RTY`, `GC` (`09:00–09:30 NY`) y `DEUIDXEUR` (`09:00–09:30 NY` y `08:30–09:00 Europe/Berlin`).

---

## 4. Convenciones de simulación, costos y filtros

- **Partición:** estrictamente `a5_bloque(td) == "DESC"`; excluye `REP`, `HOLDOUT`, `EMBARGO` y todo `>= 2026-09-30T22:00:00Z`.
- **Reloj y datos:** `enderezar_reloj(t)` (K76, oct 2020); exclusión de festivos y medias sesiones NYSE + guard de calidad (`>= 24` barras en rango y última barra de sesión `>= 15:45 NY`); exclusión de días de roll de futuros `nonadj` (`NQ`, `ES`, `YM`, `RTY`, `GC`).
- **Ambigüedad intrabar M1 (conservadora):** si `SL` y `TP` se tocan en la misma vela, siempre **`SL` primero**. En la vela de entrada de `STOP_TOUCH`, hueco se llena a `open`; si el extremo adverso toca `SL`, cierra `-1 R`; no se acredita `TP` en la misma vela de entrada (sensibilidad diagnóstica reportada aparte).
- **Costos canónicos (`config/costos/costos_canonicos.json`):** `ideal` (0 slip), `base` (spread + com. máx algo + 1 tick/pata), `adverso` (2 ticks/pata), `severo` (3 ticks/pata) y versión **Micro** (`MNQ`, `MES`, `MYM`, `M2K`, `MGC`). Para `USATECHIDXUSD` y `DEUIDXEUR`: bid/ask real Dukascopy + `+0/+1/+2` ticks slip.
- **Control de multiplicidad:** `max_null` (`10.000` permutaciones `sign-flip` agrupadas por día) sobre el conjunto de `K` celdas primarias.
- **Criterios para avanzar (no se abre `REP` sin OK de Nico):**
  1. `t_cl_neto > q95_max_null` (o `> q99` para celda única),
  2. `fric_R <= 0,08` y neto positivo en `base` (`NQ`/`MNQ`/bid-ask real) y en `2020–2026`,
  3. ventaja real sobre placebos horarios (`11:00–11:30`, `13:00–13:30`),
  4. aporte incremental o baja correlación vs `ORB_NQ`, `RUPTURA_PREVIA` y `PROP_B2_LIMPIA`.
