# Primas: las cinco familias por dentro y cuatro candidatas a sexta; ninguna entra (2026-12-30)

Estado: EXPLORACION, sólo DESC; REP y HOLDOUT no se leyeron. Motivos y vara escritos y subidos antes de medir en [IDEAS.md](IDEAS.md).
Frecuencia: posiciones casi siempre abiertas; es swing con capital propio, no sirve para prop intradía.
Lectura en dos preguntas: Pregunta 1, ninguna candidata gana lo suficiente por encima de la canasta. Pregunta 2, dos son bolsa disfrazada o azar, una pierde y la otra se apagó.

**Cuánto se miró:** 7 pruebas declaradas (3 arreglos y 4 candidatas), una versión de cada una, y la revisión. Se corrió dos veces: la primera encontró el error de abajo; los veredictos no cambiaron.

## Las cinco familias (138 meses)
| Familia | Bruto anual | Costo | Sharpe | Por tercios | Parte del riesgo | Canasta sin ella |
|---|---:|---:|---:|---|---:|---:|
| Calendario | 1,5 % | 0,2 % | 1,37 | 1,60 · 0,58 · 1,91 | 1 % | 0,75 |
| Metales y energía | 5,7 % | 0,1 % | 0,64 | 0,58 · 0,90 · 0,49 | 17 % | 0,64 |
| Crédito | 2,7 % | 0,3 % | 0,23 | 0,30 · 0,35 · 0,03 | 29 % | 0,91 |
| Momentum global | 7,9 % | 0,1 % | 0,58 | 0,97 · 0,94 · −0,06 | 41 % | 0,70 |
| Bonos y metales | 2,8 % | 0,2 % | 0,64 | 1,00 · 0,71 · 0,11 | 12 % | 0,77 |
| **Canasta** | | | **0,80** | 0,93 · 1,26 · **0,24** | | |

- **No son cinco apuestas parejas.** Momentum global y crédito ponen el 70 % del riesgo. Calendario, la mejor, pone el 1 %.
- **El costo no es el problema:** entre 0,1 y 0,3 % por año.
- **El último tercio es flojo** (0,24; desde 2022, 0,47): momentum global y crédito quedaron en cero.
- **No se saca crédito ni se agranda calendario por esta tabla.** En HOLDOUT, ya leído, calendario dio −0,44 y crédito 0,29: el orden de las familias no se mantiene. Repartir el riesgo parejo ya se había medido el 22/12 (1,10) y gana justamente por pesar calendario.

## Arreglos de construcción
| Arreglo | Canasta | Diferencia | p |
|---|---:|---:|---:|
| Fin de trimestre contado una sola vez | 0,82 | +0,02 | 0,003 |
| Oro contado una sola vez | 0,80 | 0,00 | 0,47 |
| Rebalanceo escalonado | 0,86 | +0,06 | 0,25 |
| Los tres juntos | 0,89 | +0,09 | 0,17 |

Ninguno empeora y sacan duplicación o suerte, así que cumplen lo escrito para adoptarse, pero juntos no se distinguen del azar, y el único firme suma 0,02. **El día de arranque pesa:** momentum global da entre 0,44 y 0,76 según en qué rueda empiece el ciclo de 21. Si se opera, conviene repartirlo en tandas. La regla registrada no se tocó.

## Candidatas
| Candidata | Sharpe | t propio | Canasta | Tercios que mejora | p contra su control | Veredicto |
|---|---:|---:|---|---|---:|---|
| CARRY_DIVISAS | −0,03 | −1,2 | 0,80 → 0,75 | 1 de 3 | 0,43 | NO SUMA |
| SEGURO_DE_BOLSA | 0,35 | −1,0 | 0,81 → 0,82 | 2 de 3 | 0,91 | NO SUMA |
| RETROCESO_EN_TENDENCIA | 0,60 | 0,9 | 0,80 → 0,87 | 1 de 3 | 0,04 | NO SUMA |
| COBERTURA_DE_PRODUCTORES | −0,30 | −1,5 | 0,76 → 0,57 | 0 de 3 | 0,70 | NO SUMA |

`t propio`: lo que gana sin lo que explican la canasta y la bolsa.
- **Divisas:** la diferencia de tasa que se cobra la pierde el cambio (sin ella, Sharpe −0,35), y se mueve con la bolsa (0,56).
- **Vender seguro:** es tener bolsa con 68 % de tamaño, y rinde 2,3 % por año **menos** que eso.
- **Retroceso:** el motivo se ve en fondos que no eligieron la regla y le gana a los retrocesos corridos en el tiempo, pero apenas supera a estar siempre en tendencia (0,60 contra 0,52) y todo viene del primer tercio: 1,56 · 0,38 · −0,09. Es una prima que se apagó.
- **Productores:** pierde. Son cinco mercados y 101 meses, porque el cobre arranca en 2012: la prueba es chica, pero va para el lado contrario.

## Error encontrado y corregido (K77)
La familia de bonos y metales tiene seis fondos. El 7 de diciembre un arreglo propio unió dos lectores de datos que parecían iguales y la dejó en cinco, sin DBC (materias primas); el código salteaba el faltante sin avisar.
- **A qué llegó:** la lectura de HOLDOUT del 9 de diciembre (1,02) y la premuestra (0,73) usaron la familia con cinco fondos. El seguimiento en vivo usa los seis. El motor v5 (NO_CONFIRMA) también corrió sin DBC ni IEI.
- **Cuánto mueve, en DESC:** la canasta da 0,80 en vez de 0,81 y los meses se parecen en 0,999. No cambia ninguna conclusión de acá. La cifra de HOLDOUT con seis fondos se recalculó después, con permiso de Nico: 1,013 en vez de 1,017 ([RESULTADO](../primas_holdout_corregida_20261230/RESULTADO.md)).
- **Guarda:** cada familia pide su lista y corta si le falta un activo, con prueba que reproduce el error. `medir.py` además no sigue si alguna familia no coincide con la publicada.

**Qué sigue:** no hacer variantes de estas cuatro. La canasta queda como está; no hay sexta familia por ahora.
