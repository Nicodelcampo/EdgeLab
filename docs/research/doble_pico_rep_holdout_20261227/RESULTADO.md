# Doble pico en oro y plata: falla en REP y HOLDOUT (resultado, 2026-12-27)

Estado: RESULTADO de [PREREGISTRO.md](PREREGISTRO.md) (`DOBLE_PICO_REP_HOLDOUT_20261227`). Generado por `python -m edgelab cerrar` desde `LECTURA.json` y los JSON de la corrida; no editar a mano.
Herramientas: `edgelab/sdk/regla_fija.py`, `docs/research/doble_pico_rep_holdout_20261227/leer.py`, `docs/research/doble_pico_rep_holdout_20261227/control.py`, `docs/research/doble_pico_rep_holdout_20261227/verificar.py`.

**Veredicto: EN_CONTRA: neto −0,0148 R por día en REP y HOLDOUT (p 0,6112) contra 0,1518 en DESC. LORD++ no rechaza. La regla se descarta.**

Lectura en dos preguntas: ¿gana? No: −0,0408 R por mes, Sharpe −0,11, entre −0,69 y 0,49. ¿De dónde? El filtro no separa: las mismas noches sin doble pico dan 0,0143 R, igual o mejor (p placebo 0,813).

## En R por día (metales: por operación); decide sólo la primera fila
| Corte | N | Bruto | Neto | t | 5 min tarde | Costo adverso |
|---|---|---|---|---|---|---|
| **REP y HOLDOUT (decide)** | 221 | 0,0335 | −0,0148 | −0,3 | −0,0124 | −0,0312 |
| DESC | 332 | 0,2024 | 0,1518 | 3,58 | 0,1498 | 0,1345 |
| REP | 105 | 0,0937 | 0,0439 | 0,61 | 0,0458 | 0,0266 |
| HOLDOUT | 116 | −0,021 | −0,0679 | −1,02 | −0,0652 | −0,0836 |
| Nuevos, oro | 142 | 0,0417 | −0,0038 | −0,07 | −0,0011 | −0,0161 |
| Nuevos, oro desde Shanghái | 94 | 0,0073 | −0,0373 | −0,56 | −0,0321 | −0,0493 |
| Nuevos, plata | 111 | 0,0581 | 0,0066 | 0,09 | 0,0093 | −0,0153 |
| Nuevos hasta 2015 | 54 | 0,149 | 0,0972 | 1,17 | 0,0993 | 0,0795 |
| Nuevos desde 2016 | 167 | −0,0039 | −0,051 | −0,86 | −0,0486 | −0,067 |
| Nuevos desde 2020 | 109 | 0,0424 | 0,0087 | 0,12 | 0,0146 | −0,0034 |
| Nuevos, comprar | 114 | 0,0391 | −0,0079 | −0,12 | −0,0017 | −0,024 |
| Nuevos, vender | 139 | 0,057 | 0,0079 | 0,13 | 0,0077 | −0,0091 |

## Qué se aprendió
- El control previo la había aprobado: elegido en unos meses de DESC, el filtro ganaba en los otros, y p 0,0007 contra el azar. No alcanzó. Las dos mitades eran de DESC, donde ya se habían elegido la hora, el metal, el lado y la idea de los picos.
- No es un problema de datos: REP y HOLDOUT tienen la misma cobertura, sesiones limpias y volatilidad que DESC.
- En las 14 reglas principales que el repo llevó de DESC a REP o HOLDOUT queda, en la mediana, cerca de la mitad del efecto; en 3 queda negativo. La potencia hay que calcularla con la mitad del efecto, no con el de DESC.
- Rehecha con otro código, coincide en 253 de 253 operaciones nuevas, con diferencia máxima de 0,0 R.

## Límites
- Potencia declarada: 0,97 con el efecto de DESC, 0,51 con la mitad y 0,24 con un cuarto. Un efecto chico no se descarta.
- Los días del oro eran parte de los que ya leyó ORO_MADRUGADA sin filtro.

## Sin medir
- Operación en papel o en vivo.

Frecuencia: 2,76 días por mes en REP y HOLDOUT y 2,99 en DESC: por debajo del mínimo de 4, con excepción autorizada por Nico.
Diagnóstico de grilla: una regla fija; sin elección de parámetros en esta campaña.
K68: ajusta — matrices con el salto de contrato quitado; no se opera la sesión del empalme ni la siguiente.
