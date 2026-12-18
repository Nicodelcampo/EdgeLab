# Mercados sintéticos para entrenar y medir el motor de descubrimiento: aporte de Claude

Estado: PROPUESTA (2026-12-18). Complementa el trabajo de Astra en la rama `codex/trz-motor` (`docs/research/BANCO_M1_PROTOCOLO.md`, `BANCO_M1_RESULTADO.md`, `edgelab/discovery/banco_m1.py`). También se apoya en el banco anterior (`edgelab/discovery/banco_generadores.py`, `docs/research/BANCO_PLANTADO_RESULTADOS_20261211.md`). No hay corridas nuevas.

## La idea en una línea

Mercados artificiales con ventajas plantadas de tamaño conocido sirven para medir y mejorar el motor con mucho más N que la historia real. Pero sólo valen si el motor, cuando falla o acierta en el mundo artificial, falla o acierta igual en el real. Ese parecido se mide; no se supone.

## 1. El riesgo principal: un motor que aprende a encontrar el simulador

Nico lo planteó bien: si la ventaja artificial se descubre por un camino distinto al de una real, el motor se afina para el simulador. Hay tres trampas concretas:

1. **Firma del plantado.** Si la ventaja se agrega como una deriva limpia sobre un precio que, por lo demás, no tiene estructura, cualquier detector la encuentra: no compite con nada. En el mercado real, la ventaja convive con efectos parecidos que no pagan y con regímenes que la tapan.
2. **Ventajas plantadas por quien conoce las reglas.** Astra lo dice: las presiones se diseñaron conociendo las familias. Eso mide si el motor encuentra *sus propias* ideas, no ideas nuevas.
3. **Tamaño irreal.** El tamaño "fuerte" del banco (0,55) se recupera en 27–74 %. Las ventajas reales que tenemos están en 0,05–0,15 R neto. Lo que importa es la curva de recuperación en *ese* rango.

## 2. Qué agrego

### 2.1 Anclar en ventajas reales conocidas, no en ventajas inventadas

Tenemos ventajas medidas en DESC con tamaño y frecuencia conocidos:
- IBS de la sesión siguiente: +0,18 R bruto, 5,8 operaciones por mes;
- temporada internacional;
- Franklin: +0,08–0,12 R;
- noche contra día en índices.

Propongo:
- **Control positivo real.** El motor, sin pistas, tiene que redescubrir esas ventajas en la DESC real. Si no las encuentra ahí, el problema no es el simulador.
- **Plantado con el tamaño y la frecuencia reales.** En el mundo artificial se planta la *misma* ventaja (mismo mecanismo, mismo tamaño en R, misma frecuencia de eventos). Se compara la tasa de recuperación sintética con la real.
- **Prueba de calibración del motor.** Si el sintético predice "lo encuentra en 60 % de los mundos" y en el real lo encuentra, bien. Si el sintético predice 90 % y en el real no lo encuentra, el simulador está mal o el plantado es más fácil que lo real. Con 4–6 ventajas reales conocidas se arma una tabla de "predicho contra observado". Es la única medida directa del parecido que importa: el parecido *para el detector*.

### 2.2 Base del mundo artificial: remuestrear el real en vez de inventarlo

Un generador paramétrico (volatilidad persistente, saltos, perfil horario) siempre se olvida algo. Propongo como base principal **sesiones reales de DESC remuestreadas en bloques**:
- se mezclan sesiones enteras (bootstrap estacionario de días, con bloques de 5–20 sesiones);
- se mantienen juntas todas las velas de todos los mercados de ese día, para conservar la correlación entre mercados, la forma intradía, los huecos y las colas tal como son;
- **se rompe la dirección**: cambio de signo aleatorio por bloque, o inversión temporal de la sesión. Así se borran las ventajas reales que no plantamos, y se conservan la volatilidad, los volúmenes y las frecuencias de eventos.

Sobre esa base se planta el mecanismo como **proceso**, no como regla. Ejemplo: una presión compradora que aparece tras un cierre forzado y se descarga durante la sesión siguiente con perfil horario, en lugar de "sumar X al retorno de los días con IBS < 0,1". Así el mecanismo deja huellas en varias reglas a la vez, igual que en el real.

El generador paramétrico de Astra queda como segunda familia de mundos (estrés, regímenes que no están en la historia).

### 2.3 Medir el parecido con un discriminador, no a ojo

