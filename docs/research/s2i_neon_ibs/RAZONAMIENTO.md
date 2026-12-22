# Razonamiento Cuantitativo Profundo: Conversión Swing-to-Intraday Prop de la Familia IBS (`S2I_NEON_IBS`)

- **Rama / Carpeta:** `docs/research/s2i_neon_ibs/` (exclusivamente `A5 DESC < 2026-10-01`; `REP`, `HOLDOUT` y `TERMINAL` 100% intocados).
- **Objetivo:** Convertir la familia `IBS` (`IBS_US2`, `IBS_NQ`, `IBS_JP225/NKD`, `IBS_SECTORES` — `PROBABLE, P=0.97` en swing) a ejecución **intradía apta para cuenta prop (LucidFlex / plana antes de 16:40 ET, stop obligatorio y control de drawdown intradía/mensual)**, enfrentando frontalmente los cuatro problemas documentados en EdgeLab.
- **Línea base a superar:** `IBS10` sesión completa `18:05–16:35` sin stop (`FIJA_SIN_STOP`: `Neto +0,138 R/op`, `+0,175 ATR/mes`, `Sharpe 0,82`, `2022+ +0,050 ATR/mes`, `peor mes −2,74 ATR`) y con `stop 1,5 ATR` en `18:30–16:35` (`Sh 0,62`, `2022+ Sh −0,03`, `peor mes −2,33 R`).

---

## 1. Diagnóstico del Mecanismo: Por qué funciona el IBS Swing y qué se rompe al pasarlo a Intradía Prop

### 1.1 El mecanismo económico real de IBS (por qué es estructural, no ruido)
Cuando un índice accionario cierra en el 10–20% inferior de su rango diario (`IBS = (C - L) / (H - L) < 0,10–0,20`), la presión vendedora del tramo final de RTH suele contener un componente fuerte de **oferta forzada no informacional**:
1. **Cobertura de dealers con gamma local negativa (`F-IBS10-GEX-LOCAL-NEGATIVO`):** En `spy_gex_local_20261221`, casi toda la ventaja intradía de `IBS10` ocurre cuando la gamma local `±2%` de dealers es negativa (`+0,172 R` sesión / `Sh 0,83` y `+0,106 R` RTH / `Sh 0,61`), frente a casi cero con gamma positiva (`+0,033 R` sesión, `−0,020 R` RTH). Con gamma negativa, la caída vespertina obliga a los dealers a vender futuros para cubrir delta, exacerbando el cierre en mínimos y creando sobre-extensión reversible.
2. **Rebalanceo mecánico al cierre (ETFs apalancados, fondos de control de volatilidad, liquidaciones de margen):** Venden al cierre independientemente del valor fundamental.
3. **Resolución multi-sesión (2,3 días en swing):** La reversión rara vez ocurre en línea recta. En la práctica, el día siguiente (`D+1`) suele abrir con un segundo latigazo bajista (pánico asiático/europeo o barrida de apertura NY `09:30–10:30 ET`) antes de girar; y si `D+1` aún no supera el máximo de `D0`, el rebote se completa en `D+2`.

### 1.2 Por qué el IBS intradía ingenuo pierde potencia en `2022+`
1. **Regímenes `2022+` de volatilidad intradía con "segunda ola" (0DTE + shocks macro):** Desde 2022 (explosión de opciones 0DTE, ciclo de tasas Fed, unwind carry JPY ago-2024, shock arancelario abr-2025), los días posteriores a `IBS < 0,10` frecuentemente hacen un barrido intradía de `0,7–1,3 ATR` antes de rebotar, o encadenan días tendenciales bajistas.
   - **Sin stop (`FIJA_SIN_STOP`):** Sobrevive los barridos pero absorbe colas de `−2,74 ATR/mes` (y días individuales de `−2` a `−4 ATR`), letal para el trailing drawdown de LucidFlex (`F-IBS-SESION-CME`, `F-IBS-CUENTA-LUCID-MARGINAL`).
   - **Con stop fijo único (`FIJA_10` / `FIJA_05`):** El barrido inicial liquida la posición en el peor punto y bloquea el rebote posterior (`FIJA_10` cae a `−0,011 ATR/m` en `2022+`; `FIJA_05` cae a `−0,076 ATR/m`).
