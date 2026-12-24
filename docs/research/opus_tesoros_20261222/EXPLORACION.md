# Tesoros: subastas, fin de mes y rebalanceo contra acciones

Estado: EXPLORACION (sólo DESC, 144 meses 2006-01 a 2026-07; nada está confirmado)

Unidad: rango medio 09:30-15:55 de 20 sesiones previas (ATR20). Costos base de `edgelab/costos.py`. 2.682 celdas o variantes miradas.
Reproducir: `cache.py ZN ZB ES NQ YM RTY`, luego `mapa.py`, `mapa2.py`, `eom.py`, `reb.py`, `contraste.py`, `contraste2.py`, `solape.py`.

## 1. Ciclo de subastas, intradía (mapa 980 celdas + reacción 13:00) — se descarta
Días −2 a +2 por plazo (2-7, 10, 20-30 años, TIPS) y por liquidación del cupón, siete tramos horarios, ZN, ZB, ES, NQ. Costo de ZN/ZB: 0,12-0,13 ATR.
Alivio 13:05-15:55 el día de subasta: bruto +0,017 (ZN) y +0,004 (ZB). Con concesión previa fuerte, +0,084 en ZN. Seguir la reacción de las 13:00: cerca de cero. Nada paga el costo.

## 2. Fin de mes en bonos — el efecto está en la mañana del anteúltimo hábil (T-2), pero no alcanza
| Regla ZN+ZB, largo | Días/mes | Bruto | Costo | Neto | Sharpe | 2022+ | p |
|---|---:|---:|---:|---:|---:|---:|---:|
| T-2 18:30-15:55 (original sin filtro) | 0,74 | +0,225 | 0,124 | +0,101 | 0,37 | 1,33 | 0,101 |
| T-2 08:20-13:00 | 0,84 | +0,200 | 0,125 | +0,075 | 0,41 | 1,66 | 0,076 |
| T-2 08:20-13:00 sin subasta de cupón | 0,53 | +0,278 | 0,127 | +0,151 | 0,61 | 1,16 | 0,020 |
Contra un día al azar del mismo mes p 0,0004: el efecto bruto existe. Con costo adverso da −0,005. T-1, T-3 y T-4 no ganan, y el filtro «sin subasta» no ayuda en los otros días.
Con noche (36 variantes, de T-8..T-3 a T-3..T-1): la mejor Sharpe 0,48. No mejora por alargar.

## 3. Rebalanceo de fin de mes entre acciones y bonos — única pista
Comprar índices en las últimas 7 sesiones del mes si en lo que va del mes ES viene muy por debajo de ZN (z < −1).
| ES+NQ+YM+RTY, 18:30-15:55 | Días/mes | Bruto | Costo | Neto | Sharpe | 2022+ | Sin 3 mejores meses | p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Candidato | 0,67 | +0,265 | 0,027 | +0,238 | 1,03 | 1,74 | 0,90 | 0,0005 |
| Con costo doble | 0,67 | +0,265 | 0,054 | +0,211 | 0,94 | 1,69 | 0,79 | 0,0008 |
| Últimas 12 sesiones | 1,19 | +0,207 | 0,029 | +0,177 | 1,01 | 1,45 | 0,87 | 0,0004 |
| Resto del mes (control) | 1,31 | +0,099 | 0,035 | +0,064 | 0,26 | 1,11 | 0,03 | 0,178 |
A favor: vecinos de umbral (0,6-1,5), de días (3-12) y de horario positivos salvo la noche sola (+0,007); YM y RTY no se usaron para elegir y dan positivo; placebo de calendario corrido p 0,0005; sin caída fuerte la víspera sigue (+0,285); correlación mensual con IBS10 0,12 y con caída fuerte 0,18; medir sólo la caída de acciones da la mitad (ES+NQ 0,56).
En contra:
- Se eligió mirando: q 0,072 en su tanda de 120, 0,124 en las 206 reglas netas previas y 1,0 si se suman las celdas del mapa.
- Son unos 30 meses con operación; pierde fuerte en 2018-10 y 2018-12; peor sesión −2,09 ATR.
- La misma regla con la ventana corrida 3 a 11 sesiones antes gana +0,05 a +0,13: cerca de la mitad puede ser reversión común.
- Un stop de 1,5 ATR baja el Sharpe a 0,80; en ES+NQ, stops más cortos a 0,53-0,57.
- 0,67 días por mes: no llega a las 4 operaciones; sólo sirve como complemento.
- F-FLUJOS-INST-20Y ya dio NO_REPETIR a un 60/40 de fin de mes con ETF (sin este umbral ni la versión sólo compradora de índices). Es pariente de REBALANCEO_60_40.
- En DESC el acumulado del mes arranca en la primera sesión disponible: en meses de borde está truncado. En vivo sería el mes entero.
El lado de bonos (comprar ZN/ZB rezagados) no paga: mejor Sharpe 0,40. Vender el ganador pierde en bonos y casi siempre en índices.

## Qué queda
La regla de la sección 3 para que se decida si vale congelarla. T-2 por la mañana queda como dato de horario para la pata que ya está en forward.
No medido: ZF (sin M1 local), TLT (sólo diario, no usado), tamaño de emisión, sorpresa contra el when-issued.
