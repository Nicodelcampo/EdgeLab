# MOTOR_PROP_RETIROS: Motor Unificado Intradía `sin_overnight` Enfocado en Retiros de Props (pre-registro, 2026-12-06)

Estado: PRE-REGISTRO — EF2/EF3. Evalúa estrictamente `DESC` y `REP` de A5 (`2012-01-01 → 2026-09-29`, walk-forward OOS `2016–2026-09`) sobre `6` futuros CME en M1 real (`data/m1nt8`: `NQ, ES, YM, RTY, GC, CL`) y sobre la canasta base prop `DIVERSIFICADA10` (`2020–2026-09`). **`HOLDOUT A5` y sesiones `>= 2026-10-01` permanecen estrictamente SELLADOS (`NaN` / excluidos).** Familia nueva `MOTOR_PROP_RETIROS` (padres `MOTOR_MINI_BUILDER`, `META_SIMULADOR_EDGELAB`). **Pruebas:** `2` (`MOTOR_PROP_NUEVO_WF` y `MOTOR_PROP_UNIFICADO_ESTR10`), BH `q <= 0,10`.
- North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- Pedido del usuario (2026-12-06): diseñar un motor unificado enfocado en cuentas prop (alta frecuencia estable, baja racha sin ganancia y probabilidad/tasa de retiros mensual), combinando las mejores materias primas de EdgeLab (`MNQ_RTH_Gap_ATR_Template`, `AlgoCloud ENTRY_VOL/BO Shift=1`, `C2VZ Globex`, filtro `friccion/R <= 0,08`, selección decorrelacionada de `Cartera B` / `MetaSimu V3-T` y simulador K28 `cartera_lucid._sim_cuenta`).

Cambio respecto a falla previa: ataca directamente las causas de rechazo en familias intradía pasadas (`F-MINI-BUILDER-STOP-V4-NO-LANZAR`, `F-MOTOR-MINI-BUILDER-INTRADIA-REFUTA`, `F-ORB-EMA20-NQ-STOP-OPUESTO`, `F-SQX-CATALOGO-NO`, `F-GAP-Y-RUPTURA-PREVIO-M1`, `F-REELS-20261108`, `F-C2VZ-VENTAJA-NOCTURNA`, `F-AUDITORIA-UNIDADES-Y-VIEJAS`, `F-FRENO-DIARIO-NO`):
- (1) No usa reglas H1 genéricas ni SQX Builder en crudo; evalúa `5` arquetipos económicos explícitos con **stop estructural amplio** (`0,50–0,75 × ATR20_prev` o rango `ORB30` ampliado) exigiendo **`friccion_rt / stop_mediano <= 0,08`** en M1 real (`K40`/`K43`: prioridad conservadora SL > TP intrabarra y apertura fuera de stop).
- (2) Todo indicador/rango previo (`ATR20_prev`, `NR7_prev`, `vix9d_prev_close < vix_prev_close`) usa estrictamente valores cerrados hasta `t-1` (neutralizando `Shift=0`), con cierre `sin_overnight` (`16:40 ET` para RTH, `09:30 ET` para `C2VZ Globex`).
- (3) No rankea por `t` crudo ni fija frenos diarios de PnL (`F-FRENO-DIARIO-NO`): selecciona anualmente sólo en `DESC < año` con `prop_score` ajustado por frecuencia/peor día, topes de concentración (`<= 2` por activo, `<= 3` por familia, `corr <= 0,35` cartera / `<= 0,55` pares) y evalúa directamente en `cartera_lucid._sim_cuenta` (`ev_por_mes`, `p_ganar`, `dias`, rachas).

Antecedentes:
- `python tools/antecedentes.py "motor prop retiros intradia sin overnight gap atr orb nr7 c2vz lucid" --familia MOTOR_PROP_RETIROS`
- `docs/research/cartera_lucid_20261125/` (`cartera_lucid.py`: reglas exactas `25K/50K/150K`, trailing EOD, DLL intradía, consistencia `40%`, retiro máximo).
- `docs/research/c2vz_intradia_20261130/RESULTADO.md` (`F-C2VZ-GLOBEX-SESION-CME`: bruto `+0,084 R`, positivo en 4 índices).
- `docs/research/regla_cartera_20261126/RESULTADO.md` (`F-REGLA-CARTERA-DECORRELACIONADA-B`: selección decorrelacionada reduce caída intradía `-35%`).
- `C:\StrategyQuantX145\user\settings\StrategyTemplates\MNQ_RTH_Gap_ATR_Template.sqx` y `CustomBlocksImport.xml` (`lc NR7 Breakout`, `Order Breakout High/Low`).

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v6 — §0–§9:
- K33/K34: fricción canónica `edgelab/costos.py` (`NQ`, `ES`, `YM`, `RTY`, `GC`, y `CL` dentro de `costos.estimados_permitidos` por spread estimado); reporte bruto y neto en unidad `R` sobre el stop inicial.
- K28/K40/K43: evaluador M1 conservador (`evaluar_celdas_prop_m1`) + evaluador de cuentas ya calibrado `tools/cartera_lucid.py::_sim_cuenta` (sin simulador nuevo sin calibración).
- K51/K32: pre-registro committeado antes de contar `2` pruebas en `TRIAL_REGISTRY_GLOBAL.jsonl`; `HOLDOUT A5` y `>= 2026-10-01` sellados (`NaN`).

