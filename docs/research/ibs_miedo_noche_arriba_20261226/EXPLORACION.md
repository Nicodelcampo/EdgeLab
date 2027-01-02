# IBS_CON_MIEDO y NOCHE_ARRIBA a fondo

Estado: EXPLORACION, sólo DESC. REP y HOLDOUT de las dos ya se gastaron en la canasta de 15 y no se volvieron a mirar. Unas 800 variantes, contando las grillas para elegir a ciegas. Nada confirmado.

Neto en R por día de señal, promedio de los índices que operan ese día (ES, NQ, YM, RTY); 1 R es el rango medio de 20 sesiones. t agrupado por semana. Costos de `edgelab/costos.py`, con el spread medido a cada hora
en la segunda ronda. El simulador da lo mismo que el motor en las 10 combinaciones de regla e índice (diferencia 0).

## Qué queda

| Regla | Ops por mes | Neto por día | t | Pares / impares | Desde 2020 | 1993–2005 (ETF) |
|---|---:|---:|---:|---:|---:|---:|
| NOCHE_ARRIBA | 2,3 | +0,204 | 3,0 | +0,174 / +0,236 | +0,196 | **+0,292, t 3,5** |
| **NOCHE_ARRIBA_CON_MIEDO** (VIX en su media de 10 o arriba) | 1,5 | **+0,308** | 3,3 | +0,288 / +0,330 | +0,367 | **+0,411, t 3,6** |
| La misma con el VIX debajo | 0,9 | +0,048 | 0,5 | +0,021 / +0,076 | +0,043 | +0,170, t 1,5 |
| IBS_CON_MIEDO | 2,8 | +0,205 | 2,7 | +0,116 / +0,304 | +0,179 | −0,038 |
| IBS_CON_MIEDO, salida IBS 0,7 | 2,6 | +0,299 | 3,8 | +0,225 / +0,387 | +0,237 | +0,011 |

- **NOCHE_ARRIBA es la más firme.** SPY, DIA y QQQ de 1993 a 2005 no la eligieron y gana igual; entrando a la apertura siguiente, +0,242. La misma caída sin noche arriba da +0,171 ahí: parte es el rebote de cualquier caída.
- **Corrección:** el estudio anterior publicó +0,109 para esos ETF porque probó otra salida (siempre a las dos sesiones). Con la salida de la regla da +0,292.
- **El VIX ayuda a NOCHE_ARRIBA.** Diferencia con y sin: +0,26 en DESC (p 0,03 corriendo las fechas) y +0,24 en 1993–2005 (p 0,08). Se eligió entre 17 contextos. Más exigencia da más por operación y menos operaciones: 1,1 veces la media, +0,59 con 0,7 por mes.
- **IBS_CON_MIEDO no se repite antes de 2006.** Salir en 0,7 en vez de 0,5 suma +0,15 sobre las mismas señales (t 3,8) y los vecinos 0,6 y 0,8 también suman, pero salió de mirar 35 salidas. No se cambió la regla.

## Entrada: no hay nada que afinar

76 y 77 formas contra la base, sobre las mismas señales; la que no entra vale cero. El azar de probar tantas da t 2,8; lo mejor dio 0,3 (IBS) y 1,5 (NOCHE).

- Límite más abajo, de 0,05 a 0,5, con o sin compra de respaldo: entre −0,15 y +0,015.
- IBS_CON_MIEDO pierde por esperar: a las 03:00 −0,06, a las 09:31 −0,10, a las 12:00 −0,12. NOCHE_ARRIBA no pierde: se puede entrar hasta la mañana siguiente (09:31, −0,009).
- Entrar sólo si viene subiendo o sólo si viene bajando: peor siempre.
- Stop: de 1 rango cuesta −0,125 y −0,178; de 3, −0,055. Objetivo: ninguno mejora.

## Otros mercados

- Con su propia señal: oro, plata, cobre, petróleo, gas, ZN, ZB, 6E y 6B dan entre −0,32 y −0,006 en IBS_CON_MIEDO. NOCHE_ARRIBA, entre −0,45 (cobre) y +0,16 (6E, t 1,1). EMD: +0,227 y +0,144.
- Con la señal de los índices: nada pasa t 1,4. Es una ventaja de índices de EE. UU.
- Al revés (vender noche abajo y día arriba, o IBS alto con calma): −0,042 y −0,096.

## Planas al cierre, para prop

Cierra 15:55 y vuelve a comprar 18:05 mientras la regla siga adentro.

| | Ops por mes | Días seguidos | Con noche entera | Plana al cierre |
|---|---:|---:|---:|---:|
| NOCHE_ARRIBA_CON_MIEDO | 1,5 | 2,2 | +0,308 | +0,246 (t 2,6) |
| IBS_CON_MIEDO, una sola sesión | 4,0 | 1 | +0,160 | +0,150 (t 2,5) |
| Las dos juntas | 3,3 | 2,4 | +0,260 | +0,196 (t 2,7; desde 2020 +0,107) |

NOCHE_ARRIBA en una sola sesión no sirve (+0,048): gana del segundo día en adelante. En una prop hay que volver a entrar, y sin stop las peores señales pierden de 2,5 a 3,3 R.

## Lo que se cayó

**«Que avisen la mitad o más de los índices»** era lo mejor de DESC (+0,392, t 4,8; con menos de la mitad, +0,001). En 1993–2005 no se repite: +0,215 con dos o tres contra +0,298 con uno. No se usa.

## A ciegas

Elegida la mejor en una mitad y medida en la otra, contra la regla base en esa misma parte: IBS +0,600, +0,395, +0,275 y +0,334 contra +0,304, +0,116, +0,164 y +0,241.
NOCHE +0,550, +0,149, +0,407 y +0,193 contra +0,236, +0,174, +0,167 y +0,258: en dos de cuatro, elegir no mejora. Las grillas incluyen el VIX, que ya se sabía bueno.

## Sigue

1. `NOCHE_ARRIBA_CON_MIEDO` queda como estrategia auditada. No sumarla a NOCHE_ARRIBA: son las mismas operaciones.
2. No seguir buscando entradas ni stops para estas dos.
3. Las dos juntas: 0,35 de correlación mensual. Peores señales: octubre de 2018 (−3,3) y octubre de 2014 (−2,8) en IBS; junio de 2021 (−3,4) en NOCHE_ARRIBA, que el filtro de VIX saca, y mayo de 2021 (−2,2).

Reproducir: `medir.py`, `analizar.py`, `segunda.py`, `otros.py` y `viejo.py` (este con los diarios de Yahoo de SPY, DIA, QQQ y ^VIX).
