# Los 15 módulos FundedSync con la réplica corregida

Estado: EXPLORACION (sólo DESC; REP y HOLDOUT sin leer). Nada de esto está confirmado.

**Qué se miró:** 15 reglas de fábrica, sin tocar parámetros. NQ, 2018-01 a 2026-09, 1.652 días DESC, por contrato, fricción NQ de `edgelab/costos.py`
(1,55 puntos ida y vuelta). Control: misma hora, lado y duración en otros días DESC cercanos. Tamaños normalizados al máximo de cada módulo.

**Límite principal:** el vendedor eligió estas reglas mirando casi toda esta historia y no sabemos cuántas probó. El Sharpe está inflado,
sobre todo desde 2024. Corregir por las 15 no alcanza. T, Q y N además no están verificados contra el producto.

| Módulo | Ops/mes | Bruto (pb) | Neto (pb) | t neto | t contra azar | Sharpe | 2018–23 | 2024+ |
|---|---|---|---|---|---|---|---|---|
| R | 2,9 | 34,4 | 33,1 | 4,8 | 3,7 | 1,87 | 1,58 | 2,83 |
| T (sin verificar) | 18,5 | 8,1 | 6,8 | 4,0 | 4,1 | 1,56 | 1,30 | 2,53 |
| Z | 2,2 | 16,5 | 15,2 | 2,8 | 4,1 | 1,10 | 0,92 | 1,67 |
| V | 15,9 | 4,4 | 3,2 | 2,5 | 3,0 | 0,98 | 1,01 | 0,95 |
| N (sin verificar) | 9,7 | 4,9 | 3,6 | 2,0 | 1,4 | 0,79 | 0,84 | 0,64 |
| O | 7,7 | 6,0 | 4,4 | 2,0 | −0,3 | 0,79 | 0,86 | 0,61 |
| F | 9,8 | 3,0 | 1,6 | 0,9 | 0,0 | 0,36 | 0,36 | 0,40 |
| S | 36,1 | 2,1 | 0,9 | 0,8 | 2,5 | 0,32 | −0,43 | 1,66 |
| A20 | 19,7 | 2,4 | 1,1 | 0,6 | 1,6 | 0,25 | −0,24 | 1,49 |
| P | 10,4 | 2,0 | 0,5 | 0,4 | 1,2 | 0,17 | 0,10 | 0,59 |
| C | 5,1 | 2,0 | 0,8 | 0,3 | 0,7 | 0,12 | 0,05 | 0,39 |
| W | 98,2 | 1,4 | 0,1 | 0,3 | 3,9 | 0,10 | 0,06 | 0,18 |
| E | 18,3 | 1,3 | 0,1 | 0,1 | 1,1 | 0,04 | 0,30 | −1,01 |
| Q (sin verificar) | 22,6 | 0,7 | −0,5 | −1,3 | 1,7 | −0,52 | −1,20 | 1,48 |
| A1 | 73,7 | 0,7 | −0,6 | −2,2 | 2,9 | −0,85 | −1,52 | 0,65 |

## Lectura
- **R, T y Z** siguen siendo los fuertes: ganan con largos y cortos, con el costo duplicado y sin sus 10 mejores días. R es positivo los 9 años; T pierde 2019; Z casi empata 2018 y 2019. Correlación R–T 0,24; Z con ambos −0,05 a −0,08.
- **V** gana solo, pero no suma: sobre R+T+Z le quedan 1,3 pb por día, t 1,3, y el Sharpe de la cesta no sube (2,53 → 2,50). Sólo compra.
- **O y N** no le ganan al azar: comprar NQ a esa hora y por ese tiempo rindió parecido. O además pasa la noche.
- **S y A20** ganan sólo desde 2024. Compatible con mercado nuevo o con reglas ajustadas a ese tramo; DESC no lo distingue.
- **W y A1** tienen una señal real frente al azar, pero más chica que el costo. Sirven como contexto, no como operación.

Sigue: rehacer la cartera prop de R, T y Z con las series corregidas, y mirar S y A20 en adelante sin reoptimizar.
