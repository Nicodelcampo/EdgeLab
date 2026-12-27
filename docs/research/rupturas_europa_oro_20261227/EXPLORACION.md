# Rupturas en otros mercados y horarios: el filtro dejó cinco y ninguna tiene ventaja (2026-12-27)

Estado: EXPLORACION (sólo DESC; nada confirmado). Ideas y filtro escritos antes de medir en `IDEAS.md`; `PUERTA.csv` sale de `puerta.py`; medido con `python -m edgelab explorar rupturas_europa_oro_20261227 --todo`.

Frecuencia: 9 a 11 días por mes por mercado.
Lectura en dos preguntas: Pregunta 1, no ganan: pierden antes y después de costos. Pregunta 2, no hay de dónde: el contexto que ordena las rupturas de las 09:30 no ordena las de Europa.

**Variantes miradas:** 5 reglas, 14 casillas de regla y mercado. Sin grilla.

## El filtro
De 16 mercados y 33 combinaciones de mercado y ventana, quedan afuera sin correr yen, bonos, gas, Nikkei, EMD, euro, libra, plata, petróleo y cobre: piden entre 0,04 y 0,36 rangos por operación, y la mejor ruptura del repo (ORB_NQ) da 0,053. Pasaron los índices en la apertura de Europa y el oro en la de Londres.

## Resultado (desde 2018, USD de hoy por día operado, un contrato chico)
| Regla | Mercado | Bruto | Neto | t |
|---|---|---:|---:|---:|
| Ruptura de las 03:00 con contexto, hasta 09:25 | NQ | −5,8 | −11,1 | −1,4 |
| | ES | −5,1 | −12,8 | −3,1 |
| | YM / RTY | +1,3 / +0,7 | −3,8 / −3,2 | −1,2 / −1,3 |
| La misma, hasta las 15:55 | NQ | −5,6 | −10,9 | −1,1 |
| Salida del rango de Asia (18:00 a 03:00) | NQ | −4,4 | −8,3 | −0,8 |
| Oro en la apertura de Londres | GC | 0,0 | −9,2 | −1,8 |
| Oro, salida del rango de Asia | GC | +3,3 | −3,6 | −0,5 |

La puerta pedía unos 19 USD de bruto en NQ y 20 en oro. Con contexto da lo mismo que sin contexto (p de placebo de 0,12 a 0,84). Las 14 casillas pierden neto.

## Qué se aprendió
La ventaja de ORB_NQ no viene de «romper un rango con contexto»: viene de que ocurra a las 09:30, cuando entra el volumen de las acciones. El mismo mecanismo en otra apertura del mismo Nasdaq, con el mismo costo, da cero.

## Verificación
599 operaciones de NQ rehechas aparte desde las velas crudas: iguales una por una. ORB_NQ sigue dando lo mismo. La señal pasa la prueba de no mirar el futuro.

**Límite.** Spread nocturno sin medir: el real sería peor, no mejor.

**Qué sigue:** no buscar más rupturas de rango en otros mercados u horarios. Quedan ideas con datos no usados como razón, no como filtro.
