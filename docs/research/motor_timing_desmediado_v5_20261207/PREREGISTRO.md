# MOTOR_TIMING_DESMEDIADO_V5: Motor Multi-Activo Frecuente con Señal de Timing Desmediada (pre-registro, 2026-12-07)

Estado: PRE-REGISTRO — **Etapa EF2/EF3**. Evalúa estrictamente `DESC` y `REP` de A5 (`2011–2026-09`) exclusivamente sobre datos locales auditados (`data/m1nt8/`: `14` futuros CME `ES, NQ, YM, RTY, EMD, GC, SI, HG, CL, NG, ZB, ZN, 6E, 6B` + `cboe_volatility_daily.parquet`; más `data/fabrica_primas_prop/`: `21` ETFs macro/sector/crédito + `7` FX G10). **`HOLDOUT A5` y sesiones `>= 2026-10-01` permanecen estrictamente SELLADOS (`NaN` / excluidos).** Familia `MOTOR_TIMING_DESMEDIADO_V5` (padres `MOTOR_V3`, `FABRICA_FRECUENTE_PROP_V4`, `META_SIMULADOR_EDGELAB_V2`). **Pruebas:** `2` (`MOTOR_V5_TIMING_DESM_DR` y `CARTERA_MAESTRA_PROP_V5`), BH `q <= 0,10`.
- North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- Pedido del usuario (2026-12-07): continuar revisando las herramientas del repositorio para sumar más estrategias validadas que operen seguido.

Cambio respecto a falla previa: ataca directamente la hipótesis abierta (`PISTA_VIVA`) documentada en `MOTOR_V3` (`docs/research/motor_v3_20261130/RESULTADO.md`, `F-MOTOR-V3-TOPES-Y-TIMING-PERSISTENTE`) y las lecciones de `V1–V4` (`F-FRECUENCIA-POR-SELECCION`, `F-MOTOR-PROP-RETIROS`, `F-MOTOR-SWING-PROP`, `F-METASIMU-V2-HOLDOUT-CONFIRMA-EN-EXCESO`, `F-METASIMU-FUTUROS-D1-SIN-H1`):
- (1) En `MOTOR_V3`, elegir estrategias por `t` de `timing` (`V3-M`) logró **`timing = 1,29` (`t = 4,47`)** en `16` orígenes OOS, pero el retorno total cayó porque esas reglas perdían en exposición media pasiva. Este experimento opera por primera vez la **señal desmediada estrictamente causal**: `pos_desm[t] = pos[t] - mean_expansiva_causal(pos[:t])`, capturando únicamente la oscilación de timing y operando **~100% de los días hábiles** (mucho más frecuente que reglas dispersas de eventos).
- (2) Frente a `V4` (donde operar futuros CME intradía `M1` de alta rotación sucumbió a la fricción real K34/K33), `V5` opera sobre **42 series D1** con ejecución causal estricta (`open[i+1]` en OHLC, `close[i+1]` en ETFs vía `backtest_single_v2`), en exceso de caja `K66` y bajo estrés `2x`.
- (3) Excluye explícitamente las `4` familias de `Carril 2` (`D7, TOM, TURN_TUE, IBS`) sobre activos `Equity` US (`ES, NQ, YM, RTY, EMD, SPY, QQQ, XL*`) para garantizar independencia estructural y mantiene el tamiz ortogonal `DESC` (`Sh > 0,15`, `Sh_2x > 0`, `|corr_cola_izq_5%| <= 0,25`, `|corr_normal_DESC| <= 0,30`).

Antecedentes:
- `python tools/antecedentes.py "intradia alta frecuencia m15 h1 rr negativo sl tp swing multiactivo prop" --familia MOTOR_TIMING_DESMEDIADO_V5`
- `docs/research/motor_v3_20261130/RESULTADO.md` (`F-MOTOR-V3-TOPES-Y-TIMING-PERSISTENTE`: `V3-M` `timing = 1,29`, hipótesis de señal desmediada).
- `docs/research/fabrica_frecuente_prop_v4_20261206/RESULTADO.md` (`V4 CONFIRMA`: `FAM_BONOS_METALES_MOM_ACTIVO` al `93,0%` de días activos).

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v6 — §0–§9:
- K33/K34: fricción canónica única `edgelab/costos.py` (`ES, NQ, YM, RTY, GC`, y autorización explícita K33 para `EMD, SI, HG, CL, NG, ZB, ZN, 6E, 6B` en estado `ESTIMADO` dentro de `costos.estimados_permitidos`), más K33 declarado para **FX G10** (`4 bps` base / `8 bps` `2x`) y **ETFs** (`3 bps` base / `6 bps` `2x`).
- K28/K36/K66: causalidad `shift(1)` estricta y retorno de ETFs medido en exceso de tasa libre de riesgo diaria (`risk_free_dtb3_prev / 25200`).
- K51/K32: pre-registro committeado antes de contar `2` pruebas en `TRIAL_REGISTRY_GLOBAL.jsonl`; `HOLDOUT A5` y `>= 2026-10-01` estrictamente sellados (`NaN`).

