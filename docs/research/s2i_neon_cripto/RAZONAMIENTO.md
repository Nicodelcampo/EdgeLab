# RAZONAMIENTO: Conversión Swing-a-Intradía / Prop (HyroTrader) de `CRIPTO_COMBO` (`CM4 + XSMOM`) + `OFI` + `ID44`

**Campaña:** `S2I_NEON_CRIPTO` (`docs/research/s2i_neon_cripto/`)
**Rama / Worktree:** `feat/s2i-neon-kaggle-20261221` (`E:\EdgeLab-wt-s2i-neon-kaggle-20261221`)
**Partición estricta:** **SOLO A5 `DESC` (`< 2026-10-01`)**. Cero lectura de `REP`, `HOLDOUT A5` o `TERMINAL >= 2026-10-01`.

---

## 1. Diagnóstico Profundo: ¿Por qué falló `CRIPTO_COMBO` en HyroTrader (`F-CRIPTO-COMBO-HYRO-NO-APTA`)?

`CRIPTO_COMBO` (`50% 1D V2_ENS + 50% 4H H4_ENS_SQUEEZE_CTRL`) posee alfa estadística robusta y verificada (HOLDOUT A5 `Sh = 1.47`, `1.00` a 40 bps; Bybit-restringido `DESC+REP Sh = 1.20`, `DESC Sh = 1.06`). Sin embargo, bajo las reglas reales de **HyroTrader** (`edgelab/propfirm/cuenta.py`, `config/propfirms/cuentas_saldo_fijo.json`), resultó **`NO_APTA`**:
- Criterio oficial de EdgeLab (`cuenta.py`): con **media contraída a la mitad (`f = 0.50`)** (supuesto prudente de degradación live), se exige **`P(primer retiro <= 12 meses) >= 0.50`** Y **`Neto12 > max(0, Neto12_media_cero)`**.
- Resultado observado: en el criterio pre-registrado (`UN_PASO | vol8% | min_pesimista`), **`P(retiro 12m) = 0.193`** y `Neto12 = $93`. Incluso al refinar el mínimo intradía a velas de 1H (`UN_PASO | vol12%`), **`P(retiro 12m) = 0.363–0.424`**.

### La Ecuación Matemática del Fracaso (No es Ruina, es Velocidad vs Cola Intradía)

En HyroTrader (`$100k`):
- **Un Paso (`HYRO_UN_PASO`, $749):** objetivo `+10%` (tope diario `40%` del objetivo = `+4%/día`, min `3` días), pérdida diaria fija `-4%`, pérdida total fija `-8%` (equity con abiertas), retiro financiado a `+5%` (reparto `80%` = `$4.000`, exceso sobre `5%` se pierde y reinicia). Total acumulado hasta primer retiro: **`+15%`** (`+10%` eval + `+5%` fondeada).
- **Dos Pasos (`HYRO_DOS_PASOS`, $579):** objetivos `+10%` y `+5%`, límite diario `-5%`, total `-10%`, retiro `+5%`. Total acumulado: **`+20%`**.

El cuello de botella nace del producto de **dos fricciones acopladas**:

1. **Razón Cola-Intradía / Volatilidad (`|min_dia| / sigma_dia`):**
   - A `1x`, `CRIPTO_COMBO` tiene volatilidad anual ~`25%–30%` (`~1.4%/día`), pero su **peor caída intradía 1H** llega a **`-6.6% a -10.5%`** (y `-13.7%` pesimista) — eventos de **5σ–8σ** causados por *short-squeezes* simultáneos en altcoins y *clustering* de volatilidad 4H.
   - Para no violar el límite fijo diario de `-4%` / `-5%`, el apalancamiento queda estrangulado a **`vol_objetivo = 8%–12%` anual**.
2. **Velocidad de Drift Post-Contracción (`f = 0.50`):**
   - Con `DESC Sharpe ≈ 1.06`, al contraer el alfa a la mitad (`Sh_live ≈ 0.53`) y limitar la volatilidad a `12%`, el retorno esperado anual es apenas **`0.53 × 12% ≈ +6.4%/año`**.
   - Alcanzar `+15%` (1-Paso) o `+20%` (2-Pasos) con un drift de `+6.4%/año` toma >2 años en mediana → **`P(retiro 12m) < 0.42`**.
   - Si en cambio se sube la volatilidad a `15%–20%` sin recortar la cola intradía, aumentan los quiebres por límite diario y el control sin alfa (`f = 0`, pura convexidad de opción de la prop firm) también alcanza `P(retiro 12m) ~ 0.36–0.45`, comprimiendo o destruyendo la ventaja neta sobre el azar.

