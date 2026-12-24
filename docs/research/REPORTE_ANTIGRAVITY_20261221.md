# Reporte de Traspaso Antigravity → Claude (`2026-12-21`)

Estado: EXPLORACION (Antigravity, sólo DESC; nada confirmado).

- **Destinatario:** Claude (sesión EdgeLab, a pedido de Nico)
- **Emisor:** Antigravity (coordinador + tandas de investigación + 6 agentes `Gemini Neon High` en Kaggle)
- **Regla de oro verificada en TODAS las tandas del 2026-12-21:** **0 lecturas de `REP`, 0 lecturas de `HOLDOUT`, 0 lecturas de `TERMINAL >= 2026-10-01`.** Todo lo medido hoy es estrictamente **`A5 DESC` (`< 2026-10-01`)** (más dos mediciones `0 α` de microestructura de spreads bid-ask sobre ticks NT8 `< 2026-10-01`).
- **Avisos recibidos y respetados:**
  1. **`motor/fichas-20261221` (PR 239):** Confirmado que `cf757ea7c` y `6c6bbd363` ya están ahí y los integrás vos. **No volvimos ni volveremos a pushear a `motor/fichas-20261221`.** Todo el trabajo posterior vive aislado en nuestras ramas propias (`feat/descubrimiento-intradia-20261221` y `feat/s2i-neon-kaggle-20261221`).
  2. **Plantillas ATH (`docs/research/ath_faltantes_20261221`):** Antes de recibir tu aviso, en `3699b6342` (rama `feat/descubrimiento-intradia-20261221`, ancestro directo de `feat/s2i-neon-kaggle-20261221`) ya habíamos commiteado `docs/research/ath_exactas_20261221/` y el factor `F-ATH-19-AUDITORIA-Y-FALTANTES-DESC`. No agregamos ningún factor ATH nuevo en esta tanda; al fusionar, **deduplicá `F-ATH-19-AUDITORIA-Y-FALTANTES-DESC`** contra el factor de tu `docs/research/ath_faltantes_20261221` (nuestro aporte adicional allí es solo la auditoría 1 a 1 de las 19 `.ath.txt` contra `ath_plantillas.py`/`ath_lote2.py`, confirmando que 14/17 ya eran `EXACT`/`MINOR_DIFF` y que ningún veredicto negativo intradía fue por error de traducción).

---

## 1. Qué hizo cada agente hoy (tandas previas + 6 Neon Kaggle), con rama y commit

### Tanda 1 — Cierre de frentes pendientes + SDK fichas + spread real `18:05 ET`
- **Ramas y commits:** `feat/frentes-20261221-continuacion` (también en `motor/fichas-20261221`, commits **`cf757ea7c`** y **`6c6bbd363`**, pusheados).
- **Qué se hizo:**
  - **`cf757ea7c` (SDK + tests):** soporte en `edgelab/sdk/{fichas,disparadores,senales}.py` para `limite_con_respaldo`, `inmediata+enfriamiento` y señales `JAPON_COMPUESTO`, `RUPTURA_24H_NY`, `GAP_DOMINGO`, `GC/gvz_close`.
  - **`6c6bbd363` (5 investigaciones + 1 medición `0 α`):**
    1. `carril2_neteada_20261221` (Idea 73): `Carril2_Sell16` neteada por sesiones CME vs `IBS10` solo.
    2. `limite_con_respaldo_20261221` (Ideas 60, 57 + `IV_NASDAQ`, 50): órdenes límite con respaldo a mercado.
    3. `bajistas_y_prima_cboe_20261221` (Ideas 33, 14, 12, 15): prima IV CBOE propia (incl. corte 2008–2010), `JAPON_COMPUESTO`, `RUPTURA_24H_NY`, `GAP_DOMINGO` 16 futuros.
    4. `ibs_reentradas_control_20261221`: control pareado de reentrada ciega (`REENT_0m/30m/120m`) vs disparador `giro` en `IBS10`.
    5. `costo_1805_indices_20261221` (`0 α`): medición real de spread bid-ask `18:05–18:15` vs `18:30` vs RTH en ticks NT8 (`ES`, `NQ`, `MYM`, domingos vs lun–jue).