2. **Impuesto oculto de spread a las `18:05 ET` (`costo_1805_indices_20261221`):**
   - `ES` apenas se encarece en la reapertura: `1,09t` RTH → `1,33t` (`18:05–18:15`) → `1,18t` (`18:30–20:00`).
   - `NQ` se multiplica **2,37×**: `3,03t` canónico (`3,56t` RTH) → **`8,45t` a las `18:05`** (`9,65t` domingos, `7,36t` lun–jue) → `6,70t` a las `18:30` → `5,28t` en Londres (`03:00–08:20`) → `3,56t` en RTH.
   - `MYM/YM` se multiplica **3,71×**: `1,73t` RTH → **`6,40t` a las `18:05`** → `3,27t` a las `18:30` → `2,67t` en Londres.
   - Ponderar por igual `ES/NQ/YM/RTY` entrando a las `18:05` (y peor aún, reentrando varias veces en Globex) destruye alfa por microestructura en `NQ` y `YM`, mientras `ES` es 5× más barato en términos relativos al spread nocturno.
3. **Por qué la reentrada ciega (`REENT_0m_10`) rescató `stop 1,0 ATR` — y qué aportó realmente `GIRO` (`ibs_reentradas_control_20261221`):**
   - `REENT_0m_10 − FIJA_10 = +0,105 ATR/mes` (`p = 0,003`) igualando a `GIRO_3_10` en retorno medio (`+0,165` vs `+0,167`, `p = 0,485`): el rescate del retorno medio viene de **no abandonar la exposición de la sesión tras un stop por ruido**.
   - Pero `GIRO_3_10` **sí se diferenció en dos variables críticas para prop y para `2022+`**: recortó el peor mes de `−2,87` a **`−1,75 ATR`**, subió el Sharpe global a **`0,97`** y elevó `2022+` de `+0,057` a **`+0,157 ATR/mes`** al omitir 90 de 729 sesiones (donde el precio nunca completó un giro alcista) y al entrar *después* del latigazo inicial (y típicamente fuera del peor spread de `18:05`).
4. **Por qué las órdenes límite pasivas fracasan (`limite_con_respaldo_20261221`):**
   - Selección adversa severa: el 15–31% de sesiones que no retroceden a llenar el límite ganan `+0,65` a `+1,05 R` entrando a mercado. Por lo tanto, **no debemos usar límites pasivos puros**; si esperamos un retroceso, debe ser mediante disparador causal con confirmación de giro o combinando entrada base + reentrada inteligente.

---

## 2. Hipótesis Estructurales para el Barrido Masivo en Kaggle (`DESC` Estricto)

Diseñamos un barrido estructurado de **~350–450 variantes dirigidas por hipótesis** sobre `ES, NQ, YM, RTY, EMD` (`2006–2026`, estrictamente `A5 DESC`, exclusión de empalmes `K68`, planas `< 16:40 ET`), evaluando **siempre** fricción base canónica **y** fricción ajustada por spread horario real (`18:05`, `18:30`, `03:00`, `09:30`, domingos vs lun–jue):

### Familia H1 — Anatomía Horaria y Umbrales IBS (con Spread Horario Real)
- Ventanas: `18:05–16:35`, `18:30–16:35`, `19:00–16:35`, `03:00–16:35`, `08:30–16:35`, `09:30–16:35`, `09:30–15:55`, más control nocturno `18:30–09:25` y cierre temprano `18:30–15:55`.
- Umbrales `IBS`: `< 0,08`, `< 0,10`, `< 0,15`, `< 0,20`, `< 0,25` (para evaluar meseta continua, nunca un pico aislado).
- Stops: `Sin stop`, `0,75`, `1,0`, `1,25`, `1,5`, `2,0 ATR`.

### Familia H2 — Amplitud Cross-Index (Sincronización de Venta Forzada en `ES/NQ/YM/RTY/EMD`)
- **Hipótesis:** Cuando `k ≥ 3/4`, `4/4` o `≥ 4/5` índices cierran simultáneamente con `IBS < th`, el cierre refleja liquidación sistémica (gamma/ETFs/macro) y no rotación sectorial idiosincrática.
- Variantes:
  - Canasta 4 índices (`ES/NQ/YM/RTY`) condicionada a `breadth >= 2, 3, 4` con `th ∈ {0.10, 0.15, 0.20, 0.25}`.
  - Canasta 5 índices (`+EMD`) condicionada a `breadth >= 3, 4, 5`.
  - **Cross-trigger barato:** Señal de amplitud (`breadth >= 3/4` o `mean_IBS < th`) ejecutada **solo en `ES`** (o `ES 50% + NQ 20% + YM 15% + RTY 15%`), evitando el spread nocturno caro de `NQ/YM`!

