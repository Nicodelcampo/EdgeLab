# FABRICA_PRIMAS_PROP_V3: Tanda 3 de Primas Ortogonales sin Sesgo Equity para Props (pre-registro, 2026-12-06)

Estado: PRE-REGISTRO — **Etapa EF2/EF3**. Evalúa estrictamente `DESC` y `REP` de A5 (`2006-01-01 → 2026-09-30`, foco conjunto `2011–2026-09`) exclusivamente sobre datos ya descargados y auditados (`data/m1nt8/`: `ES`, `ZB`, `ZN`, `GC`, `SI`, `HG`, `CL`, `NG`, calendario `us_market_events_calendar_2006_2026.parquet`, `cboe_volatility_daily.parquet`; más `data/fabrica_primas_prop/`: `GLD` y `9` SPDR sectoriales en `adjclose`). **`HOLDOUT A5` y sesiones `>= 2026-10-01` permanecen estrictamente SELLADOS (`NaN` / excluidos).** Familia `FABRICA_PRIMAS_PROP_V3` (padres `FABRICA_PRIMAS_PROP_V2`, `FABRICA_PRIMAS_PROP`, `PRE_FOMC_LIMPIO_20Y`). **Pruebas:** `2` (`CANASTA_V3_NUEVAS_DR` y `CARTERA_MAESTRA_PROP_V3`), BH `q <= 0,10`.
- North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- Pedido del usuario (2026-12-06): seguir sumando familias de estrategias validadas sin sesgo direccional de acciones (`V3`) antes de evaluar el `HOLDOUT A5`.

Cambio respecto a falla previa: incorpora explícitamente los hallazgos de `V2` y los antecedentes/refutaciones (`F-EOD-MOM-M1-FRICCION`, `F-CRASH-VIX-INVERTIDA-REFUTADO`, `F-LIT-MACRO-CFD`, `F-BONOS-ROTACION-SWING-SPREAD-B`, `F-PRE-FOMC-LIMPIO-20Y`, `F-TENDENCIA-NO-EQUITY-MENSUAL`, `F-MACRO-RISK-PREMIA-20Y`):
- (1) En `V2`, `FAM_GLOBAL_DUAL_MOM` pasó `|corr_cola_izq_5%| <= 0,25` pero trajo correlación normal `0,5114` con `Carril2_Sell16`, elevando `Q_DLL` en FTMO (`0,322` vs `0,252` de `V1`). En `V3` se endurece el tamiz `DESC` agregando el filtro **`|corr_normal_DESC| <= 0,30`** contra `Carril2_Sell16` y se excluye `FAM_GLOBAL_DUAL_MOM` de `CARTERA_MAESTRA_PROP_V3` (manteniendo solo las patas verdaderamente ortogonales de `V1` y `V2`: `FAM_CALENDARIO_FLUJOS`, `FAM_CREDITO_FTQ_ROTACION`, `FAM_ESTAC_METALES_ENERGIA`).
- (2) Frente a `F-BONOS-ROTACION-SWING-SPREAD-B` (rotación lineal diaria de bonos sin banda muerta), el steepener `ZN-ZB` de `V3` usa paridad de volatilidad `vol30`, señales multi-horizonte `(21, 63, 126)` rebalanceadas cada `5d` y banda muerta `|sig| >= 0,33` para evitar rotación por ruido. No repite momentum de última media hora intradía (`F-EOD-MOM-M1-FRICCION`), filtros VIX invertidos (`F-CRASH-VIX-INVERTIDA-REFUTADO`) ni reglas simples de CFD (`F-LIT-MACRO-CFD`).
- (3) Usa `5` mecanismos económicos ortogonales con sesgo equity nulo o neutral al mercado: (a) empinamiento/aplanamiento de curva de tasas (`ZN` vs `ZB`), (b) momentum cross-sectional L/S en `5` commodities físicos CME (`GC, SI, HG, CL, NG`), (c) valor relativo en ratios de metales (`GC/HG` y `GC/SI`), (d) drift pre-FOMC (`market_days_to_next_fomc` en `{0, 1}`) sobre canasta multi-activo `1/vol` (`ES, ZB, GLD`), y (e) momentum cross-sectional L/S neutral al mercado en `9` sectores SPDR (`126d` excluyendo últimos `21d`).

Antecedentes:
- `python tools/antecedentes.py "curva tasas steepener commodities momentum cross sectional metales ratio fomc drift sectores momentum" --familia FABRICA_PRIMAS_PROP_V3`
- `docs/research/fabrica_primas_prop_20261206/RESULTADO.md` (`V1 CONFIRMA`: `FAM_CALENDARIO_FLUJOS` con `Sh = 1,043`, `cola 5% = -0,0508`).
- `docs/research/fabrica_primas_prop_v2_20261206/RESULTADO.md` (`V2 CONFIRMA`: `FAM_ESTAC_METALES_ENERGIA` `Sh_DR = 0,892`, `FAM_CREDITO_FTQ_ROTACION` `Sh_DR = 0,557`).

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v6 — §0–§9:
- K33/K34: fricción canónica única `edgelab/costos.py` (`ES`, `GC`, y autorización explícita K33 para `SI`, `HG`, `CL`, `NG`, `ZB`, `ZN` en estado `ESTIMADO` dentro de `costos.estimados_permitidos`), más K33 declarado para **ETFs** (`3 bps` base / `6 bps` estrés `2x`).
- K28/K36/K66: causalidad `shift(1)` estricta y retorno de ETFs medido en exceso de tasa libre de riesgo diaria (`risk_free_dtb3_prev / 25200`).
- K51/K32: pre-registro committeado antes de contar `2` pruebas en `TRIAL_REGISTRY_GLOBAL.jsonl`; `HOLDOUT A5` y `>= 2026-10-01` estrictamente sellados (`NaN`).