---

## 2. ¿Por qué fallaron los intentos intradía ingenuos previos?

1. **`F-CRIPTO-INTRADIA-SIN-BRUTO` (`S1–S9`, `cripto_intradia_20261212`):**
   - Señales crudas de 1H–8H (`S1_XS_FLUJO_TAKER_8H`: `+4.3 bps` bruto vs `10 bps` costo; `S2_XS_EFICIENCIA_4H`: `+1.1 bps`; `S5_FUNDING_HORA`: `-7.2 bps` bruto; `S6_BTC_LIDERA_ALTS`: `-6.9 bps`; `S4_EUFORIA_FADE`: `-35.3 bps`, `t = -2.15`).
   - **Lección 1 (Matemática del Taker):** Con costos taker reales de Binance/Bybit (`10–14 bps` RT con spread e impacto), una rotación de `1.0x/día` (`30x/mes`) impone un arrastre de **`~42%–50%` anual**. Ningún factor transversal puro de 4H–8H genera suficiente bruto por operación para pagar rotación diaria sin amortiguación.
   - **Lección 2 (Signo de Euforia / Funding):** En cripto, *fadear* euforia pierde dinero (`-35 bps`): la continuidad de flujo y eficiencia domina. Y perseguir funding por hora (`S5`) pierde en precio (`-22 bps`) más de lo que cobra en funding (`+14 bps`) por reversión/desarme alrededor del corte.
2. **`F-CRIPTO-MN-4H1D-DESC-NO` (`cripto_mn_4h1d_20261214`):**
   - Rebalanceo 24H crudo (`top-6 / bot-6` sin banda muerta ni escalonamiento): `XS_TAKER_IMBALANCE_24H` cayó de `Sh +0.674` (0 bps) a `-0.452` (10 bps) por rotación de `1.23x/día`.
   - En contraste, cuando se comprimió la rotación con **banda muerta / escalonamiento** (`XS_TAKER_FLOW_7D_DB`, `H4_CM4_42b_S12`, `H4_XSMOM_CNT_42b_S12`), la señal sobrevivió holgadamente a `10–20 bps` e incluso `40 bps`!
3. **`F-CRIPTO-ID44-DISPERSION-FUNDING` (`PISTA_VIVA`):**
   - Alternar semanalmente entre `CRIPTO_COMBO` y tendencia `BTC/ETH` según la dispersión transversal de funding del top-30 logró `DESC Sh = 0.946` (`0.597` sin 2024; `0.357` invertida) y elevó `P(retiro 12m)` a `49%–58%`, pero **falló el control contra media cero** por alta volatilidad de la pata direccional (`peor_dia_1x = -16.1%`, `vol = 45.4%`).

---

## 3. Hipótesis de Conversión Swing-a-Intradía / Prop (`S2I_NEON_CRIPTO`)

Para que una conversión de `CM4 + XSMOM + OFI + ID44` sea genuinamente **`VIABLE_HYRO`** (superando `P(retiro 12m | f=0.5) >= 0.50` Y venciendo claramente al control `f=0.0`, con robustez estadística ex-2024, ex-top-3 meses, placebo y BH FDR), debemos atacar **simultáneamente** las 4 palancas estructurales:

### Palanca 1: Compresión de Cola Intradía (Subir el Techo de Volatilidad Segura de 10% → 16–20%)
- **Vol-Targeting Dinámico 4H (causal):** escalar la exposición bruta en tiempo real según la volatilidad realizada de la cartera en las últimas `18–42` barras de 4H (`3–7` días) + cap duro por pata corta (`<= 10–12.5%`) para neutralizar *short squeezes* en altcoins.
- **Freno de Pérdida Intradía / Diario (`Kill-Switch` causal en barras 4H):** si el drawdown acumulado del día UTC (00:00→24:00) supera un umbral proporcional (p.ej. `-1.5σ` o `-2.0σ` diario), reducir/aplanar riesgo hasta la siguiente apertura UTC, recortando la cola izquierda de `-6.6%..-10.5%` sin amputar la cola derecha.
- **Neutralidad Beta-BTC o Control de Exposición Neta:** los peores días 4H de carteras dollar-neutral ocurren cuando los longs tienen beta alta y BTC cae, o los shorts (memecoins/alts de alta beta) hacen squeeze cuando BTC rebota. Testear *inv-vol* + neutralización de beta corta vs *dollar-neutral* puro.

