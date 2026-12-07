# EdgeLab — Reglas Permanentes de Antigravity

> **Documento rector (North Star):** `docs/NORTH_STAR.md` — `SHA256-BODY-ABOVE`: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
> **Estado vivo compacto (arranque):** `docs/ESTADO_VIVO.md` · **Pistas y NO_REPETIR:** `docs/research/FACTORES_CON_VENTAJA.md` · **Protocolo completo:** `docs/research/LEER_ANTES_DE_CADA_CORRIDA.md` · **Módulos:** `docs/MODULES.md`.

## 1. Objetivo y Jerarquía de Decisión
Encontrar **edges netos, robustos y ejecutables en vivo** para operar cuentas propias y prop firms:
1. Expectativa económica **NETA** (después de comisiones, spread y slippage real).
2. Validez fuera de muestra (**HOLDOUT A5** y **TERMINAL** sellados).
3. Robustez estadística (BH, placebo causal, estrés `2x` de costos, consistencia mensual).
4. Ejecutabilidad real (causalidad `shift(1)`, sin overnight si es intradía prop, reglas completas SL/TP).
5. Control de riesgo (`Q_DLL`, peor racha mensual, diversificación efectiva `N_eff`).

## 2. Firewalls Duros (Fail-Closed)
- **`HOLDOUT A5` (`7 DESC / 2 REP / 3 HOLDOUT`) y `TERMINAL >= 2026-10-01` (`20261001`)**: estrictamente **SELLADOS** (`NaN` / excluidos via `edgelab.holdout`). Jamás leerlos para explorar ni seleccionar variantes; abrir holdout requiere campaña propia pre-registrada, plan de potencia `K27` y/o autorización explícita de Nico.
- **Costos canónicos únicos (`K33/K34`)**: usar `edgelab/costos.py` (`config/costos/costos_canonicos.json`). Spreads en estado `ESTIMADO` requieren `costos.estimados_permitidos("<pre-registro>")`. Nunca inventar tablas locales de costos ni transportar fricción de otro instrumento sin declararlo.
- **Exceso de caja (`K66`)**: medir ETFs y posiciones financiadas en exceso sobre tasa libre de riesgo diaria (`risk_free_dtb3_prev / 25200`).
- **Causalidad y ejecución (`K28/K36/K40`)**: señales decididas al cierre `t-1` (`shift(1)` / ventanas estrictamente `< s`). En barras intradía `M1` con SL/TP, prioridad conservadora **SL antes que TP** intrabarra (`_ejecutar_salida_k40`), y salida al `open` ante gap.

## 3. Protocolo Obligatorio Antes de Proponer o Correr
1. Leer `docs/ESTADO_VIVO.md` y revisar `PISTA_VIVA` / `NO_REPETIR` en `docs/research/FACTORES_CON_VENTAJA.md`.
2. Correr `python tools/antecedentes.py "<idea>" --familia <FAMILIA>` para listar factores relacionados.
3. Si existe un `NO_REPETIR` relacionado, el `PREREGISTRO.md` debe explicar explícitamente `Cambio respecto a falla previa:` antes de correr.
4. **K51 (pre-registro antes de correr)**: commitear `docs/research/LINAJES.jsonl` + `PREREGISTRO.md` (validado con `edgelab.research.preflight.validar_preregistro(...) == []`), luego registrar pruebas con `python tools/registro_global.py preregistrado ...` **antes** de ejecutar el script.

## 4. Higiene de Código, Push y Respuesta
- **Cero `matplotlib` en `edgelab/` o `tools/`**: `tests/test_dependencias_lock.py` falla si se importan dependencias fuera del lock.
- **Registrar archivos nuevos** en `config/modules.json` y verificar siempre con `pytest` + `python tools/check_modules.py` (`0 problemas`) + `python tools/existente.py catalogo --write` + `python tools/docs_index.py --write`.
- **Nunca commitear** `data/` ni artefactos locales (`sqx/fabrica/motor_builder/*XAUUSD*`). Antes de `git push origin fabrica-sqx-local:claude/vibrant-clarke-s9z6e2`, hacer `git fetch origin` e integrar commits automáticos de CI (`FACTORES.jsonl`, refactors, índices).
- Cerrar toda entrega de research con **`**Aporte al referente:** ...`**.
