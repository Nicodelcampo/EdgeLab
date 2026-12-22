# Estructura del día en futuros CME: apertura, almuerzo, Europa, cierre y noche (2026-12-22)

Estado: EXPLORACION (sólo DESC; nada confirmado)

**Qué se miró:** 736 variantes en 16 futuros, DESC 2006–2026 (`tanda1.py` a `tanda4.py` y `verifica_m1.py`; tablas en los JSON). Unidad: ATR20 previo; costo canónico de `edgelab/costos.py`.

## Lo que queda: POSCIERRE (caída alrededor y después del cierre, comprada a las 18:30)

- **Regla:** si un índice cae más de 0,12 ATR20 entre las 15:55 y las 16:45, se compra a las 18:30 y se vende a las 09:25. ES, NQ, YM y RTY, cada uno con su señal.
- **Razón:** los intermediarios absorben la venta del cierre y la devuelven de noche; es el mecanismo publicado por Boyarchenko, Larsen y Whelan.
- **Medida M1 (motor de fichas):** bruto +0,097, costo 0,045, neto +0,052 ATR por operación; Sharpe 0,76 (IC90 0,40 a 1,18); 4,5 días por mes; 4/4 mercados; 15/21 años; p 0,004; placebo de calendario 0,0025. Comprar a la misma hora sin la señal da −0,025.
- **2022+:** neto +0,054 por operación; Sharpe 0,57 en el panel de 5 minutos.
- **No es IBS10:** correlación mensual 0,15. En una regresión con IBS, retorno del día y VIX, la caída poscierre conserva t 3,9; la suba no predice nada (t 0,1).
- **Vecinas:** de 36 celdas con inicio 15:50–16:00, fin 16:10–16:50 y umbral 0,08–0,20, las 36 dan neto positivo a las 09:25 (28 también en 2022+). Lo que empieza a las 16:05 o después es flojo.
- **En contra:** q global 0,115 sobre 699 pruebas (0,081 con salida 12:00). Con stop de 1 ATR el Sharpe baja a 0,51 y 0,49. Sin los 3 mejores meses, 0,53. No se transfiere al Nikkei ni a los futuros que no son de índices.
- **Costo de las 18:30:** con un spread de entrada mayor en NQ, YM, ES y RTY, neto +0,041.
- **Con IBS10:** a igual riesgo, Sharpe 0,88 → 1,03; en 2022+, −0,07 → 0,26.

## Pista secundaria

Venta de los últimos 30 minutos con VIX > 20, comprada 18:30–15:55: neto +0,186, Sharpe 0,94, 1,8 días por mes. 2022+ Sharpe 0,39 y correlación 0,43 con IBS10; opera poco.

## Descartado (sin neto en DESC)

- Persistencia por tramo (día, noche, mañana, tarde), 10, 20 y 60 sesiones.
- Reversión noche-día, por mercado y en corte transversal por clase.
- Amplitud y dispersión de los 4 índices a las 10:30–14:00.
- Cierre de Europa (sigue o se devuelve), almuerzo, y tendencia hacia el ajuste propio de cada mercado.
- Noche de otros mercados hacia el día de índices, con signo fijo o aprendido. Petróleo en contra: Sharpe 1,4–1,5 en 2022+ pero negativo en la historia completa; elegido entre muchas.
- Noche con o sin volumen; tarde con la curva del VIX invertida o normal.

## Qué sigue

Con permiso de Nico, congelar una sola regla (salida 09:25) y leer REP una vez, calculando antes la potencia.
