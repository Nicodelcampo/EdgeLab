# Reencauce de recursos, mecanismos, builders y motores (2026-12-08)

Estado: VIGENTE. Decisión operativa del agente, por pedido de Nico: «ejecutá las acciones que reencaucen los recursos, mecanismos,
builders y motores con los que contamos hacia donde haya mayor probabilidad de obtener edges como estrategias y edges como motor».
- No cambia gates, FDR, holdout, costos ni el protocolo de apertura.
- La lectura en dos preguntas es una propuesta aparte, que rige sólo con la firma de Nico (`docs/incidents/AMENDMENT_LECTURA-A1_2026-12-08.md`).
- North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.

## 1. Qué dice la evidencia de noviembre y diciembre (fuente: `docs/research/FACTORES.jsonl`)

| Tipo | Qué es | Evidencia |
|---|---|---|
| Gana con muestra limpia | Cripto (CM4, OFI, combo v2) | HOLDOUT A5 de 18 meses con Sharpe 1,47 (p 0,036); con la muestra spot previa a 2021, Stouffer z 4,06 (`F-CRIPTO-COMBO-HOLDOUT-A5`) |
| Gana con muestra limpia | Carril 2 | P(>0) 0,98, dos muestras limpias (`EDGES_PROBABLES.md`) |
| Gana con muestra limpia | Motor V2/V3-T | HOLDOUT A5 en exceso de caja con Sharpe 0,84 (`metasimu_v2_holdout_20261129`) |
| Gana con muestra limpia | Macro RP | P 0,89 |
| Gana en desarrollo y réplica, espera datos nuevos | Fábrica de primas: calendario de flujos | DR t 3,53 |
| Gana en desarrollo y réplica, espera datos nuevos | Fábrica de primas: estacionalidad de metales y energía | DR t 3,02 |
| Gana en desarrollo y réplica, espera datos nuevos | Fábrica de primas: momentum activo de bonos y metales | DR t 2,7 |
| Gana en desarrollo y réplica, espera datos nuevos | Fábrica de primas: crédito y dual momentum | DR t ≈ 1,9 |
| Gana en desarrollo y réplica, espera datos nuevos | El selector como motor | Top-10 ingenuo +0,03 R por celda y día sobre el azar, p < 0,002 (`F-SELECTOR-VENTAJA-ESTRUCTURAL-PLANA`); generador G3 con Sharpe 0,84 en vivo 2021–2026 |
| No gana | Buscar reglas sobre OHLC de futuros eligiendo por su pasado | Ver la lista de abajo |

Lo que no gana, con sus factores:
- Mini-Builder (5 factores NO_REPETIR).
- Generador v3.
- Método hobbiecode H1 y D1.
- Catálogo v5 con elección as-of.
- Motor de timing desmediado v5.
- Motor swing prop y motor prop de retiros.
- Builder de FX.
- 31 familias de rescate intradía en A5 (tier 1A, 1B, 2–3 y macro).
- Mesetas decorrelacionadas.

**Patrón.**
- Gana: una prima con prior económico, diversificada entre fuentes distintas y medida por mes. También gana un motor que reparte riesgo
  entre piezas ya filtradas.
- No gana: elegir reglas entre cientos o miles por su pasado.
  - Lo elegido cae a cero en la réplica.
  - Cuando parece ganar, cobra exposición: el bruto por operación del catálogo v5 es igual al del placebo de momento con el mismo lado.
- **Edge como estrategia:** primas.
- **Edge como motor:** asignación entre primas, no descubrimiento de reglas.

## 2. Reencauce por recurso

| Recurso | Hasta hoy | Desde hoy | Por qué |
|---|---|---|---|
| **Builders** (Mini-Builder, plantillas SQX, método hobbiecode) | Buscaban reglas en grillas sobre OHLC de futuros | **No buscan edges.** Sólo expresan mecanismos con prior y paridad verificada como bloques (catálogo v5) para el motor o el forward. Grillas nuevas sobre OHLC de futuros: no | 13 factores NO_REPETIR en un mes. Ninguna grilla sobrevivió a la réplica |
| **Catálogo v5** (55 mecanismos con paridad) | Universo de elección as-of | **Biblioteca.** Insumo del motor y fuente de formas simples para la pregunta 2. No se vuelve a elegir as-of sobre él | `F-CATALOGO-MECANISMOS-V5-D1-SIN-COMBINACION` |
| **Motor V2/V3-T** | Forward mensual (foto) | **Sigue: es el único motor con muestra limpia.** Regenerar el 2027-01-01; el corte de datos lo decide Nico. Su forward es la confirmación | Holdout 0,84; regenerar sostiene ≈ 0,6 y congelar decae |
| **Selector y generador G3** | Diagnósticos sueltos | Se leen como **motor de asignación entre piezas filtradas**: pool de primas y patas confirmadas, no pool minado | Ventaja estructural plana y G3 ≈ «todas las activas»: la ventaja está en filtrar bien la materia prima |
| **Fábrica de primas** (5 familias que pasaron el tamiz) | PISTA_VIVA sin seguimiento | **A forward desde la foto de 2027-01** (`tools/forward_mensual.py`, `FABRICA_PRIMAS`), sin tamaño, con la refutación declarada | Su HOLDOUT A5 tiene potencia 0,32–0,55 con 48 meses (`holdout_ventanas.plan_potencia`): no se gasta la apertura única (E8). El forward es la ruta con potencia |
| **Holdout A5** | Aperturas de rescate intradía | Sólo se abre con potencia ≥ 0,8 declarada. Carril 2 sigue con su apertura bloqueada por K27, decisión de Nico | 21 aperturas de rescate dieron 21 descartes |
| **Intradía prop** (NQ T+R, RQ5, SOM+Franklin, U1-CRUZADO) | Rescates y grillas | **Sólo forward con e-proceso.** Sin grillas de rescate nuevas | Las pistas vivas se deciden con N independiente, no con más búsqueda |
| **Cómputo y tiempo del agente** | Mayormente grillas | Datos del forward y procedencia de los datos de primas (el cuello de botella real), triaje con la lectura en dos preguntas, motor sobre primas | El N independiente es lo que falta en todas las candidatas |

