# Pautas para Claude: Auditoría, Profundización, Mejoras y Despliegue Rentable del Stack Cripto + Multi-Frente (`2026-12-06`)

Estado: HANDOFF / AUDITORÍA — Todo el código, tests, pre-registros y resultados generados hasta la fecha están commiteados y pusheados en `claude/vibrant-clarke-s9z6e2` (`23cdc51c2`). **`TERMINAL >= 2026-10-01` y los `HOLDOUT A5` de `Macro_MVC` (`63m`), `USDJPY`, `EURUSD` y `XAUUSD` permanecen sellados.**

---

## 0. Inventario exacto subido en esta rama (qué revisar primero)

1. **Núcleo Cripto PIT (`1D`, `4H`, `Simulador K28`, `Re-Peg 15m`):**
   - `edgelab/cripto_simulador.py` (`simular_cartera_cripto`, calibrado `K28` en `config/simuladores_baseline.json`).
   - `edgelab/cripto_builder_v2.py` + `tools/run_cripto_builder_v2.py` (**`V2` confirmó `HOLDOUT A5` `18m` con `Sharpe 1,47`, `z_Stouffer = 4,06`**, ver `docs/research/cripto_combo_holdout_a5_20261205/RESULTADO.md`).
   - `edgelab/cripto_builder_4h.py` + `tools/run_cripto_4h_pre2021_y_squeeze.py` (`H4_ENS_SQUEEZE_CTRL` Spot `2,96`, baja peor racha intradía `-51%`).
   - `edgelab/cripto_algocloud_scores.py` + `tools/run_algocloud_scores_cripto.py` (evalúa `6` arquetipos de `SCORES`; `AC_S3_AROON_OSC25` dio `DR 1,22`, marcado en `FACTORES.jsonl` como `SIN_FACTOR` por correlación `0,71` con `V2`).
   - `edgelab/cripto_builder_v3.py` (`reneutralizar_y_escalar_pesos` + `V3_1D_AROON_NATR_NET` `DR 1,63`) y `tools/run_cripto_hibrido_v31d_v24h.py` (**`HIBRIDO_50_50`**: `50% V3_1D [1,00x, |net|=0] + 50% V2_4H_SQZ_CLEAN` → `DR 1,71` taker, `1,74` Lighter `Re-Peg 15m`, `Spot 32m 2,51`).
   - `edgelab/cripto_ejecucion_intradia.py` (`auditar_repeg_postonly_15m` en `1D` `7.965` ventanas → **`13,34 bps RT`** BNB / **`10,05 bps`** Lighter; y `4H` `47.790` ventanas → **`12,71 bps RT`** BNB / **`9,43 bps`** Lighter) y `edgelab/cripto_ejecutor_repeg.py` (máquina de estados `dry-run` `PlanificadorRepeg`).
   - `docs/research/cripto_builder_flujo_20261205/BROKERS_Y_ORDENES_LIMITE.md` (auditoría API/tarifas de Binance, Bybit, MEXC, Hyperliquid, Lighter y CME).
2. **Cartera Multi-Frente & `K27`:**
   - `tools/run_cartera_multifrente_cripto_tradfi.py` (`HOLDOUT A5` `18m` conjunto `Cripto v2 + Carril 2` = **`Sharpe 1,850`, `MDD -2,52%`, `Calmar 5,15`**).
   - `tools/evaluar_tercer_frente_k27.py` (`Macro_MVC` `63m` da potencia `K27` `0,224 < 0,80` → **`NO_ABRIR_E8`**; debe ir directo a `e-proceso` en forward).
3. **Auditoría `233` bloques AlgoCloud & cierre FX SQX (`NO_REPETIR`):**
   - `tools/auditar_algocloud_233.py` (`docs/research/algocloud_233_bloques_20261206/AUDITORIA_PROFUNDA_233_BLOQUES.md`: detecta **`98/233` bloques con `Shift=0`** que requieren `t-1` estricto).
   - `tools/evaluar_motor_builder.py` (`p_Fisher = 0,55` en `REP`) y `tools/run_fx_stop_usdjpy_desc.py` (`USDJPY DESC` `2.165` días → `Sharpe neto -0,033` vs `0,657` bruto; `NO_REPETIR`). **`XAUUSD` corre aparte localmente y no debe tocarse hasta finalizar.**

---

## 1. Pautas para Auditar (resolver tensiones estadísticas reales)

Antes de aprobar cambios hacia papel o dinero real, Claude debe ejecutar estas `4` verificaciones objetivas (sin tocar `>= 2026-10-01` ni re-abrir `HOLDOUT A5`):

