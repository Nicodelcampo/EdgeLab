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

## Ampliación del 2026-12-24: ruptura de Nueva York en papel

Autorizada por Nico el mismo día («Si», a la pregunta «¿Sumo la ruptura de Nueva York a la boleta en papel?»). Suma BTC y ETH con la regla congelada de `edgelab/live_swing/ruptura_ny.py`, **sin dinero** (peso 0).

- La boleta muestra los umbrales de la próxima sesión.
- El registro anota, de los días ya cerrados que la puerta admite, la hora y el precio de entrada y salida. No calcula el resultado.
- Rigen los mismos límites: hoy o los 4 días previos, ninguna medición ni ajuste.

## Ampliación del 2026-12-24: devolución del cierre en papel

Autorizada por Nico el mismo día («Si», a la pregunta «¿Sumo la pista de índices a la boleta de papel, sin dinero y marcando los días de PÁNICO?»). Suma NQ, ES, YM y RTY con la regla congelada de `edgelab/live_swing/devuelve_cierre.py`, **sin dinero** (peso 0).

- La boleta muestra la señal para la próxima sesión y si el día cumple PÁNICO (versión con 4 motivos de miedo en vez de 5).
- El registro anota la señal y, de los días ya cerrados que la puerta admite, el precio de entrada y salida. No calcula el resultado.
- Adentro usa 7 días de velas de 1 minuto y un año de velas de 1 hora, sólo para el ATR y la marca; no se muestran.
- Rigen los mismos límites: hoy o los 4 días previos, ninguna medición ni ajuste.
