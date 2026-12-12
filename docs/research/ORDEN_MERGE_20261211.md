# Orden de merge de los PR abiertos del 2026-12-11

Estado: PROPUESTA (no se mergeó nada). Fecha: 2026-12-11. Base `foundation/f0b-compatibility-probe` en `586492ce8`. Los conflictos salen de unir las ramas de verdad en una copia local descartable (nada se empujó), con las puntas de abajo. Si una rama recibe commits nuevos, volver a simular con el mismo método (§6).

| PR | Rama | Punta | Qué trae |
|---|---|---|---|
| #209 | `claude/integridad-docs-doctrina-20261211` | ver el PR | grafo de integridad, índices por script, documentos rectores, doctrina, y el arreglo de §2 |
| #206 | `claude/archivo-ramas-20261211` | `df78177c5` | registro del archivo de 109 ramas y `borrar.sh` (no borra nada al mergear) |
| #210 | `claude/banco-plantado-20261211` | `8a1986222` | banco de señales plantadas, primas y metamodelo |
| #212 | `claude/banco-generadores-20261211` | `303caa2a8` | Mini-Builder y SQX sobre el banco, metamodelo sin fricción (parte del primer commit del #210) |
| #207 | `claude/forward-eproceso-motor-20270101` | `86923c413` | forward diario sellado, e-proceso, motor del 1 de enero |
| #211 | `claude/generador-ronda2-20261211` | `4aafbe33d` | asignador de presupuesto, tasa base v2, evaluador, decisiones del banco |
| #205 | `claude/generador-transferencia-20261211` | `b4e0ef898` | generador por transferencia, corredor y pre-registro |

## 1. Orden recomendado

**#209 → #206 → #210 → #212 → #207 → #211 → #205**

Lo primero a resolver es mergear el #209: trae `.gitattributes` con las reglas de unión de los registros y `tools/unir_registros.py`. Git lee esas reglas del árbol en el que se une, así que sólo valen para los merges que vienen **después** del #209. Con el #209 primero, de los siete merges cinco salen limpios y los otros dos se resuelven con un comando, salvo una línea a mano en el #205.

| Paso | PR | Conflictos previstos | Cómo se resuelven |
|---|---|---|---|
| 1 | #209 | ninguno | — |
| 2 | #206 | ninguno | — |
| 3 | #210 | ninguno | — |
| 4 | #212 | ninguno (comparte archivos del banco con el #210, pero sobre el mismo primer commit) | — |
| 5 | #207 | ninguno (es el primero que agrega filas al registro global) | — |
| 6 | #211 | `TRIAL_REGISTRY_GLOBAL.jsonl` (FACTORES.jsonl y `tools/familias.py` se unen solos) | `python tools/unir_registros.py resolver` (re-encadena sus 3 filas detrás de las del #207) |
| 7 | #205 | `TRIAL_REGISTRY_GLOBAL.jsonl`, `FACTORES_CON_VENTAJA.md`, `tools/familias.py` | en `tools/familias.py` quedarse con la línea ya mergeada (`git checkout --ours -- tools/familias.py`: hace lo mismo que la del #205); después `python tools/unir_registros.py resolver`, que re-encadena el registro y regenera los índices |

El #205 va último porque es el único con una línea de código en conflicto: tres hilos arreglaron por separado la misma línea de `tools/familias.py` (la que se caía con las 4 entradas mal formadas de FACTORES). El #209 usa exactamente la misma línea que el #211, así que entre ellos no hay conflicto; la del #205 dice lo mismo con otra sintaxis.

Órdenes simulados que salen peor: con #205 o #211 antes del #209, FACTORES.jsonl, FACTORES_CON_VENTAJA.md y `tools/familias.py` chocan en cada merge siguiente, porque las reglas de unión todavía no están en el árbol.

## 2. Por qué se rompían los tests de FACTORES entre ramas (arreglado en el #209)

