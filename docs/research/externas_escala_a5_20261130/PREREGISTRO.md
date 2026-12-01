# EXTERNAS-ESCALA: las estrategias externas de marco ≥ 15 min re-medidas en su escala (M15, H1, H4), M1 de futuros 2006–2025 con A5 (pre-registro, 2026-11-30)

Estado: PRE-REGISTRO — se commitea antes de calcular fricción y antes de mirar cualquier desenlace.
- **Pedido de Nico (2026-11-30):** revisar las estrategias scrapeadas de Internet y volver a correr las que lo merezcan con lo que sabemos
  hoy, «de la manera más correcta y que su análisis no tenga sesgos ni positivos ni negativos».
- **North Star** sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- **Etapas:** EF2 (fase 0, sin retornos) → EF3 en DESC → EF4 en REP (partición `HOLDOUT-A5`). Holdout A5 y terminal no se abren acá.
- **Familia:** `EXTERNAS_ESCALA_A5` (nueva), **hija de `EXTERNAS_A5`**. **Módulo:** `edgelab/research/externas_escala_a5.py`. **Fase 0:**
  `tools/externas_escala_a5.py`. **DESC/REP:** `tools/a5_campana.py` con `CAMPANA.json` (motor único `ejecucion.py`).

Cambio respecto a falla previa:
- **EXTERNAS-28 (`F-EXTERNAS-28`)** corrió las 114 variantes en velas de 1 minuto. La traducción expresa todo en VELAS: ATR, stop y
  objetivo como múltiplos del ATR, enfriamiento y tope de tiempo. Por eso los stops quedaron en pocos ticks.
  - 110 de 114 murieron en la fase 0 por fricción (≥ 1,17 R) sin mirar un desenlace.
  - El resultado acotó la muerte: «esa implementación con stops de M1; no la idea en otra escala».
  - Es un nulo del estimador, no de la idea.
- **Acá cambia UNA cosa:** la escala de las velas que recibe `senales()`. Nada más.

Antecedentes:
- `python tools/antecedentes.py "supertrend macd adx donchian squeeze wavetrend bollinger rsi kalman escala H1" --familia EXTERNAS_A5`.
- EXTERNAS-28 (`docs/research/externas_a5_20261118/RESULTADO.md`): 110 descartadas por fricción, 4 Dual Thrust con bruto real y neto ≈ 0.
- EXTERNAS-ESTRUCTURALES-A5 de Antigravity: 8 reglas con stops estructurales en H1/D1, 0/16 en BH, neto negativo. Son
  IMPLEMENTACIONES DISTINTAS (reglas re-escritas), no las mismas `senales()`. Se citan, no se heredan.

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v5 — §0–§8; aplican K27/K29/K49 (potencia en días al nivel LORD++), K30/K40 (stop en M1
calibrado contra ticks), K38 (ajuste del diseñador: parámetros del catálogo, sin tocar), K41 (código vigente: las `senales()` no se
modifican), K48 (causalidad: la vela del marco decide al cerrar; se entra en la M1 siguiente) y K58 (horas).

Potencia previa: el N no es el problema.
- **Conteo medido sin retornos:** NQ, enero–junio 2019, con todas las variantes: H4 3–79 señales, H1 19–157 y M15 100–573 por variante en
  6 meses. En 20 años y 4 instrumentos son cientos a miles de operaciones por variante en DESC.
- **REP:** se lee sólo con `a5.plan_lectura` (en días, al nivel LORD++, efecto = la mitad del de DESC) y sólo las nominadas con potencia
  ≥ 0,80 (K49). Las demás quedan `SIN_POTENCIA_PREVIA`.

Diagnóstico de mecanismo:
- **Perillas:**
  - escala (M15/H1/H4): cuánto se juega por operación frente al costo, y cuántas operaciones;
  - parámetros del catálogo: los de la fuente (2–6 variantes por estrategia).
- **Lectura:**
  - meseta por estrategia a través de sus variantes y de las tres escalas;
  - operaciones por celda y años positivos;
  - número efectivo ≈ 16 mecanismos (las variantes y escalas de una estrategia están correlacionadas).

## 1. Justificación económica
- Seguimiento de tendencia y reversión con indicadores públicos de TradingView/QuantConnect:
  - **tendencia:** Supertrend, Gaussian, PMAX, AlphaTrend, UT Bot/Chandelier, SSL, Donchian/Turtle, MACD+ADX, Dynamic Breakout;
  - **compresión/oscilador:** Squeeze, WaveTrend, Fisher+Aroon+PSAR;
  - **reversión:** Connors RSI2, Bollinger+RSI, Kalman z;
  - **estructura:** SMC FVG/OB.