Potencia previa: no abre `HOLDOUT A5`. Sobre `2016–2026-09` en `DESC+REP` (`~98` meses hábiles A5 OOS de `MOTOR_PROP_NUEVO_WF`), `SE_sharpe = sqrt(12 / 98) ≈ 0,350`, MDE (`80%` potencia, `m = 2` BH) `≈ 0,98` de Sharpe anualizado (y `MDE ≈ 0,10 R` en operaciones con `N > 1.000`). En el cruce `2020–2026-09` con `DIVERSIFICADA10` (`~62m` `DESC+REP`), `SE ≈ 0,44`.

Diagnóstico de mecanismo: grilla acotada sin optimización continua (`5` arquetipos fijos × `6` instrumentos = `30` celdas evaluadas en M1 real, luego filtradas causalmente cada año `< Y`):
1. `PROP_GAP_CONT_RTH`: `|Open_0930 - Close_prev_1600| > 0,35 * ATR20_prev` → entra `09:31 ET` en dirección del gap, `SL = 0,75 * ATR20_prev`, `TP = 1,50 * ATR20_prev`, flat `16:40 ET`.
2. `PROP_GAP_FADE_RTH`: `|gap| > 0,45 * ATR20_prev` → fade en `09:31 ET` hacia `Close_prev_1600`, `SL = 0,75 * ATR20_prev`, flat `16:40 ET`.
3. `PROP_ORB30_STOP`: rango `09:30–10:00 ET`, entrada `STOP` simétrica hasta `14:30 ET`, `SL = max(rango30, 0,50 * ATR20_prev)`, `TP = 2,0 * SL`, flat `16:40 ET`.
4. `PROP_NR7_STOP_RTH`: compresión `NR7_prev` (rango CME anterior mínimo de 7 sesiones), entrada `STOP` en `Open_0930 ± 0,30 * ATR20_prev` (`09:35–14:30 ET`), `SL = 0,75 * ATR20_prev`, `TP = 2,0 * SL`, flat `16:40 ET`.
5. `PROP_C2VZ_GLOBEX`: `vix9d_prev_close < vix_prev_close` → compra apertura `18:00 ET`, `SL = 0,50 * ATR20_prev`, flat `09:30 ET`.

Pruebas BH (`q <= 0,10`):
1. `MOTOR_PROP_NUEVO_WF`: cartera walk-forward anual (`DESC < Y`, evaluada OOS en `DESC+REP`), con `50` placebos de signo diario del proceso (`p_placebo_wf`) y métrica prop en `cartera_lucid._sim_cuenta` (`50K` y `150K`, `0,5x`).
2. `MOTOR_PROP_UNIFICADO_ESTR10`: `50% MOTOR_PROP_NUEVO_WF + 50% DIVERSIFICADA10` a igual volatilidad/riesgo en `DESC+REP` (`2020–2026-09`), midiendo correlación diaria, `Δev_por_mes` y reducción de meses negativos/planos.

Criterio de confirmación (`CONFIRMA`):
- `MOTOR_PROP_NUEVO_WF` logra `q_BH <= 0,10`, `Sharpe_OOS_DR >= 0,70`, `p_placebo_wf <= 0,10` y `ev_por_mes > 0` con `p_ganar >= 0,55` en `50K` (`0,5x`), **O**
- `MOTOR_PROP_UNIFICADO_ESTR10` logra `q_BH <= 0,10`, `corr_diaria < 0,35` contra `DIVERSIFICADA10`, mejora `ev_por_mes` (`0,5x`) y reduce el `%` de meses negativos/planos frente a `DIVERSIFICADA10` sola.

## Justificación económica
Las reglas `MNQ_RTH_Gap_ATR` y `NR7/ORB` con stop amplio (`friccion/R <= 0,08`) capturan asimetría de expansión direccional o cierre de brechas de apertura sin exposición nocturna, mientras que `C2VZ Globex` captura compresión de volatilidad implícita en horario nocturno. Combinar múltiples arquetipos e instrumentos (`NQ, ES, YM, RTY, GC, CL`) con selección causal decorrelacionada debería elevar la estabilidad mensual y el cobro esperado por mes bajo reglas estrictas de prop (*trailing DD* + *DLL intradía* + consistencia `40%`).

## Cómo podría refutarse
- Ninguna combinación decorrelacionada alcanza `Sharpe_OOS_DR >= 0,70` ni supera los placebos del proceso (`p_placebo_wf > 0,10`).
- Tras aplicar costos reales `K34` (`friccion_rt / stop`) y encogimiento `0,5x` en `cartera_lucid._sim_cuenta`, el `ev_por_mes` queda `<= 0` o no mejora a `DIVERSIFICADA10` sola.
