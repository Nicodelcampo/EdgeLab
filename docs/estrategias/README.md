# Estrategias con alguna ventaja, armadas con piezas y auditadas

Estado: VIGENTE (GENERADO por `python -m edgelab estrategias --write`)

«Sana» quiere decir bien construida: no mira el futuro, cada operación se rehízo desde las velas y los datos están. **No quiere decir que gane.** Todo en DESC, neto en R por operación.

| Estrategia | Evidencia | Construcción | Ops/mes | Neto | Publicado | t | Un minuto tarde | Puntos flojos |
|---|---|---|---:|---:|---:|---:|---:|---|
| [IBS_US2](IBS_US2.md) | confirmada | SANA | 1.1 | +0.061 | — | 0.7 | — | t menor que 2; pierde en años pares o impares; vive de sus 10 mejores días; no le gana a otras fechas |
| [IBS_US2_1555](IBS_US2_1555.md) | otra regla que la confirmada | SANA | 1.4 | +0.051 | — | 0.7 | +0.055 | t menor que 2; vive de sus 10 mejores días; no le gana a otras fechas |
| [IBS_SESION](IBS_SESION.md) | pista de DESC; REP y HOLDOUT gastados en la canasta de 15, que no concluye | SANA | 5.7 | +0.045 | — | 1.4 | +0.048 | t menor que 2; vive de sus 10 mejores días; no le gana a otras fechas |
| [PRE_FOMC](PRE_FOMC.md) | pista de DESC | SANA | 1.7 | +0.054 | — | 1.3 | +0.052 | t menor que 2; pierde en años pares o impares; vive de sus 10 mejores días; no le gana a otras fechas |
| [C2VZ](C2VZ.md) | pista de DESC | SANA | 14.9 | +0.027 | — | 0.9 | +0.029 | t menor que 2; vive de sus 10 mejores días |
| [PANICO](PANICO.md) | no concluye en REP y HOLDOUT juntos (ya gastados); pierde ahí desde 2020 | SANA | 4.5 | +0.179 | +0.210 | 2.9 | +0.181 | ninguno |
| [DEVUELVE](DEVUELVE.md) | pista de DESC | SANA | 10.8 | +0.055 | +0.079 | 2.0 | +0.053 | t menor que 2 |
| [DEVUELVE_CON_MIEDO](DEVUELVE_CON_MIEDO.md) | pista de DESC; REP y HOLDOUT gastados en la canasta de 15, que no concluye | SANA | 4.4 | +0.107 | — | 2.3 | +0.103 | ninguno |
| [ENERGIA_AL_REVES](ENERGIA_AL_REVES.md) | pista de DESC; REP y HOLDOUT gastados en la canasta de 15, que no concluye | SANA | 3.8 | +0.042 | — | 1.7 | +0.039 | t menor que 2 |
| [REVERSION_DE_DIA](REVERSION_DE_DIA.md) | pista de DESC; REP y HOLDOUT gastados en la canasta de 15, que no concluye | SANA | 3.4 | +0.119 | +0.197 | 2.2 | +0.112 | no reproduce lo publicado |
| [NOCHE_ARRIBA](NOCHE_ARRIBA.md) | pista de DESC; REP y HOLDOUT gastados en la canasta de 15, que no concluye | SANA | 2.4 | +0.315 | +0.275 | 4.0 | +0.315 | ninguno |
| [NOCHE_ARRIBA_CON_MIEDO](NOCHE_ARRIBA_CON_MIEDO.md) | no concluye: REP y HOLDOUT juntos +0,194 R por día (p 0,12), con +0,601 en REP y −0,003 en HOLDOUT; el filtro de VIX se eligió mirando DESC | SANA | 1.6 | +0.393 | +0.387 | 3.7 | +0.394 | ninguno |
| [IBS_CON_MIEDO](IBS_CON_MIEDO.md) | pista de DESC; REP y HOLDOUT gastados en la canasta de 15, que no concluye | SANA | 2.9 | +0.200 | +0.230 | 2.7 | +0.200 | ninguno |
| [ORB_NQ](ORB_NQ.md) | a favor en HOLDOUT, al borde en REP (ya gastados) | SANA | 12.5 | +0.132 | +0.127 | 4.5 | +0.161 | ninguno |
| [ORB_NQ_DEBIL](ORB_NQ_DEBIL.md) | pista de DESC; el filtro nunca se leyó en REP ni HOLDOUT, y los de la regla sin filtro ya están gastados | SANA | 8.4 | +0.172 | — | 4.8 | +0.211 | ninguno |
| [RUPTURA_PREVIA](RUPTURA_PREVIA.md) | a favor en HOLDOUT, sin concluir en REP (ya gastados); floja desde 2025 | SANA | 9.3 | +0.327 | +0.386 | 2.9 | +0.213 | ninguno |
| [RUPTURA_PREVIA_DEBIL](RUPTURA_PREVIA_DEBIL.md) | pista de DESC; el filtro nunca se leyó en REP ni HOLDOUT, y los de la regla sin filtro ya están gastados | SANA | 6.5 | +0.492 | — | 3.6 | +0.367 | ninguno |
| [METALES_02](METALES_02.md) | pista de DESC | SANA | 8.0 | +0.024 | +0.027 | 1.6 | +0.023 | t menor que 2; pierde en años pares o impares |
| [METALES_03](METALES_03.md) | pista de DESC; REP y HOLDOUT gastados en la canasta de 15, que no concluye | SANA | 2.9 | +0.067 | +0.078 | 2.0 | +0.060 | pierde en años pares o impares |
| [YEN_PAGO](YEN_PAGO.md) | pista de DESC | SANA | 1.5 | +0.184 | +0.184 | 3.9 | +0.153 | ninguno |
| [SKEW25](SKEW25.md) | pista de DESC; REP y HOLDOUT gastados en la canasta de 15, que no concluye | SANA | 8.4 | +0.072 | +0.092 | 1.8 | +0.071 | t menor que 2 |
| [PCR30](PCR30.md) | pista de DESC; REP y HOLDOUT gastados en la canasta de 15, que no concluye | SANA | 12.5 | +0.055 | +0.049 | 2.1 | +0.053 | ninguno |
| [PRIMA_QQQ](PRIMA_QQQ.md) | pista de DESC; REP y HOLDOUT gastados en la canasta de 15, que no concluye | SANA | 15.9 | +0.108 | +0.110 | 2.1 | +0.109 | ninguno |
| [TESTIMONIO](TESTIMONIO.md) | pista de DESC; REP y HOLDOUT gastados en la canasta de 15, que no concluye | SANA | 1.1 | +0.099 | +0.113 | 1.8 | +0.097 | t menor que 2; vive de sus 10 mejores días; no le gana a otras fechas |
| [SIGUE_FED](SIGUE_FED.md) | pista de DESC; REP y HOLDOUT gastados en la canasta de 15, que no concluye | SANA | 2.6 | +0.138 | +0.141 | 1.9 | +0.136 | t menor que 2; vive de sus 10 mejores días |
| [ORO_MADRUGADA](ORO_MADRUGADA.md) | pista de DESC; REP y HOLDOUT gastados en la canasta de 15, que no concluye | SANA | 4.1 | +0.093 | +0.065 | 2.5 | +0.091 | ninguno |
| [TERCER_VIERNES](TERCER_VIERNES.md) | pista de DESC; REP y HOLDOUT gastados en la canasta de 15, que no concluye | SANA | 1.0 | +0.055 | +0.060 | 1.9 | +0.050 | t menor que 2 |
| [TESOROS_FIN_MES](TESOROS_FIN_MES.md) | pista de DESC; REP y HOLDOUT gastados en la canasta de 15, que no concluye | SANA | 0.9 | +0.154 | — | 1.6 | +0.157 | t menor que 2; vive de sus 10 mejores días |

## Con código propio (no entran en una ficha)

| Estrategia | Dónde está | Estado |
|---|---|---|
| TEMPORADA_INTL4 | `edgelab/live_swing/` | confirmada; los datos para rehacerla están en la PC |
| CRIPTO_COMBO | `edgelab/live_swing/` | confirmada; cartera de criptos, no entra en una ficha |
| CARRIL2 | `tools/forward_mensual.py` | operativa por probabilidad; no auditada acá |
| PRIMAS_CANASTA | `tools/forward_mensual.py` | operativa por probabilidad; no auditada acá |
| IBS_RETROCESO | `tools/ibs_retroceso_ejecucion_20261219.py` | pista +0,286; el límite vence 12:00 y la ficha todavía no lo sabe hacer |

## Afuera a propósito

- **Módulos T, R, Z, A20 y V:** son código con licencia de terceros: no se copian ni se portan.
- **Banda de ruido NQ:** en REP dio cero.
- **Gas, minutas de la Fed, temporada europea:** se cayeron o achicaron al corregir el rango medio.
