# Descubrimientos que aportan al edge y rentabilidad (2026-12-25/26)

Fecha: 2026-12-26
Estado: TRANSFERENCIA_EXPLORATORIA
Rama: `research/descubrimientos-edge-20261226` (PR contra `claude/vibrant-clarke-s9z6e2`)
Alcance: estrictamente `DESC (< 2026-10-01)` en partición `HOLDOUT-A5`. Sin lecturas de `REP`, `HOLDOUT`, `EMBARGO` ni `TERMINAL`.

Síntesis ejecutiva para la sesión en la nube (`PR #240`) con todos los hallazgos que aportan al edge, rentabilidad o disciplina de ejecución/costos. Se excluye intencionalmente `nt8/strategies/EdgeLabTRZV2_AntiCopy.cs`, que permanece en `research/ruptura-previa-anticopy-20261225` mientras se corrige paridad `NQ`/`MNQ`.

---

## 1. Mejoras estructurales a `RUPTURA_PREVIA` (`NQ`)

Detalle completo: [`ruptura_previa_mejora_20261225/EXPLORACION.md`](../research/ruptura_previa_mejora_20261225/EXPLORACION.md) · [`exploracion_derivada_20261225/EXPLORACION.md`](../research/exploracion_derivada_20261225/EXPLORACION.md)

- **`B5_COMBO_delay0935_s020`** (`delay 09:35`, `vela = 5m`, salida `VWAP RTH`, stop `0,20 U`, piso de fricción `<= 0,06 R`):
  - Rescata `2011–2019`: de **`-0,181 R`** (`t = -2,05`) a **`-0,003 R`** (`t = -0,12`).
  - `ALL 2008–2026 DESC`: sube de `+0,16 R/mes` (`t = 0,33`, `Sh = +0,10`, `C4`) a **`+0,64 R/mes`** (`t = 2,94`, `Sh = +0,89`, `C3`), placebo `p = 0,016`, `corr ORB_NQ = +0,37`.
- **`H1_NQ_delay0935_Conv2x`** (tamaño `2x` cuando consenso de contexto `3/3`, `1x` en `2/3`):
  - `ALL 2008–2026 DESC`: **`+0,89 R/mes`** (`+0,123 R/op`, `t = 3,11`, `Sh = +0,95`, `MaxDD = -15,2 R`, `55%` meses positivos, `C3`).
  - `2020+ DESC`: **`+2,28 R/mes`** (`t = 3,21`), estable con `+1m` de latencia (`+1,94 R/mes`, `t = 2,74`), meseta horaria `09:32–09:40`.
- **Trampa metodológica clave:** en `CONTEXTO_RUPTURA`, la componente `ayer` (toques a EMA20 en velas de 15m) **debe** medirse estrictamente sobre RTH previo (`09:30–16:00 NY`, `slice(62, 88)`), jamás sobre *overnight* (en `exploracion_derivada_20261225`, incluir *overnight* tiró `NQ` de `+0,64 / t = 2,94` a `+0,27 / t = 1,23`).
- **Cierre multiactivo:** no transferir `RUPTURA_PREVIA` a los otros 13 futuros. Fuera de `NQ` (`+0,64 R/mes`) y `RTY` marginal (`+0,34 R/mes`), todos quedaron `<= 0` tanto en continuación como en *fade* (`ES, YM, EMD, GC, CL, NG, SI, HG, 6E, 6B, ZB, ZN`).

---

## 2. Stack Anti-Copy Ronda 2 (`TRZ V2`, `TRZV V2`, `CORE_TRZVS V2`) y Simulación Lucid Flex 50K

Detalle completo: [`fundedsync_anticopy_r2_stack_20261225/RESULTADO.md`](../research/fundedsync_anticopy_r2_stack_20261225/RESULTADO.md) · [`fundedsync_anticopy_r2_trwn_20261225/RESULTADO.md`](../research/fundedsync_anticopy_r2_trwn_20261225/RESULTADO.md) · [`fundedsync_anticopy_r2_zvs_20261225/RESULTADO.md`](../research/fundedsync_anticopy_r2_zvs_20261225/RESULTADO.md) · [`trzv2_prop_sim_20261225/RESULTADO.md`](../research/trzv2_prop_sim_20261225/RESULTADO.md)

