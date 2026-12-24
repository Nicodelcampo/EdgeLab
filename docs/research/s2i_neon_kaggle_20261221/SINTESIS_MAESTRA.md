# Síntesis Maestra — Campaña `S2I_NEON_KAGGLE_20261221` (Conversión Swing → Intradía Prop con 6 Agentes Neon en Kaggle)

Estado: EXPLORACION (Antigravity, sólo DESC; nada confirmado).

- **Fecha:** 2026-12-21
- **Rama de trabajo:** `feat/s2i-neon-kaggle-20261221`
- **Partición estricta:** **SOLO `A5 DESC` (`< 2026-10-01`)**. Cero lecturas de `REP`, `EMBARGO`, `HOLDOUT` ni `TERMINAL >= 2026-10-01`. Cero referencias a `nicolasbuttaro/edgelab-holdout-sellado`.
- **Auditoría de puerta (`edgelab.research.puerta_kernel.validar_script_kernel`):** **`0` errores (`[]`) en los 7 scripts de kernel Kaggle ejecutados** (`is_private: true`, `enable_internet: false`).
- **Escala total del experimento:** **6 agentes independientes (`Gemini Neon High`)**, uno por familia swing viva, ejecutando **`~3.914` combinaciones estructuradas** en Kaggle + compañeros locales de verificación forense (costos horarios reales de `MEDICION.md`, empalmes excluidos `K68`, flat `< 16:40 ET` para futuros prop / reglas completas de HyroTrader con velas reales `1H` y penalidad de delist para cripto).

---

## 1. Tabla Comparativa Maestra (Las 6 Familias Swing Convertidas a Prop)

