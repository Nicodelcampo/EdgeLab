# Frontera de detectabilidad V2: banco experimental (Opus)

Estado: RESULTADO (2026-12-18). Diseño y lectura preregistrados (commits 5a49c6e72 y 72f661adf) antes de correr; la corrida completa de 1.000 mundos se agregó abajo sin cambiar lo de arriba.
Frecuencia: mundos sintéticos de 958 sesiones por réplica; N1 a N4 = 1, 2, 4 y 8 réplicas anidadas (unas 70, 150, 300 y 600 operaciones por regla).
Lectura en dos preguntas: Pregunta 1: en la banda realista de efecto (0,05–0,10 R), a igual tasa de falsos del 5 %, con 958 sesiones el oráculo detecta el 31 %, la familia conocida el 22 %, el control simple el 11 % y el motor el 10 %. Con 7.664 sesiones: 78 / 72 / 53 / 53 %. Se pierde sobre todo por información (69 puntos con 958 sesiones) y por buscar entre familias (11–19 puntos); la arquitectura del motor no pierde nada contra el control simple. Pregunta 2: a igual tasa de falsos el motor y el control simple empatan en todos los niveles; a α nominal el motor es conservador (0,5–2,5 % de falsos con α = 0,05).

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

## Resultados (corrida completa, 2026-12-18)

- **Corrida:** 1.000 mundos (400 nulos y 600 plantados, 200 por mecanismo) en 20 lotes de Kaggle, en las cuentas nicobuttaro y nicolasbutta.
- **Tiempo:** 66 s por mundo y proceso (18,2 horas de CPU), unos 40 minutos de reloj.
- **Integridad:** los 20 manifiestos tienen 50 mundos cada uno, sin repetidos.
- **Lectura:** `python -m edgelab.discovery.frontera_lectura runs/frontera/out_fv2 runs/frontera/lectura_fv2.json`, más `frontera_lectura.desglose` en `runs/frontera/desglose_fv2.json`.
- **Formato de las tablas:** potencia en %, con IC 95 % de Clopper-Pearson. Entre paréntesis después del nivel van las sesiones.

### Potencia a igual tasa de falsos (5 %)

| Nivel | A oráculo | B familia | D control simple | C motor |
|---|---|---|---|---|
| **Todos los plantados (600)** | | | | |
| 1 (958) | 40 (37–44) | 31 (28–35) | 18 (16–21) | 18 (16–21) |
| 2 (1916) | 51 (47–54) | 46 (43–49) | 26 (23–29) | 27 (24–30) |
| 4 (3832) | 69 (66–72) | 63 (60–66) | 45 (41–48) | 46 (42–49) |
| 8 (7664) | 78 (76–81) | 74 (71–77) | 60 (56–63) | 60 (56–63) |
| **Banda de efecto externo 0,05–0,10 R (259)** | | | | |
| 1 (958) | 31 (27–36) | 22 (18–27) | 11 (8–15) | 10 (7–14) |
| 2 (1916) | 40 (35–45) | 36 (31–41) | 15 (11–19) | 15 (12–20) |
| 4 (3832) | 64 (58–69) | 58 (52–63) | 36 (31–41) | 36 (31–41) |
| 8 (7664) | 78 (74–83) | 72 (67–77) | 53 (48–58) | 53 (48–58) |

- **Falsos en los nulos de reporte (impares).**
  - Con 958 sesiones: A 104 de 1.800 hipótesis, B 93 de 1.800, C y D 11 de 200.
  - Con 7.664 sesiones: A 64 de 1.800, B 78 de 1.800, C y D 7 de 200.
- **Umbral:** se calibró con los nulos pares, así que la tasa real de reporte queda entre 3,5 y 5,8 %.
- **Al 1 %:** el orden es el mismo. La banda realista con 958 sesiones da 10 / 9 / 3 / 3 %, y con 7.664 sesiones 63 / 56 / 42 / 40 %.

### Potencia a α nominal 0,05 (el motor como se usa hoy)

| Nivel | A | B | D | C |
|---|---|---|---|---|
| **Todos los plantados** | | | | |
| 1 | 31 (28–34) | 24 (21–27) | 8 (6–10) | 10 (8–12) |
| 8 | 72 (68–75) | 68 (65–71) | 51 (48–55) | 52 (49–56) |
| **Banda 0,05–0,10 R** | | | | |
| 1 | 22 (18–27) | 15 (12–20) | 3 (2–6) | 3 (2–6) |
| 8 | 68 (63–73) | 63 (58–68) | 40 (35–45) | 42 (37–47) |

