# FABRICA_PRIMAS_PROP: Fábrica Modular de Primas Económicas Ortogonales para Props (pre-registro, 2026-12-06)

Estado: PRE-REGISTRO — **Etapa EF2/EF3**. Evalúa estrictamente `DESC` y `REP` de A5 (`2006-01-01 → 2026-09-30`, foco conjunto `2011–2026-09`) sobre `17` activos descargados limpios de Yahoo Finance (`7` pares FX G10 + `10` ETFs macro/bonos/commodities/equity) más `11` futuros CME reales de `data/m1nt8` (`ES, NQ, GC, SI, HG, CL, NG, ZB, ZN, 6E, 6B`). **`HOLDOUT A5` y sesiones `>= 2026-10-01` permanecen estrictamente SELLADOS (`NaN` / excluidos).** Familia `FABRICA_PRIMAS_PROP` (padres `MOTOR_SWING_MULTIACTIVO_PROP`, `FX_MACRO_FIX_20Y`, `TESOROS_FIN_DE_MES`). **Pruebas:** `2` (`CANASTA_NUEVAS_PRIMAS_DR` y `CARTERA_MAESTRA_PROP_ORTOGONAL`), BH `q <= 0,10`.
- North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- Pedido del usuario (2026-12-06): implementar los `3` bloques del generador de estrategias de baja correlación con curva estable orientadas a props, reutilizando bloques extraídos de EdgeLab (`edgelab/metasimu/bloques_transferidos.py`), AlgoCloud SCORES y SQX STOP D1.

Cambio respecto a falla previa: ataca directamente las fallas previas del historial (`F-CRIPTO-FUNDING-CARRY-PIT`, `F-CARRIL2-NO-TRANSFIERE-FUERA-DE-ACCIONES`, `F-MOTOR-PROP-RETIROS`, `F-MINI-BUILDER-STOP-V4-NO-LANZAR`, `F-SQX-TSMOM-SP-D1`, `F-FUNDEDSYNC-SIN-VENTAJA`, `F-A20-NO-TRANSFIERE`, `F-VENDEDOR-FUNDEDSYNC-CURVAS-2022`):
- (1) **No** transfiere reglas de reversión `Carril 2` a FX/commodities (`F-CARRIL2-NO-TRANSFIERE-FUERA-DE-ACCIONES`) ni usa carry puro de funding rate cripto (`F-CRIPTO-FUNDING-CARRY-PIT`) ni reglas intradía M1/H1 genéricas (`F-MOTOR-PROP-RETIROS`, `F-MINI-BUILDER-STOP-V4-NO-LANZAR`).
- (2) **No** realiza selección ruidosa por activo individual en walk-forward (`MOTOR_SWING_MULTIACTIVO_PROP`, `F-SQX-TSMOM-SP-D1`): cada bloque nuevo agrupa una **prima económica completa** con pesos fijos `1/vol` sin optimizar parámetros finos, usando únicamente bloques extraídos validados (`reglas_d1_transferidas`, `_xsec_pesos_normalizados`, `XSEC_AC_*`, `SQX_STOP_*`, CTA no-equity y flujos de calendario).
- (3) Incorpora un tamiz anti-ruido específico de prop en `DESC`: sobrevivencia a costos **`2x`**, placebo de bloques de signo (`50` corridas), **`|corr_cola_izq_5pct| <= 0,25`** contra el ancla `Carril2_Sell16` en sus peores días, topes duros de concentración (`<= 25%` por clase) y medición directa en simulador prop `K28` (`FTMO Swing 100K` + `Lucid 50K/150K`) bajo contracción `0,5x`.

Antecedentes:
- `python tools/antecedentes.py "fabrica primas prop ortogonales carry fx calendario tesoros cross sectional commodities" --familia FABRICA_PRIMAS_PROP`
- `docs/research/censo_prop_swing_intradia_20261206/RESULTADO.md` (baseline `A_Solo_Carril2` y `D_Hibrida_70_30` con `N_eff = 4,6`).
- `edgelab/metasimu/bloques_transferidos.py` (`reglas_d1_transferidas` de SQX y scores cross-sectional de AlgoCloud).
- `docs/research/tesoros_fin_de_mes_20261130/RESULTADO.md` y `docs/research/fx_macro_fix_20261127/RESULTADO.md`.

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v6 — §0–§9:
- K33/K34: fricción canónica única vía `edgelab/costos.py` (`friccion_rt_puntos(inst, "base")`) para CME. **Autorización explícita K33:** costos `ESTIMADO` en `config/costos/costos_canonicos.json` para `EMD, SI, HG, CL, NG, ZB, ZN` (dentro de `costos.estimados_permitidos`), más fricción declarada para **FX G10 spot** (`4 bps` base / `8 bps` estrés `2x`) y **ETFs macro/equity** (`3 bps` base / `6 bps` estrés `2x`) sobre cada rotación diaria neta.
- K28/K36: causalidad estricta `shift(1)` (señal conocida al cierre `t-1` opera retorno `t`) verificada en pruebas unitarias; evaluación en props vía simuladores calibrados `cartera_operativa_20261127._mc_ftmo_100k` y `cartera_lucid._sim_cuenta`.
- K51/K32: pre-registro committeado antes de contar `2` pruebas en `TRIAL_REGISTRY_GLOBAL.jsonl`; `HOLDOUT A5` y `>= 2026-10-01` estrictamente sellados (`NaN`).

