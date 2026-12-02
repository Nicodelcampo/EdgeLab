# Pre-registro — META_SIMULADOR_CONFIANZA_V3: Calibración Histórica de Canastas por Nivel de Confianza (`C1..C4`, 2026-12-01)

Estado: preregistrado
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v5 — aplican K1–K66 (causalidad K48, K32 pre-registro antes de evaluar, K51 conteo previo `7` contrastes de políticas, K33 costos V2 `1x` y `2x`, custodia A5 estricta: únicamente `mask_dr` `DESC+REP` de `universo_v2.npz`, cero `HOLDOUT` y cero `TERMINAL >= 2026-10-01`).
North Star (`docs/NORTH_STAR.md`): sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Protocolo: `EF2` exploratorio causal sobre 16 orígenes anuales no solapados (`2010..2025`, OOS `+12m` dentro de `DESC+REP` A5).

Antecedentes: `tools/antecedentes.py` (`metasimu_edgelab_20261128`, `metasimu_v2_20261128`, `metasimu_v2_holdout_20261129`). `V2` mostró que con selección simple (`P1/P2`) y `K = 5–15` el motor acierta el *timing* (`0,59–0,66`, `t = 2,0–2,3`), mientras que compuertas rígidas (`P5`) reducen el *timing* (`0,34`) y `K > 25` de estrategias correlacionadas diluye. En `M2` además se verificó que subir `N_assets` (`N_eff`) eleva el Sharpe OOS de `0,31` a `0,83`.

Cambio respecto a falla previa:
1. En lugar de un filtro binario estricto (`P5` pasa/muere) o de promediar estrategias débiles correlacionadas (`K > 25` indiferenciado), se definen **4 bandas causales objetivas (`C1` Alta, `C2` Media-Alta, `C3` Media condicional a baja correlación `|corr| <= 0,25`, `C4` Control Negativo)** usando exclusivamente los predictores causales validados en `M3` (`t_IS`, `t_reciente 36m`, `retencion_2x`, `pct_anios_pos`, `multiasset_pass_rate`).
2. Se mide explícitamente si ampliar una canasta de `Solo_C1` hacia `C1_C2_Escalonada` (`1,0x / 0,6x`) y `C1_C2_C3_Escalonada` (`1,0x / 0,6x / 0,25x`) aporta **timing neto puro** (desplazamientos circulares), mejora el percentil 10 (`p10`) y baja el drawdown, indexado por `(banda, timeframe, archetype, N_eff, regimen_vix)` para comparar el presente con el pasado en igualdad de condiciones (`M_efectivo`, `TF/arquetipo`, `fric_R`, `N_eff`).

Potencia previa: 16 orígenes anuales no solapados (`2010..2025`, `~189` meses `DESC+REP` dentro de A5) sobre `1.574` estrategias reales fechadas + `1.574` placebos `NULO_SIM` en `56` series reales 20y (`universo_v2.npz`, `open[i+1]`). Con `se_Sh ≈ 0,28–0,32` en `16` años, contrastar `timing` y `p10` entre 7 políticas pre-registradas tiene potencia suficiente para distinguir mejoras `>= 0,25` de Sharpe y verificar que `Control_C4` / `NULO_SIM_P2` queden por debajo.

Diagnóstico de mecanismo: no aplica — evaluación walk-forward causal sobre `7` políticas anidadas y curva fija `N_eff ∈ {3, 6, 10, 15, 20}` pre-definidas sin optimización de umbrales sobre el tramo OOS.

## 7 políticas pre-registradas e hipótesis de equivalencia
1. `Solo_C1`: solo banda alta (`t_IS >= 2,0`, `t_rec36m > 0,5`, `ret_2x >= 0,65`, `años+ >= 60%`, pase multi-activo `>= 40%`), decorrelación greedy `|corr| <= 0,35`.
2. `Solo_C2`: solo banda media-alta (`t_IS >= 1,5`, `t_rec36m > 0`, `ret_2x >= 0,50`, `años+ >= 55%`).
3. `C1_C2_Igual`: unión decorrelacionada de `C1 + C2` en paridad `1/sd_IS`.
4. `C1_C2_Escalonada`: `1,0x` para `C1` y `0,6x` para `C2` decorrelacionada.
5. `C1_C2_C3_Escalonada`: suma `C3` (`0,25x`) únicamente cuando `|corr_IS| <= 0,25` frente a toda la cartera `C1+C2` ya elegida.
6. `Control_C4`: estrategias que fallan retención o `t_IS < 1,0` (control negativo interno).
7. `NULO_SIM_P2`: placebo simétrico `50/50` sometido al mismo filtro `C2`.

## Justificación económica
Cuando pocas estrategias sobreviven a todos los filtros simultáneos, la incertidumbre de estimación domina carteras concentradas (`N_eff` bajo). Incorporar estrategias de confianza intermedia (`C2`, y `C3` únicamente cuando aporta ortogonalidad real) con pesos decrecientes por confianza busca reducir el error de estimación y capturar *timing* en clases poco representadas sin diluir con ruido correlacionado ni sobre-exponer al factor pasivo.

## Cómo podría refutarse
- Si `C1_C2_Escalonada` o `C1_C2_C3_Escalonada` empeoran el **`Sh_Timing`** o el **`p10`** frente a `Solo_C1` en los 16 orígenes.
- Si el escalado por `N_eff` muestra caída de `Sh_Timing` antes de `N_eff = 6` o si `Control_C4` / `NULO_SIM_P2` igualan a `C1/C2`.
