# Cadenas de tres causas para operar todos los días: ninguna alcanza (2026-12-27)

Estado: EXPLORACION (sólo DESC; nada confirmado). Requerimientos de información, investigación, vara y cadenas escritos antes de medir en `IDEAS.md`.

Frecuencia: de 1 a 21 días por mes según la regla; se midieron versiones de todos los días.
Lectura en dos preguntas: Pregunta 1, no ganan neto con seguridad: la mejor forma de operar todos los días queda en +1,7 USD por día (t 0,1). Pregunta 2, de tres causas juntas sale algo que el azar no da, pero es más chico que el costo.

**Cuánto se miró:** 10 cadenas con sus versiones de dos causas y un día más de atraso; todas las casillas de 15 factores solos, de a dos y de a tres (unas 3.450) sobre tres resultados (día entero, última hora y rupturas) y dos períodos; 16 procesos que aprenden sólo del pasado; 1 prueba congelada en años anteriores; ruptura con salto alto en 5 mercados. Todo con costo de hoy.

## Datos nuevos (públicos, en `SERIES.csv.gz`, hasta septiembre de 2026)
Rebalanceo obligado de ETF apalancados, plata que el público pone o saca de esos fondos y de los comunes, protección comprada, futuro del VIX contra VIX, y ventas en corto por fondo y por gigante. Nada de esto se había usado así. `datos.py` y `largo.py` los arman; la venta en corto se alargó hasta 2009 con el archivo Nasdaq de FINRA (parecido con el consolidado: 0,95 en 80 días).

## Resultados
1. **Las diez cadenas escritas antes:** ninguna pasa. La mejor en NQ es +57 USD por día (t 1,7); contra fechas corridas, ninguna baja de p 0,18. El tercer eslabón casi nunca mejora a sus versiones de dos (`CADENAS.csv`).
2. **La búsqueda señaló una cadena nueva:** miedo caro ayer y gigantes con mucha venta en corto, comprar hoy. Desde 2019: +334 USD por día en cuatro índices, t 1,9. **Congelada y leída en 2010-2019, que no participó: −138 USD, t −2,2 (183 días).** Nico pidió leer REP y HOLDOUT desde 2019 por si es algo nuevo: +126 USD por día (t 0,8, 65 días), no concluye (`../miedo_gigantes_rep_holdout_20261227/RESULTADO.md`).
3. **Todos los días, aprendiendo sólo de los años anteriores (2018 en adelante, cuatro micros):**

| Forma | Días/mes | Bruto | Neto | t |
|---|---:|---:|---:|---:|
| Comprar siempre, 09:31 a 15:55 | 21 | +29,7 | +13,4 | 0,4 |
| Puntaje de todos los factores, día | 21 | +12,9 | −3,4 | −0,1 |
| Puntaje de todos los factores, última hora | 21 | +18,0 | +1,7 | 0,1 |
| Puntaje, última hora, sólo los días fuertes | 13,5 | +24,1 | +14,8 | 1,0 |
| 20 mejores tríos, última hora | 9 | −5,9 | −18,0 | −0,7 |

   En la última hora los tríos se repiten entre mitades de años más que por azar (p 0,02), pero al elegir sólo con el pasado no queda nada después del costo.
4. **Lo único sólido es viejo conocido:** en rupturas de las 09:30, comprar cuando el mercado abrió muy arriba (salto en el tercio alto de 250 días). NQ +0,20 rangos-riesgo netos desde 2018 (236 operaciones, t 3,8), umbrales vecinos iguales (0,5 a 0,8), y en 2006-2009, que no se buscó, +0,10 (t 1,1). Pero **tres de cada cuatro de esos días ya los opera ORB_NQ**, y los que no opera dan +0,09 (t 0,8).
5. **¿Doblar ORB_NQ esos días?** La cuenta pasa de 637 a 858 USD por año y pierde el 40 % de los años simulados en vez del 42 %. Doblar la misma cantidad de operaciones al azar llega a eso el 15 % de las veces. No alcanza para cambiar la regla, y REP y HOLDOUT de ORB ya están gastados.

## Qué se aprendió
- Agregar una tercera causa sube el resultado adentro de la muestra y no afuera: con unos 1.150 días desde 2018, cada trío queda con 40 a 100 días.
- Operar todos los días choca con la vara: hace falta un Sharpe que ninguna regla del repo tuvo.

## Verificación
Salto y lado de la ruptura de NQ rehechos desde las velas crudas: 99,9 % de las sesiones y 100 % de 2.718 operaciones iguales. La cadena de miedo da lo mismo con dos programas (+311 contra +334; cambia porque uno no lleva RTY). El futuro del VIX armado de dos fuentes coincide (correlación 1,00).

**Límites.** Los t de las casillas juntan cuatro índices que se mueven parecido, así que están inflados; por eso se juzga contra fechas corridas. Las cuentas simuladas son para comparar, no un pronóstico.

**Qué sigue:** no buscar más tríos de datos diarios sobre los índices. Falta información de adentro del día: VIX minuto a minuto (PC local) y desbalances de subasta (pagos).
