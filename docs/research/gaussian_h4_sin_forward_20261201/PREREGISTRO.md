# GAUSSIAN-H4 sin forward: batería de confirmación de las 2 nominadas de EXTERNAS-ESCALA (pre-registro v2, 2026-12-01)

Estado: PRE-REGISTRO. Se commitea antes de exportar los datos y antes de mirar cualquier desenlace.

Reemplaza a la v1 del mismo día, que no corrió.
- **Motivo:** la v1 sólo transfería a RTY.
- **Potencia de la v1:** con ≈ 375 operaciones de V137 y R ≈ +0,03 por operación, t esperado ≈ 0,6 (potencia ≈ 0,10).
- **Conclusión:** era una prueba que no podía confirmar nada.

Datos del pre-registro:
- **Pedido de Nico (2026-12-01):** maximizar confirmaciones y robustez sin sumar forward.
- **North Star** sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- **Familia:** `EXTERNAS_ESCALA_A5`; su presupuesto, el de la familia. **Etapa:** EF4 (confirmación sin forward).
- **Linaje:** hija de `EXTERNAS_ESCALA_A5`.
- **Módulo:** `tools/gaussian_h4_sin_forward.py`. Reusa `externas_escala_a5.eventos` y el motor único `ejecucion.desenlaces` sin cambios.

Antecedentes:
- `python tools/antecedentes.py "gaussian trend transferencia placebo exposicion" --familia EXTERNAS_ESCALA_A5`.
  - CARRIL2_CONFIANZA: transferencia + placebo, la receta que se repite acá.
  - CARRIL2_MULTICLASE: `NO_REPETIR` fuera de acciones. Eran anomalías de calendario de ACCIONES. Acá el mecanismo es tendencia, cuya prima
    documentada es más fuerte justamente en materias primas, monedas y bonos. No se repite la misma pregunta.
- **Origen:** `externas_escala_a5_20261130/RESULTADO.md`.
  - E240V136 y E240V137 (EXT-GAUSSIAN-TREND-3R, H4, `sampling` 14, `mult_banda` 1,414 y 2,0), nominadas en DESC sobre NQ/ES/YM/GC.
  - REP `SIN_POTENCIA_PREVIA`.

Cambio respecto a falla previa: la memoria marca NO_REPETIR por coincidencia de palabras con F-ORB-EMA20-NQ-STOP-OPUESTO,
F-VWAP-BANDA3-REVERSION, F-LUXIMB-EJECUCION-TIMING, F-PICOS-DEFENDIDOS-ES-REFUTADA y F-ADAPTAR-TOPE-PUNTOS-T-F. Ninguna es esta pregunta:
son reglas intradía de índices (ORB, VWAP, LuxAlgo, picos, topes en puntos). Acá no se cambia ni se adapta ninguna regla: se lleva una regla
de tendencia H4 ya nominada, congelada, a mercados que no vio, y se la compara con un control de exposición. Lo estructuralmente nuevo es
el dato (8 mercados no accionarios fuera de la selección), no la regla.

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v5 — §0–§8.
- K27/K29/K49: potencia previa.
- K30: sin ticks para calibrar estos CFD (ver riesgos).
- K33: spreads estimados declarados abajo.
- K41: `senales()` sin tocar.
- K48: causalidad, la vela H4 decide al cerrar.

Potencia previa: con el N de DESC+REP de EXTERNAS-ESCALA por instrumento, escalado por años de historia, se esperan ≈ 2.400 operaciones de
V137 y ≈ 9.000 de V136 en los 8 mercados.
- Efecto supuesto: la mitad del bruto de DESC, 0,06 y 0,033 R; sd ≈ 1 R.
- t esperado ≈ 3 en las dos; potencia > 0,8 a α 0,025 unilateral.
- Si el N real sale < 1.000 en una variante, esa prueba se declara `SIN_POTENCIA_PREVIA` y no se lee.

Diagnóstico de mecanismo: no aplica grilla.
- Dos reglas congeladas, sin perillas.
- Se publica todo:
  - por mercado;
  - por año;
  - por bloque;
  - por mitad del período.

## 1. Justificación económica
- Prima de tendencia en futuros de materias primas, monedas y bonos (Moskowitz-Ooi-Pedersen 2012; Hurst-Ooi-Pedersen 2017), con su escala
  típica de horas a meses.
- Si la ventaja de V136/V137 es de la regla y no de esos 4 índices o de la selección:
  - se transfiere a mercados que la selección no tocó;
  - le gana a una posición de dirección fija con las mismas entradas y la misma geometría.

## 2. Población y datos (decididos antes de mirar)
- **Reglas congeladas:** `senales()` y parámetros de V136 y V137 sin tocar; mismas velas H4, entrada, stop, objetivo y fin.
- **8 mercados no accionarios** (M1 de Dukascopy en StrategyQuant, exportado sin tocar, reloj EST+07 → UTC):

  | Mercado | Símbolo | Desde |
  |---|---|---|
  | Petróleo | LIGHTCMDUSD | 2011 |
  | Cobre | COPPERCMDUSD | 2012 |
  | Gas natural | GASCMDUSD | 2012 |
  | Plata | XAGUSD | 2003 |
  | Euro | EURUSD | 2003 |
  | Libra | GBPUSD | 2003 |
  | Yen | USDJPY | 2003 |
  | Bono de EE. UU. | USTBONDTRUSD | 2019 |

  Ninguno entró en la fase 0, DESC ni la selección. Es la lista COMPLETA de símbolos no accionarios con historia y costo canónico
  disponibles; no se elige entre ellos. Se excluyen:
  - XAU, por ser el mismo activo que GC, ya usado;
  - EURJPY, GBPJPY y USDCHF, sin costo canónico propio;
  - el índice de RTY, que queda como descriptivo «cercano».
