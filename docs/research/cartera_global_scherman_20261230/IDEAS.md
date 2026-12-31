# Cartera global congelada `SCHERMAN_S3 + S1` (sin cherry-picking) — Pre-registro (`DESC` A5)

Estado: EXPLORACION (sólo `DESC` A5 `< 2026-10-01`; cero `REP`, cero `HOLDOUT`).
Frecuencia: cartera swing multi-activo (`~55–85 %` de días con alguna pierna activa; `swing_prop` / capital propio).

## Cambio respecto a Ronda D (y guarda anti-selección)
En **Ronda D** armamos `EQ5_FIXED` (`Sharpe +0,955, MaxDD -7,04 %` en `2016–2026-09`) con las 5 piernas de **Ronda E previo**. En **Ronda E** vimos que `SCHERMAN_S3` funciona en `9/10` índices globales no vistos y `SCHERMAN_S1` en `8/8` pares no vistos. Para **no hacer cherry-picking** (elegir sólo `JPN/FRA/ESP` y tirar `CHE`), aquí incluimos **TODOS** los índices bursátiles y pares `S1` medidos en Ronda E con pesos iguales y `0` parámetros re-optimizados:

1. **`EQ5_REF`** (Ronda D): `S3_ES + S3_NQ + S1_YM_VXD + S1_NQ_VXN + S1_XAU_GVZ`.
2. **`S3_GLOBAL_ALL10`** (sin cherry-picking — incluye `CHEIDXCHF`!): `ES, NQ, EMD, YM, AUS, CHE, ESP, EUS, FRA, JPN`.
3. **`S3_GLOBAL_ALL10_EX_CHE`** (sólo diagnóstico de sensibilidad).
4. **`S1_CORE4`**: `YM+VXD, NQ+VXN, XAU+GVZ, XAG+GVZ`.
5. **`GLOBAL_EQ_S3_S1`**: `50 % S3_GLOBAL_ALL10 + 50 % S1_CORE4` (comparando `FIXED` vs `VT20` con `target_vol = 12 %`, tope `[0,25×, 2,0×]`).
6. **`GLOBAL_PLUS_IBS`**: `70 % GLOBAL_EQ_S3_S1 + 30 % IBS_ES` (benchmark contra `IBS_ES` puro).

## Reglas y salida esperada
- `DESC` A5 estricto (`2016–2026-09` común, `lat = 1` apertura siguiente, costos canónicos RT `2–6 pb`).
- Reportar retorno/año, vol/año, Sharpe, MaxDD, `early/late` Sharpe, `%` días activos, correlaciones diarias entre sleeves y vs `IBS_ES` / `PANICO_ES`, y `turnover` medio.
- Si `GLOBAL_EQ_S3_S1` mejora Sharpe y reduce MaxDD respecto a `EQ5_REF` **incluso incluyendo `CHEIDXCHF`**, pasa a ser la versión ampliada candidata a una sola lectura futura de `REP` (sujeta a autorización explícita de Nico).
