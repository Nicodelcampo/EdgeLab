# FABRICA_FRECUENTE_PROP_V4: Tanda 4 de Estrategias Frecuentes Ortogonales para Props (pre-registro, 2026-12-06)

Estado: PRE-REGISTRO — **Etapa EF2/EF3**. Evalúa estrictamente `DESC` y `REP` de A5 (`2011–2026-09`) exclusivamente sobre datos locales auditados (`data/m1nt8/`: `GC`, `CL`, `ZB`, `ZN`, `6E`, `6B`, `cboe_volatility_daily.parquet`; más `data/fabrica_primas_prop/`: `7` FX G10 + `TLT, IEF, GLD, DBC, HYG, LQD, SHY` en `adjclose`). **`HOLDOUT A5` y sesiones `>= 2026-10-01` permanecen estrictamente SELLADOS (`NaN` / excluidos).** Familia `FABRICA_FRECUENTE_PROP_V4` (padres `FABRICA_PRIMAS_PROP_V3`, `FABRICA_PRIMAS_PROP_V2`, `MOTOR_PROP_RETIROS`). **Pruebas:** `2` (`CANASTA_V4_FRECUENTE_DR` y `CARTERA_MAESTRA_PROP_V4`), BH `q <= 0,10`.
- North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- Pedido del usuario (2026-12-06): sumar más estrategias validadas que operen seguido (con alta participación diaria/semanal) y probar relación riesgo/beneficio negativa (`SL > TP`) para cuentas prop.

Cambio respecto a falla previa: incorpora explícitamente las directivas y refutaciones previas (`F-FRECUENCIA-POR-SELECCION`, `F-MINI-BUILDER-STOP-V4-NO-LANZAR`, `F-MOTOR-PROP-RETIROS`, `F-MOTOR-SWING-PROP`, `F-CRASH-VIX-INVERTIDA-REFUTADO`, `F-RQ5-REGIMEN-ACTUAL` y `FABRICA_PRIMAS_PROP_V3`):
- (1) Frente a `F-FRECUENCIA-POR-SELECCION` y `F-MINI-BUILDER-STOP-V4-NO-LANZAR`, la frecuencia no proviene de seleccionar variantes de grillas viejas ni de generadores genéricos H1 STOP: cada una de las `5` familias nace de un mecanismo económico diseñado para operar seguido (`>= 50–100%` de días hábiles activos por año).
- (2) Frente a `F-MOTOR-PROP-RETIROS` y `V3` (donde estrategias muy esparsas de `~16` días/año dispararon `Q_DLL = 0,500` al escalarse por `1/std` incondicional), Tanda 4 exige operación frecuente real y reporta `% días activos` y `ops/mes`, evaluando además `2` mecanismos intradía `sin_overnight` con **RR negativo congelado (`SL = 1,50 * ATR20`, `TP = 0,75 * ATR20`, ratio `0,5:1`)** en futuros no-equity (`GC, ZB, ZN, 6E, 6B`) más la versión **no-equity** de la banda de ruido de Zarattini (`GC, CL, ZB, 6E`).
- (3) Mantiene el tamiz ortogonal duro de V3 en `DESC`: `Sh > 0,15`, `Sh_2x > 0`, `|corr_cola_izq_5%| <= 0,25` y `|corr_normal_DESC| <= 0,30` contra `Carril2_Sell16` (cero sesgo equity).

Antecedentes:
- `python tools/antecedentes.py "intradia alta frecuencia m15 h1 rr negativo sl tp swing multiactivo prop" --familia FABRICA_FRECUENTE_PROP_V4`
- `docs/research/FRECUENCIA_PROP_20261119.md` (directiva por mes y frecuencia alta para Lucid/FTMO).
- `docs/research/fabrica_primas_prop_v2_20261206/RESULTADO.md` (`CARTERA_MAESTRA_V2 CONFIRMA`).

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v6 — §0–§9:
- K33/K34: fricción canónica única `edgelab/costos.py` (`GC`, y autorización explícita K33 para `CL, ZB, ZN, 6E, 6B` en estado `ESTIMADO` dentro de `costos.estimados_permitidos`), más K33 declarado para **FX G10** (`4 bps` base / `8 bps` `2x`) y **ETFs** (`3 bps` base / `6 bps` `2x`).
- K40/K28/K66: salidas intradía `_ejecutar_salida_k40` (prioridad conservadora SL > TP intrabarra, `sin_overnight`), causalidad estricta (`shift(1)` / ventanas `< s`) y exceso de efectivo en ETFs (`risk_free_dtb3_prev / 25200`).
- K51/K32: pre-registro committeado antes de contar `2` pruebas en `TRIAL_REGISTRY_GLOBAL.jsonl`; `HOLDOUT A5` y `>= 2026-10-01` estrictamente sellados (`NaN`).

Potencia previa: no abre `HOLDOUT A5`. En `2011–2026-09` (`DESC+REP`, `~141` meses hábiles A5), `SE_sharpe = sqrt(12 / 141) ≈ 0,292`, MDE (`80%` potencia, `m = 2` BH) `≈ 0,82` de Sharpe anualizado. En `2020–2026-09` (`~60` meses `DESC+REP` con intradía), `SE ≈ 0,447`.

