# META_SIMULADOR_EDGELAB_V2: el motor sí acierta el momento (Sharpe ≈ 0,6) con selección simple; más estrategias y protocolos complejos empeoran (resultado, 2026-11-29)

Estado: RESULTADO — EF2 pre-registrado en [PREREGISTRO.md](PREREGISTRO.md) (18 pruebas, `META_SIMULADOR_EDGELAB_V2`). HOLDOUT A5,
EMBARGO y TERMINAL sellados.
- **Código:** de Antigravity, sin cambios (`edgelab/metasimu/{datos,generador,motor}_v2.py`, `tools/metasimu_v2_m1_universo.py`,
  `tools/auditoria_y_metasimu_v2_unificado_20261128.py`).
- **Dónde corrió:** en la nube de Claude el 2026-11-29 (≈ 27 min, más 5 min de armado del universo); `V2_RESULTADOS_UNIFICADOS.json`.
- **Datos:** M1 de futuros CME (`edgelab-nt8-m1-futuros`), 5 CSV de Dukascopy (`edgelab-sqx-m1`, con `tools/datos.py`) y 39 ETF e índices
  bajados de Yahoo el 2026-11-29 con `tools/macro_risk_premia_20261127.py`. Los precios ajustados de Yahoo pueden diferir un poco de la
  copia local de Antigravity.
- **Universo:** 56 series, 1.574 estrategias reales más 1.574 de cada nulo (NULO_DIR y NULO_SIM).
- **Dos medidas de ventaja:**
  - timing = real − desplazamiento circular (100 desplazamientos, nulo de exposición igual, M5);
  - alpha = real − exposición media causal × retorno del activo (definición de Antigravity, que descuenta una beta estática).

> **AFECTADO por K69 (2026-12-05)**: cifras del motor calculadas con el caché anterior a la corrección de fricción de USDJPY. Las cifras de abajo no sostienen evidencia ni ejecución mientras la carpeta figure en `config/errores_afectados.json`. (Aviso generado por `python tools/grafo_integridad.py avisos --write`.)

> **AFECTADO por K68 (2026-12-05)**: continuo de futuros NT8 sin ajustar el roll en tenencias de más de una sesión. Las cifras de abajo no sostienen evidencia ni ejecución mientras la carpeta figure en `config/errores_afectados.json`. (Aviso generado por `python tools/grafo_integridad.py avisos --write`.)

## 1. El motor acierta el momento con selección simple (16 orígenes anuales, 144 meses DESC+REP)
| Generador | Protocolo | Total | **Timing (t; t por origen)** | Exposición | Alpha |
|---|---|---|---|---|---|
| Fechado simétrico | P1 Top-10 por t | 0,85 (2,96) | **0,59 (2,03; 2,41)** | 0,63 | 0,34 (1,19) |
| Fechado simétrico | P2 corte cronológico | 0,77 (2,67) | **0,66 (2,29; 2,71)** | 0,28 | 0,32 (1,10) |
| Fechado simétrico | P5 EdgeLab completo | 0,51 (1,78) | 0,34 (1,16) | 0,37 | 0,04 (0,15) |
| Prior simétrico | P1 | 0,84 (2,91) | **0,58 (2,00)** | 0,62 | 0,33 |
| Prior simétrico | P5 | 0,46 (1,59) | 0,30 (1,04) | 0,31 | −0,00 |
| Prior EdgeLab (V1) | P1 | 0,81 (2,79) | **0,54 (1,87)** | 0,61 | 0,30 |
| Neutro fechado | P1 | 0,85 (2,94) | **0,60 (2,07)** | 0,58 | 0,36 |
| Nulo direccional (control) | P1 | 0,19 | — | — | −0,66 (−2,29) |
| Nulo simétrico (control) | P1 | 0,07 | — | — | 0,05 |

- **BH q 0,10 sobre el timing de los 9 contrastes de generadores reales por protocolo:** pasan los 5 de P1/P2 (p 0,011–0,031); no
  pasa ninguno de P5 (p 0,10–0,15).
- **Contra los nulos:** la selección simple de estrategias reales da Sharpe total 0,8–0,85; la misma selección sobre los nulos, 0,07–0,19.
- **Criterio de DECISIONES** (Top-10 fechada, 7 orígenes de 24 meses): timing 0,58, t 1,87 (p 0,031).
  - **Cumple t ≥ 1,645.**
  - Se sostiene con una barra de demora (total 0,66, t 2,13) y con costo ×2 (0,66, t 2,15).
