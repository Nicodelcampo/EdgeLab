# Enmienda LECTURA-A1: leer cada prueba en dos preguntas, «¿gana?» y «¿de dónde gana?» (2026-12-08)

Estado: VIGENTE — FIRMADA por Nico el 2026-12-08 («Si firmo la enmienda»). Cambia cómo se lee un veredicto (semántica de validación); rige desde la firma
(antes: «sólo rige cuando Nico la
firme»). North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.

- **Código:** `edgelab/research/lectura_dos_preguntas.py`.
- **Test:** `tests/research/test_lectura_dos_preguntas.py`.
- **Triaje de lo que ya existe:** `tools/triaje_dos_preguntas.py` → `docs/research/reencauce_20261208/TRIAJE_DOS_PREGUNTAS.json`.

Pedido de Nico: «Un mecanismo real puede ser peor que el mejor placebo. ¿No? Es necesario construir métodos a través de los cuales
encontrar mecanismos y estrategias que realmente ganan, incluso cuando no le ganan al mejor placebo», y luego «escribí la propuesta de
enmienda con su test».

## 1. El problema

Hoy una corrida lee una sola cosa: si el proceso le gana a sus placebos. Eso mezcla dos preguntas distintas.

- **Un placebo responde DE DÓNDE sale la ganancia,** no SI hay ganancia.
  - Una prima de riesgo cobra por estar expuesta: beta larga, calendario de flujos, volatilidad vendida, carry.
  - Un placebo que conserva el lado y el tiempo en el mercado cobra la misma prima. La regla no le gana aunque gane plata.
- **Casos de esta semana:**
  - `CATALOGO_MECANISMOS_V5`: el bruto por operación es igual al del placebo de momento (+0,016 R contra +0,022 R). El placebo gana en Sharpe
    sólo porque no corta en el stop.
  - `METODO_HOBBIECODE_D1`: placebo de momento +0,62.
  - `FX_STOP_USDJPY`: «lo que daba ruptura era el drift largo».
  - `NQ_LARGOS_APERTURA_A5`: «SOM_L = exposición».
  - En los cuatro, «pierde contra el placebo» se leyó como «no hay edge».
- **El error contrario también existe.** Algo que «gana» sobre los mismos datos con que se eligió no gana: es selección. Hay que impedirlo
  en código, no con un recordatorio.

## 2. Propuesta

Toda corrida con desenlaces nueva declara y lee **dos preguntas por separado**.

### Pregunta 1, ¿GANA? (decide si se opera)

- **Qué mide:** neto contra cero, en exceso de caja si es un ETF (K66), en meses que **no se usaron para elegir**: walk-forward fuera de
  muestra, REP, HOLDOUT A5, terminal o forward.
- **Multiplicidad:** BH q 0,10 sobre la familia entera (`leer_familia`).
- **Estados:**
  - `GANA`: pasa BH.
  - `NO_GANA`: sólo con potencia. El extremo superior del IC 90 % del Sharpe anual (bootstrap estacionario de meses, bloque de 3) queda
    debajo del **Sharpe útil, 0,30**. Es K65 hecho regla.
  - `NO_CONCLUYENTE`: en otro caso. Se publica el MDE al nivel corregido (K42).
  - `TRIAJE`: si los datos ya se usaron para elegir o mirar. Ordena qué medir en datos nuevos y **nunca** promueve. El código no deja
    salir `GANA` con `no_usados_para_elegir=False`.

### Pregunta 2, ¿DE DÓNDE? (clasifica, no mata)

Contra los placebos de dirección y de momento con el mismo lado, y contra la **exposición equivalente más simple**: la posición continua con
el mismo lado y el mismo tiempo en el mercado.

| Fuente | Qué significa |
|---|---|
| `ACIERTO` | Le gana al momento al azar con el mismo lado (p ≤ 0,10). |
| `LADO` | Le gana a la dirección al azar pero no al momento: el lado elegido cobra y el momento no agrega. |
| `EXPOSICION` | No le gana a ninguno: es la prima de estar expuesto. |

### Decisión (`decidir`)

| Pregunta 1 | Pregunta 2 | Decisión |
|---|---|---|
| GANA | ACIERTO, y la forma simple rinde menos | `OPERAR_REGLA` |
| GANA | LADO o EXPOSICION, o la forma simple rinde igual o más por mes | `OPERAR_LO_MAS_SIMPLE`: se opera la forma más simple que captura la prima |
| NO_CONCLUYENTE, con prior económico | ACIERTO | `FORWARD_REGLA` |
| NO_CONCLUYENTE, con prior económico | LADO o EXPOSICION | `FORWARD_LO_MAS_SIMPLE` |
| NO_CONCLUYENTE sin prior, o NO_GANA | cualquiera | `DESCARTAR` |
| TRIAJE | cualquiera | `TRIAJE` |

Los NO_CONCLUYENTE con prior van al forward secuencial, no a gastar la apertura única del holdout sin potencia (E8).

## 3. Qué no cambia

- Los gates G0–G5, el FDR, el holdout y su protocolo de apertura, los costos canónicos y el contador global siguen igual.
  - Cada pregunta cuenta como prueba en el registro global (k = 2 por familia cuando se leen las dos).
- Las campañas ya pre-registradas se leen con su lectura declarada. Esta enmienda no reabre veredictos.
  - El triaje de lo existente es descriptivo (`TRIAJE_DOS_PREGUNTAS.json`).
- La exigencia de prior económico, «justificación económica» y «cómo podría refutarse» no se afloja. Lo que cambia es que una prima con
  prior que gana contra cero en datos nuevos ya no se descarta por no superar a su placebo de exposición.

## 4. Qué se activa al firmar

1. `preflight.validar_preregistro` exige en todo pre-registro nuevo las líneas «Pregunta 1:» (serie, datos no usados para elegir, familia
   BH) y «Pregunta 2:» (placebos y exposición equivalente).
2. Todo RESULTADO nuevo lleva la línea «Lectura en dos preguntas:» con la salida de `decidir`.
3. El placebo de momento pre-registrado trunca en el stop cuando la regla lo tiene. Sin eso, el placebo gana por menor dispersión y no por
   acierto (catálogo v5).

## 5. Cómo podría refutarse esta enmienda

Si, en el forward, las primas que pasan a `OPERAR_LO_MAS_SIMPLE` o `FORWARD_LO_MAS_SIMPLE` rinden en promedio menos que cero después de 12
meses, la pregunta 1 está aceptando beta sin prima y hay que subir el Sharpe útil o exigir más que contra cero (por ejemplo, contra la
exposición pasiva del mismo activo).
