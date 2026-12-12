# Tasa base por fuente, versión 2 (2026-12-11)

Corrige `docs/research/tasa_base_fuentes_20261211/RESULTADO.md`. No es un test de mercado: no cuenta en el registro global.

## El 63 % de «observación de Nico» es un error de clasificación

`tools/tasa_base_fuentes.py` asigna la fuente con expresiones regulares sobre el texto libre.
La regla de `observacion_nico` (`\bnico\b|visor|chart`) toma cualquier fila que nombre a Nico,
por ejemplo «K27 autorizado por Nico» o «pedido de Nico». Las 8 filas que dieron 5/8 son aperturas
de holdout y pedidos (cripto PIT v3, cripto OFI, NoCME conjunto, macro RP, sus duplicados -B y el
catálogo v5). Ninguna es una observación de gráfico de Nico. No hay base para un «motor de
observaciones de Nico» ni para darle más presupuesto a esa fuente.

## Tasa por origen estructurado (campo `origen` de FACTORES.jsonl, 374 filas)

Acierto = EN_SEGUIMIENTO / (EN_SEGUIMIENTO + PISTA_VIVA + NO_REPETIR).

| origen | n | acierto |
|---|---|---|
| sesion | 173 | 0,28 |
| humano | 75 | 0,16 |
| agente | 24 | 0,17 |
| nico (pedidos y autorizaciones) | 7 | 0,57 (0,40 sumando las 3 filas con origen «pedido de Nico…») |

`nico` son 7 a 10 filas de pedidos, no de ideas: tamaño chico y sesgo de selección.

## Tasa por tipo de hipótesis (lo que sí separa)

Clasificación por palabras en factor/efecto/donde (aproximada, auditable en el script de abajo):

| tipo | n | acierto | NO_REPETIR |
|---|---|---|---|
| económico (calendario, macro, roll, flujos, subastas, vencimientos) | 53 | 0,40 | 0,17 |
| mixto | 30 | 0,40 | 0,23 |
| otro | 102 | 0,21 | 0,41 |
| regla técnica (RSI, medias, rupturas, patrones, niveles, volumen) | 98 | 0,15 | 0,56 |

Lectura: una hipótesis con mecanismo económico tiene casi tres veces la tasa de seguir viva que una
regla técnica, y un tercio de la tasa de terminar en «no repetir». Es la señal más fuerte para repartir
presupuesto, más que quién propuso la idea.

Otras tasas que entran al asignador (de otras tareas, citadas):
- transferencia del mismo mecanismo a la misma clase de activo: 5/12 (PR 205)
- transferencia a otra clase: 0/6 (PR 205)
- plantillas de terceros (búsqueda ciega, agente, terceros): 0,24–0,25 (RESULTADO v1, esas categorías no dependen de la regex de Nico)

## Qué cambiaría esta conclusión

Si una corrida nueva de ideas técnicas con canasta de la misma clase supera 0,30 de acierto en 20 o
más hipótesis, la diferencia por tipo deja de justificar el reparto actual.

Reproducir: `python3 tools/tasa_base_v2.py`.
