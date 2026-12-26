# El filtro de índice débil, pasado por todas las estrategias de índices

> **Leído después en REP y HOLDOUT: en contra.** En ORB_NQ y RUPTURA_PREVIA los días que el filtro saca rindieron más (0,247 R) que los que deja (0,191 R). Lo de abajo vale sólo como descripción de DESC; el filtro no se usa. Ver [`rupturas_indice_debil_rep_holdout_20261226/RESULTADO.md`](../rupturas_indice_debil_rep_holdout_20261226/RESULTADO.md).

**Conclusión:** sirve, y donde más sirve es en las ganadoras. ORB_NQ y RUPTURA_PREVIA juntas ganan lo mismo por mes con un tercio menos de caída y de días operados. También hace que 112 variantes que no pagaban costos pasen a pagarlos (por azar, 34), pero casi todas son otra forma de la misma apuesta: no aparece ninguna estrategia nueva e independiente.

Sólo DESC. REP y HOLDOUT no se tocaron. Se mide con `python -m edgelab filtro-indice --destino <carpeta>`.

## Qué se midió

1.425 estrategias distintas de ES, NQ, YM y RTY: las operaciones guardadas, las fichas medidas y las armadas, sin repetidas. El filtro no opera si la víspera cerró en el tercio más alto de su año contra la media de 20 sesiones. Se probaron dos cortes (sacar el tercio alto; dejar sólo el bajo) y dos fuentes (precio y gamma de SPY): cuatro filtros.

El tipo «sigue el movimiento» se decide en una paridad de años y el resultado se mide en la otra. Todo se compara con el mismo filtro corrido en el tiempo. No entraron COT, IV_NASDAQ, VOL_SURFACE y COMBINADA donde su dato falta en esta máquina.

## Todas las que siguen el movimiento, en neto

| | Precio: saca el tercio alto | Precio: sólo el tercio bajo | Gamma: saca el tercio alto | Gamma: sólo el tercio bajo |
|---|---|---|---|---|
| Estrategias / familias | 509 / 50 | 703 / 61 | 507 / 48 | 690 / 60 |
| No pagaban costos | 284 | 322 | 274 | 321 |
| Pasan a pagarlos (azar) | 112 (34) | 180 (57) | 85 (37) | 168 (58) |
| Pagan costos, antes → después | 44 → 63 % | 54 → 76 % | 46 → 61 % | 54 → 75 % |
| Neto por familia, antes → después (R) | −0,007 → 0,024 | 0,001 → 0,048 | −0,010 → 0,026 | 0,004 → 0,046 |
| p de la mejora por familias | 0,005 | 0,010 | 0,005 | 0,070 |
| Familias que pasan corregidas | 11 de 50 | 9 de 61 | 5 de 48 | 0 de 60 |

La cantidad de estrategias cambia porque se exigen 30 días de cada lado del corte. Queda elegido el precio sacando el tercio alto: conserva dos tercios de los días y es el que más familias mejora con la corrección.

## Las rescatadas no son apuestas nuevas

Unas 94 de las 112 salen de rupturas y de sistemas de tendencia ya conocidos. Mirando cada familia entera y no su mejor variante:

| Familia | Neto por día, sin → con filtro | t con filtro | Correlación con ORB_NQ / RUPTURA_PREVIA |
|---|---|---|---|
| Lote de RUPTURA_PREVIA (54) | −0,114 → −0,002 | −0,1 | 0,70 / 0,84 |
| SOM y Franklin (60) | −0,104 → −0,047 | −1,8 | 0,60 / 0,65 |
| Régimen de T (68) | 0,022 → 0,071 | 2,6 | 0,50 / 0,49 |
| Adaptar al presente (2) | 0,011 → 0,061 | 2,5 | 0,49 / 0,44 |
| Ruptura de 24 horas (28) | −0,106 → −0,100 | −5,9 | 0,29 / 0,27 |

La familia T es la única que pasa de casi nada a algo. Correlaciona 0,50 con ORB y su lógica queda sólo en local: no va a cuentas.

## Las ganadoras

Un R por mercado y operación; caída en R; precio sacando el tercio alto.

| | Días por mes | R por mes | Peor caída | R por mes sobre caída | p contra filtros corridos |
|---|---|---|---|---|---|
| ORB_NQ | 8,7 → 5,8 | 1,44 → 1,26 | 6,5 → 5,0 | 0,222 → 0,252 | 0,030 |
| RUPTURA_PREVIA | 8,1 → 5,7 | 2,66 → 2,80 | 15,6 → 13,0 | 0,170 → 0,216 | 0,055 |
| **Las dos juntas, desde 2020** | 16,9 → 11,9 | 3,95 → 4,04 | 18,9 → 12,1 | 0,208 → 0,334 | 0,006 |

Con gamma, las dos juntas dan 0,189 → 0,307 (p 0,006): mismo efecto por otro camino.

Las otras diez armadas no mejoran: siguen poco el movimiento (PÁNICO, DEVUELVE, SKEW25, PCR30, PRIMA_QQQ, IBS_SESION, C2VZ y otras). Quedan como están, y es lo que se había anticipado.

**¿Depende del número elegido?** Se probó el par con medias de 10, 15, 20, 30 y 50 días y cortes de 0,50 a 0,80 (25 combinaciones). Sin filtro el cociente es 0,208. Con medias de 10 a 30 días mejoran las 20 (0,219 a 0,422), aunque con 30 y corte de 0,60 o más el p ya no baja de 0,05. Con 50 días mejora 1 de 5. No se cambia a la mejor combinación.

**Lo que no cierra:** para este par, dejar sólo el tercio bajo empeora (0,132): la ganancia está en los días del medio y los débiles juntos. El filtro sirve para evitar el índice fuerte, no para buscar el débil.

## Decisión

*Retirada tras la lectura: las dos versiones `_DEBIL` ya no están en `config/estrategias.json`.*

- Se agregan `ORB_NQ_DEBIL` y `RUPTURA_PREVIA_DEBIL` a `config/estrategias.json`, auditadas y sanas. Reemplazan a las originales, no se suman. Las originales quedan para comparar.
- Cumplen con el criterio escrito antes ORB_NQ y el par; RUPTURA_PREVIA sola queda en el borde (0,055).
- No se rescata ninguna familia para operar.

## Límites

- RUPTURA_PREVIA arranca en 2020 y esa fecha se eligió mirando; el p de 0,006 es el piso posible con 172 corridas.
- El filtro salió de un estudio sobre los mismos años de DESC. La única prueba en años ajenos fue en 2006–2011, en `gamma_filtro_20261226`.
- REP y HOLDOUT de las dos reglas ya se leyeron sin filtro. Leerlos con filtro sería una segunda lectura: lo decide Nico.

## Correcciones de paso

- La memoria de sinapsis separaba reglas por `salida`, que es el motivo de cierre: elegía con el resultado en la mano (19 filas). Ya no.
- Con riesgo menor a un tick la R no significa nada (una familia daba 57 R de promedio): esas operaciones no entran en neto.
