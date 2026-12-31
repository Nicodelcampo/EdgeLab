# Control incondicional Ronda C y cartera swing decorrelacionada — Pre-registro (`DESC` A5)

Estado: EXPLORACION (sólo `DESC` A5 `< 2026-10-01`; cero `REP`, cero `HOLDOUT`).
Frecuencia: swing diario/semanal (`swing_prop` / capital propio; `2006–2026-09` en futuros `ES/NQ/YM` y `2016–2026-09` en `XAUUSD`).

## Objetivo (dos preguntas cerradas, sin grilla)
1. **Control incondicional de Ronda C (evitar ilusión por deriva secular):**
   - `VXN_MINUS_VIX_REL` (`NQ − ES`, `h = 5d / 10d`): comparar retorno medio neto en días señal vs **todos los días `DESC` sin señal** (t-test de diferencia de medias / Welch) y también `ex-top-5`.
   - `VIX3M_CONTANGO_LONG` (`NQ`, `h = 5d / 10d`): ídem vs días `DESC` `NQ` sin señal (¿aporta selección o sólo captura deriva alcista del Nasdaq?).
   - `VIX9D_BACK_LONG_XAU` (`XAUUSD`, `h = 1d / 3d / 5d`): ídem vs días `DESC` `XAUUSD` sin señal.
   - Vara: para quedar viva como `PISTA_VIVA` real, debe superar al incondicional (`excess_bps > 0` con `t_excess >= 1,8` y mismo signo en `early` y `late`).
2. **Simulación de cartera swing decorrelacionada (`DESC`, `lat = 1` apertura siguiente):**
   - Combinar las 5 piernas `PISTA_VIVA` **ya descubiertas** (sin re-optimizar ningún parámetro):
     1. `S3_ES` (`ES`, 3 cierres bajistas, `C < SMA5`, `SMA200` subiendo, salida `C > SMA5`).
     2. `S3_NQ` (`NQ`, ídem).
     3. `S1_XAU_GVZ` (`XAUUSD + GVZ`, `L5`, `BB30`, salida `C > SMA30`, stop `C < BB30_lo`).
     4. `S1_YM_VXD` (`YM + VXD`, `L5`, `BB30`).
     5. `S1_NQ_VXN` (`NQ + VXN`, `L5`, `BB30`).
   - Medir en `DESC` (`2016–2026-09` común y `2006–2026-09` en `4` futuros): matriz de correlación diaria vs `IBS_US2 (ES)` y `PANICO (ES)`, Sharpe, retorno/año, MaxDD, exposición media en el mercado (`% días`) y comparación **`FIXED` vs `VT20`** (`VOL_TARGET_20D` en `0,25×–2,0×`, usando `F-VOL-TARGET-20D-INDICES-S3`).
   - **No** se toca `REP` ni `HOLDOUT`. Sólo se dimensiona la arquitectura antes de cualquier lectura futura.
