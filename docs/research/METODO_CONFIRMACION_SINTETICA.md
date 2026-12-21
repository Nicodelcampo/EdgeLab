# Método: confirmar una ventaja con n real acotado, usando el desempeño del motor en sintético

Estado: VIVO (2026-12-18). Pedido de Nico; objetivo derivado de la investigación de canastas (decisión delegada por Nico). Herramienta: `edgelab/discovery/confirmacion_sintetica.py` (tests en `tests/research/test_confirmacion_sintetica.py`). No cambia ninguna regla vigente del embudo hasta que Nico lo apruebe y pasen las validaciones V1–V3.
Frecuencia: no aplica (método); cada uso declara la del resultado real que juzga.
Lectura en dos preguntas: Pregunta 1, ¿cuánto vale hoy una confirmación del motor? Con los números de la tercera comparación, poco: entre 10 % y 39 % de probabilidad de ventaja real, según el prior. Pregunta 2, ¿qué hace falta? Bajar los falsos del motor a 0,05 %–0,3 % sin perder potencia, y medirlo con 1.000 a 6.000 mundos nulos.

## La idea en una frase

Lo sintético no agrega información sobre el mercado real; dice **cuánto vale un resultado real del motor**. Si el motor casi nunca confirma en mundos sin ventaja y sí confirma a menudo en mundos con ventaja, una confirmación real con pocos datos es evidencia fuerte. Ese «cuánto» se mide en sintético y reemplaza la potencia que faltaría con datos reales.

## Fórmula

Para el resultado «el motor confirma», medido en mundos sintéticos pareados con el caso real:

- potencia = P(confirma | ventaja del tamaño mínimo útil), en mundos con ventaja plantada;
- falsos = P(confirma | sin ventaja), en mundos nulos;
- razón = potencia / falsos;
- probabilidad posterior = prior × razón / (prior × razón + 1 − prior).

**Desempeño necesario.** Para llegar a una probabilidad posterior `objetivo` con un `prior`:

  potencia / falsos ≥ [objetivo / (1 − objetivo)] × [(1 − prior) / prior]

Se usa siempre la versión conservadora: potencia por su cota baja y falsos por su cota alta (Clopper-Pearson al 95 %). La cantidad de mundos nulos entra por la cota: con 0 falsos en N mundos, la cota alta es ≈ 3/N.

## Reglas de uso (todas antes de mirar el resultado real)

1. **Pareo.** Los mundos deben tener el mismo largo (sesiones DESC), la misma familia de plantillas, la misma fricción y un n de operaciones comparable (±25 %, `pareado`). Un motor con buena potencia a n grande no dice nada sobre un n chico.
2. **Alternativa mínima útil.** La potencia se mide con la ventaja más chica que valdría la pena operar (neto por operación declarado), no con la fuerte. Así la cota vale para cualquier ventaja mayor.
3. **Prior congelado.** Es la proporción histórica de candidatos de esa etapa del embudo que resultaron reales.
   - En el registro global hay 449 familias y unas 3 confirmadas en HOLDOUT (Núcleo 3P), del orden del 1 % por familia.
   - Para candidatos que ya pasaron DESC es mayor; hay que medirlo con el registro antes de usar el método.
4. **Objetivo de la canasta** (`objetivo_canasta`).
   - La investigación de canastas (`cartera_debil`) no decide por un umbral de p sino por **valor esperado neto**: una pata nula rinde −fricción, una real rinde `MU_REAL` (0,074 R, el efecto útil de 0,10 R achicado 26 % fuera de muestra). Con P(real) = p, el valor esperado es p·0,074 − (1 − p)·fricción.
   - **INCLUIR_FRACCIONAL**: desde P(real) = fricción / (0,074 + fricción). La pata entra chica y fraccional, con el freno de futilidad del forward.
   - **CONFIRMA** (peso pleno): desde que el valor esperado llega al 75 % del de una ventaja real.

   | Fricción (R) | Incluir desde | Confirmar desde |
   |---|---|---|
   | 0,030 | 29 % | 82 % |
   | 0,045 | 38 % | 84 % |
   | 0,080 | 52 % | 88 % |
5. **Una sola lectura.** Umbrales, semillas y mundos se fijan y commitean antes de correr el motor sobre el dato real.

## Cuándo el sintético NO puede reemplazar potencia (`veredicto` → NO_APLICA)

- **V1. El nulo no transfiere.**
  - El dato real se pasa por el mismo motor con placebos: signos sorteados por sesión y desplazamiento de fechas.
  - Si los placebos reales confirman más que la cota alta de falsos sintéticos, el nulo sintético es demasiado benévolo y el método no se usa.
  - Es la condición más importante: toda la fuerza del método está en los falsos.
- **V2. La potencia no transfiere.** Con controles positivos reales (IBS), la recuperación tiene que ser coherente con la potencia sintética al mismo n.
- **Compatibilidad.** El tramo real tiene que caer dentro de la banda del banco DR (compuerta de `banco_dr`). Si cae afuera, el banco no lo representa.
- **V3. Validación retrospectiva** (pendiente).
  - Se aplica el método a familias pasadas cuyo REP o HOLDOUT ya se leyó.
  - Las probabilidades que predice tienen que coincidir con lo que pasó, por ejemplo: de las que daban 80 %, ¿se confirmaron cerca del 80 %?