1. **Prueba del clasificador.** Un modelo intenta distinguir sesiones reales de artificiales con rasgos estándar (volatilidad por minuto, autocorrelación de |r|, curtosis, huecos, rango relativo, correlación entre mercados, frecuencia de cada evento de plantilla). Si acierta mucho más del 50 %, el mundo artificial tiene una firma, y el clasificador dice cuál.
2. **Hechos estilizados con tolerancias fijadas antes** (Cont 2001): colas, agrupamiento de volatilidad, efecto apalancamiento, perfil en U, relación noche/día.
3. **Frecuencia de eventos por plantilla** (sin mirar ganancias). Astra ya encontró que Asia–Europa casi no dispara en el sintético; hay que contrastarlo con el real. Es la comparación más barata y la más útil.

Todo esto usa sólo DESC. REP, HOLDOUT y TERMINAL no entran en el simulador, ni siquiera para calibrar.

### 2.4 Evitar que el motor se ajuste al simulador

- **Varias familias de generadores** (remuestreo real, paramétrico, basado en agentes). Una mejora del motor sólo cuenta si mejora en todas. Si mejora en una y empeora en otra, aprendió el generador.
- **Mecanismos a ciegas.** Una biblioteca de mecanismos escrita por otro agente (o por Nico) que quien ajusta el detector no ve hasta la evaluación final, como el holdout pero para mecanismos.
- **Parámetros del mundo al azar en rangos amplios** (lo que en robótica se llama aleatorizar el dominio): el detector no puede depender de un valor exacto del simulador.
- **Un mundo de evaluación por vez y sellado**, igual que el holdout real: no se reintenta con otras semillas.

### 2.5 Más sensibilidad sin más falsos positivos

El banco de Astra ya mostró lo esencial: con eventos raros no hay test que alcance. En orden:

1. **Frecuencia antes que estadística.** No se testea lo que no puede llegar a N (ya está en `encaje`).
2. **Mismo mecanismo en varios mercados, contado una vez.** Estimación jerárquica, con encogimiento entre mercados y épocas. N efectivo descontando la correlación. Un mecanismo débil en 6 mercados poco correlacionados es más detectable que en uno solo.
3. **Reducir el ruido de cada observación** sin tocar la señal:
   - comparar contra la base pareada del mismo día, como en la lente (bajó mucho el ruido de la diferencia);
   - descontar la parte explicada por el mercado del día y por la volatilidad (variables de control, como CUPED en experimentos);
   - medir en desvíos de la sesión.
4. **Menos hipótesis, con más peso a las plausibles.** BH ponderado o LORD con pesos fijados por mecanismo antes de mirar. Cada hipótesis inútil le cobra potencia a las buenas.
5. **Umbral calibrado con el banco nulo.** El umbral se fija para que la tasa de falsos positivos medida en los mundos nulos sea la nominal. Si el motor es conservador de más, el banco permite bajarlo sin pasarse.
6. **Copias falsas de cada variable** (model-X knockoffs). Por cada rasgo se fabrica una copia que imita su estructura pero no tiene relación con el futuro. Un rasgo sólo se acepta si le gana a su copia. Controla FDR con selección flexible, y es justamente "datos sintéticos para descubrir sin engañarse".

### 2.6 Lo que no se debe esperar

- El banco sintético sirve para **medir y mejorar el procedimiento**: potencia, falsos positivos, sesgos. No reemplaza la confirmación en REP, HOLDOUT y forward. Una ventaja encontrada en el sintético no existe en el mercado.
- La analogía con los modelos de lenguaje entrenados con datos sintéticos vale, con su advertencia: entrenar sólo con datos generados degrada el modelo, porque se pierde la cola de la distribución real. La protección es la misma: anclar siempre en datos reales y medir contra controles reales.

## 3. Plan concreto (orden sugerido, para Astra)

1. Comparar la frecuencia de eventos por plantilla, real (DESC) contra el sintético actual. Barato, sin ganancias.
2. Generador por remuestreo real con dirección rota (§2.2) y discriminador (§2.3).
3. Controles positivos reales: ¿el motor redescubre IBS, temporada, Franklin y noche/día en DESC?
4. Plantar esas mismas ventajas con su tamaño real en el remuestreo. Tabla de recuperación predicha contra observada (§2.1).
5. Recién con el banco calibrado: probar estimación jerárquica, controles pareados, ponderación y knockoffs (§2.5). Una mejora cuenta sólo si sube la recuperación en el rango 0,05–0,15 R en todas las familias de mundos, sin subir los falsos positivos en ningún nulo.
6. Biblioteca de mecanismos a ciegas para la evaluación final (§2.4).

