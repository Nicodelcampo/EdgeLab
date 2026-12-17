---
name: edgelab-protocolo-corrida
description: >-
  Runbook completo para diseñar, pre-registrar, verificar y publicar campañas EF2/EF3 en EdgeLab
  (LINAJES, PREREGISTRO, registro_global, check_modules y merge con CI antes de push). Activar
  cuando el usuario pida crear, validar o lanzar una nueva hipótesis o campaña de research en EdgeLab.
---

# EdgeLab — Protocolo de Corrida EF2/EF3

> **Camino corto (2026-12-16), reemplaza los pasos manuales equivalentes de abajo:** `python -m edgelab inicio` → `buscar "<idea>"` → `nueva-campana` →
> `bloquear` → `puerta <id>` → correr (deja `RESULTADO.json`) → `cerrar <id>` (crea `LECTURA.json`) → completar la lectura → `cerrar <id> --commit`.
> Para cuentas prop por saldo: `python -m edgelab cuenta`. El detalle de abajo explica qué exige cada compuerta.

## 1. Pre-flight (obligatorio antes de escribir código)
1. Leer `docs/ESTADO_VIVO.md` (`<= 150` líneas) y consultar `docs/research/FACTORES_CON_VENTAJA.md`.
2. Ejecutar búsqueda de antecedentes:
   ```powershell
   python tools/antecedentes.py "<palabras clave>" --familia <NOMBRE_FAMILIA>
   ```
3. Confirmar que el diseño no repite ningún `NO_REPETIR` sin un cambio económico explícito, y que mantiene `HOLDOUT A5` y `TERMINAL >= 2026-10-01` estrictamente sellados (`NaN`).

## 2. Pre-registro y Conteo K51 (commit antes de correr)
1. Agregar línea JSONL en `docs/research/LINAJES.jsonl` con `familia`, `padres`, `n_efectivo_heredado: "bruto"` y `justificacion`.
2. Crear `docs/research/<campania>/PREREGISTRO.md` copiando la estructura vigente de `docs/research/fabrica_frecuente_prop_v4_20261206/PREREGISTRO.md`, incluyendo:
   - `Estado: PRE-REGISTRO — Etapa EF2/EF3` y frontera `HOLDOUT A5` / `>= 2026-10-01` sellada;
   - `North Star sha256 16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`;
   - `Cambio respecto a falla previa:`, `Antecedentes:`, `Lectura previa:`, `Potencia previa:`, `Diagnóstico de mecanismo:`;
   - `Pruebas BH (q <= 0,10):` y `Criterio de confirmación (CONFIRMA):`;
   - Secciones `## Justificación económica` y `## Cómo podría refutarse`.
3. Validar formato (sin exigir commit aún) y commitear solo pre-registro + linaje:
   ```powershell
   python -c "from pathlib import Path; from edgelab.research.preflight import validar_preregistro; e = validar_preregistro(Path('docs/research/<campania>/PREREGISTRO.md'), exigir_commit=False); print(e); assert not e"
   git add docs/research/LINAJES.jsonl docs/research/<campania>/PREREGISTRO.md
   git commit -m "<FAMILIA>: pre-registro ..."
   python tools/registro_global.py preregistrado <campania> <FAMILIA> <N_PRUEBAS> docs/research/<campania>/PREREGISTRO.md
   ```

## 3. Implementación, Registro Modular y Pruebas
- Módulo bajo `edgelab/` + runner en `tools/` + tests unitarios obligatorios de causalidad/invariantes en `tests/research/`.
- Prohibido importar `matplotlib` en `edgelab/` o `tools/`.
- Registrar los `.py` nuevos y sus tests dentro de `config/modules.json` (ej. módulo `fabrica-bloques`).
- Correr primero el test unitario nuevo; luego ejecutar el runner para generar `RESULTADO.md`, `RESULTADO.json` y `SERIES_DESC_REP.csv.gz`.

## 4. Verificación Final y Push Seguro (con CI en origen)
1. Correr tests nuevos + guardas globales + regeneración de índices:
   ```powershell
   pytest tests/research/<nuevo_test>.py tests/test_guardas_principiante_20261117.py tests/test_dependencias_lock.py tests/test_parametros_por_defecto.py tests/test_holdout_unico.py -q
   python tools/check_modules.py
   python tools/existente.py catalogo --write
   python tools/docs_index.py --write
   ```
2. Verificar `git fetch origin` antes de pushear: si `origin/claude/vibrant-clarke-s9z6e2` avanzó con commits de CI (`FACTORES.jsonl`, refactors, índices), commitear selectivamente (nunca `data/` ni `*XAUUSD*`), hacer `git merge --no-edit origin/claude/vibrant-clarke-s9z6e2`, re-verificar `pytest` + `check_modules.py` + índices si hubo cambios, y recién entonces `git push origin fabrica-sqx-local:claude/vibrant-clarke-s9z6e2`.
