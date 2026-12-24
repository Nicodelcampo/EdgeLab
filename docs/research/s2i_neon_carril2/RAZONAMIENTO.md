# Fase 1 — Razonamiento Profundo: Conversión Swing-to-Intraday Prop de las Patas No-IBS de `CARRIL2`

**Familia:** `S2I_NEON_CARRIL2`  
**Alcance estricto anti-fuga:** SÓLO partición `A5 DESC` (`< 2026-10-01`). `REP`, `HOLDOUT`, `EMBARGO` y `TERMINAL` no se leen ni se tocan.  
**Restricción operativa prop:** 100% *flat* antes de las `16:40 ET` (sin tenencia nocturna de cambio de sesión `17:00–18:00 ET` ni fin de semana), exclusión de empalmes `K68`, fricción canónica y fricción real ajustada por spread horario (`18:05` vs `18:30` vs `RTH` vs `16:00–16:35`).

---

## 1. Diagnóstico Forense: Por Qué Murió la Versión Neteada Diaria (`Idea 73`)

En `docs/research/carril2_neteada_20261221/EXPLORACION.md` (`F-CARRIL2-NETEADA-SESION-NO`), netear las 16 series congeladas de `Carril2_Sell16` en sesiones CME (`18:05–16:35 ET`, tope 1 R/día) colapsó:

- `CARRIL2_BIN_5M` (sin stop): `16,07 d/mes`, bruto `+0,048 R/op`, costo `0,045 R/op`, **neto `+0,003 R/op` (`Sh 0,05`, `2018+ Sh -0,27`, `2022+ Sh -0,56`)**.
- `CARRIL2_SIN_IBS` (excluyendo `C2_IBS_ES/NQ`): `15,85 d/mes`, **neto `+0,005 R/op` (`Sh 0,08`, `2022+ Sh -0,59`)**.
- **Control crítico de solapamiento:** el `95,6%` de los días de `IBS10` (`306/320`) caía dentro de `Carril2_Sell16`. Al quitar los días de `IBS10`, los **2.129 días restantes** rindieron **`-0,012 R/op` (`-0,076 R/mes`, `Sh -0,18`, `2022+ Sh -0,34`)**.

### Los Cuatro Mecanismos Exactos de Destrucción de Edge

1. **Impuesto de Reapertura sobre Tenencias Multi-Día Rancias (*Stale Carry Tax*):**  
   Las reglas swing originales (`C2_D7`, `C2_VBB`, `C2_VZ`, `C2_TOM`, `C2_ROT`, `ID08`) fueron diseñadas para pagar **1 sola fricción ida y vuelta** a lo largo de 4 a 21 sesiones (`fricR_med ≈ 0,015 R`). Al convertirlas ingenuamente en sesiones diarias `18:05–16:35`, una posición mensual como `C2_ROT` o un hold de 8–10 días como `C2_TOM`/`C2_D7` paga **8× a 21× la fricción** (`0,045 R` diarios en costo canónico), mientras el alfa marginal de los días 2..N decae hacia la deriva incondicional del índice (`~+0,03–0,04 R/día`).
2. **Dilución por Unión Indiscriminada (`16,07 días/mes`):**  
   Unir 16 series con lógica `OR` deja el portafolio invertido el **76% de los días hábiles**. Cuando se opera 3 de cada 4 días, la estrategia se convierte en un *beta* caro con rotación diaria. Además, `GC` (oro en sesión CME diaria) mostró ser fuertemente negativo en reapertura diaria (`F-ORO-GOLDMAN-NKD-VOLSURFACE-SESION-NO`, bruto `+0,00` vs costo `0,05–0,06 R`).
3. **Trampa Microestructural de las `18:05 ET` (Medida en `costo_1805_indices_20261221/MEDICION.md`):**  
   El costo canónico del SDK asume spreads de RTH (`MES 1,10t`, `MNQ 2,11t`, `MYM 1,69t`, `MGC 2,72t`). Pero la medición real tick-a-tick en `E:\DatosNT8\tick_history` demostró que a las `18:05–18:15 ET` el libro está ilíquido:
   - `NQ`: **`8,45 ticks`** a las `18:05–18:15` (vs `6,70t` a `18:30–20:00` y `3,56t` en `RTH`; y `5,53t` al cerrar `16:00–16:35`).
   - `MYM`: **`6,40 ticks`** a las `18:05–18:15` (vs `3,27t` a `18:30–20:00` y `1,73t` en `RTH`).
   - `MGC`: **`6,82 ticks`** a las `18:05–18:15` (vs `3,97t` a `18:30–20:00` y `3,02t` en `RTH`).
   - `ES`: **`1,33 ticks`** a las `18:05–18:15` y apenas **`1,18 ticks`** a las `18:30–20:00` (casi igual a RTH `1,09t`).
   En otras palabras, entrar a las `18:05` en canasta equiponderada con `NQ/YM/GC` y salir a las `16:35` paga hasta **+60% más fricción real** que la tabla canónica!