El prompt de investigación profunda está en [PROMPT_INVESTIGACION.md](PROMPT_INVESTIGACION.md).

## 4. Adenda: lectura del último avance de Astra (`M1_PARES_PLAN.md` y `M1_PARES_RESULTADO.md`, `forma_m1.py`, `pares_m1.py`)

### 4.1 Por qué el simulador nuevo achica los rangos y la persistencia

El plan dice: «reflejar cada minuto aleatoriamente con signo común». Cambiar el signo **minuto a minuto** rompe la continuidad intradía: los días de tendencia se vuelven caminatas al azar. Por eso el rango diario cae (53,75 contra 82 real; percentil 95: 108,6 contra 208,6). No es falta de calibración: es la elección de la unidad que se refleja.

- **Propuesta.** Reflejar por tramos más largos (15 min, 60 min o la sesión entera) en vez de por minuto. Medir el rango y la persistencia en función del largo del tramo, sólo con estructura de DESC (sin ganancias), y fijar el largo antes de plantar nada.
- **Costo de la elección.** Reflejar la sesión entera conserva los efectos simétricos dentro del día (por ejemplo, que la primera hora prediga el resto), porque se invierten las dos mitades juntas. Entonces el mundo "nulo" todavía contiene esos efectos reales. Hay que declararlo y elegir el tramo que mejor equilibre realismo y nulidad.

### 4.2 Persistencia de la volatilidad (0,30 contra 0,73)

Bloques de hasta 5 días cortan la persistencia más allá de una semana.
- Usar bloques de 20–60 días, o un remuestreo **emparejado por régimen**: el bloque siguiente se elige entre los que empiezan con un nivel de volatilidad parecido al final del anterior.
- Así aparecen las calmas y las crisis largas que pide el punto 1 de Astra, sin modelar la volatilidad a mano.

### 4.3 Contra qué se compara

El plan fijaba el contraste de forma en 2022–24; el resultado lo compara contra 2025. 2025 fue un año de volatilidad alta (abril). Un solo año de régimen distinto infla la diferencia de rango y colas.
- Informar las dos comparaciones y verificar que sólo entren meses DESC (`forma_m1.leer` ya filtra DESC).

### 4.4 Detector conjunto

- **ES y NQ casi no aportan información nueva entre sí** (correlación 0,95). Por eso el conjunto gana poco. El punto 3 de Astra (instrumentos menos correlacionados con el mismo mecanismo) es donde está la ganancia real.
- **Con 3/100 contra 6/100 no se puede decidir nada.** El banco es barato, así que conviene planear la potencia *del propio banco*: cuántos mundos hacen falta para ver una mejora de 3 puntos con límites simultáneos (del orden de 1.000–2.000 mundos débiles, no 100).
- **Más confirmaciones tras la desaparición** (2 → 4 de 50) es la otra cara de más sensibilidad a cualquier ventaja pasada. Informarlo como tasa condicional a la nominación, que es lo que controla la réplica.

### 4.5 Detector de deterioro (punto 2 de Astra)

Coincido en que es el más valioso. Sugerencias:
- **Medir la tendencia del efecto dentro del desarrollo**: pendiente del R por época, con la misma corrección por múltiples pruebas.
- **Exigir que la réplica no sea peor que la mitad del efecto de desarrollo.** Un "no cero" no alcanza.
- **En forward, usar el e-proceso** que ya existe (`forward_eproceso_20261211`), que permite cortar apenas se apaga.
- En el banco, la métrica es la tasa de confirmación en mundos que desaparecen. Una mejora de sensibilidad sólo se acepta si esa tasa no sube.

### 4.6 Lo que sigue faltando

- **Los controles positivos reales del §2.1.** ¿El motor, sin pistas, redescubre en la DESC real a IBS sesión siguiente, temporada, Franklin y noche contra día? Hay que armar la tabla de recuperación predicha por el banco contra la observada. Sin eso, no sabemos si el banco mide al motor en el mundo real.
- Que los mecanismos de la evaluación final los escriba otro agente.
