# FABRICA_PRIMAS_PROP_V2: Tanda 2 de Primas Económicas Ortogonales para Props (pre-registro, 2026-12-06)

Estado: PRE-REGISTRO — **Etapa EF2/EF3**. Evalúa estrictamente `DESC` y `REP` de A5 (`2006-01-01 → 2026-09-30`, foco conjunto `2011–2026-09`) sobre `28` activos limpios de Yahoo Finance (`7` pares FX G10 + `21` ETFs macro/sectores/crédito en `adjclose`) más `2` futuros CME de `data/m1nt8` (`SI`, `CL` y `GC`). **`HOLDOUT A5` y sesiones `>= 2026-10-01` permanecen estrictamente SELLADOS (`NaN` / excluidos).** Familia `FABRICA_PRIMAS_PROP_V2` (padres `FABRICA_PRIMAS_PROP`, `MACRO_RISK_PREMIA`). **Pruebas:** `2` (`CANASTA_V2_NUEVAS_DR` y `CARTERA_MAESTRA_PROP_V2`), BH `q <= 0,10`.
- North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- Pedido del usuario (2026-12-06): seguir sumando familias de estrategias validadas y poco correlacionadas para estabilizar la cartera orientada a props.

Cambio respecto a falla previa: incorpora explícitamente los antecedentes y refutaciones (`F-CRIPTO-FUNDING-CARRY-PIT`, `F-CRASH-VIX-INVERTIDA-REFUTADO`, `F-BONOS-ROTACION-SWING-SPREAD`, `F-BONOS-ROTACION-SWING-SPREAD-B`, `F-FLUJOS-INST-20Y`, `F-CARRIL2-NO-TRANSFIERE-FUERA-DE-ACCIONES`, `F-MOTOR-PROP-RETIROS` y las familias descartadas de V1):
- (1) **No** repite momentum semanal FX G10 (`FAM_XSEC_FX_G10` en V1 dio `Sh = -0,923`), sino reversión a la media corta cross-sectional (`-RSI(5)` AlgoCloud + `-r5d`, rebalanceo `3d`, neutral al USD); ni repite reversión `Carril 2` sobre FX/commodities ni rotación lineal diaria de bonos sin banda muerta (`F-BONOS-ROTACION-SWING-SPREAD-B`) ni filtros de crash VIX (`F-CRASH-VIX-INVERTIDA-REFUTADO`) ni oro overnight (`F-FLUJOS-INST-20Y`).
- (2) Usa `5` mecanismos económicos distintos aún no explotados en `CARTERA_MAESTRA_PROP`: (a) reversión transversal FX G10 (`3d`), (b) neutral de sectores Low-Vol / BAB en los `9` SPDR (`21d`), (c) rotación de crédito Flight-to-Quality (`HYG/LQD` → `TLT/IEF`, `5d`), (d) estacionalidad física calendario de metales y energía (`GC/SI/GLD` y `CL`), y (e) Dual Momentum Global mensual (`SPY/QQQ/EFA/EEM/GLD/TLT` contra efectivo `SHY`).
- (3) Todos los ETFs comprados se miden en **exceso de efectivo** (`K66`: `r_etf - rf_diaria`), con tamiz causal `DESC` (`Sh > 0,15`, `Sh_2x > 0`, `|corr_cola_izq_5%| <= 0,25` contra `Carril2_Sell16`) y evaluación directa en `FTMO Swing 100K` y `Lucid 50K/150K` (`K28`).

Antecedentes:
- `python tools/antecedentes.py "reversion cross sectional fx g10 carry commodities estacionalidad curva bonos credit spread" --familia FABRICA_PRIMAS_PROP_V2`
- `docs/research/fabrica_primas_prop_20261206/RESULTADO.md` (`V1 CONFIRMA`: `FAM_CALENDARIO_FLUJOS` con `Sh = 1,043`, `cola 5% = -0,0508`).
- `docs/research/macro_risk_premia_20261127/RESULTADO.md` (`RP2_Sector_BAB_LowBeta` como diversificador limpio).

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v6 — §0–§9:
- K33/K34: fricción canónica única `edgelab/costos.py` (`GC`, y autorización explícita K33 para `SI`, `CL` en estado `ESTIMADO` dentro de `costos.estimados_permitidos`), más K33 declarado para **FX G10** (`4 bps` base / `8 bps` estrés `2x`) y **ETFs** (`3 bps` base / `6 bps` estrés `2x`).
- K28/K36/K66: causalidad `shift(1)` estricta y retorno de ETFs medido en exceso de tasa libre de riesgo diaria (`risk_free_dtb3_prev / 25200`).
- K51/K32: pre-registro committeado antes de contar `2` pruebas en `TRIAL_REGISTRY_GLOBAL.jsonl`; `HOLDOUT A5` y `>= 2026-10-01` estrictamente sellados (`NaN`).