1. **Líneas escritas a mano con otro formato.** Cuatro entradas del 9 al 11 de diciembre (`F-ATH-MESETAS-20261209`, `F-IBS-ORO-EURO`, `F-IBS-DIA-COMPLETO`, `F-FF1-LETF-CIERRE`) entraron a la base con `resumen`/`fuente` en vez de `efecto`/`evidencia` y con el estado `MEDIDO`, que no existe. Toda rama nacida de la base heredaba el `KeyError: 'evidencia'` de `test_factores` (es lo que hace fallar al #211). El #209 agrega una entrada nueva con `reemplaza` para cada una (`…-B`); las líneas viejas no se tocan.
2. **Dos ramas agregan al final del mismo registro.** Git marca conflicto aunque las dos líneas tengan que quedar. `FACTORES.jsonl` pasa a unirse por líneas (`merge=union`, sin configurar nada).
3. **El registro global de pruebas está encadenado por hash.** Cada fila guarda el hash de la anterior; dos ramas que agregan en paralelo apuntan al mismo `prev` y pegarlas una debajo de otra rompe la cadena. `tools/unir_registros.py` toma las filas de un lado y vuelve a encadenar las del otro con `TrialRegistry` (mismo cuerpo, `prev` y `hash` recalculados). Las filas de la base no cambian. Una misma campaña con dos números distintos de pruebas no se une: queda para decidir.
4. **Los documentos generados** (FACTORES_CON_VENTAJA.md, FAMILIAS.md, ESTADO_VIVO.md, INDEX.csv) no se unen a mano: el resolver toma uno de los lados y corre `python tools/indices.py --write`. El CI del #209 ya falla si quedan desactualizados.

Guardas nuevas para lo que la unión por líneas no ve: `test_factores` nombra la entrada y el campo que falta en vez de caerse con `KeyError`; `test_ninguna_entrada_se_reemplaza_dos_veces` frena dos correcciones paralelas de la misma entrada y los ids repetidos; `test_el_registro_global_real_esta_encadenado` frena una cadena rota.

**Botón de GitHub:** no corre drivers de merge y no hay garantía de que respete `merge=union`. Para que lo de arriba funcione, el merge se hace con `git merge` en una copia local (la sesión local de Nico es la única que escribe en `foundation`). Opcional, para que git re-encadene solo sin el comando: `git config merge.registro_encadenado.driver "python tools/unir_registros.py driver %O %A %B %P"`.

## 3. Lo que cada PR tiene que corregir aunque se una limpio

Con los siete unidos en el orden de §1, estos tests fallan por contenido de una rama (no por el merge):

- **#211:** `docs/research/generador_ronda2_20261211/` tiene RESULTADO y no está en FACTORES.jsonl (test de cierre de ciclo; hoy no se ve porque el test se cae antes por las 4 entradas viejas). Además `edgelab/generador_prior/concentracion.py` (`Q_RECORTE`) y `presupuesto.py` (`DEFLACTOR`, 3 funciones) usan constantes como valor por defecto de un parámetro (`test_parametros_por_defecto`); falla también con la rama sola.
- **#205:** sus carpetas `transferencia_generador_20261211` y `literatura_subasta_tesoro_20261211` alcanzan el código corregido por K69 y por K71. El #209 ya las deja decididas en `revisado_no_afecta` de los dos (corrieron el 11, después de los arreglos `ea6de4ae6` del 1 de diciembre y `befb8d617` del 9), así que el test del grafo no depende del orden.
- **#205 y #211 midieron el mismo mecanismo** (el ciclo de subastas del Tesoro) por separado: familias `SUBASTA_TESORO` y `SUBASTAS_TESORO`, 2 pruebas cada una, y dos entradas NO_REPETIR (`F-SUBASTA-TESORO-24H`, `F-SUBASTAS-TESORO-CICLO`). No chocan y los dos desenlaces coinciden. Contar las pruebas dos veces es conservador para la multiplicidad, y el registro sólo se agrega, así que no se borra ninguna; conviene que la próxima indagación de esa familia cite las dos carpetas.
- **#207:** `subir_desarrollo_kaggle.py` y `motor_v3c_regenerar_20270101.py` usan el `universo_v2.npz` local sin comprobar que sea posterior a `ea6de4ae6` (K69). Verificar la fecha del caché antes de correrlos.
- **#206:** mergearlo sólo agrega el registro. Correr `borrar.sh` borra ramas del remoto: es decisión de Nico, y 38 de esas ramas cerrarían PR abiertos.
- **#210 y #212:** el #212 parte del primer commit del #210 pero no tiene el segundo (sin scipy). Mergear el #210 antes deja los dos; en el orden inverso también sale limpio.

## 4. Fallas que ya vienen de la base

No las causa ningún PR de hoy y siguen después de unir los siete: `test_lectura_a1_activa`, `test_auditoria_patrones` (`tools/kaggle_grilla/cripto_terminal_main.py:62`), `test_autopilot` (3), `test_diagnostico_obligatorio`, `test_frecuencia_obligatoria`, `test_k68_lectores_nonadj`, `test_gobernanza_20261118` (3).

## 5. Resultado de la simulación completa (orden de §1)

Los siete unidos: `python tools/indices.py --check` sin desactualizados; `test_factores`, `test_unir_registros`, `test_indices`, `test_grafo_integridad`, `test_errores_afectados`, `test_north_star_hash` en verde salvo los dos tests del #211 de §3 (cierre de ciclo y parámetros por defecto); la cadena de `TRIAL_REGISTRY_GLOBAL.jsonl` válida con 915 filas. Los tests que necesitan numba no se corrieron en la copia local; los corre el CI de cada PR.

## 6. Cómo repetir la simulación

En una copia local descartable: `git worktree add --detach /tmp/sim <base>`, y en ella `git merge <rama>` en el orden de §1; ante un conflicto, `python tools/unir_registros.py resolver` y, si queda algo a mano, resolverlo y `git commit`. No se empuja nada desde ahí.

Aporte al referente: ordena la integración del trabajo del día sin perder ninguna entrada de los registros de pruebas y de factores, que son los que cuentan la multiplicidad y lo aprendido.
