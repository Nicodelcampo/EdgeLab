# El IBS de índices se cobra en la sesión regular siguiente, no de noche: versión plana para props, sin potencia en REP (resultado, 2026-12-17)

Estado: RESULTADO de [PREREGISTRO.md](PREREGISTRO.md) (`IBS_DIA_SIGUIENTE_RTH_20261217`). Generado por `python -m edgelab cerrar` desde `LECTURA.json` y los JSON de la corrida; no editar a mano.
Herramientas: `tools/ibs_dia_siguiente_rth_20261217.py`.

**Veredicto: SIN_POTENCIA: nominada en DESC (neto 0,1246 R, p 0,0354, placebo p 0,0025); REP con el mismo tamaño (neto 0,1308 R) pero t 0,99, p 0,152.**

Lectura en dos preguntas: ¿gana? Sí en DESC: bruto 0,1831 R contra costo 0,0585 R de micros, neto adverso 0,1052, 5,79 operaciones por mes, plano de noche. REP repite el tamaño sin alcanzar significancia. ¿De dónde? Es la señal: la sesión regular de los días sin IBS bajo deja −0,0673 R (p de placebo 0,0025). La noche previa a esa sesión (15:55 → 09:30) aporta casi nada en la misma unidad (DESC +0,01 R, REP −0,03 R): el IBS de índices, a diferencia de C2VZ, cobra de día. Por época el bruto es 0,3001, 0,1395 y 0,1035 R.

## R por operación (1 R = desvío de 120 sesiones del tramo 09:30–15:55)
| Bloque | Ops | Bruto | Costo | Neto | Neto adverso | t mensual | p | p placebo |
|---|---|---|---|---|---|---|---|---|
| DESC | 817 | 0,1831 | 0,0585 | 0,1246 | 0,1052 | 1,84 | 0,0354 | 0,0025 |
| REP | 240 | — | — | 0,1308 | — | 0,99 | 0,152 | — |

## Qué se aprendió
- Comprar la sesión regular siguiente a un cierre con IBS < 0,10 gana en ES, NQ e YM en DESC y en REP; RTY queda cerca de cero.
- La noche entre la señal y la sesión es ≈ 0: la parte apta para props (plana de noche) es la que lleva la ventaja de ese primer día.
- Corrige la lectura de F-LUCID-SIN-OVERNIGHT para IBS: hay una versión intradía de la familia.

## Límites
- Sólo el primer día después de la señal; la regla de Carril 2 sigue hasta IBS > 0,5.
- REP sin potencia (t esperado ≈ 1 con el efecto de DESC): no confirma ni refuta.
- El HOLDOUT A5 de la canasta de Carril 2 ya se leyó y contiene estos días: no es una muestra limpia para esta regla.

## Sin medir
- Correlación con la canasta prop actual y su efecto en la probabilidad de pasar la evaluación.
- Días 2 en adelante de la regla de Carril 2 partidos en noche y día.

Frecuencia: 5,79 operaciones por mes en cuatro índices, una sesión cada una, plana de noche.
Diagnóstico de grilla: una regla fija, cero perillas.
Episodios: IBS_SESION_SIGUIENTE: media +0.126 (n 1057); sin los 3 peores meses +0.180; sin los 3 mejores +0.072; peores {'201802': -21.85, '200712': -13.98, '202201': -12.23}; mejores {'202210': 13.04, '201108': 20.44, '202202': 26.06}.
K68: excluye — sesión con empalme o par de sesiones no contiguas afuera.