Potencia previa: no abre `HOLDOUT A5`. En `2011–2026-09` (`DESC+REP`, `~141` meses hábiles A5), `SE_sharpe = sqrt(12 / 141) ≈ 0,292`, MDE (`80%` potencia, `m = 2` BH) `≈ 0,82` de Sharpe anualizado. En `2020–2026-09` (`~60` meses `DESC+REP` con intradía), `SE ≈ 0,447`.

Diagnóstico de mecanismo: `5` familias nuevas congeladas (cero grilla paramétrica):
1. `FAM_XSEC_FX_G10_MEANREV`: L/S USD-neutral (`k=2` / `2`, rebalanceo `3d`) sobre los `7` pares FX G10 usando `-RSI(5)` AlgoCloud + `-r5d` vía `_xsec_pesos_normalizados` (`4 bps` base / `8 bps` `2x`).
2. `FAM_XSEC_SECTORES_BAB`: L/S neutral al mercado (`k=3` sectores menor `vol63` largos / `3` mayor `vol63` cortos, pesos `1/vol63`, rebalanceo `21d`) sobre los `9` SPDR (`XLE, XLF, XLI, XLK, XLP, XLU, XLV, XLY, XLB`) (`3 bps` base / `6 bps` `2x`).
3. `FAM_CREDITO_FTQ_ROTACION`: rotación semanal (`5d`) por régimen de spread de crédito `HYG/LQD` vs `SMA63`: arriba mantiene `HYG` (exceso de caja), debajo rota a `50% TLT + 50% IEF` (exceso de caja), `3 bps` base / `6 bps` `2x`.
4. `FAM_ESTAC_METALES_ENERGIA`: estacionalidad física calendario (largo `GC, SI, GLD` en `ago, dic, ene`; largo `CL` en `feb–may`; neutro el resto, pesos causales `1/vol`, costos canónicos CME + `3 bps` `GLD`).
5. `FAM_GLOBAL_DUAL_MOM`: Dual Momentum mensual (`21d`, lookback `126d`) sobre `{SPY, QQQ, EFA, EEM, GLD, TLT}`: top-2 en exceso sobre `SHY`, operados sólo si superan a `SHY` (caso contrario efectivo = exceso `0`), `1/vol` causal (`3 bps` base / `6 bps` `2x`).

Pruebas BH (`q <= 0,10`):
1. `CANASTA_V2_NUEVAS_DR`: canasta `1/vol` de las familias de Tanda 2 que aprueban el tamizado `DESC` (`Sh > 0,15`, `Sh_2x > 0`, `|corr_cola_izq_5%| <= 0,25`), medida en `2011–2026-09` `DESC+REP`.
2. `CARTERA_MAESTRA_PROP_V2`: integra `FAM_CALENDARIO_FLUJOS` (V1) + sobrevivientes de V2 + patas base (`Carril2_Sell16`, `Global_VolComp_M1DK`, `RP_Canasta_InvVol`, `CME_Div10`) con topes `<= 25%` por clase y creencias conservadoras en vivo, midiendo `N_eff`, `% meses +`, peor racha, `Q_DLL` y `EV/mes` frente a `A_Solo_Carril2`, `D_Hibrida_70_30` y `CARTERA_MAESTRA_V1`.

Criterio de confirmación (`CONFIRMA`):
- `CANASTA_V2_NUEVAS_DR` logra `q_BH <= 0,10`, `Sharpe_DR >= 0,55`, `p_placebo <= 0,10` y `Sharpe_2x_DR >= 0,35`, **Y/O**
- `CARTERA_MAESTRA_PROP_V2` logra `q_BH <= 0,10`, eleva `N_eff` respecto a `CARTERA_MAESTRA_V1` (`> 4,13`), y en `Base_10x` mejora `P(cobro)`/`EV/mes` o reduce `Q_DLL` en `FTMO Swing 100K` frente a `D_Hibrida_70_30` y `CARTERA_MAESTRA_V1`.

## Justificación económica
Sumar primas no correlacionadas entre sí (reversión de divisas a corto plazo, factor defensivo Low-Beta en sectores US, rotación defensiva por estrés de crédito, estacionalidad física de commodities y momentum global con filtro de efectivo) permite acercar `N_eff` hacia `6–8` fuentes independientes reales para estabilizar la curva mensual bajo reglas de drawdown prop.

## Cómo podría refutarse
- Que menos de `2` familias de Tanda 2 aprueben el tamiz `DESC` (`Sh > 0,15`, `Sh_2x > 0`, `|corr_cola| <= 0,25`) o no superen el placebo (`p_placebo > 0,10`).
- Que su incorporación no aumente `N_eff` ni mejore las métricas prop (`EV/mes`, `Q_DLL`) frente a `CARTERA_MAESTRA_V1`.
