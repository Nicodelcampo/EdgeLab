# T y ORB_NQ acompañadas: rinden más que solas, pero mucho menos que en DESC, y las solas también ganan (no concluye) (resultado, 2026-12-28)

Estado: RESULTADO de [PREREGISTRO.md](PREREGISTRO.md) (`ACOMPANADAS_REP_HOLDOUT_20261228`). Generado por `python -m edgelab cerrar` desde `LECTURA.json` y los JSON de la corrida; no editar a mano.
Herramientas: `docs/research/acompanadas_rep_holdout_20261228/leer.py`, `docs/research/acompanadas_rep_holdout_20261228/verificar.py`.

**Veredicto: NO_CONCLUYE: en REP y HOLDOUT juntos las acompañadas dejan 0,0398 rangos netos y las solas 0,0204. La diferencia, 0,02, es 35 % de la de DESC (0,0569) y no llega al corte escrito antes (p 0,059; se pedía 0,05). No se usa para saltear operaciones.**

Lectura en dos preguntas: ¿gana? Sí: 0,0398 rangos por operación, t 4,1728, p 0,0002; 0,0387 con costo adverso y 0,0353 sin las cinco mejores. No es noticia: T y ORB_NQ ya se habían leído ahí. ¿De dónde? Casi todo de las reglas mismas: operando siempre dejan 0,0329. Estar acompañada suma 0,02 (p 0,059; barajando dentro del año, 0,0893).

## Rangos netos por operación, T y ORB_NQ
| Corte | Acompañadas | Neto | t | Solas | Neto de las solas | Diferencia | p de la diferencia |
|---|---|---|---|---|---|---|---|
| REP y HOLDOUT (decide) | 1.686 | 0,0398 | 4,1728 | 934 | 0,0204 | 0,02 | 0,059 |
| REP | 692 | 0,0267 | 1,7898 | 374 | −0,0076 | 0,0349 | 0,0358 |
| HOLDOUT | 994 | 0,049 | 3,9466 | 560 | 0,039 | 0,0104 | 0,2823 |
| DESC (donde se encontró) | 2.339 | 0,0482 | 5,7169 | 1.209 | −0,0057 | 0,0569 | 0,0002 |
| Nuevos, desde 2018 | 913 | 0,0477 | 3,8754 | 456 | 0,0335 | 0,0152 | 0,1562 |
| Nuevos, antes de 2018 | 773 | 0,0306 | 2,0534 | 478 | 0,0078 | 0,0231 | 0,1346 |
| Nuevos, sólo T | 907 | 0,0323 | 2,7695 | 434 | 0,0253 | 0,0069 | 0,3797 |
| Nuevos, sólo ORB_NQ | 779 | 0,0486 | 4,2075 | 500 | 0,0161 | 0,0326 | 0,0404 |

## Lo que cuesta saltear las solas: t de la suma por día
| Corte | Operar siempre | Sólo acompañadas |
|---|---|---|
| REP y HOLDOUT | 4,3603 | 4,1663 |
| HOLDOUT | 4,5289 | 3,9386 |
| DESC | 4,5798 | 5,7027 |

## Por año, REP y HOLDOUT
| Año | Acompañadas | Neto | Neto de las solas |
|---|---|---|---|
| 2006 | 24 | 0,0232 | 0,0123 |
| 2007 | 25 | 0,099 | −0,0366 |
| 2008 | 35 | 0,1443 | 0,0045 |
| 2009 | 40 | 0,0196 | −0,0166 |
| 2010 | 27 | 0,1234 | 0,1117 |
| 2011 | 32 | 0,0134 | −0,0088 |
| 2012 | 103 | −0,0174 | 0,0371 |
| 2013 | 108 | 0,0315 | 0,0021 |
| 2014 | 92 | 0,0249 | −0,0069 |
| 2015 | 107 | 0,0542 | 0,0125 |
| 2016 | 91 | 0,0117 | 0,0029 |
| 2017 | 89 | 0,0025 | −0,0237 |
| 2018 | 99 | 0,1022 | 0,0063 |
| 2019 | 97 | 0,0094 | 0,0334 |
| 2020 | 104 | 0,0148 | −0,0073 |
| 2021 | 99 | 0,0483 | 0,0548 |
| 2022 | 96 | 0,0416 | 0,0439 |
| 2023 | 108 | 0,0534 | 0,0936 |
| 2024 | 95 | 0,1039 | 0,0529 |
| 2025 | 111 | 0,0345 | 0,0207 |
| 2026 | 104 | 0,0261 | 0,0054 |

## Qué se aprendió
- Las solas, que en DESC perdían (−0,0057), afuera ganan 0,0204, y en HOLDOUT 0,039: saltearlas quita plata y no mejora el t por día.
- La diferencia tiene el mismo signo en REP, en HOLDOUT, antes y desde 2018, y en 16 de 21 años; desde 2018, en 5 de 9.
- En T casi desaparece (0,0069, p 0,3797). En ORB_NQ queda 0,0326 (p 0,0404), pero mirar una sola regla no era la decisión y no cuenta como confirmación.
- Las propias T y ORB_NQ salen bien paradas: juntas, sin filtro, 0,0329 rangos netos por operación fuera de DESC, más que en DESC (0,0298).
- El verificador, desde velas crudas, da la misma cantidad, el mismo neto y la misma diferencia.

## Límites
- T, ORB_NQ y las compañeras ya se habían leído enteras en estos meses; lo único nuevo era la diferencia.
- Las dos reglas se eligieron entre ocho tablas por ser las que más mejoraban en DESC: era esperable que la diferencia se achicara.
- No se agrega a `config/conservacion.json`: estos meses no eran vírgenes.

## Sin medir
- Último holdout (desde el 2026-10-01): sellado hasta que Nico lo diga.
- Otras compañeras u otras reglas: no se miden sobre estos datos.

Frecuencia: 1.686 operaciones acompañadas en 105 meses de REP y HOLDOUT: 16 por mes; sin filtro, 25.
Diagnóstico de grilla: una regla fija declarada; sin elección de parámetros en esta campaña.
K68: excluye — la sesión de un empalme y la siguiente.
