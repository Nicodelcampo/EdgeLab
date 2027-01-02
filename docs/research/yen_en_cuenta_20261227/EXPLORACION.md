# El yen en la cuenta de ORB_NQ, y si su HOLDOUT puede decidir algo

> **Superado el mismo día:** HOLDOUT se leyó una vez y casi no gana (+0,030 R, p 0,30; `docs/research/yen_pago_holdout_20261227/RESULTADO.md`). Las cuentas de abajo quedan como registro: el yen no se suma a la cuenta.

Estado: EXPLORACION. No abrió HOLDOUT: de ese tramo sólo se contaron fechas.
Frecuencia: 1,6 operaciones por mes.
Lectura en dos preguntas: (1) ¿gana neto? DESC +0,184 R (224 ops), REP +0,131 R (66 ops, p 0,12). (2) ¿De dónde sale? Del pago de los importadores japoneses (día 25 y último hábil).

## ¿Puede decidir el HOLDOUT? (`POTENCIA.csv`)

Hay 116 fechas de pago en HOLDOUT, 40 desde 2020. Chance de pasar con p ≤ 0,05:

| Ventaja verdadera | Pasa | Sale positivo |
|---|---|---|
| La de DESC (+0,184 R) | 92 % | 100 % |
| La de REP (+0,131 R) | 67 % | 98 % |
| La mitad de DESC (+0,092 R) | 39 % | 93 % |
| Ninguna | 3 % | 48 % |

Decide bien si la ventaja es como la de DESC. Si es la mitad, lo más probable es que no concluya. Un neto negativo sí sería informativo: con media ventaja pasa 7 veces de cada 100.

## ¿Cuánto suma? (`CUENTA.csv`)

Lucid Flex 50K, bolsillo de 500 USD, 12 meses, un micro de ORB_NQ con el costo medido en ticks. Yen desde 2020: 42 USD por operación y contrato 6J, stop de unos 300 USD, peor momento −849 USD. Promedio en USD (veces que se pierde):

| Nivel de ORB_NQ | Sin yen | 1 contrato | 3 contratos | 3 contratos, media ventaja | 3 contratos, sin ventaja |
|---|---|---|---|---|---|
| 0,137 R | +1.165 (28 %) | +1.394 (21 %) | +1.903 (16 %) | +1.449 (23 %) | +1.051 (32 %) |
| 0,092 R | +554 (44 %) | +728 (36 %) | +1.174 (30 %) | +811 (37 %) | +497 (48 %) |
| 0,021 R | −45 (73 %) | +60 (65 %) | +361 (54 %) | +149 (63 %) | −21 (71 %) |
| sin ORB_NQ | | −98 (100 %) | +26 (86 %) | −101 (93 %) | −177 (97 %) |

- Un contrato suma entre 100 y 230 USD por año. Sirve más por bajar las veces que se pierde.
- Tres contratos suman entre 400 y 740 USD y, si la ventaja no existe, restan hasta 115. Es el tamaño que tendría sentido.
- Solo no sostiene una cuenta: opera muy poco para juntar el objetivo.
- Las dos series se sortean por separado, así que esto supone que no se mueven juntas. El peor momento del día se suma, que es conservador. El precio del micro del yen no está medido.

## Verificación

La fila sin yen repite, con otro sorteo, lo publicado en `../orb_ejecucion_cuenta_20261227/` (+1.191 y +623 allá; +1.165 y +554 acá).
