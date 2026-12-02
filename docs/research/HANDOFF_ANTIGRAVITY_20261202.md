# Handoff a Antigravity (2026-12-02 ~13:00)

Estado: VIGENTE. Claude deja la sesión por falta de créditos; sigue el agente local de Antigravity. Rama:
`claude/vibrant-clarke-s9z6e2` (worktree `E:/EdgeLab-fabrica`). Registro completo: `docs/research/AUDITORIA_SESION_20261130_20261201.md`.

## Qué sigue corriendo solo
- **Cola SQX:** proceso `bash tools/sqx_cola.sh sqx/cola_t4_20261201.txt`. Lee el archivo línea por línea; se pueden agregar líneas al
  final.
- **Orden de lo pendiente:**
  1. placebos T4 de SI y HG;
  2. reales T5 y K03 de ORB-V2;
  3. placebos ORB-V2;
  4. CL s3–10;
  5. re-encolados: YM s2–10, RTY, NG, GC s2–10, EURUSD.
- **Guarda de memoria:** reinicia SQX si pasa los 8 GB. Antes respalda databanks de proyectos ajenos (`sqx_reiniciar.respaldar_databanks`)
  y espera a los proyectos ajenos que estén corriendo. Ojo: un proyecto de SQX que figure «corriendo» sin trabajar la bloquea hasta 6 h.

## Qué hay que hacer (antes lo hacía el chequeo de Claude)
1. **Cada pocas horas:** ver la salida de la cola. Pasa por grep: los errores aparecen como `Traceback`.
   - Re-encolar los instrumentos que terminen sin carpetas completas `sqx/fabrica/T4_<INST>_nulo_s1..s10`.
   - Ningún CSV en `trades/` puede quedar sólo con encabezado.
   - Commitear las carpetas completas más `OPS.csv.gz`/`VIVO.md` (correr `tools/sqx_vivo.py`).
2. **EURUSD:** si vuelve a fallar con `FileNotFoundError` del CSV de `NULO_H03__EURUSD__L21-63-126-252`, investigar la exportación de H03
   sobre ese placebo.
3. **Reales de T5 completos:** revisar integridad SIN mirar P&L contra `ADENDA_V5`: conteos por año, horas de entrada en NY, duraciones,
   lado y día.
   - Si está bien, encolar `tools/sqx_tanda_t5.py placebos 1 10 <INST>` para NQ, ES, CL, EURUSD, GBPUSD, USDJPY y GC.
4. **K03 de ORB-V2:** integridad contra `ADENDA_ORB_V2`.
   - Aperturas: EQ 09:30/10:00, metales 08:20/08:50, energía 09:00/09:30, FX 03:00/03:30 NY.
   - Salidas: 15:55 en EQ y 16:30 en el resto.
5. **Al cerrar los placebos de una tanda:**
   - `RESUMEN_<tanda>.md`, aplicando ADENDA_V4 §4 (excluir operaciones que cruzan huecos de datos > 72 h).
   - Correr `tools/validar_proceso_pasado.py sqx --bloques DESC --edge-max 0.07` y guardar el JSON en `validacion_proceso/`.

## Builder y robustez (nuevo)
- **BUILDER-PILOTO:** NO_CONCLUYENTE y debilitado, porque las corridas se superpusieron (ver `builder_piloto_20261201/RESULTADO.md`).
  - Siguiente: 10 placebos con presupuesto por número de candidatas, spread 2, una corrida por vez.
  - El script ya detiene los proyectos (`stop_project`); la StopCondition por tiempo de SQX NO los detiene.
- **Plantilla de robustez:** `tools/sqx_robustez.py` (preparar / correr / leer). Guía: `SQX_ROBUSTEZ_ESTANDAR.md`.
  - Todavía sin estrenar: las 8 estrategias de Nico se perdieron en un reinicio.
  - Probar primero con ejemplos de AlgoWizard o con una búsqueda nueva.
- **Marco general:** `SQX_HERRAMIENTAS_PARA_EDGELAB.md`. SQX construye y diagnostica; EdgeLab decide.

## Antes de cada push (obligatorio; el CI de la PR #203 falla si no)
Correr los regeneradores de `docs/infra/HANDOFF_SESION_LOCAL_20261130.md` línea 30: `contexto_vivo`, `remediciones`, `familias`, `docs_index`, `existente catalogo` (todos `--write`), asentar resultados nuevos en FACTORES y correr los tests de registro. La sesión de Claude no lo hizo y la sesión en la nube tuvo que arreglar el CI cada vez.

## Restricciones que siguen
- No borrar datos de SQX ni usar `execute_shell`/`run_python`.
- No tocar el holdout; rangos hasta 2026-09-29.
- No correr `fabrica_sqx.py seleccionar/rep`.
- No reparar la cadena del registro global (rota desde `0628c49c`).
- No leer `gen_indices1` ni `t-gen-i-*`.
- Commits con rutas explícitas y `git show --stat`.
