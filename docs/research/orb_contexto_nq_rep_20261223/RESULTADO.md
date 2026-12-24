# ORB de NQ con contexto: en REP queda positivo pero no llega al corte (resultado, 2026-12-23)

Estado: RESULTADO de [PREREGISTRO.md](PREREGISTRO.md) (`ORB_CONTEXTO_NQ_REP_20261223`). Generado por `python -m edgelab cerrar` desde `LECTURA.json` y los JSON de la corrida; no editar a mano.
Herramientas: `docs/research/orb_contexto_nq_rep_20261223/regla.py`, `docs/research/orb_contexto_nq_rep_20261223/contraste.py`, `edgelab/sdk/regla_fija.py`.

**Veredicto: SIN_POTENCIA. Neto 0,0566 R en REP (Sharpe 0,96, p 0,1083) contra 0,1274 R en DESC. El corte fijado era p de una décima: no lo cumple, así que no está confirmada. LORD++ no rechaza (nivel 0,011).**

Lectura en dos preguntas: ¿gana? No se puede afirmar. El neto es positivo, también con costo adverso (0,0464 R), pero el intervalo del Sharpe va de −0,27 a 2,45. ¿De dónde? La misma ruptura sin contexto pierde en REP (−0,0505 R): el orden se repite. El p placebo declarado da 0,0025, pero sólo sortea entre las operaciones sin contexto. Con el ruido de los dos grupos la diferencia es 0,1071 R, intervalo de −0,026 a 0,245, p 0,0592 de una cola: sugiere, no prueba.

## DESC y REP
| Bloque | Ops | Bruto R | Neto R | Neto adverso | R por mes | Sharpe | p | Aciertos |
|---|---|---|---|---|---|---|---|---|
| DESC | 817 | 0,1467 | 0,1274 | 0,1158 | 1,7351 | 2,6 | 0,0 | 0,405 |
| REP | 257 | 0,0735 | 0,0566 | 0,0464 | 0,8082 | 0,96 | 0,1083 | 0,35 |

## Con y sin contexto, neto en R
| Bloque | Con contexto | Sin contexto | Diferencia | Desde | Hasta | p de una cola |
|---|---|---|---|---|---|---|
| DESC | 0,1274 | −0,0872 | 0,2146 | 0,142 | 0,288 | 0,0002 |
| REP | 0,0566 | −0,0505 | 0,1071 | −0,026 | 0,245 | 0,0592 |

## Qué se aprendió
- Es la primera de las cinco lecturas recientes de REP que conserva una parte clara del efecto: cerca de la mitad, en la regla y en el contexto.
- La caída a la mitad es lo que se espera de una regla elegida entre unas 130 variantes.
- En REP los meses de 2025 y 2026 suman −2,689 y −2,12 R; en DESC esos años dieron 12,33 y 7,496 R. Son pocos meses: no alcanza para decir que se apagó.
- Regla escrita desde cero a partir de los minutos: 817 operaciones de DESC iguales a las exploratorias, con diferencia nula.

## Límites
- 18 meses de REP: con la mitad del efecto la potencia declarada era 0,62.
- El contraste con ruido de los dos grupos se agregó después de leer; no cambia la decisión.
- Sin ningún efecto, la prueba pasaría 0,09 de las veces: el p de REP quedó justo en ese borde.
- Módulos de FundedSync con rupturas de NQ ya se habían visto en estos meses.
- Costo de NQ mini; con stop de 0,4 ATR un mini es grande para una cuenta chica y habría que usar MNQ.

## Sin medir
- HOLDOUT (sellado).
- Operación en vivo o en papel.
- ES e YM con esta regla en REP.

Frecuencia: 13,62 operaciones por mes en DESC y 14,28 en REP.
Diagnóstico de grilla: una regla fija declarada; sin elección de parámetros en esta campaña.
Episodios: media +0.110 (n 1074); sin los 3 peores meses +0.126; sin los 3 mejores +0.097; peores {'201805': -4.24, '202608': -4.04, '202003': -2.49}; mejores {'201810': 6.04, '202305': 6.41, '202006': 7.42}.
K68: excluye nada — cada operación abre y cierra en la misma sesión.
