# Avisos nocturnos juntos: fuera de DESC un solo aviso gana igual que dos o más (resultado, 2026-12-27)

Estado: RESULTADO de [PREREGISTRO.md](PREREGISTRO.md) (`AVISOS_NOCTURNOS_REP_HOLDOUT_20261227`). Generado por `python -m edgelab cerrar` desde `LECTURA.json` y los JSON de la corrida; no editar a mano.
Herramientas: `docs/research/avisos_nocturnos_rep_holdout_20261227/leer.py`, `docs/research/avisos_nocturnos_rep_holdout_20261227/verificar.py`, `edgelab/sdk/fichas.py`.

**Veredicto: EN_CONTRA: en REP y HOLDOUT juntos el contrato rinde 0,0371 ATR con dos avisos o más y 0,0428 con uno; la diferencia es −0,0057 (en DESC era 0,139). Saltear las noches de un aviso no se sostiene.**

Lectura en dos preguntas: ¿gana? Con dos avisos o más, no se puede afirmar: 0,0371 ATR por noche, de −0,0302 a 0,1007. Con uno solo sí gana: 0,0428, de 0,0132 a 0,0712 (p 0,0106). ¿De dónde? No de la coincidencia de avisos. Las ocho reglas juntas dejan 0,0421 ATR por operación, cerca de la mitad que en DESC, repartidas parejo entre noches de uno y de varios. Comprar sin ningún aviso da −0,0017.

## ES, neto por noche y contrato (ATR)
| Corte | Noches con dos o más | Neto | Noches con uno | Neto | Diferencia | Desde | Hasta | p |
|---|---|---|---|---|---|---|---|---|
| REP y HOLDOUT (decide) | 334 | 0,0371 | 646 | 0,0428 | −0,0057 | −0,0848 | 0,0683 | 0,5427 |
| REP | 119 | 0,0486 | 281 | 0,0155 | 0,0331 | −0,1255 | 0,1885 | 0,3485 |
| HOLDOUT | 215 | 0,0308 | 365 | 0,0639 | −0,0332 | −0,1161 | 0,0466 | 0,7473 |
| DESC | 467 | 0,1375 | 883 | −0,0015 | 0,139 | 0,0797 | 0,2022 | 0,0004 |
| Nuevos 2011-2017 | 128 | 0,0595 | 295 | 0,0451 | 0,0144 | −0,095 | 0,1204 | 0,3965 |
| Nuevos 2018-2026 | 206 | 0,0232 | 351 | 0,041 | −0,0177 | −0,1289 | 0,0884 | 0,6017 |

## Los otros índices, REP y HOLDOUT
| Corte | Noches con dos o más | Neto | Noches con uno | Neto | Diferencia | Desde | Hasta | p |
|---|---|---|---|---|---|---|---|---|
| NQ | 328 | 0,0251 | 636 | 0,0484 | −0,0234 | −0,0972 | 0,0479 | 0,7035 |
| YM | 314 | 0,0704 | 635 | 0,0301 | 0,0404 | −0,0346 | 0,1146 | 0,1946 |
| RTY | 203 | 0,0004 | 360 | 0,0362 | −0,0358 | −0,1246 | 0,0563 | 0,7497 |

## Comprar ES 18:30 y vender 15:55, según cuántos avisan (ATR netos)
| Avisos | Noches nuevas | Neto | t | Neto en REP | Neto en HOLDOUT | Neto en DESC |
|---|---|---|---|---|---|---|
| 0 | 633 | −0,0017 | −0,07 | −0,0014 | −0,0018 | −0,0295 |
| 1 | 620 | 0,0373 | 1,5 | 0,0354 | 0,0387 | −0,0122 |
| 2 | 251 | 0,018 | 0,41 | 0,1283 | −0,0405 | 0,073 |
| 3 o más | 83 | 0,116 | 1,04 | −0,0921 | 0,2465 | 0,3409 |

## Cada regla en los meses nuevos, ES
| Regla | Operaciones sola | Neto sola | Operaciones acompañada | Neto acompañada |
|---|---|---|---|---|
| C2VZ | 278 | −0,0001 | 117 | 0,0017 |
| IBS_SESION | 54 | 0,1116 | 68 | 0,0657 |
| PANICO | 9 | 0,3833 | 65 | −0,0277 |
| PCR30 | 109 | 0,0662 | 166 | 0,0406 |
| PRE_FOMC | 24 | 0,0334 | 27 | 0,0349 |
| PRIMA_QQQ | 91 | 0,0778 | 170 | 0,0556 |
| SKEW25 | 69 | −0,0116 | 157 | 0,0861 |
| TESTIMONIO | 12 | 0,3269 | 9 | −0,1319 |

## Qué se aprendió
- La potencia alcanzaba: con el efecto de DESC se habría visto 92 de cada 100 veces. El intervalo llega a 0,0683, por debajo de la diferencia de DESC.
- REP va para el lado esperado (0,0331) y HOLDOUT para el contrario (−0,0332); ninguno se distingue de cero.
- Tres avisos o más dan 0,116 con 83 noches: REP pierde y HOLDOUT gana. No alcanza para decir nada y no se declaró antes.
- La regla se vio en DESC sobre las mismas noches que eligieron las ocho reglas: ésa era la debilidad anotada, y explica el espejismo.
- Rehecho desde los minutos sin el motor: 1.425 de 1.425 operaciones iguales, con 151 stops.

## Límites
- Los meses no eran vírgenes para ninguna de las ocho reglas; sí lo era el reparto por cantidad de avisos.
- Las fechas de señal de seis reglas coinciden con las listas ya publicadas. Las de C2VZ y PRE_FOMC salen sólo del repo.
- Que un aviso solo gane acá no confirma nada: en DESC daba cero.

## Sin medir
- La combinación con TERMINAL (desde 2026-10-01).
- Otro mínimo de avisos: no se mide sobre estos datos.

Frecuencia: 334 noches con dos o más y 646 con uno en 80 meses: 4,2 y 8,1 por mes.
Diagnóstico de grilla: una regla fija declarada; sin elección de parámetros en esta campaña.
K68: excluye — la sesión con empalme y la siguiente a un hueco no operan.
