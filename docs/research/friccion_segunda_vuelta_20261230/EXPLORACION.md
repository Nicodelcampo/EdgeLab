# Segunda vuelta contra la fricción: tiempo, reglas repetidas y errores

Estado: EXPLORACIÓN CERRADA (2026-12-30). No se midió ninguna estrategia nueva ni se abrió REP u HOLDOUT.
Frecuencia: no aplica (herramientas).
Lectura en dos preguntas: Pregunta 1 (¿gana neto?): no aplica. Pregunta 2 (¿de dónde sale?): de los registros de la sesión y de las operaciones DESC de 436 fichas intradía ya medidas.

## Dónde se iba el tiempo
Unas 44 horas de comandos en la sesión: 12 midiendo, 14 en cierres e índices y 5,6 en esperas.

| Paso | Antes | Ahora |
|---|---|---|
| `cierre.py` completo, con las mismas pruebas | 210 s | 77 s |
| grafo de integridad | 57 s | 2 s |
| búsqueda de funciones copiadas | 60 s | 0,2 s |
| `donde` | 57 s | 1 s |

Los tiempos nuevos valen cuando lo analizado no cambió: cada archivo se vuelve a leer sólo si cambia él, el código que lo analiza o Python (`edgelab/research/por_contenido.py`). Se comprobó que el resultado es idéntico al anterior en 347 carpetas y 60 grupos de copias. `cierre.py --rapido` ahora corre además las ocho guardas que más frenaban al cierre completo (20 s).

## La misma apuesta con otro nombre
`edgelab.sdk.ya_leidas` compara lo ganado por día en DESC contra 69 reglas que ya gastaron REP u HOLDOUT. De 423 fichas con 30 días o más:
- 70 % se parece a una ya leída (correlación de 0,35 o más); 52 % es la misma apuesta (0,60 o más). Al azar el máximo fue 0,16.
- Se concentran en comprar índices después de una caída, la ruptura del Nasdaq y las primas. La muestra incluye las fichas de las que salieron esas reglas, así que parte del 52 % es esperable.
- REBALANCEO_60_40, que había pasado por nueva, da 0,61 y queda marcada.
- Lo que menos se parece a lo leído: tramos de varios días, flujos de oro, COT y prima de opciones.

`explorar` lo escribe solo en la tabla y `leer` en su último renglón. Límite: 35 carpetas leídas no guardaron una ficha (acciones, cripto, otros países, y las que sólo cambian el tamaño) y no se pueden comparar.

## Buscar con otras palabras
Con 18 frases escritas antes de armar la lista de equivalencias (`nuevas.json`), encuentra algún antecedente en 15 (antes 14) y sale primero en 8 (antes 6). En 24 frases vistas de antemano (`duras.json`), 20 contra 19. La prueba de 297 ideas no empeoró (95 %). Mejora chica: si una búsqueda no trae algo que existía, se agrega la palabra a `config/sinonimos.json`.

## Errores encontrados y corregidos
1. `leer` promediaba dos operaciones del mismo mercado y día en vez de sumarlas (K80). Ningún número publicado cambia.
2. `m1_intradia.orb` leía un minuto futuro en la media de 2 minutos (K81). Corregido sigue perdiendo.
3. `motor_intradia.cargar_5m` traía REP sin pedirlo (K81). Ahora sólo DESC.
4. `inicio` decía siempre «no se pudo consultar GitHub»: usaba una vía que la nube rechaza.
5. `| head` cortaba los comandos con un error de Python.
6. `leer` no aceptaba las estrategias auditadas (`leer ORB_NQ`), y `piezas` escupía 16 KB (ahora 1).

## Lo que queda sin tocar
- `edgelab/metasimu/datos_v2.py` lee DAX, WTI y Nikkei con el reloj viejo: cambiarlo obliga a rehacer la caché de MetaSimu y el seguimiento que la usa.
- `tools/nyo_ruptura_20261203.py` sin ajustar empalmes: estudio cerrado, el efecto medido es de 0,005 R.
- Cuatro pistas nombradas por una nota de cierre siguen sin decidirse (`python -m edgelab pistas`).
