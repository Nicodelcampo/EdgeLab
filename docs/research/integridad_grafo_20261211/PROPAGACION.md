# Propagación de K66–K72 por el grafo de integridad (2026-12-11)

Estado: INFORME (no cambia el registro). Generado con `python tools/grafo_integridad.py` sobre `foundation/f0b-compatibility-probe` al 2026-12-11. North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`. No se leyó ningún dato ni ningún desenlace: el grafo sale de lo que cada carpeta cita (código, datos, otras carpetas) y de los imports del código.

## Qué decide Nico (o la sesión local) con esto

- Para cada K de abajo, qué candidatas entran a `afecta` y cuáles a `revisado_no_afecta` (con el motivo) en `config/errores_afectados.json`. El informe no decide: una candidata es una carpeta que **pudo** usar lo corregido, no una que lo usó mal.
- Si se agregan los campos `codigo` y `corregido_en` propuestos abajo a K69 y K71, `tests/test_grafo_integridad.py` pasa a exigir que cada candidata quede decidida. Hasta entonces ese test se saltea.

## 1. Candidatas por código (propuesta de `codigo` y `corregido_en`)

Sólo cuentan las carpetas que corrieron con una versión del archivo **anterior** al commit del arreglo (sello del commit que agregó su RESULTADO).

### K69: fricción de 6J/USDJPY (1-dic)

Propuesta: `"codigo": ["edgelab/metasimu/datos.py", "edgelab/metasimu/datos_v2.py"]`, `"corregido_en": "ea6de4ae6"`. Comando: `python tools/grafo_integridad.py afectados --codigo edgelab/metasimu/datos.py edgelab/metasimu/datos_v2.py --corregido-en ea6de4ae6 --saltos-cita 0`.

| Carpeta | Por qué | Resultado del | Ya en `afecta` |
|---|---|---|---|
| `gen_sesion2` | usa edgelab/metasimu/datos_v2.py | 2026-12-01 | no |
| `metasimu_beta_timing_20261128` | usa edgelab/metasimu/datos.py | 2026-11-28 | no |
| `metasimu_edgelab_20261128` | usa edgelab/metasimu/datos.py | 2026-11-28 | no |
| `metasimu_v2_20261128` | usa edgelab/metasimu/datos.py (+1) | 2026-11-29 | no |
| `metasimu_v2_holdout_20261129` | usa edgelab/metasimu/datos.py (+1) | 2026-11-29 | sí |
| `motor_v3_20261130` | usa edgelab/metasimu/datos.py (+1) | 2026-11-30 | sí |
| `oro_a5_20261201` | usa edgelab/metasimu/datos_v2.py | 2026-12-01 | no |

### K71: `cargar_cme_d1_limpio` ajusta el roll (9-dic)

Propuesta: `"codigo": ["edgelab/fabrica_primas_prop.py"]`, `"corregido_en": "befb8d617"`. Comando: `python tools/grafo_integridad.py afectados --codigo edgelab/fabrica_primas_prop.py --corregido-en befb8d617 --saltos-cita 0`.

| Carpeta | Por qué | Resultado del | Ya en `afecta` |
|---|---|---|---|
| `fabrica_frecuente_prop_v4_20261206` | usa edgelab/fabrica_primas_prop.py | 2026-12-06 | no |
| `fabrica_primas_prop_20261206` | usa edgelab/fabrica_primas_prop.py | 2026-12-06 | sí |
| `fabrica_primas_prop_v2_20261206` | usa edgelab/fabrica_primas_prop.py | 2026-12-06 | sí |
| `fabrica_primas_prop_v3_20261206` | usa edgelab/fabrica_primas_prop.py | 2026-12-06 | no |
| `motor_timing_desmediado_v5_20261207` | usa edgelab/fabrica_primas_prop.py | 2026-12-07 | no |
| `simulador_unificado_prop_20261207` | usa edgelab/fabrica_primas_prop.py | 2026-12-07 | no |

Salvedad de K69: el error fue un caché (`universo_v2.npz`) no regenerado después del arreglo, así que una carpeta posterior al arreglo también pudo leer el caché viejo. El grafo ve el caché cuando la carpeta lo nombra:

- `metasimu_confianza_v3_20261201` (lee cache:universo_v2.npz, resultado del 2026-12-01)
- `metasimu_v2_20261128` (lee cache:universo_v2.npz, resultado del 2026-11-29)

K68, K70 y K72 no tienen un archivo corregido: el error es el continuo de NT8 sin ajustar el roll, y lo que alcanza está en la lista cerrada de lectores de `tests/test_k68_lectores_nonadj.py` (`config/lectores_nonadj_sin_revisar.json`). K66 se remidió en `docs/research/k66_remedicion_20261130` y no figura en el registro.

## 2. Candidatas por cita (un salto desde lo declarado)

Carpetas que citan un resultado afectado. Una cita puede ser apoyo (usa la cifra) o sólo contexto («la v2 ya se había refutado»): hay que abrirlas. Con `--saltos-cita` mayor la cadena marca medio repositorio, por eso el valor por defecto es 1.

### K68 (4 declaradas)

- `catalogo_mecanismos_v5_20261208` (cita metasimu_v2_20261128)
- `k66_remedicion_20261130` (cita metasimu_v2_holdout_20261129)
- `metasimu_beta_timing_20261128` (cita metasimu_v2_20261128)
- `metasimu_futuros_20261205` (cita metasimu_v2_holdout_20261129)
- `metasimu_futuros_d1_conectado_20261205` (cita motor_v3_20261130)
- `mini_builder_v2_holdout_20261209` (cita motor_mini_builder_20261204)
- `motor_builder_20261204` (cita metasimu_v2_holdout_20261129)
- `motor_mini_builder_intradia_20261205` (cita motor_mini_builder_20261204)
- `motor_mini_builder_k68_20261209` (cita motor_mini_builder_20261204)
- `motor_mini_builder_mejoras_20261205` (cita motor_mini_builder_20261204)
- `motor_mini_builder_transferencia_20261205` (cita motor_mini_builder_20261204)
- `motor_timing_desmediado_v5_20261207` (cita motor_v3_20261130)
- `motor_v3c_20261208` (cita motor_v3_20261130)
- `motor_v4_primas_20261205` (cita motor_v3_20261130)

### K69 (2 declaradas)

- `k66_remedicion_20261130` (cita metasimu_v2_holdout_20261129)
- `metasimu_futuros_20261205` (cita metasimu_v2_holdout_20261129)
- `metasimu_futuros_d1_conectado_20261205` (cita motor_v3_20261130)
- `motor_builder_20261204` (cita metasimu_v2_holdout_20261129)
- `motor_timing_desmediado_v5_20261207` (cita motor_v3_20261130)
- `motor_v3c_20261208` (cita motor_v3_20261130)
- `motor_v4_primas_20261205` (cita motor_v3_20261130)

### K70 (2 declaradas)

- `k66_remedicion_20261130` (cita metasimu_v2_holdout_20261129)
- `metasimu_futuros_20261205` (cita metasimu_v2_holdout_20261129)
- `metasimu_futuros_d1_conectado_20261205` (cita motor_v3_20261130)
- `motor_builder_20261204` (cita metasimu_v2_holdout_20261129)
- `motor_timing_desmediado_v5_20261207` (cita motor_v3_20261130)
- `motor_v3c_20261208` (cita motor_v3_20261130)
- `motor_v4_primas_20261205` (cita motor_v3_20261130)

### K71 (2 declaradas)

- `fabrica_frecuente_prop_v4_20261206` (cita fabrica_primas_prop_v2_20261206)
- `fabrica_primas_prop_v3_20261206` (cita fabrica_primas_prop_20261206)
- `primas_holdout_a6_20261209` (cita fabrica_primas_prop_20261206)

## 3. Vigencia de los sellos

219 de 234 carpetas tienen algún archivo de su código cambiado desde su resultado (`python tools/grafo_integridad.py vigencia`). La mayoría son cambios en bibliotecas compartidas (`preflight.py`, `holdout.py`) que no tocan la medición: el número sirve para saber qué re-ejecutar si una corrección cae en uno de esos archivos, no como alarma.

## 4. Avisos escritos

`python tools/grafo_integridad.py avisos --write` agregó el aviso estándar a los RESULTADO afectados que no mencionaban su K: K68 en `metasimu_v2_20261128`, `metasimu_v2_holdout_20261129`, `motor_v3_20261130` y `motor_mini_builder_20261204`; K70 en `metasimu_v2_holdout_20261129` y `motor_v3_20261130`; K71 en `fabrica_primas_prop_20261206` y `fabrica_primas_prop_v2_20261206`. El texto de cada resultado no cambió.
