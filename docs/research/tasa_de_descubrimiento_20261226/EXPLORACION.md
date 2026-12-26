# Cómo descubrir más: qué anticipa que una idea funcione (2026-12-26)

Estado: EXPLORACION, sólo DESC. Es un estudio del método, no de una estrategia.
Frecuencia: no aplica; no opera.
Lectura en dos preguntas: ¿gana neto? No aplica. ¿De dónde sale? De 446 reglas intradía medidas en unos años y vueltas a medir en otros.

## Respuesta
1. **Mirar primero si el bruto cubre el costo.** Es lo que mejor anticipa que una regla sobreviva. El t engaña: con muchas operaciones sale alto aunque no alcance para pagar.
2. **Probar una sola variante antes de abrir la grilla.** Si en años pares su bruto no supera al costo, se corta. Así se corre el 35 % de las variantes, se conserva el 78 % de las que sobreviven y la tasa de acierto pasa de 16 % a 35 %. Sin las reglas de miedo: de 8 % a 26 %, pero se conserva sólo el 53 %.
3. **`python -m edgelab explorar` ya lo hace solo.** `--todo` lo saltea. `TABLA.md` muestra la columna Bruto/costo.

## Números
«Sobrevive»: en los años que no se miraron gana neto con t mayor que 1.

| Bruto sobre costo en los años que se miran | Gana neto en los otros | Sobrevive | Sobrevive sin las de miedo |
|---|---:|---:|---:|
| negativo | 16 % | 2 % | 2 % |
| 0 a 1 | 25 % | 10 % | 10 % |
| 1 a 1,5 | 42 % | 11 % | 3 % |
| 1,5 a 3 | 49 % | 22 % | 20 % |
| más de 3 | 66 % | 34 % | 23 % |

- El orden se repite en los tres cortes de años. Con el t del bruto casi no hay escalera: de 2 a 3 sobrevive 19 %; más de 3, 16 %.
- **Con una razón detrás sobrevive 18 %; mecánicas, 2 %.** Parte de esa diferencia es porque las primeras se pensaron conociendo DESC.
- **Hasta 4 días por mes sobrevive 17 a 27 %; más de 4, 0 a 2 %.** La frecuencia conviene armarla sumando reglas raras distintas, no buscando una que opere todos los días.
- Por clase: índices 16 %; las demás, 0 a 3 %.

## Qué tipo de idea dio resultado el 25 y el 26 de diciembre
58 ideas; la clasificación es mía (`IDEAS_POR_TIPO.csv`) y se hizo sabiendo el resultado.

| Tipo de idea | Ideas | Pistas vivas |
|---|---:|---:|
| Alguien obligado a operar, o un hecho raro | 13 | **4** |
| Mejorar algo que ya teníamos (filtros, salidas, tamaño) | 19 | 2 |
| Búsqueda ancha de patrones o ideas publicadas | 18 | 1 |
| Llevar una regla a otro mercado | 8 | 0 |

Las 4: yen después del fix de Tokio, metales tras la reapertura, oro de madrugada tras un día quieto y reversión de día en índices. Llevar a otro mercado sirve para desconfiar, no para descubrir.

## Mis errores que más tiempo costaron
| Error | Cómo se evita |
|---|---|
| Leer un resultado en stops como si fuera en rangos | recalcularlo con precio de entrada y salida |
| Aprender en neto: con rango amplio el costo pesa menos y todo parece mejorar | relaciones, siempre en bruto; la plata, en neto |
| Mezclar fechas en un examen y ver 0,45 donde había 0,06 | separar siempre por años |
| Pulir una regla antes de saber si la base alcanza | el tanteo |
| Seguir cambiando el modelo con los mismos datos | tras dos versiones sin mejora, buscar otro dato |
| Cargar el mismo mercado una vez por ficha (más de 5 minutos contra 90 segundos) | una carga por mercado |

## Orden para buscar intradía de acá en más
1. **Quién está obligado a operar a esa hora y por qué.** Sin respuesta, la idea va última.
2. **Una variante, años pares, bruto contra costo.** Menos de 1: una línea y a la siguiente. Entre 1 y 1,5 es zona dudosa: no gastar la grilla sin una razón fuerte.
3. **Que no gane los mismos días que lo que ya hay.** Las reversiones de índices son una sola apuesta.
4. Recién ahí variantes, y al final salidas y filtros.
5. Sostener horas, no minutos: las ventanas de hasta 3 horas sobrevivieron menos de 3 %; las de 7 o más, más de 25 % (casi todo miedo).

**Los flujos obligados más conocidos ya están medidos y casi ninguno paga:** cierre de Londres y liquidaciones (`F-FLUJOS-HORA-FIJA-NO`), subastas del Tesoro (`F-SUBASTAS-TESORO-INTRADIA-NO`), vencimientos (`F-FLUJOS-INST-20Y`), fin de mes (`F-FLUJOS-HORA-FIJA-RESTO-NO`). Los que quedaron vivos son raros y duran horas. Lo que falta para abrir ideas nuevas es información nueva: posiciones de operadores (COT), flujo de órdenes y opciones a lo largo del día.

## En contra
- Muchas reglas son variantes de pocas señales, y rebalanceo y caída fuerte ponen gran parte de las que sobreviven.
- El piso de 1 se eligió con los mismos datos. Es un número redondo y los vecinos (0,5 a 2) también mejoran, pero no se probó en un lote nuevo.
- «Sobrevive» es una vara baja: sirve para ordenar, no para confirmar.
- El tanteo pierde un 22 % de las buenas; por eso existe `--todo`.

Rehacer: `juntar.py` y después `tasa.py`. Tabla completa en `TASAS.csv`.
