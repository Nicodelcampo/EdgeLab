# Las diez mejores que no pasaron el azar: afuera queda un tercio, no concluye (resultado, 2026-12-29)

Estado: RESULTADO de [PREREGISTRO.md](PREREGISTRO.md) (`DIEZ_MEJORES_REP_HOLDOUT_20261229`). Generado por `python -m edgelab cerrar` desde `LECTURA.json` y los JSON de la corrida; no editar a mano.
Herramientas: `docs/research/diez_mejores_rep_holdout_20261229/elegir.py`, `docs/research/diez_mejores_rep_holdout_20261229/leer.py`, `docs/research/diez_mejores_rep_holdout_20261229/verificar.py`.

**Veredicto: NO_CONCLUYE: juntas dejan 0,0533 desvíos netos por operación en REP y HOLDOUT, 34 % de lo que daban en DESC (0,1581). Le ganan al placebo (p 0,0299) pero no alcanzan a probar que ganan neto (p 0,0747; se pedía 0,05).**

Lectura en dos preguntas: ¿gana? Probablemente algo, sin prueba: t 1,45, 8 de 10 con neto positivo; sin sus cinco mejores días queda 0,0213. ¿De dónde? De la señal más que de estar comprado: los mismos lados en otras fechas dan −0,0174.

## Las diez juntas, en desvíos por operación
| Corte | Operaciones | Bruto | Neto | t | p | Placebo | p contra placebo | Conserva |
|---|---|---|---|---|---|---|---|---|
| REP y HOLDOUT (decide) | 1.376 | 0,1064 | 0,0533 | 1,45 | 0,0747 | −0,0174 | 0,0299 | 0,337 |
| Sólo REP | 559 | 0,0705 | 0,0172 | 0,28 | 0,4209 | −0,0163 | 0,2715 | 0,109 |
| Sólo HOLDOUT | 817 | 0,1309 | 0,0781 | 1,77 | 0,0512 | −0,0176 | 0,006 | 0,494 |
| REP y HOLDOUT desde 2020 | 594 | 0,1056 | 0,0695 | 1,05 | 0,1635 | 0,0221 | 0,1796 | 0,44 |
| Cuatro de familias nunca leídas | 404 | 0,0748 | 0,0142 | 0,32 | 0,3777 | −0,065 | 0,0739 | 0,09 |
| Seis de familias ya leídas | 972 | 0,1195 | 0,0696 | 1,65 | 0,0575 | −0,0004 | 0,0279 | 0,44 |
| DESC (donde se eligieron) | 1.861 | 0,212 | 0,1581 | 6,54 | 0,0002 | −0,0218 | 0,002 | 1,0 |

## Una por una, en rangos medios (descriptivo)
| Regla | Mercado | Operaciones | DESC neto | Afuera neto | t |
|---|---|---|---|---|---|
| Seguir el día extremo en la última media hora | EMD | 102 | 0,2096 | −0,0612 | −0,76 |
| Previa de la Fed, noche | RTY | 32 | 0,0899 | 0,0259 | 1,02 |
| Compras por rebalanceo sin rebote de cierre bajo | RTY | 90 | 0,1901 | 0,0881 | 0,87 |
| Cierre bajo ayer, con barrida | YM | 119 | 0,1377 | 0,0475 | 0,72 |
| Sesgo de opciones del Nasdaq | YM | 228 | 0,0861 | 0,0308 | 0,71 |
| Compras por rebalanceo de índices | ES | 93 | 0,1072 | −0,027 | −0,4 |
| Caída fuerte con umbral propio | ES | 402 | 0,092 | 0,0751 | 1,45 |
| Testimonio de la Fed | ES | 25 | 0,1176 | 0,0878 | 0,77 |
| Volatilidad que se desinfla, noche | RTY | 226 | 0,0417 | 0,0182 | 0,55 |
| Previa de la Fed | 6B | 59 | 0,143 | 0,0772 | 0,93 |

## Qué se aprendió
- La vara de la mejor t contra el azar contesta «¿está probada esta celda?», y ahí acertó: ninguna llega sola a t 2 afuera (la mejor, 1,45).
- No contesta «¿vale cero?». Como grupo, las primeras de la lista conservan más que el 6 a 14 % que estimaba el traslado con años cruzados de DESC, aunque el margen es enorme: entre −2 % y 74 %.
- Las cuatro armadas a partir de otras fichas conservan 9 %; las seis con familia propia, 44 %. Va en el sentido de «lo que tiene motivo conserva más», pero seis ya se habían leído con otra ficha.
- Rehecho desde velas crudas en las tres sin stop: mismo signo en todas las operaciones.

## Límites
- Diez reglas, 104 meses: no alcanza para decidir si hay que cambiar la vara.
- Nueve son en índices (el pre-registro decía siete, por error de cuenta) y seis de las diez son de familias que ya se habían leído en estos meses con otra ficha o mercado.
- No se rescata ninguna regla suelta.

## Sin medir
- Último holdout (desde el 2026-10-01): sellado.
- Las demás celdas del traslado en REP y HOLDOUT: no autorizado.

Frecuencia: 1.376 operaciones en 104 meses de REP y HOLDOUT: 13 por mes entre las diez.
Diagnóstico de grilla: diez fichas fijas; sin elección de parámetros en esta campaña.
K68: excluye — la sesión de un empalme y la siguiente.