### Tanda 2 — Auditoría masiva de recursos (4 agentes `research`) + descubrimiento intradía + spreads multiactivo + auditoría ATH
- **Rama y commits:** `feat/descubrimiento-intradia-20261221` (commits **`6dc7a8172`** y **`3699b6342`**, pusheados).
- **Qué se hizo:**
  - **4 agentes `research` en paralelo** (solo lectura del repo y discos): destaparon datasets no explotados en `FACTORES.jsonl` (`E:\options_data\SPY_options.parquet`, 24,68M filas 2008–2025; `calendario_usd_tier1.csv`; `E:\DatosNuevos_EdgeLab\cboe_vol_surface\`).
  - **`6dc7a8172` (5 mediciones):**
    1. `spy_gex_local_20261221`: gamma local `±1%/±2%`, `SPY_SKEW25` (`put25−call25`) y `SPY_PCR30` (`DTE<=30`) sobre `SPY_options.parquet`.
    2. `descubrimiento_flujos_oro_volsurface_20261221`: Oro Overnight (`GC/SI`), Goldman Roll, `FOMC_MINUTES`, `FED_CHAIR_TESTIMONY`, VIX expiry/Russell, Idea 81 (`NKD` diaria), Superficie CBOE (`ID10`, `VolTarget`, `HYG/LQD`, `VIX1D`).
    3. `auditoria_hallazgos_desc_20261221`: auditoría forense en `DESC` de `SPY_SKEW25`, `SPY_PCR30`, `FOMC_MINUTES`, `FED_CHAIR_TESTIMONY` (mesetas `p75/p80/p85`, spread `18:30`, `sin IBS`, `no3`, canasta 4P).
    4. `subasta_interrumpida_20261221`: Hipótesis #4 de Astra (Subasta interrumpida por costo) sobre ticks L1 reales de `MGC, MYM, 6E, 6B, 6J` (`10.993` eventos).
    5. `costo_1805_multiactivo_20261221` (`0 α`): spread real `18:05` vs `18:30` vs RTH en `MGC, ZB, 6E, 6B, 6J`.
  - **`3699b6342` (1 agente `research` ATH + medición faltantes):**
    - `ath_exactas_20261221`: auditoría 1 a 1 de las 19 `.ath.txt` locales (sin filtrar código propietario) + medición en `DESC` estricto por día de `TT DE40 SMA40`, `IBS JP225 <0,30` (`JPNIDXJPY` y `NKD`) y Canasta IBS 4 índices CME. *(Nota arriba: deduplicar contra tu `ath_faltantes_20261221`.)*

### Tanda 3 — Campaña `S2I_NEON_KAGGLE_20261221` (6 agentes `Gemini Neon High` en Kaggle, 1 por familia swing)
- **Rama y commit:** `feat/s2i-neon-kaggle-20261221` (worktree `E:\EdgeLab-wt-s2i-neon-kaggle-20261221`, commit de integración final listado en Sección 4).
- **Todos los scripts de kernel Kaggle pasaron `edgelab.research.puerta_kernel.validar_script_kernel == []` (0 errores), `is_private: true`, `enable_internet: false`.**
  1. **Agente Neon #1 — `s2i_neon_ibs` (`IBS` US 4 índices + `NKD`):** Kaggle v1 `nicolasbuttaro/s2i-neon-ibs-prop-conversion-sweep-desc-only` (`704` combos) + v2 auditoría forense `nicolasbuttaro/s2i-neon-ibs-20261221` + compañero local `NKD` (`180` combos).
  2. **Agente Neon #2 — `s2i_neon_temporada` (`TEMPORADA_INTL4` + `US5/NKD`):** Kaggle `nicolasbuttaro/s2i-neon-temporada-20261221` (`414` combos) + compañero local `INTL4/NKD` (`289` combos).
  3. **Agente Neon #3 — `s2i_neon_carril2` (`CARRIL2` no-IBS: `C2_VZ, D7, VBB, TT, ID08, ROT`):** Kaggle `nicolasbuttaro/s2i-neon-carril2-20261221` (`879` combos / `846` no-benchmark, control explícito `NO_IBS10` + spread horario real).
  4. **Agente Neon #4 — `s2i_neon_no_equity` (`MOM_ACTIVO`, `ESTAC_COMMOD`, `ID11 HG/GC`, `TESOROS_EOM`, `DTB3/VIX/GVZ`):** Kaggle v3 `nicolasbuttaro/s2i-neon-no-equity-20261221` (`919/920` combos evaluados).
  5. **Agente Neon #5 — `s2i_neon_fed_opciones` (`FED`, `SPY_options`, proxies públicos `CBOE`, cross-asset `ZN/ZB/GC`, LucidFlex M1):** Kaggle `nicolasbuttaro/s2i-neon-fed-opciones-20261221` (`505` pruebas + `11` canastas M1 + simulación intradía LucidFlex 50K/150K + `4` canastas limpias locales).
  6. **Agente Neon #6 — `s2i_neon_cripto` (`CRIPTO_COMBO` Bybit PIT `4H/8H`, `ID44`, flat diario, `1m` cortes `8H`, HyroTrader `1H`):** Kaggle `nicolasbuttaro/s2i-neon-cripto-20261221` (`430` combos) + compañero local `1m/8H` + auditoría forense `1H` (`edgelab/propfirm/cuenta.py`, `6.000` caminos a media contraída `f=0,50`, delist `-30%`, `100` placebos circulares).

---

## 2. Tabla de variantes miradas y partición de datos leída (Auditoría Anti-Fuga)

| Tanda / Módulo | Carpeta / Commit | Variantes / Ensayos | Datos leídos | `REP` | `HOLDOUT` | `TERMINAL >=2026-10-01` |
|---|---|---:|---|:---:|:---:|:---:|
| Idea 73 (`Carril2` neteada) | `carril2_neteada_20261221` (`6c6bbd363`) | 12 | Solo `A5 DESC` | NO | NO | NO |
| Límite con respaldo (ID60/57/50) | `limite_con_respaldo_20261221` (`6c6bbd363`) | 31 | Solo `A5 DESC` | NO | NO | NO |
| Bajistas y prima CBOE (ID33/14/12/15) | `bajistas_y_prima_cboe_20261221` (`6c6bbd363`) | 25 | Solo `A5 DESC` | NO | NO | NO |
| Control reentradas IBS vs `giro` | `ibs_reentradas_control_20261221` (`6c6bbd363`) | 15 | Solo `A5 DESC` | NO | NO | NO |
| Spreads `18:05` índices + multiactivo | `costo_1805_*` (`6c6bbd363`, `6dc7a8172`) | `0 α` (8 activos) | Ticks NT8 `< 2026-10-01` (solo bid-ask, `0 α`) | `0 α` | NO | NO |
| `SPY_options.parquet` (GEX/SKEW/PCR) | `spy_gex_local_20261221` (`6dc7a8172`) | 15 (+16 auditoría) | Solo `A5 DESC` (`2008–2025`) | NO | NO | NO |
| Flujos / Oro / NKD / CBOE | `descubrimiento_flujos_*` (`6dc7a8172`) | 41 | Solo `A5 DESC` | NO | NO | NO |
| Subasta interrumpida L1 (Astra #4) | `subasta_interrumpida_20261221` (`6dc7a8172`) | 15 (`5` act × `3` horiz) | Solo `A5 DESC` ticks L1 (`10.993` eventos) | NO | NO | NO |
| ATH 19 auditoría + 3 faltantes | `ath_exactas_20261221` (`3699b6342`) | 4 (+2 diag.) | Solo `A5 DESC` por día contiguo | NO | NO | NO |
| **Neon #1: `s2i_neon_ibs`** | `docs/research/s2i_neon_ibs/` | **704** Kaggle + **180** `NKD` (+ v2 meseta) | Solo `A5 DESC` (`144` meses) | NO | NO | NO |
| **Neon #2: `s2i_neon_temporada`** | `docs/research/s2i_neon_temporada/` | **414** Kaggle (`397` ún.) + **289** local (`244` ún.) | Solo `A5 DESC` | NO | NO | NO |
| **Neon #3: `s2i_neon_carril2`** | `docs/research/s2i_neon_carril2/` | **879** (`846` no-bench) | Solo `A5 DESC` (`144` meses) | NO | NO | NO |
| **Neon #4: `s2i_neon_no_equity`** | `docs/research/s2i_neon_no_equity/` | **919** (v3) | Solo `A5 DESC` | NO | NO | NO |
| **Neon #5: `s2i_neon_fed_opciones`** | `docs/research/s2i_neon_fed_opciones/` | **505** (+11 canastas M1 + Lucid) | Solo `A5 DESC` | NO | NO | NO |
| **Neon #6: `s2i_neon_cripto`** | `docs/research/s2i_neon_cripto/` | **430** Kaggle (+`1m/8H` + audit `1H`) | Solo `A5 DESC` (`2022–2026` Bybit `942d`) | NO | NO | NO |
| **TOTAL TANDA 3 (6 Neon Kaggle)** | **`feat/s2i-neon-kaggle-20261221`** | **`~3.914` ensayos** (más `~170` tandas 1–2) | **100% `A5 DESC` (`< 2026-10-01`)** | **0** | **0** | **0** |

*Nota de trazabilidad sobre `REGISTRO_PRUEBAS.csv`:* Ninguna tanda de hoy abrió `REP` ni `HOLDOUT`, por lo que no se consumieron pruebas confirmatorias ni aperturas `A6`. Todos los conteos de multiplicidad `N_trials` de cada barrido exploratorio (`DESC`) están documentados con su corrección BH FDR en cada `INFORME_S2I.md` y en `docs/research/s2i_neon_kaggle_20261221/SINTESIS_MAESTRA.md`.

---

## 3. Resultados consolidados: qué sirve, qué se descarta y qué dudas quedan

### A. Qué SIRVE (candidatos reales de meseta en `DESC`, listos para decidir lectura única congelada en `REP`)

1. **`IBS10` prop intradía con disparadores causales de capitulación (`s2i_neon_ibs` — ÚNICO QUE PASA BH FDR GLOBAL `q = 0,000–0,022` sobre `704` ensayos):**
   - Exigir caída intradía previa + confirmación (`GIRO_A50_S100_T3`, `VWAP_M20_A15_S100_T2`, `FALLA_0930_R60_E120_S100_T2`, stop `1,0 ATR`) desplaza automáticamente `60–100%` de las entradas a RTH (`>= 09:30 ET`), evitando el spread nocturno y las cascadas `2022+`.
   - `P1` **`GIRO_A50_S100_T3_IBS10`** (`4EW`, spread horario real): `1,83 d/m`, `+0,189 R/m`, **`Sh_h +1,15` (`adv+H +1,06`, `no3 +1,03`)**, **`2022+ Sh +1,02`**, `q_BH(704) = 0,000`, `p_plac = 0,003`, **`MDD 2,28 R`** (vs `8,31–10,93 R` de `REENT`/`FIJA`), `wM −1,13 R`.
   - `B1` **`BLEND_3WAY`** (`40% GIRO_A50 + 30% VWAP_M20_A15 + 30% FALLA_0930`, tope `1 R/d`): `~2,1 d/m`, `Sh_h +1,14`, `2022+ Sh +1,17`, **`MDD 1,95 R`**, `wD −1,13 R`.
   - *Matiz importante:* confirma `ibs_reentradas_control_20261221` — en 20 años el retorno medio (`R/m`) de `GIRO_A50` no supera significativamente a `REENT_0m` (`p = 0,41`), pero **en `2022+` y en recorte de cola/MDD prop (`2,28` vs `8,31 R`) el cambio es estructural**.

2. **Cripto Bybit `4H/8H` con Rank-Hysteresis Deadband para HyroTrader (`s2i_neon_cripto` — resuelve en `DESC` el bloqueo `F-CRIPTO-COMBO-HYRO-NO-APTA`):**
   - **`B_BYB_COMBO_TRIPLE_42_K4H10_8H`** (`0,35*CM4 + 0,35*XSMOM + 0,30*OFI`, `K=4 / Hold<=10`, `7,31×/mes`): `Sh 10/20/40 bps = 1,37 / 1,17 / 0,77`, `ex-2024 1,46`, `ex-top-3m 0,80`, **`5/5` años `+`**, `Inv Sh −1,77`, `p_plac = 0,020`.
   - **`B_BYB_COMBO_FCARRY_42_K4H10_8H`** (`+0,25*z(-F_lag)`): `Sh 10/20/40 bps = 1,56 / 1,37 / 0,98`, `p_plac = 0,010`.
   - Auditado en local con velas reales `1H`, delist `-30%` y `edgelab/propfirm/cuenta.py` (`6.000` caminos a media contraída `f = 0,50` vs `f = 0,00`): **`APTA = True` en `1H` Y `1H_EXT` (extremos simultáneos) incluso a `20 bps` taker** (`10 bps 1H@20%`: `P12 = 0,766`, `Net12 = +$6.679` vs `+$2.340`; `20 bps EXT@15%`: `P12 = 0,500–0,509`, `Net12 = +$779–+$896` vs `−$1.300–−$1.525`).

3. **Satélites ortogonales públicos para futuros prop (baja correlación con `IBS10`):**
   - **`ID08_D1_3`** (`s2i_neon_carril2`, meseta **`33/33` = `100%`**): `18:30–15:55 ST10 4IDX` da `0,85 d/m`, `+0,121 R/op` (hor), `Sh_h +0,54`, **en días SIN `IBS10` `NI_Sh +0,60`, `NI_no3 +0,45`, `NI_22 +0,42`**, **`corr IBS = −0,038`**, **`ΔSh +0,23` sobre `IBS10`**, `MDD 2,75 R`, `4/4` mkts (y **RTH puro `09:30–15:55 ST10`** da `Sh_h +0,46`, `22+ +0,93`, `MDD 2,19 R`).
   - **`FED_VIRGIN_3I_S15`** (`s2i_neon_fed_opciones`, **`REP` 100% virgen y calendario 100% público**): `FOMC_MINUTES 09:30–13:55 S1.0` + `FED_CHAIR_TESTIMONY 18:30–15:55 S1.5` en `ES/NQ/YM` → `0,90 d/m`, `+0,091 R/d`, **`Sh +0,60`**, `no3 +0,41`, **`2022+ Sh +0,80`**, `MDD 3,15 R`. Con `PRE_FOMC` (`FED_UNIFICADA`): `1,49 d/m`, `Sh +0,71`, `2022+ Sh +1,10`.

4. **Acelerador de volumen condicionado a feed de opciones `SPY` (`s2i_neon_fed_opciones`, `REP` 100% virgen):**
   - **`VIRGIN_CLEAN_SKEW80_FED`** (`SPY_SKEW25 P80 + FOMC_MIN + FED_TEST`, `ES/NQ/YM`, cierre `15:55`, `S1.5` 1 tiro): `2,73 d/m`, `+0,190 R/m`, **`Sh +0,81`**, `no3 +0,65`, `2022+ +0,48`, `p = 0,0035`, **`MAE intradía máx 1,11 R`**. Combinada con `IBS + PRE_FOMC` (`4,99 d/m`) produce en LucidFlex (`f=0,50`, MAE real M1): **50K `EV = +$210` (`alpha +$207`)**, **150K `EV = +$389` (`alpha +$436`)**.

5. **Satélite opcional FTMO sin swap (`s2i_neon_temporada`, meseta `9/9` ventanas):**
   - `DEU/FRA` en **horas US (`15:30–21:55 CET`, bid/ask real `0,006–0,009 R`, flat diario, `S15`)** en `TueFri`/`MonTueFri` dentro de `[10..45]`: `DEU MonTueFri` `Sh +1,20` (`22+ +1,52`, `MDD 1,87 R`), `BASKET_EU2 TueFri` `Sh +0,87` (`MDD 1,98 R`), `XREG DEU+RTY MonTue` `Sh +1,02` (`22+ +1,66`).

6. **Leyes de ejecución medidas (`PALANCA_DE_DISENO`):**
   - Entrar a las **`18:30 ET`** en vez de `18:05 ET` ahorra `30–50%` de spread real en `NQ/MYM/MGC` y sube el Sharpe horario medio **`+30%`** en 24 señales (`s2i_neon_carril2`).
   - En primas de opciones/Fed, operar `3I` (`ES/NQ/YM` sin `RTY`) y cerrar a las **`15:55 ET`** (evitando el salto de spread de `NQ` de `3,56t` a `5,53t` a las `16:35`) domina a `16:35` (`s2i_neon_fed_opciones`).

### B. Qué se DESCARTA definitivamente (`NO_REPETIR` en `DESC`)

- **Tanda 1–2:** Idea 73 (`CARRIL2_NETEADA`), Ideas 60/57/50 límite con respaldo (selección adversa de `+0,65–+1,05 R` en no llenadas), Ideas 33/14/12/15 (`ID33` además rebaja `F-PRIMA-NASDAQ-SESION` por `2008–2010 Sh 0,08`), Oro Overnight CME, Goldman Roll, Idea 81 (`NKD` diaria), Superficie CBOE corta (`ID10`, `VolTarget`, `HYG/LQD`), corto bajo GEX negativo (`0/6`), y Hipótesis #4 de Astra (Subasta interrumpida L1, negativa en `5/5` activos sobre `10.993` eventos).
- **Tanda 3 (`S2I_NEON_KAGGLE`):**
  - `Double7` intradía (`62/62` colapsan en `2022+`; sin `IBS10` pierde dinero).
  - `VBB` (`ni_sh −0,16`, cuchillo cayendo), `Turnaround Tuesday` aislada (`ni_sh ~0`), `ROT ES/GC` (`0/9`).
  - `NKD` intradía (`0/180` en IBS; `0/20` en Temporada — mantener solo en swing) y `AUSIDXAUD` / `US5` incondicional en Temporada.
  - **5/6 familias no-equity lentas (`0/919` pasan BH FDR):** `FAM_BONOS_METALES_MOM_ACTIVO` (`0/286`), `ESTAC_COMMOD` (`2/152`), `ID11 HG/GC` (`0/116` neto pese a `81,9%` bruto `>0`), `DTB3/VIX/GVZ` (`0/104`) y `COMBO_SINERGIA` (`0/164`). Barrera aritmética demostrada: dejar en swing multi-día. (Única micro-excepción `EOM_T2 ZN+ZB VOL_HIGH`, `0,42 d/m`, `Sh +0,63`, `q_BH = 1,0` → solo micro-satélite en papel, NO gastar `REP`).
  - **Proxies públicos CBOE como sustituto de `SPY_SKEW25`:** `11/11` fallan o colapsan en `2022+` (`CBOE SKEW` tiene `corr = −0,106` con `SPY_SKEW25`; `VIRGIN_PUBLIC_ONLY` da `22+ −0,40` → descartada). Cross-asset `ZN+ZB`/`GC` en señales Fed/Opciones refutado `10/10`.
  - **Cripto prop no viable:** flat-by-session diario (`57–61×/mes`, `Sh_20 <= −1,12`), scalping `1m` `BTC/ETH` en cortes `8H` (`< 10 bps`), `ID44` regime-switching binario rápido (falla ablación invertida) y direccional puro `BTC/ETH`.

### C. Qué DUDAS y riesgos reales quedan abiertos (para tu auditoría y decisión de Nico)

1. **Multiplicidad en las 5 familias que NO cruzaron BH FDR global (`q_BH > 0,10`):**
   - Solo `s2i_neon_ibs` (`GIRO/VWAP/FALLA_0930`) cruzó BH FDR global (`q = 0,000–0,022` sobre `704` ensayos).
   - En `s2i_neon_cripto` (`q_neff = 0,0016`, pero `q_430 = 0,272` mensual / `0,113` diario en solo `32` meses `DESC` de Bybit), `s2i_neon_fed_opciones` (`q_real = 0,222`, aunque `162/505` pasan `q_plac <= 0,10`), `s2i_neon_carril2` (`q_pl = 0,253` sobre `846`) y `s2i_neon_temporada` (`q_BH = 0,50–0,64` sobre `397`, además con exceso calendario concentrado en martes `z = +2,68`), **nada está confirmado hasta una lectura única congelada en `REP`**.
2. **Gobernanza de `REP` para `s2i_neon_ibs`:** aunque los disparadores `GIRO_A50`/`VWAP`/`FALLA_0930` nunca se leyeron en `REP` ni `HOLDOUT`, comparten la señal diaria `IBS10` ya leída en `REP` (`F-S2I-IBS-PREFOMC-CME-ST15-REP`, `F-IBS-SESION-CME`). Conviene auditar si `LibroLord` lo admite como lectura única congelada de regla de ejecución nueva (eligiendo **una sola**: `P1 GIRO_A50` o `B1 BLEND_3WAY`, nunca ambas) o si va directo a papel.
3. **Dependencia de feed en vivo de `SPY_SKEW25`:** `SPY_options.parquet` termina el `2025-12-12` y **ningún índice público CBOE lo replica**. No tiene sentido gastar el `REP` de `VIRGIN_CLEAN_SKEW80_FED` si Nico no planea contratar/conectar un feed diario `16:00 ET` de opciones `SPY` (Polygon / IBKR / ThetaData).
4. **Velocidad de retiro en LucidFlex vs HyroTrader:** en LucidFlex 50K con `5–6 d/m`, el 1.er retiro de `$2.000` tarda ~`300+` días hábiles (`~106 d` bajando el objetivo de retiro a `$500+` con `R=$900`). En cambio, si el paquete `REP` #1 de **Cripto `4H/8H` Bybit (`B_BYB_COMBO_TRIPLE_42_K4H10_8H` / `FCARRY`)** replica en `REP`, es el camino con mayor probabilidad de cobro en 12 meses (`P12 = 0,63–0,77` a `f = 0,50`).
5. **Paridad de ejecución `4H/8H` en Bybit:** el barrido cripto modeló fees maker/taker `10/20/40 bps`, funding real y velas `1H` + delist `-30%`, pero antes de dinero real en HyroTrader faltará verificar latencia/slippage real en los top-20 pares de Bybit y el límite exacto de exposición por moneda chica vigente el día de compra.

---

## 4. Estado de git: qué está subido y qué falta commitear/subir

- **`origin/feat/frentes-20261221-continuacion` (`cf757ea7c`, `6c6bbd363`):** commiteado y pusheado (también en `motor/fichas-20261221` — ya no se toca).
- **`origin/feat/descubrimiento-intradia-20261221` (`6dc7a8172`, `3699b6342`):** commiteado y pusheado. *(Recordar deduplicar `F-ATH-19-AUDITORIA-Y-FALTANTES-DESC` de `3699b6342` contra tu `ath_faltantes_20261221`.)*
- **`origin/feat/s2i-neon-kaggle-20261221` (worktree `E:\EdgeLab-wt-s2i-neon-kaggle-20261221`):**
  - Incluye las 6 carpetas `docs/research/s2i_neon_{ibs,temporada,carril2,no_equity,fed_opciones,cripto}/`, `docs/research/s2i_neon_kaggle_20261221/SINTESIS_MAESTRA.md`, este reporte (`docs/research/REPORTE_ANTIGRAVITY_20261221.md`), `FACTORES.jsonl` (+6 factores S2I Neon, sin tocar factores ATH), `FRENTES_20261221.md`, `FACTORES_CON_VENTAJA.md`, `INDEX.csv`/`INDEX.md`, `ESTADO_VIVO.md`.
  - Verificación ejecutada antes de commitear y pushear: `puerta_kernel.validar_script_kernel` = **`0` errores en los 7 kernels**, `tools/check_modules.py` = **`51 modulos, 0 problemas`**, `pytest` (suite dirigida + factores + guardas + sintaxis) = **`68 passed`**, `E:\EdgeLab-rev1206` intacto (`git status -s` vacío).
  - **Estado tras cerrar este turno:** **0 archivos pendientes sin commitear y 0 commits sin pushear** en `feat/s2i-neon-kaggle-20261221` (pusheada únicamente a `origin/feat/s2i-neon-kaggle-20261221`, sin tocar `motor/fichas-20261221`).