1. **Separar selección post-hoc de ingeniería pura (`V2_COMBO_UNIT` vs `HIBRIDO_50_50`):**
   - `FACTORES.jsonl` (`F-CRIPTO-BUILDER-V3`, `F-ALGOCLOUD-SCORES-CRIPTO`) advierte con razón que `V3_1D` y `HIBRIDO_50_50` se armaron después de observar `AlgoCloud SCORES` en `DESC+REP` (`+0,07` de Sharpe sobre `V2_COMBO_UNIT`: `1,71` vs `1,64`), mientras que **`V2` ya abrió `HOLDOUT A5`**.
   - **Qué medir:**
     - Bootstrap por bloques móviles (`block = 21d`, `2.000` réplicas) sobre la diferencia apareada diaria `d_t = pnl_hibrido[t] - pnl_v2_unit[t]` tanto en `DESC (39m)` solo como en `Spot 2018–2020 (32m)`: verificar si `ΔSharpe` es estadísticamente distinto de cero o ruido dentro del error estándar (`SE_51m ≈ 0,48`).
     - **Ablación limpia en `DESC (39m)` solamente:** aislar cuánto aporta **`Signal Netting` + `reneutralizar_y_escalar_pesos(1,00x)`** aplicado sobre **`V2` puro** (mejora puramente estructural sin agregar indicadores nuevos) vs la incorporación de `AroonOsc(25)` y `-NATR(20)`.
     - **Criterio de decisión honesto:** si `ΔSharpe` de `Aroon/-NATR` no tiene significancia robusta en `DESC` + `Spot`, **mantener los pesos de `V2` (cuyo `HOLDOUT A5` es 100% válido) combinados exclusivamente con `Signal Netting` + `reneutralizar_y_escalar_pesos` + `Re-Peg 15m`**. No gastar un segundo holdout sobre la misma ventana `18m`.
2. **Validación evento-a-evento `15m` vs simulador diario `K28` (`paridad de ejecución`):**
   - Hoy `binance_bnb_repeg15m` (`1,66`) y `lighter_repeg15m` (`1,74`) en `run_cripto_hibrido_v31d_v24h.py` inyectan los promedios empíricos de `auditar_repeg_postonly_15m` (`p_fill = 91,7%–92,0%`, `adv = 0,42–0,44 bps`, `chase = 56,9–58,5 bps`) dentro del modelo diario/4H.
   - Auditar si esos parámetros cambian en las **alts de cola del universo PIT (`rango 11–25`)** frente a los `15` pares más líquidos descargados en `data/crypto_binance_15m_calib/`, simulando al menos una submuestra de alts medianas en `15m` reales y verificando que `maker_fill_rate` y `adverse_bps` no se degraden por menor profundidad.
3. **Verificación de `reneutralizar_y_escalar_pesos` sobre rotación y slippage:**
   - En `run_cripto_hibrido_v31d_v24h.py`, al escalar `V3_1D` de `0,759x` a `1,00x` bruto, su rotación subió de `1,97x/m` a `2,73x/m`. Auditar si mantener `bruto_objetivo = None` + re-neutralización mínima (o aplicar un `deadband` de rebalanceo) rinde mejor retorno neto después de impacto en tamaños `>= $100k`.
4. **Integridad de paridad horaria y funding:**
   - Revisar que la repartición `funding / 6` en `edgelab/cripto_builder_4h.py` coincida con los cobros reales cada `8h` (`00:00`, `08:00`, `16:00` UTC) cuando la posición `4H` cambia en barras impares (`04/12/20` UTC).

---

## 2. Pautas para Profundizar y Mejorar el Edge (sin sobreajustar)

1. **Reducir rotación inútil con bandas muertas (`deadband` de pesos):**
   - La pata `4H` (`V2_4H_CLEAN`) rota **`6,96x/mes`** (`~$4.442` en costos en `51m` sobre `$10k`), comiéndose casi `~20%` del bruto (`+$19.219` precio → `+$16.792` neto).
   - Probar en `DESC (39m)` una regla simple sin grilla (ej. no ejecutar deltas individuales `|Δw_i| < 0,01` o `< 0,015`, re-neutralizando el residuo) para medir cuánto baja la rotación en `4H` y `1D` manteniendo el Sharpe.
2. **Paridad de volatilidad causal `1D` vs `4H` (en lugar de `50/50` nominal):**
   - `V2_4H_CLEAN` ya aplica `target_vol_ann = 0,35`, por lo que su volatilidad realizada diaria es menor que la de `1D` a bruto `1,00x`. Medir en `DESC` si ponderar ambas patas por `1 / vol_60d` causal mejora el Calmar conjunto.
