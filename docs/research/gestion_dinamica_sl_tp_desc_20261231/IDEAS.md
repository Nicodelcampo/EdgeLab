# Pre-registro exploratorio: `gestion_dinamica_sl_tp_desc_20261231`

Estado: `PRE-REGISTRADO` (**sólo `DESC` A5**, `< 2026-09-30T22:00:00Z`; **cero `REP`, cero `HOLDOUT`, cero `HOLDOUT_SELLADO`**).
Fecha: `2026-12-31`
Encaje: cuenta=intradia_prop; ops_mes=40; ops_rep=4000; potencia_rep=0.95; bruto_sd=0.10

> Propuesta explícita de Nico (`2026-12-31`): *"modificar el tamaño del tp segun cuanto se haya penetrado el stop. y viceversa. hay que determinar tambien la manera de medirlo y confirmarlo con potencia. tambien deberías hacer otras variantes como tiempo o tambien como volumen horizontal penetrado en el sl y o tp (en ticks se calcula y en m1 se realiza una aproximacion con velas)"*.

---

## 1. Universo y arquetipos (`25` estrategias limpias, `SOLO DESC` A5)
De `docs/estrategias/*.csv.gz`, excluyendo `YA_LEIDAS.csv.gz`, `YEN_PAGO.csv.gz` (`NO_REPETIR`) y `METALES_03.csv.gz` (`-0,013 R` afuera):
- **`MOMENTUM_RUPTURA` (`9`):** `ORB_NQ`, `RUPTURA_PREVIA`, `ORO_MADRUGADA`, `BCE_SIGUE`, `SIGUE_FED`, `PRE_FOMC`, `TESTIMONIO`, `TERCER_VIERNES`, `TESOROS_FIN_MES`.
- **`REVERSION_MIEDO` (`16`):** `C2VZ`, `IBS_SESION`, `IBS_US2`, `IBS_US2_1555`, `IBS_CON_MIEDO`, `SKEW25`, `PCR30`, `DEVUELVE`, `DEVUELVE_CON_MIEDO`, `REVERSION_DE_DIA`, `PRIMA_QQQ`, `NOCHE_ARRIBA`, `NOCHE_ARRIBA_CON_MIEDO`, `PANICO`, `ENERGIA_AL_REVES`, `METALES_02`.

Unidad `1R` ex-ante: columna **`R_puntos`** (`assert dtype != bool` y `> 0`; nunca la columna booleana `stop`).
Corte estricto: `a5_meses(year)[month] == "DESC"` y `sesion < 20261001`, y velas/ticks `< 2026-09-30T22:00:00Z` con `enderezar_reloj` (`K76`).

---

## 2. Diseño causal e intrabarra (inviolable)
- Al entrar en la barra `i`, se evalúan **`SL_act` y `TP_act` vigentes al cierre de `i - 1`** (`SL_0`, `TP_0` en `i == i_ent`).
- Orden conservador en barra `i`: (1) gap de apertura contra `SL_act` → sale en `O_i`; (2) extremo adverso toca `SL_act` → sale en `SL_act` (peor caso primero aunque la misma barra toque `TP_act`); (3) extremo favorable atraviesa `TP_act` → sale en `TP_act`.
- Sólo **después** de verificar que sigue abierta al cierre de `i`, se actualizan `mae_r`, `mfe_r`, `tau`, `t_red`, `t_green`, `hv_share_adv`, `hv_share_fav`, `hv_norm_adv`, `hv_norm_fav` para barra `i + 1`.
- **Volumen horizontal analítico en `M1` (cero discretización):** para barra `[L_i, H_i]` con volumen real `V_i`, se integra exactamente la porción en zona adversa `[a, b]` respecto de `P_0` ponderada por profundidad media `min((|P_0-a|+|P_0-b|)/(2R), 1.0)`. Idem en zona favorable. Referencia causal `V_ref_causal`: mediana rodante de `20` sesiones previas (`shift(1)`) del volumen acumulado de esa estrategia/mercado.

---

## 3. Reglas congeladas (`24` primarias + controles)