## Dónde estamos (números de la tercera comparación; ilustrativos, porque no están pareados a ningún n real)

`completo_ambos`: potencia 222/900 = 24,7 % (cota baja 22,3 %); falsos 6/300 = 2 % (cota alta 3,9 %). Razón conservadora: 5,7.

| Prior | Razón necesaria (objetivo 90 %) | Probabilidad hoy | Falsos máximos con esta potencia | Mundos nulos sin falsos para demostrarlo |
|---|---|---|---|---|
| 2 % | 441 | 10 % | 0,051 % | 5.920 |
| 5 % | 171 | 23 % | 0,13 % | 2.295 |
| 10 % | 81 | 39 % | 0,28 % | 1.087 |

Lectura: hoy una confirmación del motor no alcanza para dar por real una ventaja con n acotado. Para llegar hay que **hacer el motor mucho más estricto** (umbral de p más bajo, consistencia entre mitades más exigente) **sin perder demasiada potencia**, y demostrarlo con miles de mundos nulos. Ese compromiso entre falsos y potencia se elige en sintético; es lo que el método convierte en requisito.

## Herramientas construidas (2026-12-18, en el orden propuesto)

1. **Detalle por mundo.**
   - `banco_m1.elegir(detalle=True)` y `recuperacion_dr.detalle_completo` guardan la columna de máximo z, z, p familiar, n, y la suma y t de cada mitad.
   - `confirmacion_sintetica.confirma_con`, `curva_umbral` y `mejor_umbral` recorren umbrales sin volver a simular.
2. **Mundos pareados con efecto medido.**
   - Diseño `potencia[:sesiones][:desalineado]` de `recuperacion_dr2`: largo del caso real, intensidad sorteada.
   - Efecto verdadero = R neto por operación plantado menos sin plantar, en el mismo mundo (`efecto_plantado`).
3. **V1, placebo real** (`falsos_reales`): centra cada columna real en cero y la remuestrea por bloques de 20 sesiones, conservando colas, rachas y correlación.
   - **Primer resultado, familia IBS (5 índices, 2.000 repeticiones):** con el umbral actual (p ≤ 0,05, suma > 0 en cada mitad), el motor confirma 5,9 % (cota 6,8 %), más que el 2 % del nulo sintético. El nulo sintético es benévolo frente a este dato real, y por eso el veredicto usa el peor de los dos.
   - Con p ≤ 0,01 baja a 1,15 %, y con p ≤ 0,005 y t > 1 a 0,45 %.
   - **Corrección:** el «0 de 2.000 con p ≤ 0,002» que se informó antes es un artefacto. Con 399 sorteos el p mínimo es 1/400 = 0,0025, así que ese umbral no se cumple nunca. Desde ahora el detalle guarda `sorteos` y `curva_umbral` marca los umbrales inalcanzables.
   - **Consecuencia:** el método necesita falsos del 0,05 %–0,1 %, y para eso el nulo de signos necesita del orden de 10/α sorteos (unos 10.000). La calibración en curso usa 399 y sólo explora α ≥ 0,005; hace falta una segunda con más sorteos.
   - **V1 en las 14 campañas de regla fija** (1.000 repeticiones cada una, `runs/kreg4local/v1_regla_fija.json`). Con p ≤ 0,05 y suma > 0, el motor confirma entre 1,9 % y 6,5 % sin ventaja, y 9,4 % en post_fomc, que tiene sólo 86 sesiones. Con p ≤ 0,01, entre 0,2 % y 1,2 % (3,7 % en post_fomc). Las familias con pocas sesiones y colas pesadas hacen al nulo de signos optimista: V1 es obligatorio caso por caso.
4. **Miles de nulos:** se corren en esta PC con 2 procesos, sin Kaggle, porque empaquetar el código para un kernel era más riesgoso que útil. Plan: [M1_V5_CALIBRACION_MOTOR_PLAN.md](M1_V5_CALIBRACION_MOTOR_PLAN.md).
5. **V3, calibración retrospectiva** (`calibracion`, `rep_esperado`): por tramo de P(real), compara las confirmaciones de réplica observadas con las esperadas (P(real)·potencia + (1 − P(real))·falsos) con la cola exacta.
   - **Falta el dato:** las campañas pasadas guardaron agregados (suma, cuadrados, n), no la matriz sesión × columna que necesita el motor.
   - Para alimentar V3, el embudo tiene que guardar M y N por sesión de DESC y de REP. Es un cambio a coordinar con el flujo de `cerrar`.
6. **Comando:** `python -m edgelab confirmar-sintetico requisito --prior P --fric F [--potencia X]` y `python -m edgelab confirmar-sintetico veredicto --prior P --fric F --sim A.json B.json … --real caso.npz --alfa A --t-mitad T [--compatible]`.

## Herramientas que faltaban (lista original)

1. Guardar en cada mundo el p y el z de la columna elegida, y el n de operaciones, para recorrer umbrales sin volver a simular. Hoy sólo se guarda confirma/no confirma.
2. Fijar en el banco el largo del caso real y medir la potencia con la ventaja mínima útil.
3. Placebos reales con el mismo motor (V1), como comando del CLI.
4. Correr miles de nulos en Kaggle, porque esta PC no da.
5. Validación retrospectiva sobre familias ya leídas (V3).
6. Un comando `python -m edgelab confirmar-sintetico` que arme el veredicto completo.