Ronda 1 de referencia: [`fundedsync_anticopy_tr_20261225/RESULTADO.md`](../research/fundedsync_anticopy_tr_20261225/RESULTADO.md) · [`fundedsync_anticopy_zv_20261225/RESULTADO.md`](../research/fundedsync_anticopy_zv_20261225/RESULTADO.md). `A20` queda excluida del núcleo.

- **`TRZ V2`** (`46m DESC`, `MNQ 1x`): **`+251,6 R`** (**`120,9%`** del original, `Sh = 1,96`, `t_m = 3,83`, `67%` meses `+`), `corr diaria = +0,359`, sincronización cruzada `e±60s = 2,6%`, `x±60s = 2,3%`, `exactPx = 1,9%`.
  - Historia larga `2010–2026 DESC` (`116m`): **`+269,0 R`** (`Sh = 1,04`, `MaxDD = -43,3 R`) vs `+113,2 R` (`Sh = 0,53`, `MaxDD = -121,1 R`) del original.
- **`TRZV V2`** (`46m DESC`, `MNQ 1x`): **`+319,7 R`** (**`133,3%`** del original, `Sh = 2,01`, `t_m = 3,94`, `70%` meses `+`), `corr diaria = +0,429`, `e±60s = 4,4%`, `x±60s = 4,5%`, `exactPx = 2,3%`.
  - **`Z_V2`** aporta diversificación pura (`corr diaria = -0,02` con `T_V2` y `V_V2`, `-0,00` con `R_V2`).
- **Simulación Lucid Flex `50K`** (`USD 500` presupuesto, 800 caminos bootstrap por bloques de `5` días hábiles, columna conservadora **MITAD**):
  - `TRZ_V2`: **`+USD 1.560`** (`12m`, `P_perder = 0,37`) / **`+USD 3.697`** (`24m`, `P_perder = 0,19`).
  - `TRZV_V2`: **`+USD 1.888`** (`12m`, `P_perder = 0,35`) / **`+USD 4.165`** (`24m`, `P_perder = 0,27`).
  - `CORE_TRZVS_V2`: **`+USD 2.311`** (`12m`, `P_perder = 0,39`) / **`+USD 4.631`** (`24m`, `P_perder = 0,38`).
- **Nota honesta:** retención `> 100%` en `DESC` combina rediseño estructural real y riesgo de selección por iterar sobre `2018–2026`. Requiere validación en demo/paper antes de capital real. La estrategia NT8 (`EdgeLabTRZV2_AntiCopy.cs`) **no** se incluye en este PR y sigue en `research/ruptura-previa-anticopy-20261225` mientras se depura paridad `NQ`/`MNQ`.

---

## 3. Costos reales en `263 M` ticks (`bid/ask`) y flujos obligados fuera de `NQ` (`P1` + `P3`)

Detalle completo: [`p1_spread_flujos_reales_20261225/RESULTADO.md`](../research/p1_spread_flujos_reales_20261225/RESULTADO.md) · [`p3_tick_microestructura_20261225/RESULTADO.md`](../research/p3_tick_microestructura_20261225/RESULTADO.md)

Kernel Kaggle ejecutado: `nicolasbuttaro/edgelab-p3-tick-microestructura-20261225` (`COMPLETE`, `263,0 M` ticks reales con `bid_ticks`/`ask_ticks` de `edgelab-liquid-ticks-20261014`).

