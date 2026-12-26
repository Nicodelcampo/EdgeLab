# PÁNICO en índices: en los meses no usados suma poco y no concluye (resultado, 2026-12-26)

Estado: RESULTADO de [PREREGISTRO.md](PREREGISTRO.md) (`PANICO_REP_HOLDOUT_20261226`). Generado por `python -m edgelab cerrar` desde `LECTURA.json` y los JSON de la corrida; no editar a mano.
Herramientas: `docs/research/panico_rep_holdout_20261226/leer.py`, `docs/research/panico_rep_holdout_20261226/verificar.py`, `edgelab/sdk/regla_fija.py`.

**Veredicto: NO_CONCLUYE: en REP y HOLDOUT juntos el neto es 0,0435 R por día (p 0,3156), un cuarto de lo que daba en DESC (0,1732). LORD++ no rechaza. No pasa a papel como pata propia ni a una cuenta.**

Lectura en dos preguntas: ¿gana? No se puede afirmar: intervalo de −0,094 a 0,177 R; con costo adverso, 0,0328. HOLDOUT solo da 0,1307 (p 0,0147) y REP −0,0911; decidía la suma, así que HOLDOUT solo no cuenta como confirmación. ¿De dónde? No se distingue de comprar otros días: sin señal rinde −0,0122 R (p placebo 0,1721).

## Neto por día operado, promedio de los índices con señal
| Corte | Días | Operaciones | Bruto R | Neto R | Desde | Hasta | Total R | Sharpe | p | Sin señal | Total sin los 3 mejores días |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Meses nuevos (decide) | 112 | 324 | 0,0761 | 0,0435 | −0,094 | 0,177 | 4,88 | 0,18 | 0,3156 | −0,0122 | −0,87 |
| DESC | 234 | 643 | 0,2048 | 0,1732 | 0,087 | 0,259 | 40,53 | 1,08 | 0,0004 | −0,0186 | 32,64 |
| REP | 44 | 122 | −0,057 | −0,0911 | −0,375 | 0,186 | −4,01 | −0,26 | 0,7121 | −0,0059 | −9,75 |
| HOLDOUT | 68 | 202 | 0,1622 | 0,1307 | 0,003 | 0,257 | 8,88 | 0,95 | 0,0147 | −0,0163 | 4,75 |
| Todo | 346 | 967 | 0,1631 | 0,1312 | 0,055 | 0,207 | 45,4 | 0,69 | 0,001 | −0,0158 | 37,5 |
| Nuevos 2006-2012 | 35 | 83 | 0,0581 | 0,0112 | −0,164 | 0,189 | 0,39 | 0,06 | 0,474 | −0,0647 | −3,16 |
| Nuevos 2013-2019 | 42 | 121 | 0,262 | 0,2259 | −0,026 | 0,464 | 9,49 | 1,18 | 0,0243 | −0,0148 | 3,75 |
| Nuevos 2020-2026 | 35 | 120 | −0,129 | −0,143 | −0,403 | 0,103 | −5,0 | −0,43 | 0,7895 | 0,0381 | −8,6 |

## Meses nuevos, por índice
| Índice | Operaciones | Bruto R | Neto R |
|---|---|---|---|
| ES | 97 | 0,0783 | 0,0395 |
| NQ | 93 | 0,0299 | 0,0011 |
| YM | 87 | 0,1082 | 0,0784 |
| RTY | 47 | 0,0439 | 0,0274 |

## Qué se aprendió
- Los peores días son desplomes que siguieron: febrero de 2018, agosto de 2015 y la última semana de febrero de 2020. Ese último mes solo explica la pérdida de REP.
- Desde 2020 los meses nuevos pierden −0,143 R por día.
- Operó menos de lo esperado: 112 días contra unos 171. La potencia real fue menor que la declarada.
- La versión rehecha desde los minutos coincide en las 122 operaciones de REP y las 202 de HOLDOUT.

## Límites
- No prueba que la regla no sirva: la mitad del efecto de DESC sigue dentro del intervalo.
- La combinación se escribió después de mirar DESC.
- No lleva stop: agregarle uno ahora, después de ver febrero de 2020, sería ajustar a la lectura.

## Sin medir
- PÁNICO con stop: no se mide sobre estos datos.
- PÁNICO como etiqueta de otras reglas fuera de DESC.

Frecuencia: 1,07 días por mes en los meses nuevos y 1,39 en toda la historia.
Diagnóstico de grilla: una regla fija declarada; sin elección de parámetros en esta campaña.
K68: excluye — sesión con empalme, la siguiente y las que siguen a un hueco.
