# Trabado con amplitud en 13 futuros: en HOLDOUT no cubre el costo (resultado, 2026-12-27)

Estado: RESULTADO de [PREREGISTRO.md](PREREGISTRO.md) (`TRABADO_AMPLITUD_HOLDOUT_20261227`). Generado por `python -m edgelab cerrar` desde `LECTURA.json` y los JSON de la corrida; no editar a mano.
Herramientas: `edgelab/sdk/regla_fija.py`, `docs/research/trabado_amplitud_holdout_20261227/leer.py`, `docs/research/trabado_amplitud_holdout_20261227/verificar.py`, `docs/research/trabado_amplitud_holdout_20261227/robustez.py`.

**Veredicto: NO_CONCLUYE según la letra del criterio, porque el neto no es negativo: 0,0021 R por operación (p 0,479) contra 0,0966 en DESC. En la práctica es cero, y con costo adverso pierde (−0,024). LORD++ no rechaza. La regla no se usa así.**

Lectura en dos preguntas: ¿gana? No: 0,0341 R por mes, Sharpe 0,03, entre −0,76 y 0,83. REP y HOLDOUT juntos dan 0,0286 R en 1.413 operaciones (p 0,1826). ¿De dónde? La señal separa pero no alcanza: las demás noches movidas dan −0,0994 R (p placebo 0,005). El bruto, 0,0655 R, apenas iguala al costo de 0,0635.

## En R por operación; decide sólo la primera fila
| Corte | Ops | Bruto | Neto | t | 5 min tarde | Costo adverso |
|---|---|---|---|---|---|---|
| **HOLDOUT (decide)** | 852 | 0,0655 | 0,0021 | 0,05 | 0,0028 | −0,024 |
| DESC | 2.030 | 0,1624 | 0,0966 | 3,32 | 0,0922 | 0,0692 |
| HOLDOUT, sólo oro | 71 | −0,0259 | −0,1052 | −0,81 | −0,1145 | −0,1267 |
| HOLDOUT, sin oro | 781 | 0,0739 | 0,0118 | 0,27 | 0,0135 | −0,0147 |
| HOLDOUT, índices | 345 | 0,0918 | 0,0335 | 0,46 | 0,0428 | 0,0136 |
| HOLDOUT, divisas | 197 | 0,0158 | −0,0503 | −0,69 | −0,0509 | −0,0828 |
| HOLDOUT, metales | 192 | 0,1043 | 0,0295 | 0,33 | 0,0178 | 0,0021 |
| HOLDOUT, energía | 118 | 0,0088 | −0,047 | −0,48 | −0,0487 | −0,0783 |
| HOLDOUT, comprar | 439 | 0,0918 | 0,0274 | 0,44 | 0,0238 | 0,001 |
| HOLDOUT, vender | 413 | 0,0377 | −0,0248 | −0,42 | −0,0194 | −0,0506 |
| HOLDOUT hasta 2015 | 272 | 0,1519 | 0,0695 | 0,85 | 0,0466 | 0,0372 |
| HOLDOUT 2016 a 2019 | 198 | 0,0775 | 0,0021 | 0,02 | 0,0012 | −0,0286 |
| HOLDOUT desde 2020 | 382 | −0,0021 | −0,0459 | −0,78 | −0,0276 | −0,0652 |
| HOLDOUT, todas sin tope | 1.335 | 0,0648 | 0,0025 | 0,07 | 0,0022 | −0,023 |

## Qué se aprendió
- El efecto se achicó en cada lectura: 0,097 R en DESC, 0,069 en REP y 0,002 en HOLDOUT.
- Desde 2020 en HOLDOUT el bruto es cero: no es un problema de costo ni de años viejos.
- Los grupos que ganaban en REP no se repiten: divisas pasó de +0,134 a pérdida e índices de +0,122 a +0,034. Elegir mercados por REP habría fallado.
- El oro pierde en HOLDOUT, con pocas operaciones. El resto tampoco gana.
- Fuera de DESC el bruto sigue positivo (+0,093 R, t 2,8, 1.413 operaciones): hay algo de información, menor que el costo de operarla sola.
- La meseta y los otros mercados no eran pruebas independientes (`ROBUSTEZ.json`). Las 48 variantes usan los mismos meses, con correlación de 0,81 con la elegida. Sorteando meses sin ninguna ventaja, cuando la mejor llega a t 2 también quedan a favor 0,96 de las variantes.
- De 13 mercados ganan 12 en DESC, 9 en REP y 6 en HOLDOUT: suben y bajan juntos (correlación 0,4 entre operaciones del mismo día).
- Rehecha con otro código, coincide en 851 de 852 operaciones. La diferencia es un casi empate entre S&P y Dow el mismo día, con igual resultado.

## Límites
- Potencia declarada: 0,76 con el efecto de DESC, 0,51 con el de REP y 0,22 con la mitad. No descarta una ventaja chica, pero sí la de DESC.
- El intervalo es ancho: el Sharpe verdadero podría ser algo positivo o negativo.

## Sin medir
- Operación en papel o en vivo.

Frecuencia: 16,38 operaciones por mes en HOLDOUT y 16,64 en DESC, en unos 10 días por mes.
Diagnóstico de grilla: una regla fija; sin elección de parámetros en esta campaña.
K68: ajusta — matrices con el salto de contrato quitado; no se opera la sesión del empalme ni la siguiente.
