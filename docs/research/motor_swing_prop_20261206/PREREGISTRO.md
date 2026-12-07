# MOTOR_SWING_MULTIACTIVO_PROP: Motor Swing Multi-Activo CME D1 Enfocado en Props (pre-registro, 2026-12-06)

Estado: PRE-REGISTRO — EF2/EF3. Evalúa estrictamente `DESC` y `REP` de A5 (`2008-01-01 → 2026-09-29`, walk-forward OOS `2014–2026-09`) sobre `14` futuros CME en barras diarias de sesión conectadas desde M1 real (`data/m1nt8`: `ES, NQ, YM, RTY, EMD, GC, SI, HG, CL, NG, ZB, ZN, 6E, 6B`) y sobre la pata base swing confirmada `Carril2_Sell16`. **`HOLDOUT A5` y sesiones `>= 2026-10-01` permanecen estrictamente SELLADOS (`NaN` / excluidos).** Familia nueva `MOTOR_SWING_MULTIACTIVO_PROP` (padres `MOTOR_PROP_RETIROS`, `METASIMU_FUTUROS_D1_CONECTADO`). **Pruebas:** `2` (`MOTOR_SWING_CME_WF` y `MARGINAL_CONTRIB_CARRIL2`), BH `q <= 0,10`.
- North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- Pedido del usuario (2026-12-06): permitir estrategias **swing + intradía** de baja correlación para armar carteras estables orientadas a retiros de props, generando nuevas patas en clases poco representadas (bonos, commodities, metales, divisas).

Cambio respecto a falla previa: ataca explícitamente las fallas previas (`F-MINI-BUILDER-STOP-V4-NO-LANZAR`, `F-SQX-CATALOGO-NO`, `F-SQX-TSMOM-SP-D1`, `F-DIA-TENDENCIA-CLASES-NUEVAS-NULAS`, `F-METASIMU-FUTUROS-D1-SIN-H1`):
- (1) Opera **exclusivamente en marco diario `D1` de sesión CME** con cero reglas H1 genéricas de alta rotación (`F-MINI-BUILDER-STOP-V4-NO-LANZAR`, `F-METASIMU-FUTUROS-D1-SIN-H1`), cero filtros aleatorios de SQX Builder (`F-SQX-TSMOM-SP-D1`) y cero reglas crudas de `F-SQX-CATALOGO-NO` (sin range breakout 13:00, sin inside bar H4, sin ADX+trailing H4, sin VP POC ni Turtles estrechos).
- (2) Usa unidad de riesgo estructural amplia **`R = 2,0 × ATR20_prev`** y filtro duro **`friccion_rt / R_mediano <= 0,05`**, evitando el colapso por fricción observado en reglas intradía `M1`/`H1` (`F-STOP-CORTO-ES-FRICCION`).
- (3) No intenta anticipar «días de tendencia» intradía (`F-DIA-TENDENCIA-CLASES-NUEVAS-NULAS`); evalúa `5` mecanismos swing económicos distintos (TSMOM multivelocidad, Donchian 55/20, IBS tendencial largo, Turn-of-Month en ventana, expansión de volatilidad) repartidos en `5` clases de activos (`Equity`, `Metals`, `Energy`, `Bonds`, `FX`) con topes causales de concentración (`<= 2` por instrumento, `<= 3` por clase, `<= 4` por mecanismo, `|corr| <= 0,30` cartera / `<= 0,45` miembro).

Antecedentes:
- `python tools/antecedentes.py "swing multiactivo D1 H4 tendencia breakout commodities metales bonos divisas futuros CME cartera prop" --familia MOTOR_SWING_PROP`
- `docs/research/censo_prop_swing_intradia_20261206/` (Censo Swing+Intradía previo y simulador FTMO Swing 100K + Lucid).
- `docs/research/motor_prop_retiros_20261206/RESULTADO.md` (`MOTOR_PROP_RETIROS`: `NO_CONFIRMA` en intradía `sin_overnight`).
- `docs/research/metasimu_futuros_d1_conectado_20261205/PREREGISTRO.md` (`F-METASIMU-FUTUROS-D1-SIN-H1`).

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v6 — §0–§9:
- K33/K34: fricción canónica única vía `edgelab/costos.py` (`friccion_rt_puntos(inst, "base")`). Autorización explícita **K33** para los `7` instrumentos con spread en estado `ESTIMADO` en `config/costos/costos_canonicos.json`: `EMD`, `SI`, `HG`, `CL`, `NG`, `ZB` y `ZN` (dentro de `costos.estimados_permitidos(...)`), mientras `ES`, `NQ`, `YM`, `RTY`, `GC`, `6E` y `6B` tienen costo medido (`OK`). Reporte bruto y neto en unidad `R` sobre `2,0 × ATR20_prev`.
- K28/K40/K43: ejecución diaria conservadora (`SL` tiene prioridad sobre `TP`/canal en la misma barra y apertura con hueco fuera de stop llena al `Open`), combinada con el evaluador FTMO Swing 100K ya calibrado `tools/cartera_operativa_20261127.py::_mc_ftmo_100k` (sin crear simulador nuevo).
- K51/K32: pre-registro committeado antes de contar `2` pruebas en `TRIAL_REGISTRY_GLOBAL.jsonl`; `HOLDOUT A5` y `>= 2026-10-01` sellados (`NaN`).

