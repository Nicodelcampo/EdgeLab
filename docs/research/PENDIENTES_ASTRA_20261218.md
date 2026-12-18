# Pendientes de la sesión de Astra (Codex) al quedarse sin créditos

Estado: PENDIENTE (2026-12-18). Rama `codex/trz-motor`, sin integrar a `foundation/f0b-compatibility-probe`.

Claude sólo commiteó lo que Astra dejó sin commitear y corrió los tests; no cambió código ni decidió nada.

## Hecho por Astra (en esta rama)
- `docs/cartera/IDENTIDAD_TRZ.md`: qué versión de T, R y Z respalda cada evidencia; corrección del motivo de retiro de B en `docs/CURRENT.md` y `tools/canastas_vigentes.py`.
- `tools/cartera_lucid.py`: tope de micros respetado (planes fijos que no entran quedan como inviables), caída máxima que cuenta la pérdida inicial, exposición neta por instrumento además de la bruta, salida nueva `PLANES_v2.json`.
- `tools/ibs_cuenta_lucid_20261217.py`: informa si sumar IBS cambia los pesos de la cartera base; salida `RESULTADO_v2.json`.
- `edgelab/research/lente_direccional.py`: señal disponible a un minuto dado (`disponible_ny`), base en ese minuto, víspera correcta para el gap.
- `edgelab/research/fill_pasivo.py`: `auditar_orden` (toque, penetración de 1 tick, sin cobertura).
- `edgelab/research/generador_viable.py`: rechaza condiciones o filtros posteriores a la entrada, calcula el estado sólo dentro de bloques permitidos, no reetiqueta fechas por calibración, `agrupar` exige G3.
- Tests nuevos: `test_lucid_integridad.py`, `test_lente_disponibilidad.py`, `test_motor_fuentes.py`, ampliación de `test_fill_pasivo.py`.

## Pendiente (requiere criterio, para Astra o quien siga)
1. Terminar la corrección del generador (quedó "en curso"): revisar si los cambios en `eventos_de` alteran campañas históricas que lo usan (`tools/tablas.py`, `tools/proceso_generador.py`, `edgelab/research/gen/*`) y decidir si hay que re-correrlas.
2. Volver a correr `cartera_lucid simular` e `ibs_cuenta_lucid` con el simulador corregido y comparar con las cifras viejas (PLANES.json, RESULTADO.json).
3. Paridad T/R/Z contra NinjaTrader (contrato, sesión, instante, lado, cantidad), según `IDENTIDAD_TRZ.md`.
4. Lente direccional sobre Franklin (10:00) y SOM (09:35) con `disponible_ny`, con pre-registro propio.
5. Ejecución pasiva con ticks reales usando `auditar_orden`.
6. Mejorar el motor/generador de estrategias (pedido de Nico: el valor está en la fuente de estrategias).
7. Integrar la rama a `foundation/f0b-compatibility-probe` cuando lo anterior esté revisado.
