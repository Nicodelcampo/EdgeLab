# Valor relativo y adelanto-rezago entre mercados, intradía (2026-12-22)

Estado: EXPLORACION (sólo DESC; nada confirmado; REP y HOLDOUT sin leer)

**Resultado: no hay una ventaja nueva firme.** Queda una pista débil (bono de 30 años de la víspera → petróleo a la mañana), que no supera el ajuste por la cantidad de pruebas.
Variantes miradas: 15.224 (9.432 + 5.276 en dos mapas, 516 en pruebas dirigidas). Costo base de `edgelab/costos.py`; sesiones con empalme afuera.

| Mecanismo | Script | Resultado |
|---|---|---|
| Sorpresa de A en una ventana → B más tarde el mismo día (16 futuros, DAX, CAC, Nikkei) | `mapa.py` | Ruido: correlación entre años pares e impares 0,04 (nulo 0,02) |
| Movimiento de la víspera de A → B hoy; 16 pares con dos patas | `mapa2.py`, `fwer.py` | Algo de señal bruta (correlación 0,17 contra −0,02) pero el mejor caso tiene p de familia 0,43 en neto y 0,19 en consistencia entre mitades |
| Presión contra información: índice que se mueve sin que lo expliquen bonos, yen, cobre, petróleo, euro y oro | `divergencia.py` | 166 variantes; bruto casi cero; revertir el residuo pierde |
| Cobertura cambiaria al fixing de Londres (S&P → 6E/6B/6J) | `dos_mecanismos.py`, `exacto.py` | La versión fiel (desde el fixing anterior) pierde. Con el cierre de la víspera: 6E bruto 0,075, neto 0,037 ATR, Sharpe 0,52; con 6B baja a 0,37 y a costo adverso queda en cero |
| S&P de la víspera → ZN/ZB (rebalanceo) | `pistas.py` | Bruto 0,19, neto 0,06 desvíos, Sharpe 0,30; desde 2022 negativo |
| IBS10 filtrado por bonos, yen, cobre, petróleo, oro, euro o Nikkei; elegir un solo índice | `ibs_cruzado.py` | Ningún filtro separa (menor q 0,60). Elegir un índice no mejora a la canasta |

## La pista: ZB de la víspera → CL 09:30–12:00 en contra (`candidato.py`, velas M1)
567 operaciones, 5,25 por mes, 2011–2026. En ATR20 de CL: bruto 0,071, costo 0,027, neto 0,044 (MCL 0,033; adverso 0,030). Sharpe 0,70; 2022+ 1,22; sin los 3 mejores meses 0,44; p 0,018; p placebo 0,0025; 14/16 años; correlación con IBS10 0,02.
- A favor: funciona de los dos lados, crece con el umbral, vecinos de horario positivos.
- En contra: umbral 0,6 baja a Sharpe 0,33 y 7/16 años; con ZN en vez de ZB 0,37, y con el promedio de los dos 0,34; no se ve en HG, NG, GC ni SI; sin marzo y abril de 2020, 0,56; caída máxima 6,2 ATR. No hay explicación económica probada.
- Lectura: compatible con ser la mejor de muchas. No gastar REP; a lo sumo papel.

## Se descarta
Adelanto-rezago del mismo día entre clases, reversión de índices no confirmada por otros mercados, cobertura al fixing con 6B/6J, filtros entre mercados sobre IBS10, pares intradía.

## Límites
Los mapas usan precios cada 15 minutos, señal a un desvío y sin stop; a las 18:30 no se cobró el spread extra de los índices, lo que sólo favorece a lo descartado. DAX, CAC y Nikkei son CFD desde 2016. `panel/` (8,6 MB) se rehace con `panel.py`.