3. **Rescatar sólo las 2 piezas valiosas no probadas de los datos locales ya descargados:**
   - Cruzar `Cripto` contra métricas reales de posicionamiento/desarme en **`4H`** o usar `basis perp vs spot` (ya están cacheados `Spot` y `Perps` en `data/`) exclusivamente como **filtro de crowding en extremos** — nunca como factor semanal simple (ya refutado en `CRIPTO_OI_POSICIONAMIENTO`).
   - En paralelo (frente TradFi/Prop sin overnight): auditar causalidad (`Shift=0`, filtros de fecha `K48`) de `C:\StrategyQuantX145\user\settings\StrategyTemplates\MNQ_RTH_Gap_ATR_Template.sqx` + bloques `ENTRY_BO/VOL` (`Shift=1`) de AlgoCloud sobre `M1NT8`.

---

## 3. Pautas para Aplicar y Maximizar las Ganancias Operativas de Dinero

Para convertir Sharpe validado en **crecimiento compuesto geométrico máximo (`g = μ - σ² / 2`) sin riesgo de ruina**:

1. **Arquitectura de ejecución en Cripto (ahorro compuesto directo):**
   - **Venue primario (`$25k → $2M`):** **Binance Futures USD-M** con fee `BNB` en API (`1,5 bps` maker / `3,75 bps` taker) y **`PlanificadorRepeg` en modo `GTX` (`Post-Only`)** cada `15m` (`cap_chase = 25 bps`, ventana `60m`, fallback `TWAP-Taker`). En la calibración real logra `~12,7–13,3 bps RT` y sostiene Sharpe `~1,64–1,71` hasta `$2M`.
   - **Venue secundario opcional (`< 25%` del capital cripto):** **Lighter** (`0%/0%`, `9,4–10,1 bps RT`), **únicamente tras auditar en vivo**: (a) profundidad real de orderbook en alts `rango 11–25` y (b) impacto real de su *speed bump* de `300ms` sobre `Re-Peg`. Nunca concentrar >25% en un DEX nuevo por riesgo de liquidez/contraparte.
   - **Implementar en `edgelab/cripto_ejecutor_repeg.py`:** añadir soporte de `deadband` de rebalanceo, `minNotional` por par (`$10–$20` en Binance), verificación de salud/conectividad API y reconciliación en tiempo real de `costo_real_bps_rt` vs `costo_esperado_simulador`.
2. **Palanca real de rentabilidad: Cartera Multi-Frente + Tamaño por Volatilidad Objetivo (no operar cripto suelto a 25% vol):**
   - Cripto solo (`HIBRIDO` o `V2`) tiene `MDD ~ -26%` sobre su propio notional (`-$2.600` sobre `$10k`, peor mechas intradía `-$4.337`). Operarlo suelto con apalancamiento alto destruye tasa geométrica.
   - Al combinarlo en cartera con **`Carril 2`** (IB, acciones/ETFs, **`HOLDOUT A5` conjunto ya confirmado: `Sharpe 1,850`, `MDD -2,52%`, `Calmar 5,15`**) y seguir **`Macro_MVC`** por `e-proceso` en forward (`corr = -0,15` con Cripto, baja el MDD en `51m` de `-7,2%` a `-4,4%`), la caída máxima cae a menos de la mitad y el **`Calmar` sube a `> 2,0–5,0`**, permitiendo **escalar el riesgo objetivo conjunto (`vol targeting` `10% → 15–18%` anual según tolerancia de DD)** con mucha mayor rentabilidad esperada por dólar arriesgado que apalancar un solo frente.
   - Respetar **`F-FRENO-DIARIO-NO`**: no usar *stops* diarios arbitrarios de PnL; dimensionar mediante fracción de Kelly (`0,25x–0,50x` de la tabla empírica), `target_vol_ann` causal y tope de posición individual (`<= 0,20` largo, `<= 0,125` corto en `4H`).
3. **Escalera obligatoria hacia dinero real (`TERMINAL >= 2026-10-01` intacto):**
   - **Paso 1 (Shadow / Paper 4–6 semanas):** correr diariamente en `00:00 UTC` (`1D`) y cada `4H` con `PlanificadorRepeg` en modo orden real de testnet/paper o cotización L1 viva, midiendo la divergencia exacta entre `fill rate real` y `91,7–92,0%`.
   - **Paso 2 (Canario real acotado + `e-proceso` sobre `TERMINAL >= 2026-10-01`):** activar en capital real pequeño (`5%–10%` del tamaño objetivo) registrando cada sesión bajo protocolo `e-proceso` (`K27`/`K51`) mientras corre en paralelo con `Carril 2` (`IB`).
   - **Paso 3 (Escalado por evidencia):** subir tamaño gradualmente hacia el `100%` del presupuesto objetivo (`$100k–$500k+`) únicamente cuando el `e-proceso` confirme consistencia operativa y paridad de costos (`<= 15 bps RT` realizados en Binance).

**Aporte al referente:** deja a Claude una hoja de ruta auditable para depurar sesgos de selección entre `V2` y `V3/HIBRIDO`, eliminar costos muertos por rotación y desplegar `Cripto 1D+4H + Carril 2` con máxima tasa compuesta y riesgo controlado.
