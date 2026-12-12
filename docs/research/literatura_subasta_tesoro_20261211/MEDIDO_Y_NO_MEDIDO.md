# SUBASTA_TESORO: registro MEDIDO / NO MEDIDO

Se actualiza en el mismo commit que cada resultado de la familia (`docs/DOCUMENTATION_PROTOCOL.md`). Sólo se agrega.

## 1. MEDIDO
| Fecha | Qué | Datos | Resultado | Documento |
|---|---|---|---|---|
| 2026-12-11 | SUBASTA_PRE_CORTO congelada (corto 13:00 de la sesión previa a la racha → 13:00 del día de la primera subasta), canasta ZN ZB | M1 NT8, DESC A5, 2006-01 → 2026-09 | NO_GANA, EXPOSICION → DESCARTAR | [RESULTADO.md](RESULTADO.md) |
| 2026-12-11 | SUBASTA_POST_LARGO congelada (largo 13:00 del último día de la racha → 13:00 de la sesión siguiente), canasta ZN ZB | igual | NO_CONCLUYENTE, ACIERTO → FORWARD_REGLA mecánico; la cláusula de fin de mes lo atribuye al fin de mes | [RESULTADO.md](RESULTADO.md) §2–3 |
| 2026-12-11 | Separación fin de mes / resto por mercado | igual | POST: ZN +9,3 / −2,6 pb, ZB +4,6 / −0,7 pb neto | [RESULTADO.md](RESULTADO.md) §2 |
| 2026-12-11 | N efectivo de la canasta | igual | 1,09 en las dos piernas | [RESULTADO.md](RESULTADO.md) |

## 2. NO MEDIDO
| Qué | Por qué no | Cuándo |
|---|---|---|
| Meses REP | Reservados como réplica de la familia | No se abren: no hay candidata propia de subasta |
| Meses HOLDOUT y TERMINAL | Gobernanza A5/A4 | Apertura única por familia, con plan de potencia |
| t del bruto fuera de fin de mes | El CSV de eventos quedó en la salida de Kaggle y el proxy no deja bajarlo; la tabla da sólo una aproximación | Con `tools/datos.py` o la página del notebook, como descriptivo |
| Variantes «sólo fuera de fin de mes» o «sólo en fin de mes» | Se elegirían mirando este resultado | Sólo con un mecanismo propio pre-registrado y datos que no sean estos |
| Subastas de letras (bills) y TIPS | El pre-registro fijó las de cupón nominal | Si un lote del generador lo justifica por potencia |
| Costo micro y estrés 2 × | El pre-registro fijó la fricción base | No aplica: ninguna pierna pasa a forward propio |
| Encogimiento por mercado de `medir_mecanismo` | El script copia una versión recortada (una sola clase, nada que encoger) | No aplica con una clase |
