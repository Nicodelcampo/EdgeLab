# Fed y calendario macro: extender la prima de anuncio (2026-12-22)

Estado: EXPLORACION (sólo DESC, filtrado por día; REP y HOLDOUT sin leer; nada confirmado).
Variantes: 102 contadas (62 + 25 + 15) más las patas de referencia, que ya estaban medidas. Futuros CME M1, 2006–2026, costo canónico, empalmes excluidos, entrada nocturna 18:30.

## Qué se encontró
- **La prima no se extiende a otros eventos.** El Libro Beige, también a las 14:00 y con fecha fija, usa la misma regla que las minutas (09:30–13:55) y pierde: bruto −0,055 R, neto −0,101 R, 0/4 índices. Es una réplica fallida y baja la confianza en la pata de minutas.
- **Pista nueva: la noche siguiente a la decisión de la Fed, metales y divisas siguen la reacción del día.** 18:30–08:20, a favor del movimiento 13:55–15:55, stop 1 ATR: bruto +0,229 R, neto +0,173 R (adverso +0,148), 6/6 mercados, Sharpe 0,76, sin los 3 mejores meses 0,58, 2022+ 1,13, correlación con IBS10 −0,05. Seguir la reacción de un día sin Fed rinde −0,040 R (p placebo 0,0002 con 4.000 corrimientos). Con micros: neto +0,157 R, Sharpe 0,69.
- **No llega sola a la frecuencia pedida:** 0,60 días por mes.
- **La misma regla en otros datos es floja:** minutas neto 0,000 R, CPI +0,053 R, empleo −0,114 R. FOMC + minutas + CPI: 2,0 días/mes, bruto +0,126, neto +0,068 R, Sharpe 0,74; con micros baja a 0,56 y con micros y costo adverso a 0,29.

## Canasta (1 R por día y pata, repartido entre sus mercados)
| Canasta | Días/mes | R/mes | Sharpe bruto | Sharpe neto | Costo adverso | Sin 3 mejores | 2022+ |
|---|---:|---:|---:|---:|---:|---:|---:|
| Fed índices (pre-FOMC + minutas + testimonio) | 1,49 | 0,103 | 1,05 | 0,75 | 0,64 | 0,58 | 1,05 |
| + noche tras FOMC y minutas | 2,68 | 0,193 | 1,65 | 1,08 | 0,85 | 0,95 | 1,64 |
| + IBS10 | 4,73 | 0,269 | 1,81 | 1,21 | 0,97 | 1,09 | 1,25 |

Estas canastas suman patas elegidas mirando DESC: el Sharpe está inflado. Sólo con IBS10 se pasan las 4 operaciones por mes.

## Ajuste por variantes
Sobre las 102: la noche tras la Fed tiene p mensual 0,005 y q 0,17 (no pasa 0,10); por placebo de calendario q 0,013. Vecinos medidos sobre FOMC + minutas (salida 03:00 a 09:25, entrada 20:00, stop 1,5 o sin stop, lectura hasta 14:45 o 16:25): todos netos positivos; hasta las 03:00 casi cero (+0,006 R). La época 2015–2021 es la débil (+0,082 R).

## Descartes
- Ciclo del FOMC por semanas (Cieslak y otros): semanas pares −0,005 R, impares −0,010 R.
- Reacción al dato, a favor y en contra, 09:36/10:16 a 15:55, en índices, divisas y metales: ningún caso gana neto con p < 0,10 (el más cercano, metales a favor de la Fed el mismo día: +0,115 R, p 0,104).
- Subastas del Tesoro vistas desde índices, antes y después de las 13:00: −0,038 a −0,099 R.
- Petróleo tras inventarios: a favor −0,004 R, en contra −0,037 R.
- Víspera roja o verde en la canasta Fed: +0,086 y +0,064 R, sin diferencia útil.

## Límites
- La regla nocturna salió de mirar muchas; FOMC es un solo evento cada seis semanas y los seis mercados comparten el dólar.
- El costo de M6E, M6B y M6J no está medido en el repo: se supuso 1,5 veces el del contrato completo. SI y HG completos son grandes para una cuenta de 50 mil.
- Con la Fed un miércoles, se entra el miércoles 18:30 y se sale el jueves 08:20, antes del dato de las 08:30.
- No hay calendario local del BCE, Banco de Japón ni discursos sueltos de la Fed.

## Qué sigue
Potencia en REP: 56 % (42 meses, t esperado 1,43; 29 % con la mitad del efecto). Si se gasta una lectura, congelar sólo la noche tras FOMC, con la potencia declarada antes. No sumar minutas ni CPI por el Sharpe conjunto.

Archivos: `ronda1.py`, `ronda2.py`, `ronda3.py`, `canasta.py`, `chequeos.py`, `senales_macro.py`; `RONDA*.json`, `CANASTA.json`, `CHEQUEOS.json`.
