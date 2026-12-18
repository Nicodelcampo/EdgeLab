# Frontera de detectabilidad V2: banco experimental (Opus)

Estado: PREREGISTRADO (2026-12-18). El diseño y la lectura se fijan antes de correr; los resultados se agregan abajo sin cambiar lo de arriba.
Frecuencia: mundos sintéticos de 958 sesiones por réplica; N1 a N4 = 1, 2, 4 y 8 réplicas anidadas (unas 70, 150, 300 y 600 operaciones por regla).
Lectura en dos preguntas: Pregunta 1: ¿cuánta sensibilidad se pierde por falta de información, cuánta por multiplicidad y cuánta por la arquitectura del detector? Pregunta 2: ¿a igual tasa de falsos sobre los mismos nulos? (Se completan con los resultados.)

Delegación de Astra, retransmitida por Nico. Sólo sintético: no se abre REP ni HOLDOUT, no se lee ningún resultado económico real nuevo y no se promueve nada a cartera.

## Pregunta

¿Cuánta sensibilidad se pierde por falta de información, cuánta por buscar entre muchas hipótesis y cuánta por la arquitectura del detector actual?

## Detectores (mismos mundos, comparación pareada)

| | Qué sabe | Qué prueba |
|---|---|---|
| A, oráculo | mecanismo, instrumento, reglas y dirección | la suma de las reglas objetivo de los instrumentos plantados, como una sola serie; nulo de signos unilateral; no busca |
| B, familia conocida | el mecanismo | máximo z con nulo de signos sólo entre las reglas del mecanismo (ES y NQ) |
| C, motor actual | nada | `completo_ambos`: máximo z sobre las 20 reglas, nulo de signos y consistencia por mitades |
| D, control simple | nada | t por regla (sesiones), normal unilateral, Bonferroni sobre las reglas con ≥ 30 operaciones |

- A no es un detector usable en mercado: mide cuánta información trae la muestra.
- En los mundos nulos, A y B se evalúan para las 9 hipótesis (3 mecanismos × 3 formas de plantado), así cada configuración plantada tiene su propia tasa de falsos.

## Mundos (`edgelab/discovery/frontera.py`)

- **Mismo generador** que la calibración 1: banco DR, remuestreo de bloques reales con choques de volatilidad; mecanismos asia, inventario y londres con horario desalineado; plantado en ambos índices, sólo ES o sólo NQ.
- **Anidados:** N4 son 8 réplicas del mismo mundo (mismos parámetros, misma ventaja, mismo horario plantado), cada una con innovaciones nuevas. N1 es la primera, N2 las dos primeras, N3 las cuatro primeras. Las mitades del detector C son la primera y la segunda mitad en el orden del tiempo.
- **Limitaciones declaradas:**
  - cada réplica repite el calendario de 958 sesiones y vuelve a sortear bloques del mismo pasado real, así que los mismos días reales pueden reaparecer en réplicas distintas;
  - la persistencia de volatilidad se corta en las uniones.
  - Se registran sesiones y operaciones por nivel. El n efectivo puede ser menor que el nominal; se estima con la autocorrelación de la serie por sesión del oráculo.
- **Intensidad:** log-uniforme en [0,5; 2] × un centro por mecanismo (asia 0,40; inventario 0,22; londres 0,85). El centro sale de la calibración 1, para que el efecto esperado ronde 0,074 R.
- **Verdad independiente:** por cada mundo plantado, 2 réplicas más con otra corriente de azar, que ningún detector ve.
  - Se mide el efecto incremental (plantado menos sin plantar), el neto de la regla objetivo plantada y el neto base.
  - El efecto realizado en la muestra se guarda aparte y no se usa para clasificar.
- **Etiquetas:** van en `verdad`, separadas de lo que reciben los detectores.

## Cantidad y semillas

- 400 nulos y 200 plantados por mecanismo; semilla 20261229; 999 sorteos (p mínimo 0,001).
- Lotes independientes con semilla determinista por mundo `[semilla, mecanismo, i]`. Punto de control: una línea JSON por mundo; reanudar salta los ya hechos.
- Cuentas de Kaggle secundarias; la cuenta principal y la cola de Astra no se tocan.
- Antes de la corrida completa: benchmark pequeño (segundos por mundo, memoria, paralelismo, arranque) e identidad contra la corrida local de los mismos mundos.