Potencia previa: no abre `HOLDOUT A5`. En `2014–2026-09` (`DESC+REP`, `~116` meses hábiles A5 OOS de `MOTOR_SWING_CME_WF`), `SE_sharpe = sqrt(12 / 116) ≈ 0,322`, MDE (`80%` potencia, `m = 2` BH) `≈ 0,90` de Sharpe anualizado. En operaciones individuales D1 multi-año (`N >= 250`), `MDE ≈ 0,18 R`.

Diagnóstico de mecanismo: grilla acotada de `5` mecanismos swing fijos × `14` futuros CME (`70` celdas totales, sin optimización continua):
1. `SWING_TSMOM_3H`: tendencia D1 multivelocidad `pos = (sign(r21) + sign(r63) + sign(r126)) / 3` (causal hasta `t-1`), MTM diario en `R = ret / (2,0 * ATR20_prev)` y fricción canónica proporcional a `|pos[t] - pos[t-1]|`.
2. `SWING_DONCHIAN_55_20`: ruptura de canal `55d` (alto/bajo `t-55..t-1`) ejecutada a la apertura `Open[t]`, salida por canal opuesto `20d` o stop `2,0 * ATR20_prev` (`K40`).
3. `SWING_IBS_LONG_TREND`: `IBS[t-1] < 0,25` con filtro de tendencia `Close[t-1] > SMA200[t-1]`, largo en `Open[t]`, salida si `Close > High[t-1]`, máximo `5` días o stop `2,0 * ATR20_prev`.
4. `SWING_TOM_LONG`: ventana de cambio de mes (`últimos 2 + primeros 2` días hábiles del mes calendario), sólo comprado, unidad de riesgo y stop `2,0 * ATR20_prev`.
5. `SWING_VOL_EXP_CONT`: compresión `ATR5[t-2]/ATR20[t-2] < 0,75` seguida de impulso `|r1[t-1]| > 0,75 * ATR20[t-1]`, entrada en `Open[t]` en dirección del impulso, horizonte máximo `5` días o stop `2,0 * ATR20_prev`.

Pruebas BH (`q <= 0,10`):
1. `MOTOR_SWING_CME_WF`: cartera walk-forward anual (`DESC+REP < Y`, orígenes `2014..2026`), elegibles `fric_r_med <= 0,05`, `n_ops >= 25`, `t_IS >= 1,0`, `>= 55%` años positivos, selección causal greedy decorrelacionada (`|corr| <= 0,30` cartera / `<= 0,45` miembro, topes `2/inst`, `3/clase`, `4/mecanismo`, `K_max = 12`, pesos `1/vol`), `50` placebos de signo diario por bloques (`p_placebo_wf`) y evaluación en FTMO Swing 100K (`_mc_ftmo_100k`, `0,5x`).
2. `MARGINAL_CONTRIB_CARRIL2`: mezcla `50/50` a igual volatilidad de `MOTOR_SWING_CME_WF` + `Carril2_Sell16` en `2014–2026-09 DESC+REP`, midiendo correlación diaria, mejora de Sharpe, `%` de meses positivos, reducción de rachas negativas y `EV/mes` FTMO Swing 100K (`0,5x`).

Criterio de confirmación (`CONFIRMA`):
- `MOTOR_SWING_CME_WF` logra `q_BH <= 0,10`, `Sharpe_OOS_DR >= 0,55`, `p_placebo_wf <= 0,10` y `ev_mes > 0` en FTMO Swing 100K (`0,5x`), **O**
- `MARGINAL_CONTRIB_CARRIL2` logra `q_BH <= 0,10`, `|corr_diaria| < 0,30` contra `Carril2_Sell16`, Sharpe combinado `>` `Carril2_Sell16` solo en igual ventana, `% meses +` mejor o igual, y mayor `EV/mes` FTMO Swing 100K (`0,5x`).

## Justificación económica
Los estudios previos demostraron que los futuros CME de índices en M1 intradía sufren por fricción relativa y alta correlación entre índices. Pasar a marco `D1` con stop `2,0 * ATR20` baja la fricción bajo `5%` de `R` y permite explotar primas estructurales ortogonales en bonos (`ZB/ZN`), metales (`GC/SI/HG`), energía (`CL/NG`) y divisas (`6E/6B`), complementando la pata confirmada `Carril2_Sell16` de reversión en renta variable US para estabilizar retiros mensuales en cuentas prop Swing.

## Cómo podría refutarse
- Que los `5` mecanismos `D1` en bonos, commodities, metales y divisas no superen `t_IS >= 1,0` ni el filtro de fricción, o que su walk-forward causal quede debajo de `Sharpe 0,55` y no supere los placebos (`p_placebo_wf > 0,10`).
- Que el aporte marginal sobre `Carril2_Sell16` reduzca el Sharpe o el `EV/mes` neto en FTMO Swing 100K bajo contracción `0,5x`.
