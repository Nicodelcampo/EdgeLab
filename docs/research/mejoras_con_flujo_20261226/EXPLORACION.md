# ¿El flujo de órdenes y los ticks mejoran las estrategias que ya tenemos?

Estado: EXPLORACION, sólo DESC. Nada nominado. Peso cero.
Frecuencia: no cambia; ninguna modificación queda para operar.
Lectura en dos preguntas: ¿gana neto? Ninguna mejora le gana a la regla original a igual riesgo en los dos períodos. ¿De dónde sale lo que parecía ayudar? De que el precio ya venía a favor: los ticks no agregan nada medible sobre eso.

Reglas: T, R, Z, V, A20, S, ORB_NQ y RUPTURA_PREVIA, en NQ con costo de micro. Período de ticks: agosto 2025 en adelante, 111 a 116 sesiones DESC, 664 operaciones (229 de ruptura).

## Qué se miró
| Prueba | Cuánto | Resultado |
|---|---|---|
| Demora, espera, corte, suma, reentrada y tamaño con flujo por minuto (`mejoras.py`) | 660 | Demorar, cortar antes y reentrar empeoran en ticks y en 2018–25. Cortar a los 5 min si va en contra: −0,021 y −0,011 ATR (t −2,6 y −3,6). Sumar a favor gana en bruto (+0,017 y +0,016), pero el precio solo hace lo mismo |
| Las mejores, a igual riesgo (`finalistas.py`) | 25 | Lo que mejora en un período empeora en el otro. T con tamaño por la última hora mejora en los dos, y casi todo es precio |
| 45 lecturas de ticks por mercado (`rasgos_tick.py`) en 9 decisiones y 3 grupos (`examen_tick.py`) | 2.430 (NQ y ES) | mejor t 2,6 en NQ y 3,1 en ES; el listón del mejor por azar es 3,7 y 4,0. Hay menos «aciertos» que en el placebo (1,5 % y 2,3 % contra 5 %) |
| Coeficientes aprendidos con los 8.106 minutos del mercado, siempre hacia adelante (`coeficientes.py`) | 24 modelos | correlación fuera de muestra entre −0,02 y +0,06, t máximo 1,4 |
| 30 lógicas compuestas minuto a minuto (`logicas_tick.py`) | 180 (NQ y ES) | una pasa el listón en NQ y no se repite con los ticks de ES |
| Esa pista, a igual cantidad (`extremo.py`) | 42 | se cae: t 1,2 a 1,4 en NQ |
| Tamaño según lo que hizo el precio antes de romper (`impulso_previo.py`) | 10 × 4 | Sharpe 2,08 → 2,03 a 2,13; p entre 0,08 y 0,48 |

Lecturas: absorción en el extremo, escalones apilados, impacto por contrato (lambda de Kyle) y su asimetría, precio no explicado por el flujo, toxicidad, divergencia, grandes contra chicas, barridas, puntas del libro, persistencia del signo, intensidad, spread, tamaño medio y distancia al precio más operado.

## La que más se acercó
Romper con mucha agresión pegada al extremo, o con órdenes grandes y puntas a favor, rinde más en las rupturas. No es «absorción mala»: filtrar esas entradas fue lo peor de toda la prueba. Pero la señal se prende más seguido justo en las rupturas, y al comparar la misma cantidad de operaciones la diferencia no se distingue del azar. Estimada con velas, en 2018–25 da t 1,6 a 60 minutos y −0,6 a 15.

Lo que sí se repite en los dos períodos es más simple: las rupturas que llegan con la última hora a favor ganan más por operación. Tercio alto contra el resto: +0,073 y +0,028 en 2018–25; +0,102 y +0,016 en ticks. Con umbral decidido antes (45 min) la mitad a favor gana +0,064 y la otra +0,020. Aun así las dos mitades ganan, por eso cambiar el tamaño no mejora a igual riesgo. Sirve si hay que elegir con pocos contratos: con la mitad de las operaciones queda casi todo el Sharpe (1,99 contra 2,08).

## Límites
- 229 rupturas sólo dejan ver una brecha de unos 0,12 ATR entre señal sí y no, casi el triple de lo que gana una ruptura promedio. Es «no se ve», no «no existe».
- Se probó siempre sobre operaciones que ya existen. No se buscó acá una regla nueva nacida de los ticks (ver `F-ABSORCION-TICKS-DISPARADORES`).
- La primera escala usa el percentil 80 de todo el período de ticks: no mira resultados, pero no es utilizable tal cual en vivo.

## Datos, contratos y saneamiento
Los ticks se leen sólo con `edgelab.sdk.ticks`:
- contrato y sesión salen del catálogo (`RESOLVER.json`), decidido con el volumen hasta la víspera;
- se sacan la sesión del roll y la siguiente; el sellado se mira en los metadatos, sin abrir otras filas;
- se verifica que las filas coincidan con el catálogo y se cuenta todo lo descartado.

Control contra las velas de NT8: los minutos coinciden al 100 % en NQ y ES, salvo feriados (faltan minutos del cierre temprano) y el 16-mar-2026, cuando NT8 ya usaba el contrato siguiente. Esa sesión se excluye. El flujo por minuto de los diez mercados usa ahora el mismo contrato del catálogo; antes se elegía por volumen del mismo día. Rehecho, ninguna conclusión cambió.

## Repetirlo
Bajar `data/NQ_ticks.parquet` y `data/ES_ticks.parquet` del conjunto privado `edgelab-liquid-ticks-20261014` a `data/ticks_crudos/`. Las listas de operaciones de los módulos quedan fuera del repo.
