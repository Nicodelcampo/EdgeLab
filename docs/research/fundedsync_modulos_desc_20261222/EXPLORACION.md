# Los 15 módulos FundedSync con la réplica corregida

Estado: EXPLORACION (sólo DESC, recalculado). Nada de esto está confirmado.

**Corrección (2026-12-22):** la primera versión de esta nota decía «sólo DESC» pero incluía 383 días de REP de 1.652: usó `mascara_a5_limpia`, que deja pasar
DESC y REP. Las cifras de abajo son sólo DESC (1.269 días). HOLDOUT no se leyó. **REP queda visto para estos 15 módulos: no sirve como confirmación limpia;
hace falta un período posterior.** Para explorar está ahora `holdout.mascara_a5_desc`, con prueba.

**Qué se miró:** 15 reglas de fábrica, sin tocar parámetros. NQ, 2018-01 a 2026-09, 1.269 días DESC, por contrato, fricción NQ de `edgelab/costos.py`
(1,55 puntos ida y vuelta). Control: misma hora, lado y duración en otros días DESC cercanos. Tamaños normalizados al máximo de cada módulo.

**Límite principal:** el vendedor eligió estas reglas mirando casi toda esta historia y no sabemos cuántas probó. El Sharpe está inflado,
sobre todo desde 2024. Corregir por las 15 no alcanza. T, Q y N además no están verificados contra el producto.

| Módulo | Ops/mes | Bruto (pb) | Neto (pb) | t neto | t contra azar | Sharpe | 2018–23 | 2024+ |
|---|---|---|---|---|---|---|---|---|
| R | 2,9 | 40,5 | 39,2 | 4,8 | 4,0 | 2,13 | 1,91 | 2,96 |
| T (sin verificar) | 18,5 | 8,7 | 7,5 | 3,8 | 3,3 | 1,69 | 1,53 | 2,35 |
| O | 7,8 | 9,4 | 7,8 | 3,3 | 0,2 | 1,48 | 1,71 | 0,69 |
| Z | 2,2 | 16,3 | 15,1 | 2,5 | 3,8 | 1,12 | 1,01 | 1,40 |
| V | 15,6 | 4,5 | 3,3 | 2,2 | 2,5 | 0,98 | 1,04 | 0,86 |
| N (sin verificar) | 9,7 | 5,4 | 4,1 | 2,0 | 0,8 | 0,90 | 0,95 | 0,80 |
| A20 | 19,3 | 2,9 | 1,6 | 0,8 | 0,6 | 0,35 | −0,20 | 1,74 |
| E | 18,5 | 1,7 | 0,5 | 0,6 | 2,5 | 0,29 | 0,72 | −1,50 |
| F | 9,8 | 2,3 | 0,9 | 0,5 | 0,3 | 0,20 | 0,22 | 0,15 |
| W | 98,2 | 1,4 | 0,2 | 0,4 | 3,2 | 0,18 | 0,14 | 0,27 |
| S | 36,0 | 1,7 | 0,4 | 0,4 | 1,6 | 0,16 | −0,69 | 1,63 |
| P | 10,4 | 1,8 | 0,3 | 0,3 | 0,0 | 0,11 | 0,04 | 0,53 |
| C | 5,2 | 1,9 | 0,6 | 0,2 | 0,5 | 0,10 | −0,03 | 0,60 |
| Q (sin verificar) | 22,6 | 0,8 | −0,5 | −1,1 | 1,0 | −0,50 | −1,41 | 2,87 |
| A1 | 72,5 | 0,6 | −0,7 | −2,3 | 2,0 | −1,02 | −1,65 | 0,41 |

## Lectura
- **R, T y Z** siguen siendo los fuertes: ganan con largos y cortos, con el costo duplicado y sin sus 10 mejores días. R es positivo los 9 años; T pierde 2019;
  Z pierde poco en 2019. Correlación R–T 0,28; Z con ambos −0,05 a −0,10.
- **V** gana solo, pero no suma: sobre R+T+Z le quedan 1,2 pb por día, t 1,1, y el Sharpe de la cesta no sube (2,74 → 2,68). Sólo compra.
- **O y N** no le ganan al azar: comprar NQ a esa hora y por ese tiempo rindió parecido. O además pasa la noche.
- **S, A20 y Q** ganan sólo desde 2024. Compatible con mercado nuevo o con reglas ajustadas a ese tramo; DESC no lo distingue.
- **W** tiene una señal frente al azar, pero más chica que el costo; A1 es más débil (t 2,0) y pierde neto.

Sigue: cartera prop de R, T y Z (hecha en exploración), y mirar S y A20 en adelante sin reoptimizar.