- La prima de tendencia en futuros está documentada en escalas de horas a meses (Moskowitz-Ooi-Pedersen; Hurst-Ooi-Pedersen). La reversión
  de corto plazo, en días.
- Lo esperado a priori es ≈ 0 en índices (lógicas muy difundidas). La medición existe para no descartar por un estimador malo, no porque se
  espere un hallazgo.

## 2. Espacio de eventos y población
- **Estrategias incluidas (16):** las del catálogo externo cuya fuente las usa en marcos ≥ 15 min (lista `INCLUIDAS` del módulo).
- **Excluidas (12), con motivo fijado antes de mirar:**
  - ya medidas en su propia escala de minutos: ORB+RVOL, caja Asia→Londres, Gao, VWAP ±σ, Dual Thrust, Freqtrade, Coinrule, QFL;
  - no aplican a velas de futuros: Avellaneda-Stoikov, grilla/martingala, Composer, Option Alpha.

  Ninguna se excluye por su resultado.
- **Variantes:** las mismas de EXTERNAS-28 para esas 16 (`A.variantes`), × 3 escalas (M15, H1, H4) = **198**.
  - Las escalas se fijan para todas.
  - No se elige escala por estrategia ni se tocan parámetros.
- **Velas del marco:** se arman con el M1 real dentro de cada sesión (reloj alineado: hh:00, hh:15…). Una vela incompleta al cortar la
  sesión cuenta como vela.
- **Instrumentos:** NQ, ES, YM y GC (M1 real de NT8, costos canónicos), los de EXTERNAS-28. Prueba agrupada por variante. RTY y EMD quedan
  reservados para confirmar fuera de muestra.
- **Ventana:** 2006-01-06 → 2025-07-31 (la de EXTERNAS-28). Desenlaces sólo en DESC y REP.
- **Ejecución:**
  - entrada a mercado en la vela M1 siguiente al cierre de la vela del marco que decide;
  - objetivo y stop en precio: cierre ± `target_pts` / `stop_pts` de la estrategia, en ATR del marco;
  - fin = k + (velas del marco × minutos del marco) o fin del tramo continuo (motor único).

## 3. Fases y decisión
- **Fase 0 (EF2, sin retornos):** la MISMA regla de EXTERNAS-28. Mediana de fricción canónica / riesgo inicial ≤ 0,08 R y ≥ 30 sesiones en
  DESC, agrupada en los 4 instrumentos. Las que no pasan quedan `DESCARTADA_FRICCION` sin mirar desenlaces.
- **Calibración (K30):** M1 contra ticks reales en la ventana 2025-08-05 → 2026-03-31 (ya mirada), de las que pasan la fase 0, con
  `a5_campana` (`calibrar_m1` → `lanzar_ticks` → `calibracion`), ANTES de correr desenlaces.
- **Fase 1 (EF3, DESC):** BH q 0,10 sobre el R bruto (una prueba por variante), con estas condiciones de nominación (`a5.nominar`):
  - calibra;
  - R bruto > 0;
  - ≥ 60 % de años positivos.

  Se publica también el R neto, el subconjunto operable y la meseta por estrategia a través de variantes y escalas.
- **Fase 2 (EF4, REP):** nominadas con potencia ≥ 0,80 en días, un paso de LORD++ (`a5_campana.py rep`).
- **Lo ya visto antes de este pre-registro (sin retornos):**
  - el conteo de señales en NQ, enero–junio de 2019, para verificar que el armado de velas funciona;
  - la igualdad del lector rápido de M1 con el estándar.

  No se calculó ningún riesgo ni desenlace.

## 4. Cómo podría refutarse
- **Por variante:** queda refutada si:
  - su R bruto en DESC no supera BH q 0,10;
  - o su fricción mediana supera 0,08 R;
  - o su R neto es ≤ 0;
  - o REP con potencia no la confirma al nivel LORD++.
- **Si ninguna pasa:** estas 16 lógicas, en su escala y en estos 4 futuros, no tienen ventaja. Eso sí cierra la línea EXTERNAS para ellas,
  porque ya no queda el atenuante de escala.
- **Riesgo de sesgo a favor:** 198 pruebas sobre lógicas parecidas. BH dentro de la familia, la meseta y REP con LORD++ lo controlan. Una
  variante aislada entre vecinas negativas no se lee como hallazgo.
- **Riesgo de sesgo en contra:**
  - la traducción conserva su salida genérica (múltiplos de ATR y tope de tiempo), no la salida por señal contraria de algunas fuentes;
  - si muere, el alcance es «esta traducción en su escala», no «el indicador».

## 5. Contador y linaje
- **Pruebas:** **198** (todas las variantes, también las que descarta la fase 0).
- **Linaje:** `EXTERNAS_ESCALA_A5` hija de `EXTERNAS_A5` (mismas `senales()`, otra escala).