### Familia H3 — Reconstrucción Intradía de la Continuación Swing (`D1`, `D2`, `D1+D2`, `IBS_2d`)
- **Hipótesis:** El swing IBS gana en `2,3` días porque cuando `D1` no rebota (`Close_D1 < High_D0` o `IBS_D1 < 0,50`), la presión vendedora aún no se limpió y `D2` captura la segunda mitad del rebote. En prop no se puede dormir posición, pero **sí se puede re-entrar en `D2` a las `18:30 ET`**.
- Variantes: `D1` solo, `D2_cont` solo (condicionado a `C_D1 < H_D0` o `IBS_D1 < 0,50` o `R_D1 < 0`), `D1 + D2_cont` (sesión entera y RTH), y `IBS_2d` (media de 2 días `< 0,15 / 0,20 / 0,25` o 2 días seguidos `< 0,25 / 0,30`).

### Familia H4 — Ponderación por Microestructura y Selección de Índices
- Comparación controlada del mismo mecanismo sobre: `4 índices EW`, `5 índices EW (+EMD)`, `ES solo`, `ES+YM`, `ES+NQ`, `ES+RTY`, `ES-heavy (50/20/15/15)`, y `Inv-Spread weighted` (ponderación inversamente proporcional al costo horario en R).

### Familia H5 — Régimen de Volatilidad, Curva VIX y Unidad de Riesgo (`IV` vs `ATR20`)
- Respetando `F-CRASH-VIX-INVERTIDA-REFUTADO` (NO filtrar fuera `VIX9D/VIX >= 1`):
  - **Confirmación de estrés:** `VIX9D/VIX >= 1,00` (y vecinos `0,95`, `1,05`) vs `< 1,00` (control).
  - **Pico de miedo diario:** `VIX_t / VIX_{t-1} >= 1,03 / 1,05 / 1,08` (caída con salto de IV, proxy CBOE de estrés de cobertura).
  - **Bandas de VIX:** `VIX >= 15`, `VIX >= 18`, `15 <= VIX <= 35`, `VIX <= 35` (¿evita los meses de crash extremo 2008/2020 sin matar el edge?).
  - **Percentil de VIX (`vix_ivp_252_prev_close`):** `>= 0,50`, `>= 0,65`, `<= 0,90`.
  - **Unidad de riesgo `IV` (`movimiento_implicito`):** El ATR20 tarda 2 semanas en reaccionar a un shock de volatilidad; usar el movimiento implícito de 1 día de `VIX/VXN/VXD/RVX` adapta el stop al instante el día del shock!

### Familia H6 — Disparadores Causales (`disparadores.py`) + Reentradas + Tope Diario Prop
- Implementación exacta en Numba (idéntica a `edgelab/sdk/disparadores.py`) + **tope de pérdida diaria prop** (ej. máx `−1,5 R` o `−2,0 R` por sesión para proteger LucidFlex):
  - **Control de reentrada ciega (`inmediata`):** `stop ∈ {0.75, 1.0, 1.25}`, `tope ∈ {2, 3}`, `enfriamiento ∈ {0, 30, 60}` en `18:30–16:35` y `09:30–16:35`.
  - **Meseta `giro`:** `atr ∈ {0.20, 0.30, 0.40, 0.50}`, `velas ∈ {5, 10}`, `memoria ∈ {60, 120}`, `stop ∈ {0.75, 1.0}`, `tope ∈ {1, 2, 3}` (tanto en `18:30–16:35` como en `09:30–16:35`, con y sin `breadth >= 3`).
  - **Meseta `barrida`:** `memoria ∈ {60, 120, 180}`, `espera ∈ {15, 30}`, `atr_min ∈ {0.0, 0.10}`, `stop ∈ {0.75, 1.0}`, `tope ∈ {2, 3}`.
  - **Meseta `falla_de_rango`:** `rango ∈ {30, 60}`, `espera ∈ {60, 120}`, `stop ∈ {0.75, 1.0}`, `tope ∈ {2}`.
  - **Meseta `vwap_reclamo`:** `minutos_abajo ∈ {20, 30, 60}`, `atr ∈ {0.0, 0.15, 0.25}`, `stop ∈ {0.75, 1.0}`, `tope ∈ {2}`.
  - **Híbrido (Rescate Prop sin perder rebote inmediato):** Entrada fija `18:30` con `stop 1,0 ATR` (1.er disparo); si salta el stop, **reentrada condicionada** por `giro` o `vwap_reclamo` o a las `09:30 ET` (máx 2 disparos → pérdida máxima acotada a `2,0 ATR`, o con `stop 0,75` → `1,5 ATR`).

