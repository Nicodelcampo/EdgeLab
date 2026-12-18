# Método: confirmar una ventaja con n real acotado, usando el desempeño del motor en sintético

Estado: PROPUESTO (2026-12-18). Pedido de Nico. Herramienta: `edgelab/discovery/confirmacion_sintetica.py` (tests en `tests/research/test_confirmacion_sintetica.py`). No cambia ninguna regla vigente del embudo hasta que Nico lo apruebe y pasen las validaciones V1–V3.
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
4. **Objetivo declarado.** Por ejemplo, 90 % para operar con dinero real; eso lo decide Nico.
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

## Herramientas que faltan (en orden)

1. Guardar en cada mundo el p y el z de la columna elegida, y el n de operaciones, para recorrer umbrales sin volver a simular. Hoy sólo se guarda confirma/no confirma.
2. Fijar en el banco el largo del caso real y medir la potencia con la ventaja mínima útil.
3. Placebos reales con el mismo motor (V1), como comando del CLI.
4. Correr miles de nulos en Kaggle, porque esta PC no da.
5. Validación retrospectiva sobre familias ya leídas (V3).
6. Un comando `python -m edgelab confirmar-sintetico` que arme el veredicto completo.