| # | Familia Swing | Kernel Kaggle (`N_trials`) | Mejor Candidato de Meseta (congelable) | Frec. | Neto Real (`R/op` o bps) | `Sh` Real | `no3` | `2022+ Sh` | BH FDR (`q`) / `p_plac` | `MDD` / Riesgo Prop | Veredicto Honesto (`DESC`) |
|---:|---|---|---|---:|---:|---:|---:|---:|---|---|---|
| **1** | **IBS Familia** (`ES/NQ/YM/RTY` + `NKD`) | `s2i-neon-ibs-prop-conversion-sweep-desc-only` (`704`) + `s2i-neon-ibs-20261221` (v2) + `180` `NKD` | **`P1` `GIRO_A50_S100_T3_IBS10` (`4EW`)** y **`B1` `BLEND_3WAY`** (`40% GIRO_A50 + 30% VWAP_M20_A15 + 30% FALLA_0930`) | `1,83–2,1 d/m` | `+0,186 R` (`R/m +0,189` / `+0,148`) | **`+1,15` / `+1,14`** | **`+1,03` / `+1,01`** | **`+1,02` / `+1,17`** | **`q_BH(704) = 0,000`** (`p_plac 0,003`) | **`MDD 2,28 / 1,95 R`**, `wD −1,13 R` (**pasa Lucid 25K/50K/150K**) | **`VIABLE_PROP_CONVERSION` (HALLAZGO #1)** (`NKD` cerrado) |
| **2** | **CRIPTO_COMBO & `ID44`** (Bybit PIT `2022–2026`) | `s2i-neon-cripto-20261221` (`430`) + local `1m/8H` + `1H` forense + Hyro `6.000` caminos | **`B_BYB_COMBO_TRIPLE_42_K4H10_8H`** y **`B_BYB_COMBO_FCARRY_42_K4H10_8H`** (Rank-Hysteresis `4H/8H`, `7,3×/mes`) | `8H` (`942d`) | `Sh 10/20/40 bps`: `1,37–1,56` / `1,17–1,37` / `0,77–0,98` | **`+1,37` / `+1,56`** (`10 bps`) | **`+0,80` / `+0,88`** (`ex-top-3m`) | **`5/5` años `+`** (`ex-24: 1,46`) | `q_neff = 0,0016` (`q_430 = 0,272` m / `0,113` d), `p_plac 0,010–0,020` | **Hyro `f=0,50`: `APTA_EXT = True` hasta `20 bps`** (`10 bps 1H@20% P12=0,77, +$6.679`) | **`VIABLE_HYRO` EN `DESC` (HALLAZGO #2)** — congelar 2 candidatos para `REP` |
| **3** | **Fed & Opciones SPY** (`ES/NQ/YM`, cierre `15:55`) | `s2i-neon-fed-opciones-20261221` (`505`) + `11` canastas M1 + LucidFlex 50K/150K | **`VIRGIN_CLEAN_SKEW80_FED`** (`SKEW25 P80 + FOMC_MIN + FED_TEST`, `S1.5`) y **`FED_VIRGIN_3I_S15`** (100% pública) | `2,73` / `0,90 d/m` | `+0,070 R` (`R/m +0,190`) / `+0,091 R` | **`+0,81` / `+0,60`** | **`+0,65` / `+0,41`** | **`+0,48` / `+0,80`** | `q_real = 0,222` (`162/505` `q_plac <= 0,10`), `p = 0,0035` | **`MAE máx 1,11 R`** (`MDD 6,04 / 3,15 R`); cartera `+IBS` **Lucid 50K `+$210` / 150K `+$389`** (`0,5×`) | **`VIABLE_CONDICIONADO`** (`SKEW25` requiere feed cadena SPY; `FED` 100% pública) |
| **4** | **CARRIL2 Resto** (`C2_VZ`, `D7`, `VBB`, `TT`, `ID08`, `ROT`) | `s2i-neon-carril2-20261221` (`879` / `846` no-bench) | **`ID08_D1_3` `18:30–15:55 ST10 4IDX`** (y **RTH puro `09:30–15:55 ST10`**) | `0,85 d/m` | `+0,121 R` (`1,5×` adv `+0,098`) | **`+0,54`** (`NI +0,60`) | **`+0,41`** (`NI +0,45`) | **`+0,28`** (`ST125 +0,69`; `RTH +0,93`) | `q_pl(846) = 0,253`, `p_plac = 0,025`, **meseta `33/33` (`100%`)** | **`MDD 2,75 R` (`2,19 R` RTH)**, `wD −1,08 R`, **`corr IBS −0,038`**, `ΔSh +0,23` | **`RESCATE_SELECTIVO`**: solo `ID08_D1_3` vivo; `D7/VBB/TT/ROT` **`NO_REPETIR`** |
| **5** | **TEMPORADA_INTL4** (`DEU/FRA/JPN/AUS` + `US5/NKD`) | `s2i-neon-temporada-20261221` (`414`) + `289` local `INTL4/NKD` | **`DEU_F2_1530_2155_S15_MonTueFri`** / **`BASKET_EU2_US_S15_TueFri`** (`DEU+FRA`) / **`XREG_DEU_RTY_MonTue`** | `3,2–4,8 d/m` | `+0,029` a `+0,046 R` (`spread 0,006–0,009 R`) | **`+0,87` a `+1,20`** | **`+0,55` a `+0,95`** | **`+1,09` a `+1,66`** | `q_BH(397) = 0,496–0,635`, `p_pl42d = 0,001–0,008`, **meseta `9/9`** | **`MDD 1,87–2,22 R`**, `wD −0,79 R`, `9–10/11` años `+` | **`CANDIDATO_REP_SELECTIVO`** (solo horas US en `DEU/FRA/RTY`; `NKD/AUS/US5` cerrados) |
| **6** | **Primas & Bonos/Metales** (`MOM`, `ESTAC`, `ID11`, `EOM`, `DTB3/GVZ`) | `s2i-neon-no-equity-20261221` (`919` v3) | **`EOM_T2 \| ZN+ZB \| VOL_HIGH \| 18:30–15:55 \| S15`** (única excepción) | `0,42 d/m` | `+0,088 R` (`curr +0,069`) | **`+0,63`** (`curr +0,50`) | **`+0,42`** | **`+1,40`** | `q_BH(919) = 1,00`, `p_plac = 0,022` (`0/919` pasan FDR) | `MDD 1,76 R`, `corr_ES −0,101` (`tail5 −0,224`), `2/2` bonos | **`NO_PASA_FDR`**: 5/6 familias **`NO_REPETIR`** intradía (dejar en swing); `EOM` solo micro-satélite forward |

---

## 2. Descubrimientos Estructurales Transversales (Leyes de Diseño Confirmadas)

1. **Los disparadores causales de capitulación intradía transforman `IBS10` en un motor prop de clase institucional (`S2I_NEON_IBS`):**
   - Exigir una caída intradía mínima (`≥ 0,45–0,60 ATR`) antes de confirmar giro (`GIRO_A50`), reclamo de VWAP (`VWAP_M20_A15`) o falla de rango RTH (`FALLA_0930_R60_E120`) con stop `1,0 ATR` **desplaza automáticamente 60%–100% de las entradas a RTH (`≥ 09:30 ET`)**.
   - Efecto triple simultáneo verificado con `q_BH(704) = 0,000`: (i) elimina el spread nocturno de `18:05–18:30`, (ii) **resucita `2022–2026` (`Sh +1,02` a `+1,17` vs `+0,08` en `REENT` ciega)**, y (iii) **recorta el `MDD` prop en 3,6×–4,8× (`1,95–2,28 R` vs `7,65–10,93 R`)**, haciéndolo operable incluso en LucidFlex 25K/50K.
2. **La histéresis de ranking `4H/8H` desbloquea HyroTrader en cripto (`S2I_NEON_CRIPTO`):**
   - El problema histórico (`F-CRIPTO-COMBO-HYRO-NO-APTA`, `P12 = 0,19`) era la baja cadencia/rotación del rebalanceo diario frente al reloj de 12 meses.
   - Al pasar `COMBO_TRIPLE_42` (`CM4 + XSMOM + OFI`) y `COMBO_FCARRY_42` a cortes `8H` con deadband de ranking (`K=4 / Hold<=10`, rotación `7,3×/mes`), la estrategia mantiene **`Sh 1,37–1,56` a `10 bps`** (`1,17–1,37` a `20 bps`), **`5/5` años positivos**, y pasa a **`APTA = True` en HyroTrader (`f = 0,50`) incluso bajo extremos simultáneos `1H_EXT` a `20 bps` taker** (`P12 = 0,63–0,77` a `10 bps`).
3. **Regla dura de microestructura de ejecución CME (`18:30` y `15:55`):**
   - A través de 24 señales núcleo (`S2I_NEON_CARRIL2`), retrasar la entrada de `18:05` a **`18:30 ET`** eleva el Sharpe horario real promedio en **`+30%`** (`+0,214 → +0,279`) y el neto en **`+43%`**.
   - En primas de opciones y calendario Fed (`S2I_NEON_FED_OPCIONES`), **sacar `RTY` (`3I = ES/NQ/YM`) y cerrar a las `15:55 ET`** (evitando el salto de spread de `NQ` de `3,56t` a `5,53t` a las `16:35`) mejora el Sharpe real en toda la meseta.
4. **Barrera aritmética de fricción diaria vs derivas lentas (`S2I_NEON_NO_EQUITY` & `S2I_NEON_CRIPTO`):**
   - Las primas lentas multi-día (`ID11 HG/GC`, `ESTAC_COMMOD`, `FAM_BONOS_METALES_MOM_ACTIVO`, `ROT ES/GC`, `NKD`, `Cripto flat diario`) muestran alfa bruto real (`+0,015–0,021 R/día` o `Sh_0 ~ 2,0`), pero **el costo de cerrar y reabrir cada sesión (`0,017–0,053 R/día` o `60×/mes` en cripto) las destruye matemáticamente**.
   - Regla definitiva: **solo los mecanismos concentrados en `<= 1–3` sesiones (`IBS`, `ID08_D1_3`, `FED`, `SPY_SKEW25`, `EOM_T2`, `EU2` horas US) o en cuentas que permiten overnight (`HyroTrader` `4H/8H`, capital propio/broker swing) sobreviven.**
5. **Alerta crítica de datos en vivo (`SPY_SKEW25` vs proxies públicos CBOE):**
   - Ninguno de los 11 proxies públicos gratuitos de CBOE replica `SPY_SKEW25` (`corr(SPY_SKEW25, CBOE SKEW) = -0,106` en `2.480` días!). La ventaja exige la **cadena real de opciones `SPY` a las `16:00 ET`** (`put25 - call25` absoluto).

---

## 3. Arquitectura de Cartera Prop Emergente (2 Carriles Complementarios)

### Carril A — Prop Futuros Intradía (`LucidFlex 50K / 150K`, 100% flat `< 16:40 ET`)
1. **Núcleo principal (alta robustez `DESC`, `q_BH = 0,000`):** `IBS10` con **`GIRO_A50_S100_T3`** o **`BLEND_3WAY`** (`1,83–2,1 d/m`, `Sh_h +1,14–+1,17`, `2022+ Sh +1,02–+1,17`, `MDD 1,95–2,28 R`).
2. **Satélite 100% público de descompresión de volatilidad (`corr IBS = -0,038`):** **`ID08_D1_3`** (`18:30–15:55 ST10` o `09:30–15:55 ST10`, `0,85 d/m`, `NI_Sh +0,60`, `ΔSh +0,23` sobre `IBS10`, `MDD 2,19–2,75 R`, meseta `33/33`).
3. **Satélite 100% público de calendario Fed (`REP` 100% virgen):** **`FED_VIRGIN_3I_S15`** (`FOMC_MIN 09:30–13:55 S1.0` + `FED_TEST 18:30–15:55 S1.5`, `0,90 d/m`, `Sh +0,60`, `2022+ +0,80`) junto a `PRE_FOMC` (`FED_UNIFICADA`: `1,49 d/m`, `Sh +0,71`, `2022+ +1,10`).
4. **Acelerador de volumen condicionado a feed `SPY` (`REP` 100% virgen):** **`SPY_SKEW25 P80`** (o `COMP_SKEW_PCR`, `18:30–15:55 S1.5` en `ES/NQ/YM`, `~2,0 d/m` nuevos, lleva la cartera a `~5–6 d/m` y **LucidFlex 50K `EV(0,5×) = +$210` / 150K `+$389`**).
5. **Satélite internacional opcional (`FTMO` / CFD flat diario sin swap):** **`BASKET_EU2_US_S15_TueFri`** (`DEU+FRA 15:30–21:55 CET`, `3,2 d/m`, `Sh +0,87`, `MDD 1,98 R`) o **`XREG_DEU_RTY_MonTue`** (`Sh +1,02`, `2022+ +1,66`).

### Carril B — Prop Cripto (`HyroTrader`, permite bots propios + posiciones multi-día)
- **Motor independiente 100% descorrelacionado de equities:** **`B_BYB_COMBO_TRIPLE_42_K4H10_8H`** y/o **`B_BYB_COMBO_FCARRY_42_K4H10_8H`** (`Sh 1,37–1,56` a `10 bps`, `APTA_EXT = True` hasta `20 bps` taker en simulación `1H`).

---

## 4. Cierres Definitivos `NO_REPETIR` (Ahorro Permanente de Cómputo y `REP`)

- **Intradía CME `NO_REPETIR`:** `Double7` (espejismo `IBS10` + `62/62` negativas en `2022+`), `VBB` (cuchillo cayendo), `Turnaround Tuesday` aislada, `ROT ES/GC`, `FAM_BONOS_METALES_MOM_ACTIVO`, `FAM_ESTAC_METALES_ENERGIA`, `ID11 HG/GC` intradía, `DTB3/VIX/GVZ` diario no-equity, `NKD` intradía (`IBS` y `TEMPORADA`), `AUSIDXAUD`, cross-asset `ZN+ZB`/`GC` en señales Fed/Opciones, proxies gratuitos CBOE como sustituto de `SPY_SKEW25`.
- **Cripto Prop `NO_REPETIR`:** Flat-by-session diario (`57–61×/mes`), scalping `1m` `BTC/ETH` en cortes `8H`, `ID44` regime-switching binario rápido en `4H/8H`, direccional puro `BTC/ETH`.

---

## 5. Plan Exacto de Lecturas Congeladas en `REP` (Solo con Autorización de Nico)

Por disciplina anti-multiplicidad (**0 cambios post-hoc, 1 sola lectura congelada por paquete**), el orden de mayor retorno esperado por unidad de presupuesto `REP` es:

1. **Paquete `REP` #1 — Cripto HyroTrader (`REP` virgen para `4H/8H`):** 2 candidatos congelados (`B_BYB_COMBO_TRIPLE_42_K4H10_8H` y `B_BYB_COMBO_FCARRY_42_K4H10_8H`). Si replica en `REP`, es el camino más rápido a retiros reales en prop (`P12 = 0,63–0,77`, `100%` automatizable con bot propio en Bybit/HyroTrader).
2. **Paquete `REP` #2 — `IBS` Prop (`GIRO_A50` o `BLEND_3WAY`):** elegir **1 sola opción** (`P1 GIRO_A50` o `B1 BLEND_3WAY`) + **`ID08_D1_3` (`18:30–15:55 ST10`)** + **`FED_VIRGIN_3I_S15`** (`FOMC_MIN + FED_TEST`) en una lectura congelada conjunta para LucidFlex (100% datos públicos ya disponibles en vivo).
3. **Paquete `REP` #3 — `SPY_SKEW25` (condicionado a confirmar feed diario `16:00 ET` de cadena `SPY`):** leer `VIRGIN_CLEAN_SKEW80_FED` solo si Nico confirma acceso práctico a cadena diaria `SPY` (ej. Polygon/IBKR/ThetaData/CBOE LiveVol).
4. **Paquete `REP` #4 — `TEMPORADA_EU2` (opcional para FTMO sin swap):** 2 celdas congeladas (`BASKET_EU2_US_S15_TueFri` y `XREG_DEU_RTY_MonTue`).

---

## 6. Índice de Informes Individuales

- **IBS Familia:** [INFORME_S2I.md](../s2i_neon_ibs/INFORME_S2I.md) · [RAZONAMIENTO.md](../s2i_neon_ibs/RAZONAMIENTO.md)
- **CRIPTO_COMBO & ID44:** [INFORME_S2I.md](../s2i_neon_cripto/INFORME_S2I.md) · [RAZONAMIENTO.md](../s2i_neon_cripto/RAZONAMIENTO.md)
- **Fed & SPY Opciones:** [INFORME_S2I.md](../s2i_neon_fed_opciones/INFORME_S2I.md) · [RAZONAMIENTO.md](../s2i_neon_fed_opciones/RAZONAMIENTO.md)
- **CARRIL2 Resto:** [INFORME_S2I.md](../s2i_neon_carril2/INFORME_S2I.md) · [RAZONAMIENTO.md](../s2i_neon_carril2/RAZONAMIENTO.md)
- **TEMPORADA_INTL4:** [INFORME_S2I.md](../s2i_neon_temporada/INFORME_S2I.md) · [RAZONAMIENTO.md](../s2i_neon_temporada/RAZONAMIENTO.md)
- **Primas & Bonos/Metales:** [INFORME_S2I.md](../s2i_neon_no_equity/INFORME_S2I.md) · [RAZONAMIENTO.md](../s2i_neon_no_equity/RAZONAMIENTO.md)
