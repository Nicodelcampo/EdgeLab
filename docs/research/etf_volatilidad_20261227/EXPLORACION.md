# ETF de volatilidad dentro del día: lo que pierden no lo pierden de 09:31 a 15:55

Estado: EXPLORACION, sólo días DESC (2009 a 2026, 2.445 días). No abre REP ni HOLDOUT.
Frecuencia: la principal opera casi todos los días (unas 20 por mes); no se propone operarla.
Lectura en dos preguntas: (1) ¿gana neto? No: vender VXX en la rueda con la curva hacia arriba deja +3,5 pb con t 0,5. (2) ¿De dónde sale? De la suba del S&P: con el mismo riesgo, el S&P da lo mismo o más (exceso −1,3 pb, t −0,3).

Protocolo escrito antes: `IDEAS.md`. **110 celdas** (`CELDAS.csv`). Pb por día, con costo.

| Regla | Días | Neto | Exceso sobre el S&P | t |
|---|---|---|---|---|
| **Principal: vender VXX 09:31→15:55, VIX debajo del VIX3M** | 2.151 | +3,5 | −1,3 | −0,3 |
| La misma, todos los días | 2.326 | −0,4 | −5,4 | −1,2 |
| Vender UVXY, VIX debajo del VIX3M | 1.847 | +2,5 | −0,3 | 0,0 |
| Comprar SVXY, VIX debajo del VIX3M | 1.840 | +1,0 | −1,0 | −0,3 |
| Seguir el día en VXX desde las 15:00 | 2.311 | −5,4 | −6,6 | −3,8 |
| Desacuerdo entre VXX y el S&P a las 12:00, operando VXX | 2.323 | +5,0 | +0,2 | 0,1 |

- **La mejor de las 110 da t 1,26**; el azar da 3,05 una de cada 20 veces (p 0,91). No hay nada ni cerca.
- La famosa caída del VXX no se cobra dentro de la rueda. Por descarte tiene que ocurrir de noche, donde una cuenta intradía no puede estar y donde están los saltos peores. No se midió.
- El costo no era el problema: 5 a 14 pb contra movimientos de varios cientos. No hay efecto bruto.
- El peor día de vender VXX es −27 % y el de UVXY −44 %.

## Controles y límites
- La fila «todos los días» de VXX se rehízo con otro código desde el archivo bajado y coincide: 2.326 días y −5,41 pb. Esa revisión encontró dos fallas mías, ya corregidas: la primera tabla salió antes de terminar la descarga y la beta quedaba mal junto a los meses de 2019 en que VXX no tiene datos. No cambiaron la conclusión.
- La beta usa los 60 días DESC previos, que no siempre son seguidos. SVXY pasó de −1 a −0,5 veces en febrero de 2018; la beta lo sigue con demora.
- Faltan mayo y julio de 2026, que la fuente no tiene, y de febrero a abril de 2019 en VXX. Costo estimado y sin préstamo; con préstamo sería peor.

## Qué sigue
No seguir con ETF de volatilidad intradía, ni solos ni como aviso para el índice.