### Etapa 0 — Auditoría *model-free* de drift residual
Sin ajustar parámetros: sobre bracket de referencia `SL=1R, TP=2R` (y salida nativa), medir por bandas de `MAE` (`0–25 %`, `25–50 %`, `50–75 %`, `75–95 %`), `MFE`, `tau`, `hv_norm_adv` y `hv_norm_fav`:
- `E[R_final - R_actual | estado]` (drift futuro condicional),
- `P(toca TP_0 antes de SL_0 | estado)` vs benchmark exacto de caminata aleatoria `P_RW = (x - SL_0) / (TP_0 - SL_0)`.

### Experimento A — Bracket universal (`SL_0 = 1R, TP_0 = 2R` primario + `TP_0 = 1R` sensibilidad)
1. **Precio (`SL ↔ TP`, `12` reglas):**
   - `P_SL2TP_SHRINK_LIN_05`, `P_SL2TP_SHRINK_LIN_10` (`TP_dist = TP_0 * max(0.1, 1 - alpha * mae_r)`).
   - `P_SL2TP_BE_50`, `P_SL2TP_BE_70` (si `mae_r >= theta`, `TP -> P_0`).
   - `P_SL2TP_WIDEN_05` (control signo opuesto, `alpha = -0.5`).
   - `P_TP2SL_TIGHT_LIN_05`, `P_TP2SL_TIGHT_LIN_10` (`SL_dist = R * (1 - beta * q)` con `q = min(1, mfe_r / m)`).
   - `P_TP2SL_BE_50`, `P_TP2SL_BE_70` (si `q >= theta`, `SL -> P_0`).
   - `P_TP2SL_TRAIL_LOCK50` (si `q >= 0.70`, `SL -> +0.35 * TP_0`).
   - `P_DUAL_SHRINK05_TIGHT05`, `P_DUAL_BE50_BE50` (ambas direcciones simultáneas).
2. **Tiempo (`6` reglas):**
   - `T_TP_DECAY_05`, `T_SL_TIGHT_05`, `T_RED_TP_SHRINK`, `T_GREEN_SL_TIGHT`, `T_DUAL_ASYM`, `T_STOP_EARLY_50`.
3. **Volumen horizontal penetrado (`6` reglas, `M1` analítico):**
   - `V_ADV_TP_SHRINK_NORM`, `V_ADV_TP_BE_50`, `V_FAV_SL_TIGHT_NORM`, `V_SHARE_DUAL`, `V_DUAL_NORM`, `V_UNWEIGHTED_ADV_TP` (control sin ponderar por profundidad).

### Experimento B — Overlay sobre salida NATIVA real de EdgeLab (`SL_0` nativo + `sale_ny`)
Evaluar sobre las `11` estrategias con `SL` nativo (y las `14` sin `SL` con `SL=1R` de referencia):
- Rescate `TP = 0R` o `+0,5R` sólo tras penetración adversa (precio `mae_r >= 0.5/0.7`, tiempo rojo `t_red >= 0.4`, volumen adverso `hv_norm_adv >= 0.5`).
- Ratchet/BE de `SL` tras penetración favorable (`mfe_r >= 0.75/1.0/1.5 R`, `t_green >= 0.4`, `hv_norm_fav >= 0.5`).
- Exportar series diarias de `PROP_B2_LIMPIA` (`ORB_NQ`, `RUPTURA_PREVIA`, `ORO_MADRUGADA`, `BCE_SIGUE`) para correr `--estres-vivo` local en `FTMO_DOS_PASOS` y `AXI_SELECT_ACCEL_100K`.

### Experimento C — Auditoría exacta en ticks CME (`edgelab-ticks-nt8-canonical`, `2025–2026-09` `DESC`)
Sobre trades `DESC` `2025–2026-09` coincidentes:
- Volumen horizontal exacto tick-a-tick (`V_adv`, `W_adv`, `V_fav`, `W_fav`) vs aproximación analítica `M1` (correlación Spearman/Pearson y error relativo).
- Re-simulación tick-a-tick de `{BASE, P_SL2TP_BE_50, P_TP2SL_BE_50, P_DUAL_SHRINK05_TIGHT05, V_ADV_TP_SHRINK_NORM, V_DUAL_NORM}` y discrepancia `|ΔR_tick - ΔR_M1|`.