- **Falsos de C a α 0,05:** 2, 10, 3 y 7 de 400 en los cuatro niveles; de D: 2, 6, 1 y 5 de 400.
- **A nominal también es conservador:** 93 de 3.600 hipótesis, un 2,6 %.
- **Causa:** el R neto incluye la fricción, así que en un mundo nulo la esperanza neta es negativa y el nulo de signos queda conservador.
- **Por eso la comparación justa es a igual tasa de falsos.**

### Descomposición

Puntos de potencia perdidos, a igual tasa de falsos del 5 %, en la banda de efecto externo 0,05–0,10 R.

| Nivel | Información (100 − A) | Multiplicidad en la familia (A − B) | Multiplicidad entre familias (B − D) | Arquitectura (D − C) | Queda (C) |
|---|---|---|---|---|---|
| 1 (958 ses.) | 69 | 9 | 11 | 1 | 10 |
| 2 (1916) | 60 | 4 | 21 | 0 | 15 |
| 4 (3832) | 36 | 6 | 22 | 0 | 36 |
| 8 (7664) | 22 | 6 | 19 | 0 | 53 |

**Respuesta a la pregunta de la delegación:**
- **Falta de información.** Es la pérdida principal con la muestra que hay. Con 958 sesiones, unas 130 operaciones de la hipótesis verdadera, ni el oráculo pasa del 31 %.
- **Multiplicidad.** Buscar dentro del mecanismo cuesta 4 a 9 puntos. Buscar entre familias cuesta 11 a 22 puntos, y es la segunda pérdida.
- **Arquitectura del motor.** No pierde: C y D empatan en todos los niveles y bandas, dentro de 2 puntos.
- **El costo real del motor es su calibración nominal.** Si se lo usa a α 0,05, queda conservador: en la banda realista con 958 sesiones da 3 % contra el 10 % que alcanza a igual tasa de falsos.

### Eficiencia relativa C / A

Sólo donde A tiene al menos 20 aciertos, a igual tasa de falsos del 5 %.

| Banda | 958 ses. | 1916 | 3832 | 7664 |
|---|---|---|---|---|
| todas | 0,45 | 0,53 | 0,66 | 0,76 |
| 0,05–0,10 R | 0,33 | 0,38 | 0,56 | 0,67 |
| 0,10–0,20 R | 0,50 | 0,63 | 0,81 | 0,94 |
| ≥ 0,20 R | 0,86 | 0,86 | 0,96 | 1,00 |

- La eficiencia sube con la muestra y con el tamaño del efecto.
- El motor se acerca al oráculo cuando la señal es clara. Donde más pierde contra el oráculo es en efectos pequeños con poca muestra: ahí la multiplicidad pesa más.

### Qué confirma el motor (C, 600 plantados)

| Nivel | Régimen | Exacta | Mecanismo bien, instrumento mal | Mecanismo equivocado | Abstención |
|---|---|---|---|---|---|
| 1 | igual falsos 5 % | 109 | 1 | 30 | 460 |
| 1 | nominal 0,05 | 57 | 0 | 7 | 536 |
| 8 | igual falsos 5 % | 359 | 0 | 7 | 234 |
| 8 | nominal 0,05 | 314 | 0 | 1 | 285 |

- **Con 958 sesiones, 1 de cada 5 confirmaciones apunta a otro mecanismo** a igual tasa de falsos (30 de 140). A α nominal es 7 de 64. Con 7.664 sesiones baja a 2 %.
- **El instrumento casi nunca falla** cuando el mecanismo es el correcto.
- **Dirección: no medida en V2.** En las 20 plantillas cada mecanismo tiene un solo sentido, así que acertar el mecanismo ya implica la dirección. El evaluador de fuentes V1 sí la separa.

### Por mecanismo y por intensidad

Plantados recuperados, a igual tasa de falsos del 5 %, con 958 / 7.664 sesiones.

| | n | A | B | D | C |
|---|---|---|---|---|---|
| asia | 200 | 103 / 191 | 76 / 191 | 46 / 157 | 47 / 157 |
| inventario | 200 | 57 / 135 | 42 / 120 | 19 / 89 | 18 / 90 |
| londres | 200 | 82 / 145 | 70 / 136 | 44 / 112 | 44 / 112 |
| intensidad baja (< 0,79 × centro) | 186 | 39 / 112 | 21 / 102 | 9 / 52 | 8 / 54 |
| intensidad media | 215 | 80 / 174 | 59 / 167 | 25 / 135 | 24 / 134 |
| intensidad alta (> 1,26 × centro) | 199 | 123 / 185 | 108 / 178 | 75 / 171 | 77 / 171 |