- **Las dos medidas no coinciden del todo:**
  - el alpha de beta estática queda en 0,3 (t 1,1–1,3);
  - el timing contra exposición igual, en 0,6 (t 2,0–2,3).
  - La diferencia es la exposición que cada regla elige activamente: por ejemplo, una regla de tendencia comprada en mercados que suben.
    Es ventaja del motor si la exposición se decide con información, y no lo es si es exposición fija.
  - El número prudente para planificar es **0,3–0,6**.

## 2. Respuestas a las preguntas del prompt (`curva_k_16orig`, `signal_netting`, `cadencia_regeneracion`, `forense_predictores_timing`)
| Pregunta | Respuesta medida | Qué hacer |
|---|---|---|
| ¿Cuántas estrategias? | Timing: K = 1: 0,19 → K = 5: 0,49 (t 1,71) → K = 10–15: 0,40–0,42 → K = 25: 0,15. El total cae de 0,88 (K = 1, casi todo exposición) a 0,16 (K = 25) | **K entre 5 y 15.** Más de 25 diluye con estrategias débiles: «más N de estrategias» no mejora a partir de ahí |
| ¿Protocolo? | La selección simple (P1/P2) supera a P5 «completo» (0,34). La compuerta conjunta, el estrés y la decorrelación forzada sacan estrategias buenas | Usar P1/P2 con generador fechado; **no** P5_v2 |
| ¿Neteo de señales? | Separado y neteado dan casi igual (K = 10: 0,81 contra 0,79); el «ahorro de fricción» es negativo o nulo | No hace falta netear; no viabiliza K grandes |
| ¿Cada cuánto regenerar? | Congelado desde 2010: −0,38; cada 12 meses: 0,32 (t 1,13); cada 6 y cada 24 meses: ≈ 0,1. Ninguno es significativo | **Regenerar cada 12 meses**, como hipótesis, sin evidencia fuerte. Congelar para siempre decae |
| ¿Qué predice el futuro? | t y Sharpe en IS predicen el total (IC 0,22) pero **no el timing** (IC 0,02, t 1,07) | Las métricas de desarrollo predicen exposición, no acierto: la validación individual sirve poco para elegir timing |
| ¿Prior EdgeLab? | Prior simétrico, neutro y fechado dan lo mismo (0,58–0,60) | El prior no agrega; usar el fechado (sin conocimiento futuro) |
| ¿Tendencia lenta? | TSMOM126 en ES: timing ≈ 0 con cualquier desplazamiento mínimo; exposición 0,36–0,49 | La tendencia lenta en un índice es exposición |

## 3. Lectura para decidir
- **La tesis de Nico tiene sustento parcial.** Un generador sin conocimiento futuro, con selección simple, produce carteras de 5–15
  estrategias con timing fuera de muestra ≈ 0,6 (≈ 0,3 con la medida más estricta), consistente en 16 orígenes, y que resiste demora y costo
  doble.
- **La parte de la tesis que no se sostiene:**
  - «cuantas más estrategias, mejor»: el óptimo es 5–15, y más de 25 empeora;
  - «validar al motor permite usar estrategias no validadas»: las no validadas promediadas dan timing 0,10 (t 0,34, 7 orígenes).
- **Esto no es una ventaja operable todavía:**
  - son 18 pruebas pre-registradas más muchas variantes descriptivas;
  - es EF2 (exploratorio), sin holdout de la familia abierto;
  - el criterio de 7 orígenes pasa justo (t 1,87).
- **Siguiente paso:** pre-registrar la confirmación del motor «fechado + P1/P2 + K = 10 + regenerar cada 12 meses» en el HOLDOUT A5 de la
  familia (63 meses sellados, potencia a calcular antes de abrir) y en paralelo en forward.

Diagnóstico de grilla: sin grilla nueva. Los protocolos, K, cadencias y generadores son los del pre-registro; el timing usa 100
desplazamientos. Se publican todas las celdas en el JSON.
Episodios: 16 orígenes anuales 2010–2025; el timing de P1 es positivo por origen con t 2,41; congelado desde 2010 decae (−0,38).

Aporte al referente: primera medida, con el universo completo, de que un motor sin conocimiento futuro acierta el momento fuera de
muestra, y de cuántas estrategias y qué protocolo usar. Queda listo para confirmarse en su holdout sellado.