---

## 4. Métricas emparejadas, potencia y 4 controles anti-sesgo
1. **Métricas emparejadas (`Δ = R_mod - R_base`):** `ΔR_bruto`, `ΔR_neto` (`t_cl` agrupado por fecha `sesion`), `ΔSharpe` con IC95 *block-bootstrap* (`2.000` reps por día), amplitud `k/25` estrategias + media equiponderada por estrategia, y peor cola / `--estres-vivo`.
2. **Potencia (`MDE`):** efecto mínimo detectable al `80 %` (`α = 0,05`, 2 colas) para 1 estrategia, por arquetipo y en el pool total.
3. **Sanity 0A — Prueba Martingala (nulo exacto de Doob):** `5.000` trayectorias sintéticas sin drift; **abortar** si alguna regla da `|ΔR_bruto| >= 0,025` o `|t| >= 3,0`.
4. **Sanity 0B — Reconstrucción línea base:** paridad de `R_bruto` nativo en `M1` frente a `docs/estrategias/*.csv.gz` (`corr >= 0,95` y sesgo `<= 0,05 R` en estrategias con `SL + tiempo`).
5. **Multiplicidad + validación interna:** `max_null` (`10.000` permutaciones `sign-flip` emparejadas por fecha `sesion`) simultáneo sobre las `24` reglas + **LOSO** (`25` folds) + **LOYO**.

---

## 5. Addendum pre-ejecución — Cohorte 2 (Universo Ampliado + Positivas en Bruto / Negativas en Neto)

> Pedido explícito de Nico (`2026-12-31`): *"asegurate que sea en todas las estrategias, incluso las positivas en bruto pero no en neto"*.

Sin modificar ni relajar ninguna de las `24` reglas primarias ni de los `11` overlays nativos, se añade la **Cohorte 2** (`colab_gestion_dinamica_ampliado_desc.py`, `SOLO DESC` A5, `< 2026-09-30T22:00:00Z`) reusing el mismo simulador causal `@njit` verificado por Martingala:
- **2A. Oficiales restantes (`2`):** `YEN_PAGO` (`6J`) y `METALES_03` (`GC, HG, SI`) → completa **27/27** `docs/estrategias/*.csv.gz`.
- **2B. `15` módulos FundedSyncStack (`docs/research/m1_largo_20261117/FS_OPS_{NQ,ES,YM,RTY}.csv.gz`):** `T, Z, R, V, F, S, W, N, A1, A20, Q, E, P, O, C` (`t` epoch segundos UTC → `America/New_York`, horizonte `15:55 NY`, `1R` = `riesgo` o `0,25 × atr20` para módulos sin stop nativo).
- **2C. `9` plantillas intradía (`docs/research/ath_plantillas_20261209/OPS_*_DESC.csv.gz`):** `FRMS-NQ`, `FURETEST-ES`, `GOLONG-NQ`, `TJR-NQ` (las `4` positivas en bruto y negativas en neto) + `ATREXP-GC`, `DONCH-GC`, `RSIEMA-NQ`, `TT-NQ`, `TT-YM` (`1R` causal `0,30 × ATR20_prev20` `shift(1)` desde `M1`).
- **2D. `ORB_5M` canónica (`F-ORB5-BRUTO-ESTABLE`) en `NQ, ES, YM, RTY`:** rango `09:30–09:34 NY`, ruptura `09:35–11:00 NY`, `SL` opuesto, salida `15:55 NY`.

**Estratificación obligatoria por `BASE` en `DESC`:** cada serie `(estrategia, mercado)` se clasifica en **`NET_POS`** (`R_bruto > 0` y `R_neto > 0`), **`BRUTO_POS_NETO_NEG`** (`R_bruto > 0` y `R_neto <= 0`) y **`BRUTO_NEG`** (`R_bruto <= 0`). Se reporta siempre tanto ponderado por trade (agrupado por día) como **equiponderado por serie**, `max_null` (`10.000` perms por día), `LOSO`, `LOYO`, y **tasa de rescate (`k/M` que pasan de `R_neto <= 0` a `R_neto > 0`)** en `BRUTO_POS_NETO_NEG`.