Diagnóstico de mecanismo: `5` familias frecuentes congeladas (cero grilla paramétrica):
1. `FAM_INTRA_ON_FADE_RRNEG`: intradía `M1` `sin_overnight` en `{GC, ZB, ZN, 6E, 6B}`; al primer minuto `>= 08:20 ET`, si el desplazamiento overnight desde el cierre RTH previo `>= 0,30 * ATR20_prev`, entra en contra con `SL = 1,50 * ATR20_prev`, `TP = 0,75 * ATR20_prev` (`RR 0,5:1` negativo) y cierre `15:00 ET` vía `_ejecutar_salida_k40`.
2. `FAM_INTRA_LONDON_FIX_FX`: intradía `M1` `sin_overnight` en `{6E, 6B}`; si el movimiento Londres-NY `03:00 → 08:30 ET` alcanza `>= 0,25 * ATR20_prev`, entra en `08:30 ET` en contra con `SL = 1,50 * ATR20_prev`, `TP = 0,75 * ATR20_prev` (`RR 0,5:1` negativo) y cierre `15:55 ET`.
3. `FAM_INTRA_NOISE_BAND_NO_EQ`: versión no-equity de banda de ruido Zarattini en `M1` `{GC, CL, ZB, 6E}`; `open_min` (`09:00 ET` CL; `08:30 ET` GC/ZB/6E) y `6` puntos de control (`+60..+210 min`), umbral causal = mediana de las `14` sesiones previas (`>= 10` válidas), entrada al minuto siguiente a favor de la ruptura con `SL = 1,0 * ATR20_prev` sin TP y cierre `15:55 ET`.
4. `FAM_BONOS_METALES_MOM_ACTIVO`: rotación cada `3d` sobre `{TLT, IEF, GLD, DBC, HYG, LQD}` en exceso sobre `rf`; promedio `(r21 - r21_SHY + r63 - r63_SHY)/2 > 0`, ponderado por `1/vol20` respecto al total `sum(1/vol20)` (exposición acotada `<= 1,0`, `3 bps` / `6 bps`).
5. `FAM_FX_G10_TREND_ACTIVO`: tendencia multi-horizonte rápida `(sign(r10) + sign(r21) + sign(r63))/3` cada `3d` en los `7` pares FX G10, pesos `1/vol20` normalizados por `sum(|1/vol20|)` (`4 bps` / `8 bps`).

Pruebas BH (`q <= 0,10`):
1. `CANASTA_V4_FRECUENTE_DR`: canasta `1/vol` causal (desde `DESC`) de las familias V4 que aprueban el tamizado ortogonal `DESC` (`Sh > 0,15`, `Sh_2x > 0`, `|corr_cola_izq_5%| <= 0,25`, `|corr_normal_DESC| <= 0,30`), medida en `2011–2026-09` `DESC+REP`.
2. `CARTERA_MAESTRA_PROP_V4`: integra patas base (`Carril2_Sell16`, `Global_VolComp_M1DK`, `RP_Canasta_InvVol`, `CME_Div10`) + sobrevivientes ortogonales `V1+V2` (`FAM_CALENDARIO_FLUJOS`, `FAM_CREDITO_FTQ_ROTACION`, `FAM_ESTAC_METALES_ENERGIA`) + sobrevivientes frecuentes `V4` con tope `<= 25%` por clase, midiendo `N_eff`, `Q_DLL` y `EV/mes` frente a `CARTERA_MAESTRA_V2`.

Criterio de confirmación (`CONFIRMA`):
- `CANASTA_V4_FRECUENTE_DR` logra `q_BH <= 0,10`, `Sharpe_DR >= 0,50`, `p_placebo <= 0,10` y `Sharpe_2x_DR >= 0,30`, **Y/O**
- `CARTERA_MAESTRA_PROP_V4` logra `q_BH <= 0,10`, eleva `N_eff > 4,56` (respecto a `MAESTRA_V2`), y en `Base_10x` reduce `Q_DLL` respecto a `CARTERA_MAESTRA_V2` (`< 0,320`) o mejora `EV/mes` / `P(cobro)` en `FTMO 100K` o `Lucid 50K`.

## Justificación económica
Para superar evaluaciones prop y sostener retiros mensuales consistentes hace falta flujo frecuente de operaciones descorrelacionadas: el fade de sobre-extensión overnight/sesión europea con `SL > TP` (`0,5:1`) y la ruptura intradía sobre banda de ruido en commodities/tasas/divisas, sumados a rotación rápida multi-horizonte (`3d`) en renta fija, metales y FX G10, aportan actividad diaria/semanal real sin beta direccional de índices US.

## Cómo podría refutarse
- Que las familias intradía `M1` o de rotación rápida `3d` pierdan tras fricción base/2x o excedan `|corr_normal_DESC| <= 0,30` contra `Carril2_Sell16`.
- Que su incorporación no eleve `N_eff > 4,56` ni mejore `Q_DLL` o `EV/mes` frente a `CARTERA_MAESTRA_V2`.
