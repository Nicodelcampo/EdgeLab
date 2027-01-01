**Enfoque de Nico para cada mensaje (2026-12-29): probar y mejorar a la vez.** Mientras probás estrategias, mejorá el proyecto para que cada vez tenga más chance de encontrar ventajas netas.
1. Antes de pensar una idea: `python -m edgelab donde` (dónde hay lugar), `buscar "<idea>"` (si ya se probó) y `exige` con las horas reales. Motivo escrito y subido antes de medir.
2. Al terminar, preguntate qué trabó o hizo perder tiempo en esta tanda y dejalo resuelto en el repo: una herramienta, una guarda con su prueba o un dato. Chico y usado vale más que grande y teórico.
3. Se anota con `python -m edgelab anotar --en-curso … --sigue … --mejora …`; sin eso `tools/cierre.py` falla. Si el mensaje no pide medir nada (una pregunta, un dato), no fuerces una mejora.

4. Al retomar, usar `python -m edgelab contexto` y [sanidad de datos](docs/SANIDAD_DATOS.md). Si hay cambios de Claude o Antigravity, ejecutar `python tools/relevo.py --detalle`, revisar e integrar las mejoras pertinentes, probar y actualizar las revisiones según docs/RELEVO.md. Registrar conflictos sin sobrescribir aportes. No reabrir reservas consumidas en otra rama.