Potencia previa: no abre `HOLDOUT A5`. En `2011–2026-09` (`DESC+REP`, `~141` meses hábiles A5), `SE_sharpe = sqrt(12 / 141) ≈ 0,292`, MDE (`80%` potencia, `m = 2` BH) `≈ 0,82` de Sharpe anualizado. En `2020–2026-09` (`~60` meses `DESC+REP` con intradía), `SE ≈ 0,447`.

Diagnóstico de mecanismo: `5` familias económicas ortogonales congeladas (cero grilla):
1. `FAM_CALENDARIO_FLUJOS`: canasta `1/vol` de (a) Fin de mes en Tesoros sólo comprador (`ZB, ZN` + `SHY, IEI, IEF, TLT`, últimos `3` días hábiles), (b) Pre-Feriado EE. UU. en renta variable (`SPY, QQQ, ES, NQ`, víspera de feriados bursátiles US), y (c) Rebalanceo de fin de trimestre en bonos (`TLT, IEF, ZB, ZN`, últimos `3` días hábiles de mar/jun/sep/dic).
2. `FAM_XSEC_FX_G10`: ranking L/S semanal neutral al USD (`k=2` largos / `2` cortos en `7` pares G10 vs USD) combinando los `3` scores extraídos de AlgoCloud (`XSEC_AC_ROC`, `XSEC_AC_LINREG_SLOPE`, `XSEC_AC_REL_STRENGTH`) vía `_xsec_pesos_normalizados` (`4 bps` base).
3. `FAM_XSEC_CME_NO_EQ`: ranking L/S semanal (`k=2` / `2`) en los `9` futuros CME no-equity (`GC, SI, HG, CL, NG, ZB, ZN, 6E, 6B`) con los `3` scores AlgoCloud y fricción canónica K34.
4. `FAM_SQX_BLOQUES_NO_EQ`: canasta `1/vol` de los `4` bloques simétricos D1 extraídos de SQX/AlgoCloud (`SQX_STOP_BB_HL_LS`, `SQX_STOP_KC_ATR_LS`, `SQX_STOP_NR7_BO_LS`, `SQX_STOP_RANGE_BO_LS` vía `reglas_d1_transferidas(..., solo_habilitados=False)`) sobre los `9` futuros CME no-equity.
5. `FAM_CTA_TREND_NO_EQ_FX`: tendencia multi-horizonte (`21/63/126/252d`, rebalanceo semanal `5d`, `1/vol`) en los `9` futuros CME no-equity + `7` pares FX G10.

Tamizado causal (`DESC` únicamente): sobrevive la familia que cumpla `Sh_DESC > 0,15`, `Sh_2x_DESC > 0` y `|corr_cola_izq_5pct_DESC| <= 0,25` contra `Carril2_Sell16`.

Pruebas BH (`q <= 0,10`):
1. `CANASTA_NUEVAS_PRIMAS_DR`: canasta `1/vol` de las familias que superan el tamizado causal en `DESC`, medida en `2011–2026-09` `DESC+REP` (`Sharpe`, `t`, `q_BH`, `p_placebo`, estrés `2x`).
2. `CARTERA_MAESTRA_PROP_ORTOGONAL`: integración `1/vol` + topes (`<= 25%` por clase) + creencias conservadoras en vivo (`0,35–0,50`) con las patas base de EdgeLab (`Carril2_Sell16`, `Global_VolComp_M1DK`, `RP_Canasta_InvVol`, `CME_Div10`), midiendo `N_eff`, `corr_cola_izq_5pct`, `% meses +`, peor racha, y mejora de `EV/mes` y `Q_DLL` en `FTMO Swing 100K` y `Lucid 50K/150K` (`0,5x`).

Criterio de confirmación (`CONFIRMA`):
- `CANASTA_NUEVAS_PRIMAS_DR` logra `q_BH <= 0,10`, `Sharpe_DR >= 0,60`, `p_placebo <= 0,10` y `Sharpe_2x_DR >= 0,40`, **Y/O**
- `CARTERA_MAESTRA_PROP_ORTOGONAL` logra `q_BH <= 0,10`, eleva `N_eff` respecto a `D_Hibrida_70_30` (`> 4,6`), y bajo creencias vivas (`Base_10x`) mejora el `EV/mes` o reduce `Q_DLL` respecto a `D_Hibrida_70_30` y `A_Solo_Carril2` en `FTMO Swing 100K`.

## Justificación económica
Reemplazar la búsqueda de reglas técnicas sueltas por un ensamblador modular de primas económicas estructuralmente ortogonales (flujos institucionales de calendario, cross-sectional G10/commodities, bloques SQX/AlgoCloud fuera de índices US y CTA no-equity) permite construir carteras con correlación normal y de cola izquierda cercana a cero frente al núcleo swing en acciones (`Carril 2`), elevando la estabilidad mensual exigida por las cuentas prop.

## Cómo podría refutarse
- Que menos de `2` de las `5` familias pasen el tamizado `DESC` (`Sh_DESC > 0,15`, `Sh_2x > 0`, `|corr_cola_izq| <= 0,25`), o que `CANASTA_NUEVAS_PRIMAS_DR` no supere al placebo (`p_placebo > 0,10`).
- Que sumar las familias sobrevivientes no mejore `N_eff`, `Q_DLL` ni `EV/mes` frente a `D_Hibrida_70_30` en los simuladores prop.