- **Sesión (día de operación):** fecha NY + 7 h (cierre 17:00 NY, convención de FX y CME). Fines de semana fuera.
- **Bloques:** partición A5 por fecha de sesión. Se usan **DESC + REP**; HOLDOUT A5 y EMBARGO quedan sellados.
- **Ventana:** desde el inicio de cada serie hasta **2026-09-29**. El terminal A4 no se toca.
- **Costos:** sólo `edgelab/costos.py`, fricción canónica «base» del futuro equivalente:

  | Mercado | Futuro equivalente |
  |---|---|
  | Petróleo | CL |
  | Cobre | HG |
  | Gas natural | NG |
  | Plata | SI |
  | Euro | 6E |
  | Libra | 6B |
  | Yen | 6J |
  | Bono de EE. UU. | ZB |

  - Fricción en puntos del CFD = la del futuro (misma escala de precio).
  - Yen: 6J cotiza 1/USDJPY, así que la fricción en puntos de USDJPY = fricción 6J × precio².
  - **Spreads estimados declarados (K33):** CL, HG, NG, SI, 6J y ZB, dentro de `costos.estimados_permitidos(este pre-registro)`.
- **Control de exposición (C2):** las mismas entradas (misma M1 `k`), siempre en compra, con la misma distancia de stop y objetivo y el
  mismo fin.

## 2b. Enmienda v3 (2026-12-01, antes de leer cualquier desenlace)
- **Defecto encontrado:** el chequeo de integridad (conteos y fricción, sin mirar R) dio fricción ≈ 0 en EURUSD, GBPUSD y cobre.
- **Causa raíz:** `emitir_espaciadas` (`_indicadores_ext.py`) pone un piso de **0,5 puntos** al stop y al objetivo.
  - En índices y oro (precios de cientos a miles, ATR H4 de varios puntos) nunca actúa.
  - En EURUSD (precio ≈ 1,2) el stop queda en 0,5 = 4.000 pips: el riesgo es constante 0,5 y la operación sólo sale por tiempo.
  - Medir eso no es medir la regla.
- **Corrección:** las `senales()` se calculan sobre los precios multiplicados por `f = max(1, 10000 / mediana del cierre)`. Stop, objetivo y
  riesgo se dividen después por `f`, y la ejecución corre sobre los precios reales.
  - El filtro gaussiano, el ATR, el TR y las bandas escalan linealmente; RSI y MFI son invariantes. La regla es la misma.
  - Lo único que cambia es que el piso de 0,5 queda en 0,005 % del precio, como en los 4 instrumentos donde se eligió.
  - `senales()` no se toca (K41).
- **Se descartan las operaciones** generadas antes de la enmienda: nadie leyó su R.

- **4 pruebas, unilaterales, BH q 0,10 sobre las 4.**
  - **C1-V136 y C1-V137 (transferencia):** R **neto** por operación, agrupado en los 8 mercados.
  - **C2-V136 y C2-V137 (placebo de exposición):** diferencia regla − control en R bruto, mismos datos.
- **Estadístico:**
  - las operaciones se suman por **fecha de sesión** a través de los mercados (agrupa lo que se mueve junto: monedas, metales);
  - t = media / error estándar de esas sumas diarias.
- **Descriptivos (no son pruebas):**
  - R bruto, neto y operable;
  - por mercado;
  - por año y años positivos;
  - por bloque;
  - mitades;
  - costos ×2;
  - RTY (transferencia cercana, M1 NT8);
  - Sharpe deflactado con N = 198 + 4.
- **Lectura:**
  - **SUBE** la confianza si alguna variante pasa C1 y C2 a la vez;
  - **BAJA** si C1 da R neto ≤ 0 en las dos;
  - **SIN CAMBIO** en otro caso.
  - Nada de esto promueve a edge: la confirmación final es la apertura única del HOLDOUT A5 (`holdout_apertura.py`).

## 4. Cómo podría refutarse
- **C1:** R neto ≤ 0 en los 8 mercados → la ventaja era de esos 4 índices o de la selección.
- **C2:** diferencia ≤ 0 → lo que gana es una dirección fija (deriva), no la señal.
- **Riesgos de sesgo:**
  - **Sin calibrar contra ticks (K30):**
    - el M1 de CFD puede mentir en el orden stop/objetivo dentro del minuto;
    - en H4 los stops son decenas a cientos de ticks, así que el error esperado es chico.
    - Si la transferencia pasa, la calibración con ticks de los futuros equivalentes es condición antes de cualquier uso.
  - **Costos y precio:** spread estimado en 6 de 8 mercados, y precio del CFD ≠ precio del futuro (base, roll). Se publica costos ×2.
  - **Riesgo a favor:** los años de 2003–2011 de algunos mercados son de tendencia fuerte; se publica por año y por mitad.
  - **Riesgo en contra:** la traducción usa la salida genérica (múltiplos de ATR y tope de tiempo), no la de la fuente.

## 5. Contador
- **4 pruebas** en `TRIAL_REGISTRY_GLOBAL.jsonl`.