4. **Paradoja del Stop Prop + Crashes (`F-REVERSION-CORTA-APAGADA-2018` y `F-IBS-REENTRADA-CIEGA-EXPLICA-RESCATE`):**  
   - En reglas de reversión (`D7`, `TT`, `VBB`), el deterioro post-2018 proviene en gran parte de días de *crash* severo donde el mercado cae sin freno.
   - Sin embargo, poner un stop rígido de `0,75–1,25 ATR` sin reentrada amputa la recuperación intradía (*whipsaw*): en `IBS10`, el stop `1,0 ATR` fijo destruyó 65% del retorno (`+0,175 → +0,060 ATR/mes`), pero **reentrar a ciegas (`REENT_0m` / `REENT_30m`)** recuperó prácticamente todo (`+0,165 ATR/mes`, `t = +3,00`).
   - Por otro lado, `limite_con_respaldo` (`F-LIMITE-RESPALDO-SELECCION-ADVERSA`) **empeoró** `C2_VZ` (`+0,046 → +0,018 R`) porque los días no llenados eran los mejores (`+0,65 R` a mercado). Por eso **no** repetiremos entradas límite pasivas aquí.

---

## 2. Hipótesis de Rescate Estructural para las Patas No-IBS

En lugar de barrer parámetros al azar, probamos **5 mecanismos económicos y microestructurales concretos**, exigiendo que cada candidato sobreviva **específicamente en días SIN `IBS10`** y bajo **spread horario real**:

### H1 — Concentración en el Día 1 (*Day-1 Front-Loading*)
Si la ventaja de `Double7` (`C2_D7`), `Turnaround Tuesday` (`C2_TT`), `VIX Bollinger Spike` (`C2_VBB`), `Compresión Vol` (`C2_VZ`) y `Descompresión VIX9D/VIX` (`ID08`) proviene de un shock de estado o rebalanceo inmediato, entonces el bruto por sesión debe concentrarse en la **primera sesión (`Day 1`)** (o `D1–D2` / `D1–D3` en `ID08`), mientras que los días posteriores sólo suman costo de reapertura.
- **Contraste explícito:** compararemos `D1` (inicio fresco) vs `ALL` (todos los días en que la condición sigue activa) vs `SWING_HOLD` (reapertura diaria durante toda la vida del swing).
- **Guardia de crash causal:** probaremos filtro ex-ante `VIX_prev < 35` en las patas de reversión (`D7_D1`, `UNION_D1`) para aislar el factor *pierde en crashes* (`F-REVERSION-CORTA-APAGADA-2018`).

### H2 — Confluencia No-IBS (`>= 2` Señales Simultáneas) y Combinaciones Ortogonales a `IBS10`
En vez de sumar 16 señales por `OR` (16 d/m), probamos:
- **Confluencia por intersección (`CONF_NONIBS_GE2`):** `>= 2` patas no-IBS activas el mismo día (p. ej. `D7 + VBB`, `TT + C2_VZ`, `VBB + ID08`, `D7 + TT`). Menos días/mes, mayor convicción económica y mayor relación bruto/costo.
- **Canasta de Régimen de Volatilidad (`C2_VZ` + `ID08`):** `C2_VZ` (compresión de vol `cz < -1`) y `ID08` (descompresión de estrés `VIX9D/VIX` bajando de `>= 1,10` a `< 1,00`) son señales impulsadas por la superficie de volatilidad, **estructuralmente descorrelacionadas de `IBS10`** (que requiere un cierre diario de precio en el 10% inferior del rango). Esta es la candidata más limpia para aportar **verdadero alfa incremental sobre `IBS10`**.
- **Control `NO_IBS10` obligatorio:** para **cada una** de las 450+ combinaciones evaluadas, mediremos el desempeño aislando estrictamente los días donde `IBS10 == False` (ningún índice cerró con `IBS < 0,10`), además de la correlación mensual con `IBS10` y el `Delta Sharpe` al combinarla con `IBS10`.

### H3 — Rescate Microestructural: `18:30 ET` / `15:55 ET` + Universo `ES`-Ponderado y `ES`-Solo
- **Ventanas (todas 100% flat `< 16:40 ET`):**
  1. `18:05–16:35` (referencia base de EdgeLab).
  2. `18:30–16:35` (evita la peor iliquidez `18:05–18:30` en `NQ/MYM/MGC` y lleva `ES` a `1,18t`).
  3. `18:30–15:55` (además evita el ensanchamiento de spread `16:00–16:35` en `NQ` de `3,56t → 5,53t` y `MYM` `1,73t → 2,38t`, saliendo 50 min antes del corte prop).
  4. `09:30–15:55` (RTH puro: spread mínimo absoluto, sin riesgo de gap nocturno).
