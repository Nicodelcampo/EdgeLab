# 121 ideas y un encendedor de estrategias

Estado: EXPLORACION (sólo DESC A5, 2008–2026; no confirma nada). Pedido de Nico, 2026-12-22: proponer y probar más de 50 ideas, meta 100; después, encender y apagar muchas estrategias según su desempeño.

## Qué se miró
121 ideas, 346 variantes escritas antes de medir, sobre 29 mercados en velas de 1 minuto, planas en el día y con costo real. Familias: entre mercados 25, fixings y flujos con hora 24, datos macro 22, órdenes con límite 14, opciones 13, recorrido 13, volumen 6, posiciones 4. Placebo: la misma señal corrida entre 7 y 400 sesiones, 24 veces. Después, unas 85 variantes vecinas de las mejores. Todas las filas en `IDEAS.csv`; se consultan con `python -m edgelab matriz --ideas "<palabras>"`.

## Resultado
- Mejor variante de cada idea: 22 terminan en positivo después del costo (1 queda en pie, 21 dentro del ruido o débiles), 11 tienen bruto que no paga el costo y 88 no muestran nada.
- Hay más información que por azar: 33 variantes superan al placebo por más de 2 desvíos, contra unas 8 esperables. Casi nunca paga el costo: bruto típico de 0 a 0,03 ATR contra 0,02 a 0,04 de costo.
- Elegir las 10 mejores ideas en unos años da Sharpe −0,3 a −0,6 en los otros. La criba sirve para descartar, no para armar cartera.

### La que queda en pie: fin de mes en divisas (idea 38)
Si las acciones de EE.UU. subieron en el mes, los fondos extranjeros venden dólares en el fixing de Londres del último día hábil; si bajaron, al revés.
- Entrar 18:05 y salir 11:00 de Nueva York: bruto +0,206 ATR, neto +0,172, t 4,07 (380 operaciones, 71 días, 8 series que en parte se repiten). Positivo en los 4 períodos y en las 8 series.
- Crece con el tamaño del movimiento de las acciones y no aparece en los días −2, −3, −5 ni −10.
- Después de las 11:00 se devuelve: ir en contra hasta 15:55 da neto +0,078 (t 1,9). Las dos patas juntas: t 4,5, y 66 % de los días en positivo.
- Casi todo viene de los meses en que las acciones subieron (t 5,2); con caídas, t 0,5.
- Cuidado: la hora de entrada se eligió después de mirar. La variante escrita primero (08:00) da t 1,1. Desde 2021 es más débil (+0,103; t 1,5). Permutar los meses da p 0,001, pero en todo el lote se miraron más de 400 variantes.
- Reabre `F-FIX-FIN-DE-MES-FX`, que pedía más monedas con spread medido. Es un día por mes: complemento, no motor de una cuenta. Correlación con T −0,03.

### Pistas débiles
- El crédito (HYG) contradice a las acciones con fuerza: neto +0,094 ATR, t 2,8, unos 3,5 días por mes; en 2023–2026 baja a +0,056. Umbral elegido después de mirar.
- Volumen extremo ayer (más del doble): ir contra el movimiento, neto +0,070, t 1,95; concentrado desde 2020.
- Inventario de gas de los jueves: t 2,1 en total, cero desde 2023.

## Encender y apagar estrategias según su desempeño
Panel: 896 mil operaciones reales (346 variantes × mercado) con resultado, costo, duración, peor momento en contra, rachas propias, de su familia y de su mercado, y VIX. Se entrena hasta un año y se mide en los dos siguientes, desde 2012. El mismo proceso corre sobre paneles de placebo.

| Regla para encender | Bruto | Costo | Neto | Neto del placebo |
|---|---:|---:|---:|---:|
| Todas siempre | 0,000 | 0,035 | −0,035 | −0,035 |
| Las que superaban al placebo en el pasado | +0,002 | 0,035 | −0,033 | −0,034 |
| Mejor 10 % de las últimas 60 operaciones | −0,002 | 0,026 | −0,028 | −0,026 |
| Mejor 10 % de las últimas 250 | +0,003 | 0,025 | −0,022 | −0,024 |
| Boosting con todo, mejor 10 % | +0,011 | 0,022 | −0,010 | −0,017 |
| **Lineal (ridge) con todo, mejor 10 %** | **+0,012** | 0,015 | −0,003 | −0,012 |
| Lineal, sólo cuando espera ganar | +0,022 | 0,014 | +0,007 (t 1,5) | +0,008 y −0,016 |

- **La racha propia no predice.** Encender lo que viene ganando rinde como hacerlo con señales al azar. En las 1.446 estrategias del repo con datos, seguir las rachas sirve para apagar las que siempre pierden; las mejores quedan alrededor de cero.
- **El contexto conjunto sí aporta algo**, muy chico: correlación 0,03 a 0,05 entre lo previsto y lo ocurrido. Lo que más usa el boosting es la racha de la familia y lado, el costo y el cambio del VIX; la duración y el peor momento en contra no figuran entre las 10 primeras.
- **Compensar órdenes opuestas** en una sola posición baja el costo 67 % si operan todas (que incluyen variantes espejo), pero sólo 5 a 8 % entre las elegidas por el modelo, porque apuntan para el mismo lado.
- La versión lineal que espera ganar deja neto positivo, pero uno de los dos placebos también: no es una ventaja probada.

## Qué sigue
1. Repetir el encendedor lineal sobre reglas con bruto propio (T, R, Z, rupturas de energía, fin de mes, crédito) en vez de sobre 346 variantes casi sin ventaja.
2. Seguir la idea 38 en papel cada fin de mes. No gastar REP todavía: quedarían pocos eventos.
3. Buscar más flujos obligados con hora fija, que es donde apareció lo único firme.

## Límites
- Los placebos del encendedor son 3 (2 con compensación de órdenes y con el modelo lineal): alcanza para ver diferencias grandes, no chicas.
- El límite exige que el precio atraviese la orden, pero no modela la cola.
- Las series de Dukascopy arrancan en 2016; 6E y 6B, en 2008.

Código: `motor.py` (simulador de minutos), `ideas.py` (las 121), `corre.py` y `resumen.py`, `fondo.py`, `fondo2.py` y `pata2.py` (vecinos y controles), `panel.py`, `meta.py`, `ridge.py`, `meta2.py`, `neteo.py` y `rachas_repo.py` (encendedor), `grilla.py` (datos).
