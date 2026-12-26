# Estrategias con alguna ventaja, armadas con piezas y auditadas

Estado: VIGENTE (GENERADO por `python -m edgelab estrategias --write`)

«Sana» quiere decir bien construida: no mira el futuro, cada operación se rehízo desde las velas y los datos están. **No quiere decir que gane.** Todo en DESC, neto en R por operación.

| Estrategia | Evidencia | Construcción | Ops/mes | Neto | Publicado | t | Un minuto tarde | Puntos flojos |
|---|---|---|---:|---:|---:|---:|---:|---|
| [IBS_US2](IBS_US2.md) | confirmada | SANA | 1.7 | +0.221 | — | 2.7 | — | no le gana a otras fechas |
| [IBS_US2_1555](IBS_US2_1555.md) | otra regla que la confirmada | SANA | 2.0 | +0.128 | — | 1.9 | +0.130 | t menor que 2; no le gana a otras fechas |
| [IBS_SESION](IBS_SESION.md) | pista de DESC; REP y HOLDOUT gastados en la canasta de 15, que no concluye | SANA | 6.5 | +0.072 | — | 1.9 | +0.074 | t menor que 2 |
| [PRE_FOMC](PRE_FOMC.md) | pista de DESC | SANA | 2.2 | +0.052 | — | 1.2 | +0.051 | t menor que 2; pierde en años pares o impares; vive de sus 10 mejores días; no le gana a otras fechas |
| [C2VZ](C2VZ.md) | pista de DESC | SANA | 17.8 | +0.035 | — | 1.1 | +0.035 | t menor que 2; vive de sus 10 mejores días |
| [PANICO](PANICO.md) | no concluye en REP y HOLDOUT juntos (ya gastados); pierde ahí desde 2020 | SANA | 4.6 | +0.201 | +0.210 | 2.8 | +0.204 | ninguno |
| [DEVUELVE](DEVUELVE.md) | pista de DESC | SANA | 10.3 | +0.068 | +0.079 | 1.8 | +0.066 | t menor que 2 |
| [DEVUELVE_CON_MIEDO](DEVUELVE_CON_MIEDO.md) | pista de DESC; REP y HOLDOUT gastados en la canasta de 15, que no concluye | SANA | 4.0 | +0.140 | — | 2.2 | +0.134 | ninguno |
| [ENERGIA_AL_REVES](ENERGIA_AL_REVES.md) | pista de DESC; REP y HOLDOUT gastados en la canasta de 15, que no concluye | SANA | 4.5 | +0.045 | — | 1.7 | +0.042 | t menor que 2 |
| [REVERSION_DE_DIA](REVERSION_DE_DIA.md) | pista de DESC; REP y HOLDOUT gastados en la canasta de 15, que no concluye | SANA | 3.4 | +0.192 | +0.197 | 2.8 | +0.187 | ninguno |
| [NOCHE_ARRIBA](NOCHE_ARRIBA.md) | pista de DESC; REP y HOLDOUT gastados en la canasta de 15, que no concluye | SANA | 2.6 | +0.317 | +0.275 | 3.5 | +0.318 | ninguno |
| [IBS_CON_MIEDO](IBS_CON_MIEDO.md) | pista de DESC; REP y HOLDOUT gastados en la canasta de 15, que no concluye | SANA | 4.1 | +0.256 | +0.230 | 3.4 | +0.255 | ninguno |
| [ORB_NQ](ORB_NQ.md) | a favor en HOLDOUT, al borde en REP (ya gastados) | SANA | 14.8 | +0.124 | +0.127 | 3.7 | +0.145 | ninguno |
| [RUPTURA_PREVIA](RUPTURA_PREVIA.md) | a favor en HOLDOUT, sin concluir en REP (ya gastados); floja desde 2025 | SANA | 11.2 | +0.386 | +0.386 | 3.0 | +0.256 | ninguno |
| [METALES_02](METALES_02.md) | pista de DESC | SANA | 8.8 | +0.030 | +0.027 | 1.7 | +0.031 | t menor que 2; pierde en años pares o impares |
| [METALES_03](METALES_03.md) | pista de DESC; REP y HOLDOUT gastados en la canasta de 15, que no concluye | SANA | 3.1 | +0.080 | +0.078 | 2.0 | +0.076 | pierde en años pares o impares |
| [YEN_PAGO](YEN_PAGO.md) | pista de DESC | FALTA DATO | — | — | — | — | — | falta 6J_M1_nonadj_utc.parquet |
| [SKEW25](SKEW25.md) | pista de DESC; REP y HOLDOUT gastados en la canasta de 15, que no concluye | SANA | 11.0 | +0.092 | +0.092 | 2.2 | +0.090 | ninguno |
| [PCR30](PCR30.md) | pista de DESC; REP y HOLDOUT gastados en la canasta de 15, que no concluye | SANA | 14.5 | +0.051 | +0.049 | 1.7 | +0.050 | t menor que 2; no le gana a otras fechas |
| [PRIMA_QQQ](PRIMA_QQQ.md) | pista de DESC; REP y HOLDOUT gastados en la canasta de 15, que no concluye | SANA | 19.1 | +0.127 | +0.110 | 2.3 | +0.128 | ninguno |
| [TESTIMONIO](TESTIMONIO.md) | pista de DESC; REP y HOLDOUT gastados en la canasta de 15, que no concluye | SANA | 1.3 | +0.113 | +0.113 | 1.9 | +0.111 | t menor que 2; vive de sus 10 mejores días; no le gana a otras fechas |
| [SIGUE_FED](SIGUE_FED.md) | pista de DESC; REP y HOLDOUT gastados en la canasta de 15, que no concluye | SANA | 3.3 | +0.141 | +0.141 | 1.8 | +0.138 | t menor que 2; vive de sus 10 mejores días |
| [ORO_MADRUGADA](ORO_MADRUGADA.md) | pista de DESC; REP y HOLDOUT gastados en la canasta de 15, que no concluye | SANA | 4.6 | +0.065 | +0.065 | 1.6 | +0.064 | t menor que 2; vive de sus 10 mejores días |
| [TERCER_VIERNES](TERCER_VIERNES.md) | pista de DESC; REP y HOLDOUT gastados en la canasta de 15, que no concluye | SANA | 0.7 | +0.054 | +0.060 | 1.4 | +0.047 | t menor que 2; vive de sus 10 mejores días |
| [TESOROS_FIN_MES](TESOROS_FIN_MES.md) | pista de DESC; REP y HOLDOUT gastados en la canasta de 15, que no concluye | SANA | 1.3 | +0.154 | — | 1.6 | +0.157 | t menor que 2; vive de sus 10 mejores días |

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
