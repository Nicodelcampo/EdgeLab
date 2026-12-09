# MINI_BUILDER_V2_CONGELADO: resultado de la lectura informativa del HOLDOUT A5 (2026-12-09)

Estado: RESULTADO — NO_CONFIRMA (lectura informativa A6-2; apertura de la familia gastada). Pre-registro: `PREREGISTRO.md`.
Corredor: `tools/mini_builder_v2_holdout.py leer` (relanzado igual tras un reinicio del contenedor; misma semilla, apertura ya registrada).

## Frecuencia
19.727 operaciones en 51 meses con datos HOLDOUT: **387 por mes** (ES 77, NQ 216, YM 94). La estimación previa era ≈ 370 por mes.

## Lectura en dos preguntas
Lectura en dos preguntas: P1 NO_CONFIRMA (canasta −0,107 R/mes, t −0,71, p 0,76; 18/51 meses positivos; Sharpe −0,34; sin los 3 mejores
meses −0,29). P2 sin ventaja propia: el lado invertido da −0,35 (diferencia t 0,88, p 0,19) y el real queda en el percentil 60 de 20
desplazamientos de momento.

R neto por operación: ES −0,054, NQ −0,031, YM +0,014. La fricción no explica la pérdida de ES y NQ: también el bruto es ≈ 0 o negativo.

## Decisión (la del pre-registro)
El conjunto v2 congelado del Mini-Builder pasa a NO_REPETIR. Con la auditoría del descarte, el cierre es completo: ni el motor re-corrido
(Fisher 0,25) ni el conjunto v2 congelado (HOLDOUT −0,11 R/mes) tienen ventaja neta. La frecuencia alta en índices por búsqueda masiva de
firmas queda refutada en datos no usados.

Diagnóstico de grilla: no aplica — conjunto congelado; la selección v2 fue Top-30 de 6.930 por índice.
Episodios: 51 meses HOLDOUT; serie en `SERIE_HOLDOUT_MENSUAL.csv`.
Frecuencia: 387 operaciones por mes, la mayor del repo, con R neto por mes negativo: no compensa.
