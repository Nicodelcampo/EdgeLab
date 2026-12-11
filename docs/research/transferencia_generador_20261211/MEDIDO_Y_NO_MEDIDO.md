# TRANSFERENCIA_GENERADOR: registro MEDIDO / NO MEDIDO

Se actualiza en el mismo commit que cada resultado de la familia (`docs/DOCUMENTATION_PROTOCOL.md`). Sólo se agrega.

## 1. MEDIDO
| Fecha | Qué | Datos | Resultado | Documento |
|---|---|---|---|---|
| 2026-12-11 | TESOROS_FIN_MES_LARGO congelada en ES NQ YM RTY EMD 6E 6B GC SI HG CL NG (canasta) | M1 NT8, DESC A5, 2006-01 → 2026-07 | NO_GANA, EXPOSICION → DESCARTAR | [RESULTADO.md](RESULTADO.md) |
| 2026-12-11 | PRE_FOMC congelada en ZN ZB 6E 6B SI HG CL NG (canasta) | M1 NT8, DESC A5, 2008-01 → 2026-07 | NO_CONCLUYENTE, ACIERTO → FORWARD_REGLA | [RESULTADO.md](RESULTADO.md) |
| 2026-12-11 | N efectivo y ganancia de varianza de cada canasta | igual | 4,37 / 2,34 × y 5,03 / 3,47 × | [RESULTADO.md](RESULTADO.md) §3 |

## 2. NO MEDIDO
| Qué | Por qué no | Cuándo |
|---|---|---|
| Meses REP de estas 2 canastas | Reservados como réplica de la familia; se abren con su propio pre-registro | Réplica de PRE_FOMC si se decide (TESOROS quedó descartada) |
| Meses HOLDOUT y TERMINAL | Gobernanza A5/A4 | Apertura única por familia, con plan de potencia |
| Otros mecanismos del libro (`config/cartera/edges_probables.json`) | Esta prueba fijó 2 | Próximo lote del generador, transfiriendo por clase |
| Lado opuesto de TESOROS en renta variable y metales | Sería elegir por el resultado de esta corrida | Sólo con un mecanismo propio pre-registrado y datos que no sean estos |
| Mercados por separado como pruebas | La prueba es la canasta; por mercado es descriptivo | No se nomina ninguno por su máximo |
| Costo micro y estrés 2 × | El pre-registro fijó la fricción base de `costos.py` | Con el forward |

## Diagnóstico de tasa base (TASA_BASE_TRANSFERENCIA.md)
| | Qué |
|---|---|
| MEDIDO | Tasa base de transferencia desde FACTORES.jsonl: 5 de 12 dentro de la clase, 0 de 6 entre clases; cola del libro cotejada contra NO_REPETIR (vacía) |
| NO MEDIDO | Ninguna transferencia nueva: el lote CARRIL2, C2VZ_GLOBEX, FXF3 no se corrió porque choca con antecedentes NO_REPETIR |
