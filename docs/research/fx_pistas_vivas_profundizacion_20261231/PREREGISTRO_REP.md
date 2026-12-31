# Pre-registro de lectura única de `REP` — `A1_DN_EURJPY_GBPJPY` (`08:00 UTC`, `K33_1X`)

Estado: `PREREGISTRO_REP` (autorizado explícitamente por Nico el `2026-12-31`; **una única lectura de `REP`**, **cero `HOLDOUT`**).
Rama / código congelado de referencia: `gemini/ticks-forex-y-binarias-20261230`, commit **`40a4a0884`** (`docs/research/fx_pistas_vivas_profundizacion_20261231/`).

## 1. Regla congelada (cero cambios, cero re-optimización, cero grilla)
- **Señal causal (`00:00 UTC`, cierre `t`):** regresión OLS rodante de `L = 20` días hábiles de `log(EURJPY)` sobre `log(GBPJPY)`. Residuo estandarizado `z[t]`.
- **Entrada (`t + 1`):** cuando `|z[t]| >= 2,0`, `0,1 <= |β[t]| <= 3,0`, operaciones no solapadas (`side = -sign(z[t])` en `EURJPY`, lado opuesto ponderado por `β` en `GBPJPY`, normalizado por `w_norm = 1 + |β|`).
- **Salida (`j + 1`):** primer día `j` con `|z[j]| <= 0,5` o máximo **`H = 10`** días hábiles.
- **Costos:** `2,4 pb` RT por pierna + swap asimétrico `K33` con **triple swap de miércoles** (`EURJPY`: largo `+0,25` / corto `-1,25 pb/d`; `GBPJPY`: largo `+0,40` / corto `-1,45 pb/d`).

## 2. Partición estricta (`A5`)
- **Evaluación principal:** únicamente operaciones cuya fecha de entrada cae en **meses `REP`** (`a5_meses(año)[mes] == "REP"`, `< 2026-10-01`, `HOLDOUT_UTC = 2026-09-30T22:00:00Z`).
- **Sensibilidad obligatoria:** subconjunto donde **tanto entrada como salida** caen en meses `REP` (y se excluye cualquier operación cuya salida pise un mes `HOLDOUT` o `>= 2026-10-01`).
- **Prohibido:** calcular, imprimir o inspeccionar cualquier métrica sobre meses `HOLDOUT` o fechas `>= 2026-10-01`.

## 3. Endpoints
- **Primario:** ejecución a **`08:00 UTC` (Londres, evita rollover)** bajo **`K33_1X`** (`DESC` ref: `n=74, WR 66,2 %, net=+12,31 pb, t=+2,70, ex5=+7,15`).
- **Secundarios (sólo informativos):** mismas operaciones bajo `K33_2X` y `SWAP_0`; ejecución a `00:00 UTC` (`K33_1X` y `K33_2X`); subconjunto `both_in_REP`; desglose por lado y por año.
- **Medición complementaria `DESC`-only de spread real:** spread bid/ask real por hora (`00:00 UTC`, `08:00 UTC`, `13:00 UTC`, `16:00 UK`) de `EURJPY` usando el nuevo dataset privado `nicolasbuttaro/edgelab-forex-eurjpy-ticks-2326-20261231` (`s1_*.parquet`, **sólo días `DESC` `2023–2026-07`**).

## 4. Regla de veredicto fijada ANTES de mirar `REP`
*(Muestra esperada en `REP`: `n ≈ 20–24` operaciones; `MDE80 ≈ 20–22 pb`, que se reporta explícitamente.)*
- **`CONFIRMA` (`PISTA_VIVA`):** en el primario (`08:00 UTC`, `K33_1X`), `net_REP >= +5,0 pb` (`>= 40 %` de retención frente a `+12,31 pb`), `net_K33_2X > 0`, `t_REP >= 1,65` (`p_one_sided <= 0,05`) y `WR >= 55 %`.
- **`NO_CONCLUYENTE / EN_SEGUIMIENTO`:** `net_REP > 0` (signo correcto) pero `t_REP < 1,65` o `net_K33_2X <= 0` o `n < 15`.
- **`DESCARTA (NO_REPETIR)`:** `net_REP <= 0`.
