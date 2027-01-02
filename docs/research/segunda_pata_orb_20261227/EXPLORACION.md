# Segunda pata para la cuenta de ORB_NQ: entre las reglas que ya tenemos no hay una que alcance

Estado: EXPLORACION. No abrió REP ni HOLDOUT: días DESC desde 2020 y medias ya publicadas de los otros tramos.
Frecuencia: ORB_NQ opera 10 días por mes; las candidatas, de 0,4 a 10 operaciones por mes.
Lectura en dos preguntas: (1) ¿gana neto? ORB con las tres patas chicas que pasan deja +717 USD por año contra +625 sola, y pierde 37 % contra 39 %. (2) ¿De dónde sale? Casi todo sigue saliendo de ORB. La única que suma mucho, RUPTURA_PREVIA, es la misma apuesta con más tamaño.

Protocolo escrito antes: `IDEAS.md`. Lucid Flex 50K, 500 USD, 12 meses, 4.000 caminos. **19 candidatas × 4 niveles × 3 niveles de ORB: 234 filas** (`CUENTA.csv`, `PATAS.csv`). Después, 9 armados en 5 escenarios (`JUNTAS.csv`), decididos mirando la primera tabla.

## Las que importan, con ORB a 0,092 R por día
| Cuenta | Ops por mes | Neto a 12 meses | Pierde | Si la pata rinde la mitad | Si no rinde nada |
|---|---|---|---|---|---|
| **ORB sola** | | **+625** | **39 %** | | |
| + TERCER_VIERNES, 1 MNQ | 1,1 | +728 | 36 % | +657, 38 % | +599, 41 % |
| + BCE_SIGUE, 1 6E | 0,4 | +695 | 37 % | +662, 38 % | +627, 39 % |
| + TESTIMONIO, 1 MES | 0,4 | +660 | 37 % | +626, 38 % | +602, 39 % |
| + RUPTURA_PREVIA, 1 MNQ | 10,3 | +1.952 | 31 % | **+986, 49 %** | +248, 70 % |
| + DEVUELVE, 1 MES | 3,5 | +906 | 45 % | +828, 47 % | +738, 49 % |
| + ORO_MADRUGADA, 1 MGC | 5,0 | +504 | 49 % | +437, 51 % | +360, 54 % |
| ORB con 2 micros | | +1.042 | 55 % | | |

Cada pata entra con lo que conservó fuera de DESC según lo publicado. BCE_SIGUE nunca se leyó: lleva la mediana de las leídas (54 %).

- **Pasan el criterio completo sólo tres, y son chicas:** el tercer viernes, el BCE y el testimonio de la Fed. Juntas suman unos 90 USD por año a mitad de nivel y no cambian la chance de perder (37 contra 39 %). Si no rinden, restan unos 45.
- **RUPTURA_PREVIA no pasa.** Opera 390 de sus 429 días junto con ORB, van para el mismo lado del resultado el 68 % de esas veces (relación 0,54) y en los días malos de ORB pierde otros 123 USD. Con lo que rindió en 2025-2026, que es la mitad, la cuenta gana más de media pero pierde 49 % de las veces. Es casi lo mismo que poner dos micros de ORB.
- **Si los años recientes fuera de DESC son la verdad, ningún armado funciona:** ORB da cerca de cero y agregarle RUPTURA_PREVIA sube la chance de perder a 79 %.
- Las reglas de noche en índices no se parecen a ORB, pero sus días malos llegan a −2.000 USD de peor momento con un solo MES, y la cuenta muere con 2.000.

## Qué tendría que tener una segunda pata (`META.csv`)
Una pata inventada, sin relación con ORB y con su misma frecuencia (10 días por mes):

| Tamaño contra ORB | Rinde por mes | Neto a 12 meses | Pierde |
|---|---|---|---|
| Mitad (riesgo de unos 240 USD) | 104 USD | +810 | 34 % |
| Mitad | 191 USD | +1.081 | 27 % |
| Igual (unos 480 USD) | 382 USD | +1.431 | 31 % |

**La vara para seguir buscando:** unos 10 días por mes, otro mercado u otra hora, unos 240 USD de riesgo por día y 100 USD netos por mes o más después de descontar lo que se pierde fuera de DESC. Ninguna de las 19 llega: la mejor sin relación con ORB, el tercer viernes, deja unos 44 por mes con 1.200 de riesgo.

## Controles y límites
- El tercer viernes se rehízo desde las velas crudas: 45 operaciones de 45, media 103 contra 100 USD; la diferencia máxima es de 11.
- Un simulador escrito aparte, sólo para la etapa de prueba, ordena igual: aprueban 88 % ORB, 91 % con el tercer viernes y 96 % con RUPTURA_PREVIA a la mitad. No simula los cobros ni las cuentas quemadas después.
- Otra semilla cambia el neto en menos de 40 USD en los casos de la tabla y la chance de perder en un punto.
- Ordenar por lo conservado es elegir con datos ya leídos: sirve para armar la cuenta, no confirma nada.
- El peor momento de las patas se suma aunque no coincida en hora. Es conservador.
- El deslizamiento de RUPTURA_PREVIA en la apertura no está medido; se le cobraron 4 ticks de más en `JUNTAS.csv` y ninguno en `CUENTA.csv`.
- Error corregido en el camino: `META.csv` pasaba R a dólares de otra manera y ORB sola daba +1.011; ahora da +625 en las tres tablas.

## Qué sigue
Si se compra una cuenta, ORB sola con 1 micro, y el tercer viernes como agregado chico. No sumar RUPTURA_PREVIA. Buscar reglas nuevas contra la vara de arriba, descartando de entrada las que operan menos de 5 días por mes o piden 1.000 USD de riesgo.
