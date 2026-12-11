# IBS con día completo y salidas del reel (pre-registro, 2026-12-10)

Estado: PRE-REGISTRO. 10 pruebas. Familia `ATH_PLANTILLAS`. Etapa EF2 (DESC nomina con BH q 0,10 sobre las 10; REP confirma las nominadas).
North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- Fuente: reels de FundedCove (9 y 5 dic 2026), scrap que pasó Nico. Ahí la regla es: compra al cierre diario con IBS < 0,10 y salida en
  el primer cierre con IBS ≥ 0,90. El propio scrap propone controlar con salida al día siguiente.
- Diferencias con lo ya medido: (1) vela = sesión CME completa (18:00–17:00 NY), no 09:30–15:55; (2) salidas 0,90 y día siguiente, no 0,5.

Antecedentes: «IBS día completo salida 0,90» — F-ATH-IBS-NQ-REPLICA, F-IBS-ORO-EURO (FACTORES.jsonl, 2026-12-10); tools/ath_lote2.py
Cambio respecto a falla previa: la versión RTH recortaba el día de oro y euro; se mide la definición de la fuente tal cual.
Potencia previa: ~1,5–2 ops/mes; DESC ≈ 170–230 ops por activo, MDE ≈ 0,17–0,20 R.
Diagnóstico de mecanismo: placebo de momento y de dirección que trae `correr_ibs`.
Frecuencia: ~1,5–2 ops/mes por activo.
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v6 — §0–§9:
- §4 se publican las 10 celdas; no se elige la salida por resultado.
- K60 sólo DESC y REP.
K68: excluye — no se usa código de Carril 2.
Pregunta 1: ¿gana en REP con LECTURA-A1?
Pregunta 2: ACIERTO vs EXPOSICION con placebos.

## Pruebas
`IBSD-{NQ,ES,YM,GC,6E}-{X90,X1D}`: entrada al último minuto de la sesión con IBS < 0,10; X90 sale al primer cierre de sesión con IBS > 0,90; X1D sale
al cierre de la sesión siguiente. Sin stop (como la fuente); cierre forzado antes de meses no permitidos. Costos canónicos (`edgelab/costos.py`).
Lectura de la fuente: si X1D no gana y X90 sí, X90 se lee como salida ajustada (lo dice el propio scrap).

## Justificación económica
Reversión de corto plazo tras cierre en el mínimo (presión vendedora forzada que se compensa al día siguiente).

## Cómo podría refutarse
Ninguna celda nominada en DESC, o NO_GANA en REP, o placebo de momento igual al real (deriva alcista y no IBS).