### Palanca 2: Fusión Ortogonal `CM4 + XSMOM + OFI + Funding/ID44` en Cadencias 4H / 8H / 12H / 24H
En el dataset PIT de Kaggle (`221` perpetuos `4H` con `open, high, low, close, qvol, count, taker_qvol` + `funding` diario + `UNIVERSO_PIT.csv`), tenemos los 4 pilares validados:
1. **`CM4` (Eficiencia direccional × Actividad de trades):** `eff_L * log1p(cnt_L / cnt_long)` — captura avance limpio acompañado de expansión de participación minorista/flujo.
2. **`XSMOM` (Momentum transversal ajustado por volatilidad, con y sin actividad/skip):** `ret_L / vol` y `xsmom * cnt_ratio`.
3. **`OFI` (Flujo agresor Taker no-OHLC):** `ofi = (2*taker_qvol - qvol)/qvol`, `ofi_z`, `signed_vol`, `ofi_accel` — ortogonal a precio (`corr ~ 0.20`).
4. **`ID44` / Funding (Carry + Dispersión de Régimen):**
   - **A nivel transversal (score):** penalizar/filtrar extremos de funding adverso (evitar pagar funding extremo en longs o shortear shorts hacinados con funding muy negativo propensos a squeeze), o combinar tilt de carry/funding con `CM4+XSMOM+OFI`.
   - **A nivel de régimen (`ID44` rápido en 4H/8H/24H):** usar la **dispersión transversal de funding** (`IQR` o `std` del top-30) para modular dinámicamente el peso entre el núcleo transversal market-neutral (`CM4+XSMOM+OFI`) y una pata direccional de **alta calidad / baja cola** (`BTC/ETH` filtrado por tendencia + OFI + vol-target, o simplemente escalar el gross del núcleo XS cuando la dispersión es favorable vs defensiva!).

### Palanca 3: Ventanas de Liquidación de Funding 8H (`00:00 / 08:00 / 16:00 UTC`) y Compresión de Rotación
- En lugar de rebalancear ciegamente cada barra 4H (rotación explosiva), comparar sistemáticamente:
  - **Rebalanceo 4H escalonado (`S6 / S12 / S18 / S24`)** — suaviza turnover a `4–10x/mes` manteniendo reacción intradía.
  - **Rebalanceo sincronizado a ventanas de Funding 8H (`00:00, 08:00, 16:00 UTC`)** y **12H (`00:00, 12:00 UTC`)** y **24H (`00:00 UTC`)**.
  - **Banda muerta de ranking (`hold_rank` hysteresis: entrar top-K, sostener hasta rank `<= H`)** — reduce rotación `40%–60%` manteniendo neutralidad exacta por pata (top-K long vs bot-K short re-normalizado a `+0.5 / -0.5`), corrigiendo el defecto de deriva neta de la banda de peso `0.01` de `cripto_deadband_v2`.
  - **Variantes `Flat-by-Session` (sin riesgo overnight completo):** operar únicamente ventanas activas de 8H/12H o sesiones `00–12 UTC` / `08–20 UTC` / `12–24 UTC` / post-funding `00–08, 08–16, 16–24` condicionadas por `CM4 + XSMOM + OFI` para verificar si el alfa se concentra en ventanas horarias específicas o se pierde al cerrar diario.

### Palanca 4: Microestructura Local 1m (`BTC/ETH`) + Panel Funding Real 8H (`0` hits previos)
- En paralelo al barrido masivo de Kaggle, ejecutar un estudio local estricto `DESC` sobre:
  1. **`funding_8h_panel_pre20261001.parquet` (`221` pares × `19.243` slots exactos de 8H):** medir si la dispersión y los extremos de funding **exactos de 8H** (sin el promedio diario `/6` de `1d_funding`) mejoran el timing en las ventanas `00:00 / 08:00 / 16:00 UTC` junto con `CM4+XSMOM+OFI` (4H PIT).
  2. **`BTCUSDT_1m.parquet` & `ETHUSDT_1m.parquet` (`3.55M` filas con `taker_quote`):** medir eventos intradía puros (flat al cierre de ventana, cero overnight) alrededor de las 3 liquidaciones diarias de funding (`00:00, 08:00, 16:00 UTC`):
     - Pre-settlement (`-60m → 0m`, `-120m → 0m`) y Post-settlement (`0m → +30m`, `+60m`, `+240m`, `+480m`) condicionados por: signo/magnitud del funding 8H, flujo taker 1m previo (`OFI_1m`), y dirección tendencial `CM4/XSMOM` previa.

