# Oro de las 03:01, versión más pareja: afuera no gana (resultado, 2026-12-30)

Estado: RESULTADO de [PREREGISTRO.md](PREREGISTRO.md) (`ORO_0301_REP_HOLDOUT_20261230`). Generado por `python -m edgelab cerrar` desde `LECTURA.json` y los JSON de la corrida; no editar a mano.
Herramientas: `docs/research/oro_0301_rep_holdout_20261230/leer.py`, `docs/research/oro_0301_rep_holdout_20261230/verificar.py`, `docs/research/oro_0301_rep_holdout_20261230/repaso.py`.

**Veredicto: EN_CONTRA: en REP y HOLDOUT juntos deja −0,025 rangos netos por operación (p 0,7568); en DESC daba 0,0836. La regla se descarta.**

Lectura en dos preguntas: ¿gana? No: 360 operaciones, bruto −0,0015, neto −0,025, t −0,79. Ni siquiera sin costos. ¿De dónde? De ningún lado: elegir el lado con el modelo da −0,0165 contra los mismos días con los lados barajados (p 0,7216). En DESC esa diferencia era 0,0997.

## Rangos netos por operación
| Corte | Operaciones | Neto | t | p | USD por micro | Contra lados barajados | p |
|---|---|---|---|---|---|---|---|
| REP y HOLDOUT desde 2020 (decide) | 360 | −0,025 | −0,79 | 0,7568 | 14,4 | −0,0165 | 0,7216 |
| REP | 143 | −0,0079 | −0,18 | 0,5583 | 9,4 | −0,0077 | 0,5807 |
| HOLDOUT | 217 | −0,0363 | −0,83 | 0,7972 | 17,8 | −0,0277 | 0,7776 |
| DESC (donde se encontró) | 435 | 0,0836 | 2,81 | 0,0028 | 47,2 | 0,0997 | 0,0005 |
| Nuevos, 2020-2022 | 167 | −0,0955 | −2,09 | 0,9876 | −23,5 | −0,0617 | 0,942 |
| Nuevos, desde 2023 | 193 | 0,0361 | 0,83 | 0,2523 | 47,3 | 0,0216 | 0,2929 |
| Nuevos, antes de 2020 | 188 | −0,0028 | −0,07 | 0,5317 | −0,0 | 0,0232 | 0,2759 |

## Por año, REP y HOLDOUT
| Año | Operaciones | Neto |
|---|---|---|
| 2020 | 49 | −0,0449 |
| 2021 | 63 | −0,1003 |
| 2022 | 55 | −0,1326 |
| 2023 | 39 | −0,0686 |
| 2024 | 63 | 0,0114 |
| 2025 | 46 | −0,0087 |
| 2026 | 45 | 0,2158 |

## Qué se aprendió
- Las nueve horas vecinas que ganaban juntas en DESC equivalen a 1,9 pruebas distintas: comparten casi todo el día. Parecían nueve confirmaciones y no lo eran.
- En DESC ganaban los siete años; afuera, en esos mismos años, ganan dos. Que todos los años salgan bien donde se eligió la regla no protege.
- El saldo en USD es positivo (14,4 por micro) sólo porque 2026 ganó con el oro mucho más caro. No es una pista: es un año de siete.
- La vara de azar de DESC (p 0,01) sorteó el modelo ya armado. No descontaba la hora, el año de inicio, el stop ni el tamaño, elegidos mirando los mismos días.
- El verificador rehízo modelo, lado, tamaño y precios con otra cuenta: las mismas operaciones y el mismo neto.

## Límites
- Un día de REP (2025-01-20, feriado) no tenía el resultado del lado contrario y dejó vacío el placebo en RESULTADO.json. La tabla usa REPASO.json, con ese día completado; la decisión ya era EN_CONTRA por el neto.
- El modelo aprendió sólo de días DESC de años anteriores, como se escribió antes. Con más días podría aprender algo distinto; no se prueba sobre estos meses.
- La versión original (LA FIJA) no se leyó, pero usa los mismos factores y casi los mismos días.

## Sin medir
- Último holdout (desde el 2026-10-01): sellado hasta que Nico lo diga.
- La versión original y las otras horas: no se leen.

Frecuencia: 360 operaciones en 35 meses de REP y HOLDOUT: unas 10 por mes.
Diagnóstico de grilla: una regla fija declarada; sin elección de parámetros en esta campaña.
K68: ajusta — matrices sin escalones de contrato; no opera la sesión del empalme ni la siguiente.
