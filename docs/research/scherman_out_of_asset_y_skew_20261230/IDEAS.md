# Generalización fuera de activo de Scherman (`S3` / `S1`) y `CBOE SKEW` — Pre-registro (`DESC` A5)

Estado: EXPLORACION (sólo `DESC` A5 `< 2026-10-01`; cero `REP`, cero `HOLDOUT`).
Frecuencia: swing diario/semanal (`~4–10` ops/año por activo, `swing_prop` / capital propio).

## Cambio respecto a fallas previas y por qué vale la prueba
- **F-CARTERA-SWING-S3-S1** mostró que las 5 piernas congeladas de Iván Scherman (`S3_ES`, `S3_NQ`, `S1_YM_VXD`, `S1_NQ_VXN`, `S1_XAU_GVZ`) logran `Sharpe +0,955` y `MaxDD -7,04 %` en `DESC 2016–2026-09` con correlación casi nula entre oro y bolsa (`0,009–0,052`).
- **Ronda D** demostró un riesgo metodológico clave: las reglas largas en índices US pueden parecer buenas sólo por **deriva secular** (como pasó con `VIX3M_CONTANGO_LONG NQ`).
- Esta ronda hace **cero optimización** y evalúa tres bloques estrictos en `DESC` (`lat = 1` apertura siguiente, costos canónicos RT), **siempre restando el retorno incondicional de cada activo al mismo horizonte** (`Welch t_excess`):

1. **Bloque 1 — `SCHERMAN_S3` congelado (`3` cierres bajistas, `C < SMA5`, `SMA200` subiendo; salida `C > SMA5`, `max_hold = 60`) en activos NO usados para elegirla:**
   - Futuros US (`RTH`): `EMD`, `RTY`, `YM`, `ZN`, `6E` (`edgelab-nt8-m1-v2-20261222`).
   - Índices globales y otros (`D1` sobre UTC, sin depender del reloj intradía — evita `F-DATO-M1DK-RELOJ-DAX-UTC`): `AUSIDXAUD`, `CHEIDXCHF`, `ESPIDXEUR`, `EUSIDXEUR`, `FRAIDXEUR`, `JPNIDXJPY`, `USA30`, `XAGUSD`, `COPPER`, `USTBOND`, `BUND`, `EURUSD`, `USDJPY` (`edgelab-dukascopy-m1-20261222`). *(Referencias `ES_FUT`, `NQ_FUT`, `XAUUSD` marcadas explícitamente como referencia.)*
   - Vara: si `S3` es una regla estructural de retroceso y no un accidente de `ES/NQ`, la **mayoría** de índices globales no vistos deben dar **`excess_bps > 0`** y `PF > 1,2` neto con `t_excess` positivo.
2. **Bloque 2 — `SCHERMAN_S1` (`L5`, `BB30`, `lat = 1`) fuera de activo:**
   - `XAGUSD + GVZ`, `EUSIDXEUR + VIX`, `FRAIDXEUR + VIX`, `JPNIDXJPY + VIX`, `USA30 + VXD`, `EMD + RVX` (y `XAUUSD + GVZ` como referencia).
   - Nota: no existe archivo `GC` en `edgelab-nt8-m1-v2-20261222`; se reporta el rango real exacto de `XAUUSD` y `XAGUSD` en Dukascopy (`GVZ` arranca `2008-06`).
3. **Bloque 3 — `CBOE SKEW` (11.º índice aún sin probar):**
   - `SKEW > 140`, `z_score(SKEW, 60d) > +1,5` y `< -1,5` en `ES` y `XAUUSD` (`h = 1, 5, 10d`, `lat = 1`) contra días `DESC` sin señal.
   - Filtro diagnóstico de `SKEW` sobre `S3_ES` (`SKEW_Z > 0` vs `<= 0`, `SKEW > 140` vs `<= 140`).

## Reglas anti-sesgo y descarte
- `DESC` A5 estricto (`< 2026-10-01`, entrada y salida `< 2026-10-01`, entrada en mes `DESC`).
- Si en índices no-US `S3` rinde `<= 0` o no supera al incondicional (`excess_bps <= 0`), pasa a anotarse como específica de mega-caps US (`ES/NQ`) y no como regla universal.
- Si `SKEW` no supera `|t_excess| >= 2,0` con signo consistente en `early/late`, se cierra como `NO_REPETIR`.
- `exige`: `swing_prop` / capital propio; `~4–10` ops/año por activo; cierre al `C > SMA5` o `C > SMA30 / C < BB30_lo`.