- **`MGC` nocturno (`18:05–20:00 → 02:00 NY`):** spread real medido en `27,9 M` ticks (`85` días `DESC`) = `4,99t` (`18:00`), `3,37t` (`19:00`), `3,27t` (`20:00`), `2,70t` (`02:00`), promedio nocturno **`~3,44 ticks`** (½ spread RT **`~1,72t`** vs `6,92t` canónico). Al reemplazar el fallback canónico, `MGC 0,30 ATR` pasa a **`~+0,055 ATR` neto**.
- **`SI` (`SIL`) reapertura `0,30 ATR`:** **`+0,1268 ATR` neto** (`t = +2,3`, `n = 70`) con spread real `2,95 / 1,95t`; sobrevive a `1,5x` (`+0,1161 ATR`, `t = +2,1`) y `2x` (`+0,1054 ATR`, `t = +1,9`), `+USD 185,5/op`, `MaxDD -USD 1.336` (**`PAPER`**).
- **`6J` Fix Tokio (`09:55 JST` días 25 y último hábil → `02:00 NY`):** spread real en `6,9 M` ticks (`115` días `DESC`) = **`1,06–1,07 ticks`** (`94%` del tiempo a `1 tick`), costo real `~USD 11,3/contrato` (`~0,012 ATR`) → sobrevive holgado frente al bruto documentado `+0,110 ATR`.
- **Regla de ejecución en rupturas `NQ` (`61,0 M` ticks reales, `K40/K43`):** las órdenes límite pasivas sufren selección adversa extrema. El `5–6%` de rupturas que **no llenan** rinden **`+169 a +182 pts`** en promedio contra **`-12 a -15 pts`** cuando sí llenan (`timeout 5m`: `-4,43` vs `-3,26 pts` a mercado; `15m`: `-5,30` vs `-3,26 pts`). Ejecutar rupturas `NQ` (`T_V2`, `V_V2`, `ORB`) **siempre a mercado**.
- **Pistas piloto OFI (`bid/ask` real, `n = 22..24`, muestra chica, NO confirmadas):**
  - `H_0830_ES_CONT_120M`: `+0,1327 ATR`, `t = +2,54`, `p_perm = 0,005`.
  - `H_0830_GC_CONT_30M`: `+0,0603 ATR`, `t = +1,99`, `p_perm = 0,035`.
  - `H_OP5_NQ_CONT_1130`: `+0,1003 ATR`, `t = +1,80`, `p_perm = 0,110`.

---

## 4. Cripto HyroTrader intrahora y cierre de reversión `4H` majors (`P2`)

Detalle completo: [`p2_cripto_hyro_maker_20261225/RESULTADO.md`](../research/p2_cripto_hyro_maker_20261225/RESULTADO.md)

- **Estrés simultáneo `H/L` intrahora en HyroTrader (`-4,0%` diario, `-8,0%` total, `8` majors Binance `1h`):**
  - `10%` vol: peor excursión **`-5,75%`**, `3` días `<= -4,0%` intrahora (`1` al cierre).
  - `12%` vol: peor excursión **`-6,90%`**, `6` días `<= -4,0%` intrahora (`1` al cierre).
  - `15%` vol: peor excursión **`-8,63%`**, `9` días `<= -4,0%` intrahora (`2` al cierre).
  - Acción: calibrar tope de pérdida intrahora antes de pasar a evaluación real.
- **Reversión transversal `4H` (`8` majors Binance):** bruto por unidad de turnover = **`0,44 bps`** (`Sh = +0,38`). Inviable incluso a `0 bps` maker con `2 bps` de selección adversa (`Sh = -1,36`) o a `2 bps`/lado (`Sh = -1,36` a `-6,75`). **Cerrar esa pista.**

---

## 5. Hoja de ruta intradía y nota de inventario para `PEDIDO_DATOS_2026-12-26_nube_a_local.md`

- **Hoja de ruta intradía:** [`hoja_ruta_edge_intradia_20261225/DIAGNOSTICO_Y_RUMBO.md`](../research/hoja_ruta_edge_intradia_20261225/DIAGNOSTICO_Y_RUMBO.md) — síntesis de frentes cerrados y priorización `P0–P4`.
- **Nota de inventario para la nube ([`PEDIDO_DATOS_2026-12-26_nube_a_local.md`](PEDIDO_DATOS_2026-12-26_nube_a_local.md)):**
  - Los ticks de **`YM`, `RTY`, `GC`, `6E`, `6J`, `6B`, `ZB` y `MBT`** con `aggressor` + `bid_ticks`/`ask_ticks` (`2025-08` — `RTY` desde `2025-10` — hasta `2026-09-25/30`, ya sin holdout) **ya están en Kaggle** en `nicolasbuttaro/edgelab-liquid-ticks-20261014`. No hay ticks anteriores a julio de 2025 ni en disco ni en Kaggle.
  - **`6J_M1_nonadj_utc.parquet`** (`86,4 MB`) **ya está en Kaggle** en `nicolasbuttaro/edgelab-nt8-m1-6j-nkd`.
  - Sólo faltan ticks de **`CL`, `SI`, `ZN`**. No existen archivos de opciones intradía de `SPX`/`SPY`/`QQQ` ni en disco ni en Kaggle.

---

Aporte al referente: concentra en una rama limpia y revisable los hallazgos con evidencia `DESC` sobre `RUPTURA_PREVIA`, el Stack Anti-Copy V2, costos reales en `263 M` ticks (`bid/ask`), flujos institucionales fuera de `NQ`, límites de HyroTrader y el estado exacto del inventario en Kaggle, sin arrastrar código NT8 aún en depuración.
