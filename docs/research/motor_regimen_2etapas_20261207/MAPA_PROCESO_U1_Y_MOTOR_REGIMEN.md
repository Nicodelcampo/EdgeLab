# Mapa del Proceso `U1-CRUZADO` y Arquitectura del Motor de Régimen en 2 Etapas

Fecha: `2026-12-07`
Estado: DOCUMENTO FUNDACIONAL + ESPECIFICACIÓN OPERATIVA (`MOTOR_REGIMEN_2ETAPAS`)
Objetivo: codificar exactamente el proceso empírico que produjo `U1-CRUZADO`, explicar por qué fallaron las variantes anteriores (`regimen_busqueda_20261108`, `U1-B`), establecer cómo distinguir **régimen real** de **sobreajuste**, y servir de plano maestro para el motor generador/validador de estrategias de régimen.

---

## 1. Anatomía del linaje `U1-CRUZADO` (qué pasó realmente paso a paso)

`U1-CRUZADO` NO salió de un barrido ciego de una etapa ni de esperar 15 años de consistencia estática. Salió de una cadena de **descubrimiento reciente + filtro estructural + réplica rápida congelada + desacoplamiento Sensor ≠ Ejecución**:

| Etapa | Qué se hizo exactamente | Resultado medido | Lección crítica para el motor |
|---|---|---|---|
| **0. Idea económica previa** | `AREAS-EXP-1`: zonas de desequilibrio `LUX-IMB` acumuladas (`>= 3` zonas en `40` pts), impulso largo (`A/H >= 8`) y retroceso (`75%`) apostando a regresión hacia el área sin llenar | Base conceptual con justificación de microestructura (órdenes remanentes + reversión a valor justo) | No se parte de una combinación arbitraria sin narrativa económica de microestructura/liquidez |
| **1. Barrido masivo en ventana reciente (`8 meses`, `2025-08 -> 2026-03`)** | `DESC v1.3` sobre `995.328` celdas en `USATECH` y `NQ`; `v1.4` con Romano-Wolf por sesiones + canal reciente (`t máx 5,45` en `USATECH`, `p RW = 0,12`) | **0 celdas pasaron** FDR `q=0,10` ni Romano-Wolf sobre el millón de celdas (falso negativo por penalización masiva sobre 8 meses) | Exigir Romano-Wolf estricto sobre ~1M de celdas en una ventana de régimen (`8–12m`) mata los regímenes reales antes de nacer |
| **2. Extracción compacta + Réplica rápida congelada (`4–6 meses`, `2026-04 -> 2026-09`)** | En `FALSOS_NEGATIVOS_EMBUDO_20261024`: re-ranking del `DESC` tomando solo **Top-20 por `IC90_low` por sesión** y evaluando esas 20 congeladas en la réplica inmediata de 6 meses con **Simes / BH** (`80 pistas -> 75 murieron`, `+28,8 -> +1,6 pts/op`) | `5` celdas de `U1` en `USATECH` sobrevivieron con `p <= 0,0015`; el lote Top-20 rechazó con **`p_Simes = 0,009995 <= 0,010937`**, confirmando `U1` sin mirar 1M de celdas | **Dividir potencia en 2 etapas**: Etapa 1 (`8–12m`) solo propone un lote chico (`K = 10–20`); Etapa 2 (`4–6m`) congela y aplica Simes/BH sobre `K` (multiplica potencia) y liquida el sobreajuste de la maldición del ganador |
| **3. Estructura, Meseta y Monotonía (`U1-INDAGA`)** | Marginales sobre `2.985.984` celdas alrededor de `U1` (`SPEC_U1_INDAGA.md`) | `A/H >= 4 / 8 / 16` ordenó el retorno de forma **monótona** (`+3,3 -> +17,7 -> +36,5 pts/op`), VWAP en el recorrido (`+27,7`), volumen alto en ida (`+25,4`), con **meseta** local estable | Un régimen real muestra **monotonía económica** y **meseta entre vecinos**; un pico aislado de un parámetro puntual es sobreajuste |
| **4. Desacoplamiento `Sensor ≠ Ejecución` (`MANIFIESTO_U1_CRUZADO.md`)** | En `NQ` directo (`2025-08 -> 2026-03`), las mismas reglas de `U1` daban `+0,4 pts/op`; en el CFD 24h `USATECH` daban `+17,8..+20,9 pts/op`. Se fijó **señal en `DK:USATECHIDXUSD`** y **ejecución en `NQ`** (trasladando niveles vía `base = NQ - USATECH`) | En desarrollo (`2025-08 -> 2026-03` y `2026-04 -> 2026-09`): `T1 +16,8 / +21,1`, `T3 +21,5 / +28,4 pts/op` (`10/13` meses positivos), y tests de integridad (`pico 0s`, placebo negativo, latencia 5m estable) | Separar el **sensor de señal** (feed 24h, activo líder o par correlacionado) del **vehículo de ejecución** (futuro líquido) desbloquea señales invisibles sobre barras del propio ejecutable |
| **5. Evidencia de régimen temporal + Holdout real** | OOS retrospectivo `USATECH 2023-01 -> 2025-07` (`fix 27`): `T1 -0,16`, `T3 -4,84 pts/op`. Holdout abierto autorizado `2026-10-01..2026-12-03`: **`+1.295,91 pts NQ`** (`79 ops`, `26` sesiones, `77,2%` WR, `3/3` meses `+`, `p_boot_ses = 1,64%`, `sign-flip = 2,07%`) | `U1-CRUZADO` perdió en 2023–jul 2025 y luego lleva **16 meses seguidos positivos (`2025-08..2026-12`)**, además con correlación diaria **contra-cíclica** frente a `R (-0,584)`, `SOM (-0,322)`, `T (-0,252)` y `FR (-0,230)` | Una estrategia de régimen **puede fallar durante años en el pasado viejo** y aun así producir alfa real concentrado durante `12–18+` meses cuando se dispara su régimen |