## Lectura fijada antes de ver los datos

Para cada detector × nivel:
- nulos y alternativos; potencia con IC 95 % (Clopper-Pearson) y falsos con IC 95 %;
- recuperación del mecanismo, del instrumento y de la dirección; confirmaciones de mecanismos equivocados; abstención;
- operaciones y sesiones; sensibilidad por intensidad y por efecto externo; tiempo.

Dos regímenes de comparación:
1. **Nominal:** α = 0,05 y 0,01 (C además con suma positiva en cada mitad, como hoy).
2. **A igual tasa de falsos:** el umbral de p de cada detector es el cuantil empírico de sus nulos que da 5 % y 1 %, con nulos de calibración (los pares) separados de los de reporte (los impares).

Descomposición (en la banda de efecto externo [0,05; 0,10) R y por intensidad):
- **información:** potencia de A según el nivel;
- **multiplicidad:** A → B (buscar dentro de la familia) y B → D (buscar en las 20 reglas con un método simple);
- **arquitectura:** D → C (el motor actual contra el control simple, a igual tasa de falsos);
- **eficiencia relativa:** potencia de C / potencia de A, sólo donde A tenga al menos 20 aciertos. Sin umbral de eficiencia elegido después.

Lo que no se va a afirmar: que una potencia baja de C con N4 pruebe que el detector es deficiente (corrección de Astra). Eso sólo se lee contra A.

## Identidad del código

- Rama `opus/frontera-v2` (worktree aparte).
- El banco depende de dos archivos de Astra que no están commiteados: `edgelab/discovery/regimen_v3.py` (sin seguimiento) y `edgelab/research/generador_viable.py` (con cambios). Se usan como instantánea, sin commitearlos; los hashes están en `runs/frontera/INSTANTANEA_ASTRA.sha256` y el diff contra HEAD en `runs/frontera/INSTANTANEA_generador_viable.diff`.
- Verificado que con la instantánea los mundos de referencia son idénticos a los de la corrida de Astra. Con el `generador_viable.py` de HEAD el banco no corre (falta `compilar_fuentes`).
- Fricción: ES 0,8877 y NQ 1,5455 (los valores de `edgelab/costos.py`, fijados en el paquete de Kaggle, como hizo Astra).

## Benchmark (2026-12-18, antes de la corrida completa)

Los mismos 4 mundos del plan (índices 398 a 401: 2 nulos y 2 de inventario), en esta PC y en un kernel de Kaggle (cuenta nicobuttaro).

| | Esta PC (2 procesos) | Kaggle (1 kernel, 4 CPU, 4 procesos) |
|---|---|---|
| Segundos por mundo, por proceso | 32–46 | 86–110 |
| Mundos por hora | ≈ 180 | ≈ 126 por kernel |
| Arranque (descomprimir fuentes y datos) | — | 4 s |
| Memoria máxima | — | 2,0 GB por proceso hijo; 0,17 GB el padre |
| Identidad | referencia | idéntica salvo 3 p del detector D que difieren en el último bit (1e-16, erfc de libm) |

- Un núcleo de Kaggle es unas 2,4 veces más lento que uno de esta PC, así que un kernel rinde 0,7 veces lo que esta PC.
- La ganancia viene del paralelismo: las dos cuentas secundarias aceptaron 10 kernels a la vez, 5 por cuenta, todos `running` y sin cola. Eso da unos 1.260 mundos por hora, 7 veces esta PC.
- Lotes de 50 mundos (20 lotes): unos 22 minutos por lote, en dos tandas.
- La verificación de identidad usa los archivos `runs/frontera/local_bench.jsonl` y `runs/frontera/kaggle_bench_out/`.
- Herramientas, en `runs/frontera/kaggle/` (ignorado por git): `empaquetar.py` (copia independiente del método de Astra), `probar_paquete.py`, `lanzar.py` y `esperar.sh`. Las credenciales nunca pasan por el código: se usa `tools/kaggle_kernel.py` con la cabecera de cada cuenta.

## Resultados

(pendiente)