---

## 4. Protocolo de Evaluación Brutal (Anti-Data-Mining & Anti-Fuga)

1. **Partición:** **100% A5 `DESC` únicamente** (`a5_bloque(td) == "DESC"`, `< 2026-10-01`). `REP`, `HOLDOUT`, `EMBARGO` y `TERMINAL` excluidos/enmascarados antes de calcular cualquier métrica o calibración.
2. **Universo sin Sesgo de Supervivencia:** Exclusión estricta de `TRADFI_EXCLUDE` + acciones tokenizadas (`SNDKUSDT`, `SKHYNIXUSDT`, etc.). Se evalúan ambos universos causales:
   - `PIT_TOP25`: `UNIVERSO_PIT.csv` + histéresis de volumen (`<=20 / <=25`) + `vol >= 25%` (estándar EdgeLab).
   - `BYBIT_TOP30_LIQ`: subconjunto causal líquido (`mediana QV 30d >= $50M`, `>= 180d` listado en Bybit sin mirar bajas futuras) para realismo HyroTrader.
3. **Matriz de Costos Completa:** Cada una de las **200–350+ variantes** se evalúa exactamente a:
   - **`0 bps`** (techo bruto / Lighter maker cero-fee ideal),
   - **`10 bps` RT** (maker/post-only realista tipo Lighter/Bybit Re-Peg),
   - **`20 bps` RT** (taker conservador Binance/Bybit con spread+impacto),
   - **`40 bps` RT** (estrés severo de deslizamiento).
   - Plus **funding real** incluido en todos los escenarios.
4. **Filtros Estadísticos y de Robustez:**
   - **Sharpe Neto (`0/10/20/40 bps`)**, `t-stat` diario/mensual, **Sharpe ex-2024** y **Sharpe ex-top-3 meses** (para detectar dependencia de un solo régimen o mes).
   - **BH FDR `q-value`** corregido sobre el total **`N_trials`** de la grilla completa (y `N_eff` por autovalores).
   - **Placebo (`p_placebo`)** sobre los mejores candidatos y controles: permutación/inversión de señal y signos aleatorios (`50–200` corridas).
   - **Simulación HyroTrader oficial** (idéntica a `edgelab/propfirm/cuenta.py`, `HYRO_UN_PASO` y `HYRO_DOS_PASOS`, vols `10/12/15/18/20%`, **media contraída `f=0.5` vs control `f=0.0`**) usando el **mínimo intradía 4H real de la cartera** (`min_4h`) y el mínimo pesimista (`min_pes`).

---

## 5. Criterio de Veredicto Honesto

- **`VIABLE_HYRO`:** Al menos una estrategia limpia (en universo operable Bybit/top-30 líquido) cumple simultáneamente en `DESC`:
  1. `q_BH <= 0.10` a `10–20 bps`, `p_placebo <= 0.05`,
  2. Positiva a `40 bps`, `Sharpe ex-2024 >= 0.60` y `Sharpe ex-top-3 meses >= 0.60`,
  3. En HyroTrader (`f = 0.50`, `min_4h`): **`P(retiro 12m) >= 0.50`** Y **`Neto12 > max(0, Neto12_cero)`** con margen claro (no dependiente solo de convexidad de evaluación).
- **`VIABLE_INTRADIA`:** Supera los filtros estadísticos, de costos y de robustez como estrategia intradía/4H-8H rentable en capital propio (o venue maker tipo Lighter/Bybit), pero **no** alcanza `P(retiro 12m) >= 0.50` sobre el control cero en HyroTrader.
- **`NO_VIABLE_PROP`:** Ninguna variante supera simultáneamente los filtros de costos, multiplicidad BH FDR, ex-2024/ex-top-3, placebo y el criterio HyroTrader sobre control cero.
