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

## Ampliación del 2026-12-28: T en NQ con uno o dos micros

Autorizada por Nico el mismo día («Armá la boleta de T»). Suma la regla congelada de `docs/research/t_siete_causas_20261228/`: dos micros con siete causas o más, uno el resto. No manda órdenes; el dinero real lo decide Nico.

- `python tools/boleta_t.py` da la señal de la sesión de hoy; `--esperar` avisa cuando aparece la entrada o se mueve el stop.
- Adentro usa las velas de NQ posteriores al 2026-10-01 que el módulo necesita como pasado (120 aperturas, 21 cierres y su modelo trimestral). Quedan en `data/vivo_t/`, fuera del repo, y no se muestran.
- Yahoo da los futuros con unos 10 minutos de demora. En DESC, entrar 11 minutos tarde con la misma salida dejaba +0,067 rangos los días de siete causas o más (a tiempo, +0,078) y +0,033 en total (+0,038). Después de 30 minutos la boleta dice que no se entre.
- No opera en media rueda, feriado, cambio de contrato ni el día siguiente, igual que en la medición.
- No calcula resultados. El último holdout de T sigue siendo una lectura aparte, desde el 2026-10-01.
- Al probarla se repitió la sesión del 2026-12-23 y se vio la entrada de las 10:15 (5 causas) y que ya estaba cerrada a las 10:20. No se usó para nada.

## Ampliación del 2026-12-28: R y Z al lado de T

Autorizada por Nico («Si dale», a sumar R y Z a la boleta). `tools/boleta_t.py` muestra por defecto la canasta T+R+Z, un micro de NQ cada una; `--solo-t` deja a T sola con sus causas.

- Rigen los mismos límites que para T: precios desde el 2026-10-01 sólo como pasado del indicador y para la señal de hoy, sin resultados ni ajustes.
- R y Z se calculan con los módulos sin modificar. Coinciden con la medición en 256 consultas con operación y 80 sin operación, todas en DESC. Z se conoce antes de la apertura (110 de 110).
- Con los 10 minutos de demora de Yahoo, en DESC desde 2020, R deja 200 USD por operación en vez de 230 y Z 95 en vez de 123. Z se puede entrar a mano a las 9:31, porque queda armada antes. Pasados 30 minutos la boleta dice que no se entre.
- R y Z no tienen stop en la regla original. Nico aprobó sumarles uno de seguridad («Si», 2026-12-28): 0,40 rangos medios de 20 sesiones desde el precio de entrada, fijo. Se eligió en DESC y no está confirmado; en DESC desde 2020 resigna un 3 % por mes y baja el peor momento de R y Z de 2.012 a 791 USD.
