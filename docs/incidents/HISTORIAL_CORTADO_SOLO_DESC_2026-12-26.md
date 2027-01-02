# El motor de fichas cortaba el historial y, cruzando días, contaba de más las que salían rápido
Estado: CORREGIDO en `edgelab/sdk` con permiso de Nico (2026-12-26). ABIERTO: qué hacer con lecturas viejas de IBS_US2.

## 1. Historial cortado
- **Qué pasaba.** Los bloques son meses salteados. Con sólo DESC, los promedios de 20 sesiones no existían al empezar cada racha y se perdían 4.585 operaciones de 23 reglas (`docs/research/historia_oculta_20261226/EXPLORACION.md`).
- **Arreglo.** `senales.cargar_con_pasado` carga todo lo anterior al sellado como pasado y anota qué bloque se pidió; `fichas.operar` devuelve sólo ese bloque. TERMINAL no se carga. Lo usan `explorar`, `armar`, `confirmar`, `estrategias` y `filtros`.
- **Control.** Las 24 fichas con datos dan las mismas 141.213 filas que la medición independiente de `historia_oculta_20261226`, 0 distintas (antes del arreglo 2).

## 2. Elegir por cuándo salió
- **Qué pasaba.** En las reglas que cruzan días, una operación contaba sólo si alcanzaba a salir antes del fin del bloque o del cambio de contrato. Las que salen rápido son las ganadoras: el filtro usaba el resultado.
- **Arreglo.** Se decide el día de la señal, con el calendario: tiene que caber entera (`tope` sesiones). Prueba: `test_varios_dias_no_elige_por_cuando_salio`.

| Regla, DESC, neto R por operación | Con el defecto | Sin cruce de bloque | Sin ninguno |
|---|---:|---:|---:|
| IBS_US2 | +0,172 (251) | +0,096 (190) | +0,061 (163) |
| IBS_US2_1555 | +0,108 (295) | +0,080 (233) | +0,051 (197) |
| IBS_CON_MIEDO | +0,242 (495) | +0,202 (443) | +0,175 (389) |
| NOCHE_ARRIBA | +0,292 (372) | +0,255 (342) | +0,279 (317) |
| TESOROS_FIN_MES | +0,154 (127) | +0,154 (127) | +0,154 (127) |

La tabla filtra las operaciones ya hechas; el motor corregido además libera los días que ocupaban las descartadas, y por eso las hojas de `docs/estrategias/` difieren un poco.

## A qué alcanza
- **IBS_US2, núcleo de la cartera.** `tools/evaluar_holdout_a6_ibs_donch.py` (línea 108) y `tools/evaluar_holdout_a6_div_ort.py` (línea 457) usan el mismo criterio con tope de 10. Su confirmación en HOLDOUT está inflada en una medida que no se conoce. No se recalculó: tocar una lectura de HOLDOUT lo decide Nico.
- **Canasta de 15 en REP y HOLDOUT.** Tres patas cruzan días. Dio NO_CONCLUYE y dos de las tres estaban infladas en DESC, así que la conclusión no cambia; no se recalcula.
- **Otras reglas IBS y Donchian** medidas con «entra y sale en el mismo bloque»: hay que suponer el mismo defecto hasta remedirlas.
- Las reglas de un solo día no tienen el defecto 2.
- **Sin cambiar:** `edgelab/sinapsis/neuronas.py`, `edgelab/research/movimiento_costo.py`, `edgelab/research/lente_direccional.py` y herramientas viejas siguen cargando sólo el bloque pedido.