### Familia H7 — Condicionamiento Nocturno para RTH (`09:30–16:35` / `09:30–15:55`)
- **Hipótesis:** A las `09:30 ET` el spread es mínimo (`ES 1,09t`, `NQ 3,56t`, `YM 1,73t`) y ya conocemos la reacción nocturna (`18:00–09:29 ET`).
- Condiciones causales a `09:30`:
  - `ON_ret < 0` / `< -0,25 ATR` / `< -0,50 ATR` (segunda pierna bajista nocturna → pánico en apertura).
  - `ON_ret > 0` (confirmación de rebote nocturno).
  - `O_930 < L_prev` (apertura debajo del mínimo de ayer — capitulación pura).
  - `ON_dip <= -0,25 ATR` y recuperación `O_930 > ON_low + 0,20 ATR` (barrida nocturna ya revertida antes de las 09:30).

### Familia H8 — Salidas Asimétricas, Targets Estructurales, Breakeven y Trailing Stop
- **Hipótesis:** En `2022+`, muchos rebotes de IBS alcanzan `+0,5` a `+1,2 ATR` por la mañana o mediodía y luego se devuelven en la tarde.
- Variantes (sobre `18:30–16:35` y `09:30–16:35`, con `stop 1,0` y `1,5 ATR`):
  - **Targets estructurales del swing:** `Prev_High` (`H_{D-1}`, la salida clásica de IBS!), `Prev_Mid` (`(H+L)/2` de `D-1`, i.e., `IBS=0,50`), `Prev_Close + 0,5/0,75/1,0 ATR`.
  - **Targets fijos en R:** `TP ∈ {0.75, 1.0, 1.25, 1.5, 2.0, 2.5 R}`.
  - **Breakeven tras avance:** Mover stop a entrada (`0,0 R`) cuando `H >= pe + be_trig * ATR` (`be_trig ∈ {0.50, 0.75, 1.0}`).
  - **Trailing stop causal (barra a barra M1):** Trailing de `trail ∈ {0.50, 0.75, 1.0} ATR` activado tras ganancia de `act ∈ {0.50, 0.75, 1.0} ATR`.

### Familia H9 — Calendario, Día de la Semana y Spread Dominical
- `Excluir domingos 18:05` (en sesión de lunes, entrar `18:30` o `03:00` o `09:30` para evitar `NQ 9,65t` / `MYM 7,08t`).
- `Excluir FOMC` / `Solo Lun–Jue` / `Excluir viernes` / `Excluir early-close`.

### Familia H10 — Acompañamiento Local: `NKD` (Nikkei CME) + `SPY_options` GEX/Skew
- **`NKD` intradía (`E:\EdgeLab-rev1206\data\m1nt8\NKD_M1_nonadj_utc.parquet`, sólo `DESC`):** Como `IBS JP225 < 0,30` lideró `2022+` en swing (`+0,130 R`), probamos `NKD` en ventanas prop estrictamente intradía (`19:05–02:25 ET` Tokio, `19:05–09:25 ET` Tokio+Londres, `19:05–16:35 ET` sesión CME, `09:30–15:55 ET` US RTH) midiendo `IBS` tanto al cierre de Tokio (`02:25 ET` / `15:25 JST`) como al cierre US (`15:55 ET`), con stops `1,0 / 1,5 ATR` y disparadores.
- **`SPY_options` GEX local (`spy_gex_local_20261221`):** Verificar interacción de `GEX_local < 0` con los mejores candidatos de amplitud / disparador / trailing en `DESC`.

---

## 3. Filtros Estadísticos y Prop (Criterios de Supervivencia Brutales)

Cada combinación del barrido Kaggle reportará **en `DESC` puro**:
1. `Neto base (R/op)` y **`Neto horario-ajustado (R/op)`** (cargando el spread real medido por franja horaria de `costo_1805_indices_20261221`).
2. `R/mes` (1 R/día repartido en la canasta o ponderado según variante) y `Días/mes`.
3. `Sharpe anualizado mensual` (base y horario-ajustado) + **`Sharpe sin los 3 mejores meses (no3)`**.
4. **`2022–2026` Neto horario-ajustado y Sharpe `2022+`** (criterio crítico: si muere en `2022+`, no resuelve el problema central!).
5. **`p_boot` mensual** y **`p_placebo` de calendario** (desplazamiento circular de la máscara de señal conservando clustering).
6. **`q_BH` (Benjamini-Hochberg FDR sobre el TOTAL exacto de `N_trials` probados en todo el barrido)**.
7. **Métricas Prop LucidFlex:** `Peor día (R)`, `Peor mes (R)`, `MDD acumulado (R)`, `% de mercados positivos`, y `Consistencia de meseta vecina` (ningún ganador aislado se recomienda si sus vecinos inmediatos colapsan).