## 3. Acciones ejecutadas hoy

1. **Enmienda propuesta LECTURA-A1, con código y test.**
   - `edgelab/research/lectura_dos_preguntas.py` y `tests/research/test_lectura_dos_preguntas.py`, con 5 tests.
   - El código impide que algo «gane» con datos ya usados para elegir: lo marca TRIAJE.
2. **Triaje en dos preguntas de lo existente** (`TRIAJE_DOS_PREGUNTAS.json`, `tools/triaje_dos_preguntas.py`).
   - **Proceso del catálogo v5** (meses fuera de muestra, válidos para la pregunta 1):
     - pregunta 1 NO_CONCLUYENTE: Sharpe 0,31, IC 90 % −0,19 a +0,93, MDE 0,72;
     - pregunta 2 LADO: p de dirección 0,080, p de momento 1,0;
     - decisión FORWARD_LO_MAS_SIMPLE. Esa forma simple es la exposición larga a índices, que ya es beta de la cartera, así que no se agrega
       nada al forward.
   - **Mecanismos solos del catálogo v5** (TRIAJE):

     | Mecanismo | Sharpe | IC 90 % |
     |---|---:|---|
     | PRE_FERIADO | 0,94 | 0,40 a 1,49 |
     | PRICE_DIP | 0,83 | 0,46 a 1,15 |
     | C2_VZ | 0,79 | 0,31 a 1,32 |
     | C2_VBB | 0,76 | 0,23 a 1,38 |
     | TESOROS_FIN_MES | 0,68 | 0,13 a 1,21 |

     - Ninguno pasaría BH sobre los 55.
     - Los dos de calendario ya están dentro de la familia de calendario de flujos de la fábrica, que va al forward. Las dos de Carril 2
       ya están en forward.
   - **Fábrica v1** (TRIAJE): calendario de flujos con Sharpe mensual 1,18 e IC 90 % de 0,69 a 1,65. Las otras 4 familias de v1 quedan en
     C4, como ya decía su resultado.
3. **Forward.** Las 5 familias de la fábrica que pasaron su tamiz quedan congeladas como reglas nuevas desde la próxima foto mensual, sin
   tamaño. Son calendario de flujos, estacionalidad de metales y energía, crédito FTQ, dual momentum global y momentum activo de bonos y
   metales.
4. **Factores** `F-LECTURA-DOS-PREGUNTAS` y `F-REENCAUCE-20261208` en `FACTORES.jsonl`.

## 4. Cola priorizada (lo que sigue, con bloqueo y dueño)

| # | Acción | Edge que acerca | Bloqueo | Dueño |
|---|---|---|---|---|
| 1 | **Datos diarios de primas con procedencia.** Registrar el dataset en `tools/datos.py` (hash por archivo) y extender la descarga más allá de 2026-10-01 para el forward. Antes de medir: reproducir `SERIES_DESC_REP.csv.gz` de la fábrica con los datos nuevos (compuerta de integridad) | Las 5 primas de la fábrica | Yahoo devuelve 429 desde la nube y la descarga original no dejó hashes en el repo | Máquina de Nico o del Debian; el agente escribe el registro |
| 2 | **Runner de forward de las familias de la fábrica**: mensual, en exceso de caja, con e-proceso y pre-registro propio | Primas como estrategia | Paso 1 | Agente |
| 3 | **Firma de LECTURA-A1** | Que no se descarten primas reales por perder contra el placebo | Decisión de semántica de validación | Nico |
| 4 | **Regenerar el motor V3-T el 2027-01-01** | Edge como motor | Corte de datos (hasta 2026-09-30 o todo) | Nico |
| 5 | **Motor sobre primas:** el motor V3-T con el pool restringido a primas con prior y patas confirmadas (Carril 2, Macro RP, fábrica, cripto), leído en dos preguntas en el forward | Edge como motor | Pasos 1 y 2. V4-primas (p 0,19) no se repite igual: se mide en datos nuevos | Agente |
| 6 | **Dinero real** en lo PROBABLE (Carril 2, cripto, Macro RP, motor) | Ganancia en cuenta | Decisión humana | Nico |

## 5. Qué no se hace más (salvo hipótesis nueva con prior propio y pre-registro)

- Grillas de reglas sobre OHLC de futuros elegidas por su pasado: Mini-Builder, métodos de terceros, catálogos con elección as-of.
- Rescates de familias intradía en A5 sin potencia previa ≥ 0,8.
- Abrir un holdout sin potencia para «ver qué da».
- Leer «pierde contra el placebo» como «no gana», ni «gana sobre lo que se eligió» como «gana».