Potencia previa: no abre `HOLDOUT A5`. En `2011–2026-09` (`DESC+REP`, `~141` meses hábiles A5), `SE_sharpe = sqrt(12 / 141) ≈ 0,292`, MDE (`80%` potencia, `m = 2` BH) `≈ 0,82` de Sharpe anualizado. En `2020–2026-09` (`~60` meses `DESC+REP` con intradía), `SE ≈ 0,447`.

Diagnóstico de mecanismo: `2` variantes walk-forward congeladas (cero grilla paramétrica) sobre universo de `42` series D1 (`14` futuros CME + `21` ETFs + `7` FX G10) con reglas fechadas simétricas de `generador_v2`, posición desmediada causal (`min_periods=60`, `shift(1)`), selección anual Top-`10` por `t` en exceso de caja con topes `<= 2` por activo y `<= 4` por arquetipo:
1. `FAM_MOTOR_TIMING_DESM_ALL`: selección Top-10 multi-activo (`~42` activos, excluyendo `D7/TOM/TURN_TUE/IBS` en `Equity` US).
2. `FAM_MOTOR_TIMING_DESM_NO_EQ`: selección Top-10 restringida a activos no accionarios (`Commodities, Rates, Credit, FX` + `GLD/TLT/IEF/SHY/HYG/LQD/DBC`), cero exposición a índices US.

Pruebas BH (`q <= 0,10`):
1. `MOTOR_V5_TIMING_DESM_DR`: canasta `1/vol` causal (desde `DESC`) de las variantes `V5` que aprueban el tamizado ortogonal `DESC` (`Sh > 0,15`, `Sh_2x > 0`, `|corr_cola_izq_5%| <= 0,25`, `|corr_normal_DESC| <= 0,30`), medida en `2011–2026-09` `DESC+REP`.
2. `CARTERA_MAESTRA_PROP_V5`: integra patas base (`Carril2_Sell16`, `Global_VolComp_M1DK`, `RP_Canasta_InvVol`, `CME_Div10`) + sobrevivientes ortogonales `V1+V2+V4` (`FAM_CALENDARIO_FLUJOS`, `FAM_CREDITO_FTQ_ROTACION`, `FAM_ESTAC_METALES_ENERGIA`, `FAM_BONOS_METALES_MOM_ACTIVO`) + sobrevivientes `V5` con tope `<= 25%` por clase, midiendo `N_eff`, `Q_DLL` y `EV/mes` frente a `CARTERA_MAESTRA_V4`.

Criterio de confirmación (`CONFIRMA`):
- `MOTOR_V5_TIMING_DESM_DR` logra `q_BH <= 0,10`, `Sharpe_DR >= 0,50`, `p_placebo <= 0,10` y `Sharpe_2x_DR >= 0,30`, **Y/O**
- `CARTERA_MAESTRA_PROP_V5` logra `q_BH <= 0,10`, eleva `N_eff > 4,57` (respecto a `MAESTRA_V4`), y en `Base_10x` reduce `Q_DLL` respecto a `CARTERA_MAESTRA_V4` (`< 0,340`) o mejora `EV/mes` / `P(cobro)` en `FTMO 100K` o `Lucid 50K`.

## Justificación económica
Desmediar causalmente la posición (`pos - E_causal[pos]`) elimina el sesgo estructural largo/corto y convierte cualquier mecanismo de timing en una fuente pura de ajuste dinámico neutral en exposición media que opera ~`100%` de los días hábiles, aportando flujo operativo continuo sin fricción intradía de micro-barras y sin colinealidad con `Carril2_Sell16`.

## Cómo podría refutarse
- Que la señal desmediada walk-forward pierda en `DESC+REP` neto (`Sh_1x < 0,50` o `Sh_2x < 0,30`), falle el placebo (`p_placebo > 0,10`) o exceda `|corr_normal_DESC| <= 0,30`.
- Que `CARTERA_MAESTRA_PROP_V5` no supere `N_eff > 4,57` ni mejore las métricas prop (`Q_DLL`, `EV/mes`, `P(cobro)`) frente a `CARTERA_MAESTRA_V4`.
