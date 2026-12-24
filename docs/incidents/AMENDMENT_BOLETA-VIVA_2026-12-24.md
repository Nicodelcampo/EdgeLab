# Enmienda BOLETA-VIVA: leer precios de hoy para operar el Núcleo 3P (2026-12-24)

Estado: VIGENTE. Autorizada por Nico el 2026-12-24 («Permitir para la boleta»). No cambia `edgelab/holdout.py`, A4, A5 ni A6.

**Qué se permite.** Leer precios desde el 2026-10-01 sólo para dar la señal del día de `IBS_US2`, `TEMPORADA_INTL4` y `CRIPTO_COMBO`, y para controlar la ejecución.

**Qué sigue prohibido.** Elegir, ajustar o medir reglas con esos precios, calcular su resultado fuera de una lectura registrada y usarlos en cualquier otro módulo.

**Cómo se cumple.** La única puerta es `edgelab/live_swing/vivo.py`:
- sólo acepta la fecha de hoy o los 4 días previos;
- devuelve señal, último precio y ATR, nunca retornos ni series;
- calcular la señal exige historia reciente (hasta 6 meses en cripto, 3 en futuros), que se usa adentro y no se muestra;
- usa las reglas congeladas sin modificarlas;
- los cargadores de investigación siguen rechazando el tramo sellado.

El registro `docs/forward/PAPEL_NUCLEO3P.jsonl` guarda señales, precio de referencia y posiciones. No guarda resultados: medirlos es otra decisión de Nico.