---

## 2. Por qué fallaron los dos intentos alternativos (casos negativos documentados)

1. **`U1-B` (maldición del ganador + sensor equivocado):** elegida sobre `x = 0,15` (`85%` de retroceso, peor que la meseta en `x = 0,25`) operando con señal del propio `NQ` (`+7,3 pts/op`, `IC90 [1,2, 12,8]`). En `Fase A` (`2026-04..09`, `91 ops`) colapsó a **`-0,18 pts/op`** (`LIMITE_VIOLADO: -241 < -221`).
2. **`regimen_busqueda_20261108` (`106` cubos, `k = 3`, nulo `B = 100`):** buscó en ventanas muy cortas **`W = 1–3 meses`**, en **1 sola etapa** (sin réplica inmediata ni filtro de meseta), eligiendo celdas con baja potencia diaria. Resultado en los 4 pre-registros: **todo negativo neto (`-0,10` a `-0,18 R/op`)**, **`p = 0,11..0,74`** contra el nulo de volteo de signo por sesión, y **perdiendo siempre contra la selección estática histórica (`Δ = -0,067` a `-0,160 R/op`)**.

---

## 3. Reglas exactas para diferenciar Régimen Real de Sobreajuste

El motor de 2 etapas incorpora cinco criterios objetivos y medibles para separar ambos fenómenos:

1. **Tasa de supervivencia empírica en Etapa 2 (`REP`) frente al Nulo de Volteo de Signo por Sesión (`B >= 100`):**
   - Si el nulo (donde toda señal real fue destruida invirtiendo aleatoriamente el signo de cada sesión simultáneamente en todas las estrategias) produce ~la misma cantidad de "ganadoras" o el mismo Sharpe en `VIVO` que el universo real, lo seleccionado es **puro sobreajuste**.
   - Un régimen real exige **exceso claro de `VIVO_real` sobre la distribución nula (`p_regimen`)** y **ratio real/nulo de sobrevivientes `> 1`**.
2. **Longitud mínima de ventana (`IS >= 8–12m` + `REP = 4–6m`, nunca `1–3m`):**
   - `1–3` meses tienen demasiado ruido de muestreo diario; `8–12m + 4–6m` permite acumular `n_dias` suficientes para filtrar por `IC90_low > 0` antes de congelar.
3. **Filtro de Meseta Local y Monotonía en Etapa 1:**
   - Exigir que la celda candidata no sea un punto aislado (`meseta >= 50–60%` de vecinos paramétricos directos con `t_ses > 0`). El sobreajuste suele formar picos aislados que se rompen al mover un parámetro un paso.
4. **Curva de Decaimiento Post-Descubrimiento (`+1m .. +12m` en `VIVO`) y Vida Media:**
   - Si las candidatas mueren en el mes `+1` (`VIVO_m1 <= 0`), toda la ganancia de `IS` + `REP` era ruido retrospectivo (sobreajuste).
   - Si conservan **retención positiva real en `+1..+6m`** y luego decaen gradualmente hacia cero o negativo en `+6..+12m`, estamos ante un **régimen finito real con horizonte operable medible**, capturable mediante reglas de corte (`kill-switch` / drawdown en R / e-proceso).
5. **Comparación directa contra Selección Estática de Largo Plazo y 1 Etapa (sin `REP`):**
   - Responde con números a la hipótesis central: *¿las estrategias de régimen rinden más retorno esperado mientras viven que las de histórico completo?* Y cuantifica cuánto sobreajuste elimina el filtro de Etapa 2 frente a operar directamente los ganadores de Etapa 1.

---

## 4. Arquitectura operativa del Motor en 2 Etapas (`edgelab/research/motor_regimen_2etapas.py`)

```
[Pool / Grilla + Sensor != Ejecucion] (estrictamente pre-holdout & DESC+REP en A5)
        │
        ▼
[ETAPA 1: IS_REGIMEN (W_is = 8-12m)]
  • Fricción relativa <= 0,08 R, pisos n_ops y n_dias
  • IC90_low por sesión > 0 (bootstrap / Student-t)
  • Meseta local (vecinos con t_ses > 0) >= umbral + Monotonía
  • Deduplicación por (familia, instrumento) -> Top-K congelado (K = 10-20)
        │
        ▼
[ETAPA 2: REP_REGIMEN inmediata (W_rep = 4-6m, solo sobre Top-K)]
  • Evalúa ÚNICAMENTE los K candidatos congelados (potencia concentrada)
  • p unilateral por sesión + Benjamini-Hochberg / Simes sobre K
  • Sobreviven solo mu_rep > 0 y q_BH <= alpha_bh
        │
        ├──► [VIVO_REGIMEN (+1..+12m)] -> Curva mensual de decaimiento, vida media y corte por DD/e-valor
        └──► [CALIBRACIÓN CONTRA 3 CONTROLES]
               1) Nulo de volteo de signo por sesión (B >= 100) -> p_regimen y tasa exacta de sobreajuste
               2) Selección Estática (todo el histórico previo) -> ¿rinde más el régimen?
               3) Selección 1 Etapa (sin Etapa 2) -> valor exacto del filtro BH/Simes
```
