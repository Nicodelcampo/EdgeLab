# El rango medio de 20 sesiones cruza los huecos entre tramos DESC
Estado: CORREGIDO en `edgelab/sdk`. Encontrado el 2026-12-25 al extender la regla de metales.

- **Qué pasa.** Al cargar sólo días DESC quedan tramos separados por meses (62 en GC). `rolling(20)` los pega: tras cada hueco, las «20 sesiones previas» son de meses antes.
- **Qué no es.** No mira el futuro. Es una unidad equivocada en las primeras sesiones de cada tramo: mueve umbrales y el resultado en ATR.
- **Dónde.** `edgelab/sdk/senales.py` líneas 291 y 395; `futuros_flujos_hora_fija_20261225/flujos.py`; `metales_reapertura_*/`; y probablemente muchas de las 88 exploraciones desde el 21-dic que usan `rolling` de 14 o 20 sesiones. No se revisaron una por una.
- **Tamaño medido.** Reapertura de metales, a precio de hoy y sin 2025-26: base de +0,048 (t 3,7) a +0,046 (t 3,2); versión con víspera de +0,124 (t 3,2) a +0,086 (t 1,9); reversión de índices 23:00 a 01:30 en años pares, de +0,041 a −0,003.
- **Arreglo.** Calcular el rango por tramo, reiniciando cuando hay más de 5 días de hueco (`regimenes_oro_20261225/corregido.py`, función `arregla`). Se pierden las primeras 10 sesiones de cada tramo.
- **Corregido con permiso de Nico (25-dic).** `media_previa` en `edgelab/sdk/datos.py`, usada en `senales.py` (tres lugares), `fichas.py` y los tres cargadores de sesiones. Prueba: `tests/test_media_previa_tramos.py`. Las fichas nuevas llevan `rango: por_tramo` en `FICHAS_MEDIDAS.jsonl`; las que no lo llevan son de la versión vieja.
- **Remedición.** `remedir_rango_intradia_20261225/` y `remedir_rango_sesion_20261225/`: ninguna pista pasa a perder. Se caen por debajo de la vara gas tras la liquidación y minutas de la Fed; se achica temporada en DAX, CAC y RTY. ORB, V, pánico, noche arriba y banda NQ no tenían el defecto. IBS_US2 no cambia.
- **Qué queda sin tocar, a propósito.** `fichas.py` con unidad `sd120` y los percentiles de 250 sesiones siguen cruzando huecos: por tramo no juntarían datos. `edgelab/research/catalogo_condiciones.py` lo declara en su diseño. `tools/evaluar_holdout_a6_div_ort.py` es de una lectura ya cerrada.
- **No se pudo rehacer aquí.** TEMPORADA_INTL4 (velas en la PC) e ID10 (falta VIX6M).