Potencia previa: no abre `HOLDOUT A5`. En `2011–2026-09` (`DESC+REP`, `~141` meses hábiles A5), `SE_sharpe = sqrt(12 / 141) ≈ 0,292`, MDE (`80%` potencia, `m = 2` BH) `≈ 0,82` de Sharpe anualizado. En `2020–2026-09` (`~60` meses `DESC+REP` con intradía), `SE ≈ 0,447`.

Diagnóstico de mecanismo: `5` familias nuevas congeladas (cero grilla paramétrica):
1. `FAM_CURVA_TASAS_STEEPENER`: par neutral en volatilidad `ZN` vs `ZB` (`21/63/126d`, rebalanceo `5d`, banda muerta `|sig| >= 0,33`), costos CME canónicos.
2. `FAM_COMMOD_XSEC_MOM`: ranking transversal L/S (`k=2` / `2`, rebalanceo `10d`, pesos `1/vol30`) sobre `{GC, SI, HG, CL, NG}` con score promedio `(r63/vol30 + r126/vol30)/2`, costos CME canónicos.
3. `FAM_METALES_RATIO_MACRO`: valor relativo entre pares `("GC", "HG")` y `("GC", "SI")` neutrales en volatilidad, según media móvil `63/126d` de la razón de precios (rebalanceo `5d`), costos CME canónicos.
4. `FAM_EVENTOS_FOMC_DRIFT`: calendario oficial `us_market_events_calendar_2006_2026.parquet`, entra al cierre `t` cuando `market_days_to_next_fomc` de `t+1` está en `{0, 1}`, pesos `1/vol30` en `(ES, ZB, GLD)` (con `GLD` en exceso de `rf`), costos CME + `3 bps` `GLD`.
5. `FAM_SECTORES_XSEC_MOM`: momentum cross-sectional L/S neutral al mercado (`k=3` / `3`, rebalanceo `21d`, pesos `1/vol63`) en los `9` SPDR con score `r126 - r21` (`3 bps` base / `6 bps` `2x`).

Pruebas BH (`q <= 0,10`):
1. `CANASTA_V3_NUEVAS_DR`: canasta `1/vol` causal (desde `DESC`) de las familias de Tanda 3 que aprueban el tamizado ortogonal `DESC` (`Sh > 0,15`, `Sh_2x > 0`, `|corr_cola_izq_5%| <= 0,25` y **`|corr_normal_DESC| <= 0,30`**), medida en `2011–2026-09` `DESC+REP`.
2. `CARTERA_MAESTRA_PROP_V3`: integra patas base (`Carril2_Sell16`, `Global_VolComp_M1DK`, `RP_Canasta_InvVol`, `CME_Div10`) + sobrevivientes estrictamente ortogonales de V1/V2 (`FAM_CALENDARIO_FLUJOS`, `FAM_CREDITO_FTQ_ROTACION`, `FAM_ESTAC_METALES_ENERGIA`, excluyendo `FAM_GLOBAL_DUAL_MOM`) + sobrevivientes de V3 con tope `<= 25%` por clase y creencias conservadoras en vivo, midiendo `N_eff`, `Q_DLL` y `EV/mes` frente a `CARTERA_MAESTRA_V2`.

Criterio de confirmación (`CONFIRMA`):
- `CANASTA_V3_NUEVAS_DR` logra `q_BH <= 0,10`, `Sharpe_DR >= 0,50`, `p_placebo <= 0,10` y `Sharpe_2x_DR >= 0,30`, **Y/O**
- `CARTERA_MAESTRA_PROP_V3` logra `q_BH <= 0,10`, eleva `N_eff > 4,56` (respecto a `CARTERA_MAESTRA_V2`), y en `Base_10x` reduce `Q_DLL` respecto a `CARTERA_MAESTRA_V2` (`< 0,322`) o mejora `EV/mes` / `P(cobro)` en `FTMO 100K` o `Lucid 50K`.

## Justificación económica
Incorporar primas estructurales independientes del ciclo direccional de renta variable estadounidense (pendiente de curva de tasas `ZN-ZB`, rotación relativa entre commodities físicos, razón oro/cobre y oro/plata, deriva pre-FOMC multi-activo y dispersión momentum intra-sectorial neutral) permite ampliar `N_eff` sin reintroducir correlación normal alta con `Carril2_Sell16` ni disparar el límite de pérdida diaria (`Q_DLL`) en evaluaciones prop.

## Cómo podría refutarse
- Que las `5` familias nuevas no superen el tamiz ortogonal `DESC` (`Sh > 0,15`, `Sh_2x > 0`, `|corr_cola_izq_5%| <= 0,25`, `|corr_normal_DESC| <= 0,30`) o pierdan el placebo (`p_placebo > 0,10`).
- Que la incorporación de los sobrevivientes `V3` no eleve `N_eff` por encima de `4,56` ni mejore el compromiso entre `Q_DLL` y `EV/mes` frente a `CARTERA_MAESTRA_V2`.