- **Inventario es el más difícil para todos.** Su presión se reparte en un día largo.
- **Con intensidad baja, el motor recupera la mitad que el oráculo** (54 contra 112 con 7.664 sesiones).

### Operaciones y sesiones

- Mediana de operaciones de la hipótesis verdadera, es decir, la serie del oráculo, que suma las plantillas del mecanismo en los instrumentos plantados: 130, 263, 531 y 1.067 en los cuatro niveles.
- El encabezado preveía unas 70 a 600 operaciones por regla. Esa cifra es por plantilla; la serie del oráculo junta varias.

## Enmienda tras la auditoría de Astra (2026-12-18)

Astra reprodujo la tabla completa desde los 1.000 archivos y verificó los 20 hashes. El resultado preregistrado no cambia. Lo que cambia es cómo se lee.

1. **C y D no son detectores independientes.** Eligieron la misma columna en las 4.000 comparaciones (1.000 mundos × 4 niveles; verificado). Ordenan con el mismo estadístico y sólo difieren en cómo calculan la significancia. Por eso este experimento compara dos procedimientos de confirmación sobre el mismo ranking. **No muestra que la arquitectura de descubrimiento sea óptima**, sólo que cambiar el nulo de confirmación no aporta. Queda retirada la recomendación 1 («no invertir en la arquitectura del detector»): detectores que ordenan distinto (combinar evidencia entre reglas emparentadas, por ejemplo) quedan sin evaluar.
2. **La tasa de falsos «igual al 5 %» es un objetivo.** Sobre los 200 nulos de reporte (impares), los falsos observados de C con el umbral calibrado fueron 11, 9, 6 y 7 (5,5 %, 4,5 %, 3,0 % y 3,5 % por nivel). La comparación sigue valiendo, porque C y D comparten umbral y elección, pero no prueba tasas exactamente iguales. Tampoco alcanza para bajar el umbral operativo: eso pide calibrar con nulos propios y cruzar con el placebo real (recomendación 2, que se mantiene como hipótesis).
3. **El efecto incremental no es la expectativa neta.** De los 259 mundos en la banda de efecto 0,05–0,10 R, 44 tienen neto externo ≤ 0 y sólo 77 tienen el neto dentro de esa misma banda. Abajo va una lectura descriptiva por neto externo, separada de la preregistrada.

### Lectura descriptiva por expectativa neta externa (no preregistrada)

Potencia a igual tasa de falsos del 5 % (umbral calibrado en nulos pares), por banda del **neto** externo medido en réplicas independientes. Entre paréntesis, el IC 95 %. Archivo: `runs/frontera/lectura_neto_fv2.json` (`frontera_lectura.tabla(filas, clave="neto", bandas=...)`).

| Neto externo (R) | Mundos | Sesiones | A | B | D | C |
|---|---|---|---|---|---|---|
| ≤ 0 | 83 | 958 | 19 (12–28) | 11 (6–18) | 2 (0–7) | 1 (0–6) |
| | | 7.664 | 59 (49–68) | 57 (47–66) | 33 (24–42) | 31 (23–41) |
| 0–0,05 | 141 | 958 | 30 (24–37) | 23 (18–30) | 12 (8–18) | 11 (7–17) |
| | | 7.664 | 74 (67–80) | 68 (61–75) | 51 (44–58) | 52 (45–59) |
| **0,05–0,10** | **144** | **958** | **41 (34–48)** | **30 (24–37)** | **17 (12–23)** | **19 (14–25)** |
| | | **7.664** | **84 (78–89)** | **78 (71–83)** | **61 (54–68)** | **61 (54–68)** |
| 0,10–0,20 | 176 | 958 | 51 (45–58) | 42 (36–49) | 24 (19–30) | 24 (19–30) |
| | | 7.664 | 85 (80–89) | 82 (77–87) | 73 (67–78) | 73 (67–79) |
| ≥ 0,20 | 56 | 958 | 61 (49–72) | 52 (40–63) | 39 (28–51) | 39 (28–51) |
| | | 7.664 | 84 (74–91) | 84 (74–91) | 77 (66–86) | 77 (66–86) |

- Con 958 sesiones, el motor detecta 19 % (14–25) de las fuentes cuyo neto cae en 0,05–0,10 R. Por efecto incremental eran 10 %. La diferencia viene de que las fuentes con neto en esa banda tienen efecto incremental mayor (pagan la fricción).
- El 31 % que el motor «detecta» con neto ≤ 0 y 7.664 sesiones es un recordatorio: detectar la regla no es detectar una regla que gana. Confirmar exige leer el neto, como ya hace la cadena real.
- **No medido:** la potencia para un neto exacto de 0,074 R. La banda 0,05–0,10 lo contiene, pero la potencia depende de cómo se reparte el neto dentro de ella.

