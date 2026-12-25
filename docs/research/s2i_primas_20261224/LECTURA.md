# Lectura previa: primas swing (sin reversión en índices) a intradía — 2026-12-24

Escrito antes de medir. Sólo DESC.

## Qué leí
Repo: BRIEF, SINTESIS_MAESTRA, swing_a_intradia, mapa_tramos, ola5 S2I, sniper piloto y reversión, devuelve_vs_panico, INFORME y RAZONAMIENTO de temporada y no_equity, INFORME de fed_opciones; EXPLORACION de opus_{temporada, primas_canasta, fed_macro, tesoros} y swing_y_canastas; factores S2I, TEMPORADA, FOMC, PRIMAS, MVC1, TESOROS.

Afuera:
- Lou, Polk y Skouras, *A Tug of War* (texto completo, tabla 3): en 22 futuros de índices, 1996–2016, la tendencia (TSMOM) gana de noche (alfa +1,40 % al mes, t 3,24) y de día −0,10 % (t −0,24), con toda la asimetría negativa de día.
- Boyarchenko, Larsen y Whelan, *The Overnight Drift* (texto completo, tabla IX): 02:00–03:00 da Sharpe 1,1 antes de la horquilla y −0,5 después; sólo paga condicionada a venta al cierre previo. Eso es reversión en índices: tema de otro agente.
- Fed de Nueva York (Liberty Street, 2018): desde 2011 la deriva pre-FOMC sólo aparece con conferencia de prensa: unos 40 pb desde la apertura del día previo y otros 30 pb hasta el fin de la conferencia.
- Soebhag, Verwijmeren y Martinetti, 2026 (sólo resumen; SSRN bloqueado): la presión de fin de mes en bonos llega a su pico en la hora en que se toma el precio del índice, se devuelve en parte y se corrió cuando Bloomberg cambió la hora. La hora (15:00 antes de 2021, 16:00 después) es de mi memoria, no está verificada.
- Órdenes límite (varios de arXiv, sólo resúmenes): se llenan más cuando el precio va en contra; se pierden las operaciones que arrancan a favor.

## Ya muerto (no se repite)
Reapertura diaria de momentum, estación, HG/GC, tasas y volatilidad (919); oro intradía; subastas; DAX por días de la semana; pre-FOMC por la mañana; T-2 en bonos; filtros de caída, dato y volatilidad sobre las primas (216); 4 patas elegidas; relación entre mercados.

## Lista cerrada
| # | Idea | Mecanismo | Variantes |
|---|---|---|---:|
| I1 | Cuenta de bruto por día contra costo, por prima (momentum bonos/metales, estación, crédito, MACRO_RP, tendencia MVC1) y tramo (noche, día, sesión CME), con todos los días y con el tercio más fuerte de la señal | Si la tendencia se gana de noche, el día no puede pagar; si la fuerza ordena, elegir pocos días sube el bruto | 30 |
| I2 | Una sola canasta: operar un mercado sólo si 3 o más primas coinciden en el lado | Un costo para varias razones | 4 |
| I3 | Límite a 0,25 y 0,50 ATR en el sentido de la tendencia, por clase | Mejor precio en el retroceso | 16 |
| I4 | Pre-FOMC: víspera + noche como dos sesiones; con conferencia; con VIX en alza; pasar el anuncio; tramo de la conferencia | La prima paga incertidumbre y desde 2011 depende de la conferencia | 12 |
| I5 | TEMPORADA_INTL4 en canasta: sesión entera y horas de EE. UU., sin elegir días de la semana; tras un día bajo, tras 5 días bajos, con VIX en alza; con límite | Prima de incertidumbre: debería crecer con miedo o caída previa | 14 |
| I6 | Bonos, último día hábil hasta la toma de precio del índice, y corto después | Los fondos indexados compran duración a esa hora | 8 |
| I7 | Juntar en una canasta lo que haya pagado solo | Diversificar | ≤ 2 |

Vara: neto mayor que la conversión simple conocida y que un placebo con igual exposición; p corregido por todas las variantes; prueba con stop de 1 y 1,5 ATR para lo que quede vivo. I1 mide de paso el bruto swing (cierre a cierre) para decir qué parte se conserva.
Límite de CFD: costo = 1,25 × horquilla medida + 0,6 pb (la convención de `datos_nuevos_intradia_20261223`), porque `edgelab/costos.py` no trae esos CFD.