- **Universos:**
  - `4IDX_EQ` (`ES, NQ, YM, RTY` 25% c/u).
  - `ES_WGT` (`50% ES, 20% NQ, 15% YM, 15% RTY`): concentra riesgo en el contrato más líquido del mundo (`1,18t` a las `18:30`).
  - `ES_ONLY` (`100% ES`): costo horario casi idéntico al canónico (`4,65–4,73 ticks RT` vs `10,9–12,8t` en `MNQ`).
  - `5M_EQ` / `GC_ONLY` específicamente para medir si `GC` en `D7` y `ROT` aporta o destruye valor.

### H4 — Palanca Prop de Reentrada Ciega (`REENT_0m` / `REENT_30m`) con Stops Ajustados (`0,75–1,25 ATR`)
En cuentas prop no se puede operar sin stop diario. Replicando exactamente la lógica causal de `edgelab/sdk/disparadores.py` (`inmediata` con `enfriamiento = 0` o `30` minutos, hasta 2 o 3 disparos):
- Evaluamos si `REENT_0m` / `REENT_30m` rescata el desempeño de `C2_VZ`, `VBB`, `D7_D1`, `TT`, `ID08` y confluencias bajo stops de `0,75 / 1,00 / 1,25 ATR`, **incorporando el costo horario real en cada disparo** (si dispara 1,4 veces promedio, paga 1,4× la fricción horaria del minuto exacto de cada entrada y salida).
- Compararemos tanto en `R/op` como en **`ATR/mes` y `peor día / peor mes`**, para evitar la ilusión óptica de inflar `R` achicando el denominador del stop mientras se multiplica el riesgo diario.

### H5 — Disparadores Intradía Causales en Día 1 (`barrida`, `falla_de_rango`, `vwap_reclamo`, `giro`, `climax`) y `ROT ES/GC` como Filtro de Régimen
- Implementaremos los 5 disparadores causales exactos de `edgelab/sdk/disparadores.py` (`barrida`, `falla_de_rango`, `vwap_reclamo`, `giro`, `climax`) compilados con Numba sobre las patas clave de Día 1 (`18:30–16:35` y `09:30–15:55`, stops `0,75` y `1,00 ATR`, 1 y 3 disparos) y los compararemos directamente contra `FIXED` y `REENT_0m/30m` para separar **selección de cola** vs **efecto reentrada**.
- Para `ROT ES/GC` (`ES/GC > SMA20m`), dado que es un filtro de baja frecuencia (~mensual), probaremos tanto su versión directa (mes completo vs primeros 3 días hábiles del mes) como su uso de **filtro macro de régimen** sobre las patas de índices (`D7_D1`, `TT`, `VBB`, `C2_VZ`, `ID08`).

---

## 3. Protocolo Estadístico Brutal (Fase 2–3 en Kaggle, Sólo `DESC`)

El barrido estructurado en Kaggle (`nicolasbuttaro/s2i-neon-carril2-20261221`) probará **~480–520 combinaciones** estrictamente en `A5 DESC` (`< 2026-10-01`, filtrando `a5_bloque(td) == "DESC"` tanto en futuros M1 como en `cboe_volatility_daily.parquet` desde la carga inicial).

Cada combinación será juzgada por **8 filtros simultáneos**:
1. **Neto horario real (`neto_op_hourly`, `R_mes_hourly`)** usando los spreads medidos por franja horaria de `MEDICION.md`, no sólo el spread canónico RTH.
2. **Sharpe mensual anualizado horario (`Sh_h`)** y **Sharpe excluyendo los 3 mejores días (`Sh_no3`)** (mata dependencias de 2–3 eventos extremos tipo marzo 2020 o abril 2025).
3. **Régimen reciente (`2022–2026 DESC`)**: `Sh_2022` y `R_mes_2022` positivos (o no colapsados).
4. **Valor incremental genuino SIN `IBS10` (`no_ibs_Sh`, `no_ibs_neto_op`, `no_ibs_2022_Sh`, `corr_ibs10`, `delta_Sh_con_IBS10`)**.
5. **Placebo de calendario (`p_placebo`, 400 corrimientos circulares)** preservando la estructura de racimos y correlación entre mercados.
6. **Corrección Benjamini-Hochberg (`q_bh_boot` y `q_bh_placebo`)** sobre **TODO `N_trials`** (sin esconder pruebas).
7. **Supervivencia prop**: `peor_dia`, `peor_mes`, `mdd_mensual`, consistencia de años positivos y mercados positivos (`4/4`).
8. **Consistencia de meseta (*plateau*)**: fracción de variantes vecinas (ventana / stop / universo) que también permanecen positivas en `DESC` y en `NO_IBS10`.

Sólo si un mecanismo pasa **todos** estos filtros se considerará pista viva candidata a pre-registro futuro (sin tocar `REP` ni `HOLDOUT` en esta investigación). Si ninguno sobrevive al control `NO_IBS10` + spread horario + `2022+` + `BH FDR`, se reportará el veredicto negativo con total transparencia.