## Discrepancias

1. **Dos versiones de `recuperacion_dr.py` en la misma corrida.**
   - Los lotes 0–9 se empaquetaron con la versión anterior y los lotes 10–19 con la que acepta intensidad por sesión (commit 43f0410be, hecho mientras el lanzador seguía empaquetando).
   - Con intensidad escalar el cálculo es el mismo. Se verificó recalculando en local el mundo 100 de inventario (lote 10) con la versión anterior: 0 diferencias mayores a 1e-12.
2. **El p del detector D difiere de la corrida local en el último bit** (1e-16, erfc de libm). No cambia ninguna decisión.
3. **n efectivo: no medido.** El plan decía estimarlo con la autocorrelación de la serie por sesión del oráculo, pero `frontera.mundo` no guarda esa serie: sólo sesiones y operaciones. Medirlo requiere volver a correr.
4. **Desglose agregado después.** `frontera_lectura.desglose` se agregó después de ver la tabla principal. Cubre ítems ya preregistrados (recuperación por tipo, por mecanismo y por intensidad, operaciones y tiempo) con los mismos umbrales; no cambia ninguno.

## Limitaciones

- **Las réplicas no son tiempo nuevo.** Repiten el calendario y vuelven a sortear días del mismo pasado real. Los niveles miden más información sintética, no más historia de mercado.
- **El banco cubre 3 de los mecanismos de las 20 plantillas.** La pérdida entre familias depende de cuántas familias compitan.
- **La potencia agregada depende de cómo se repartió la intensidad.** La banda de efecto externo da la lectura económica, con el efecto medido en réplicas independientes.
- **Umbrales de C y D a igual tasa de falsos:** salen de 200 nulos de calibración, así que el del 1 % es impreciso (2 nulos).
- **Sin efecto de ejecución.** Son las fricciones canónicas fijas, no fills.

## Recomendaciones para Astra

1. ~~No invertir en la arquitectura del detector.~~ **Retirada (ver enmienda):** C y D eligen la misma columna en todos los mundos, así que sólo se compararon dos maneras de confirmar el mismo ranking. Cambiar el nulo de confirmación no aporta; cambiar cómo se ordena y combina la evidencia queda sin evaluar.
2. **Calibrar el umbral de confirmación con nulos sintéticos con fricción, en lugar del α nominal.**
   - En la banda realista con 958 sesiones, el motor pasa del 3 % al 10 % de potencia sin aumentar los falsos por encima del 5 %.
   - Antes de usarlo en real, cruzarlo con el placebo V1: las tasas reales de falsos fueron 1,9–6,5 %.
3. **Atacar la multiplicidad entre familias**, que es la mayor pérdida controlable: 11 a 22 puntos. Opciones que deberían recuperar parte de la distancia entre D y B:
   - pruebas jerárquicas por familia, con α ponderado por prior (el de las réplicas del embudo);
   - menos familias por campaña.
4. **Información.** Con unas 130 operaciones ni el oráculo detecta efectos de 0,05–0,10 R más de 1 de cada 3 veces. El motor con más sesiones rinde más que cualquier mejora de método: pasar de 958 a 7.664 sesiones lleva al motor del 10 % al 53 %.
5. **Con poca muestra, toda confirmación necesita una réplica fuera de muestra**: 1 de cada 5 confirmaciones apunta al mecanismo equivocado.

## Reproducción

- **Código:**
  - `edgelab/discovery/frontera.py` (commit 5a49c6e72 y el siguiente, reglas congeladas);
  - `edgelab/discovery/frontera_lectura.py` (72f661adf y el desglose);
  - `tools/frontera/` (empaquetar, lanzar, recolectar, esperar);
  - `tools/frontera/reglas.json`, idéntico a `runs/calib2/reglas.json` de Astra.
- **Salidas,** en `runs/` (ignorado por git):
  - `runs/frontera/out_fv2/edgelab-fv2-000…019.jsonl` y sus `.manifiesto.json`;
  - `runs/frontera/kaggle/fv2_lanzamientos.jsonl`;
  - `runs/frontera/lectura_fv2.json` y `runs/frontera/desglose_fv2.json`.
- **Dependencias de Astra sin commitear** (instantánea): `runs/frontera/INSTANTANEA_ASTRA.sha256`.
