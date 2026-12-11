# IBS en oro (GC) y euro (6E) — regla congelada (pre-registro, 2026-12-10)

Estado: PRE-REGISTRO. 2 pruebas nuevas. Familia `ATH_PLANTILLAS`. Etapa EF2 (DESC nomina, REP confirma; HOLDOUT A5 no se toca).
North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- Pedido de Nico tras ver un video que muestra IBS rentable en Nasdaq, oro, S&P, EURUSD y Dow (2021–2026).
- Ya medidos en esta familia (no se repiten): NQ (replica parcial), ES (no replica), YM (DESC p 0,06), RTY (nada).

Antecedentes: «IBS reversión índice oro euro» — F-ATH-IBS-NQ-REPLICA, F-ATH-LOTE2-REFUTADAS (FACTORES.jsonl, 2026-12-09); tools/ath_lote2.py
Cambio respecto a falla previa: activos no índice nunca medidos con IBS; regla idéntica (umbral 0,10, salida IBS > 0,5) para que no haya ajuste.
Potencia previa: ~225 ops en DESC por activo (como IBS10-NQ); MDE ≈ 0,16 R a 80 %, comparable al efecto de NQ.
Diagnóstico de mecanismo: placebo de momento (300) que ya trae `correr_ibs`.
Frecuencia: ~1,5 ops/mes.
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v6 — §0–§9:
- §4 sin selección; K60 sólo meses DESC y REP.
- Limitación declarada: la vela diaria es la ventana 09:30–15:55 NY de los índices (misma función); en oro y euro no es el día completo del video.
K68: excluye — no se usa código de Carril 2.
Pregunta 1: ¿gana en REP (meses no usados para elegir) con LECTURA-A1?
Pregunta 2: placebo de momento (ACIERTO vs EXPOSICION).

## Reglas
IBS10-GC e IBS10-6E: compra al cierre 15:55 NY si IBS < 0,10; sale al primer cierre con IBS > 0,5. Costos canónicos de `edgelab/costos.py`
(GC y 6E medidos). Nominación: BH q 0,10 sobre las 2 en DESC; REP sólo para las nominadas.

## Justificación económica
Reversión de liquidez de corto plazo tras cierre en el mínimo del día (vendedores forzados); no es exclusiva de índices en teoría.

## Cómo podría refutarse
R neto ≤ 0 o p ≥ BH en DESC; o en REP NO_GANA; o placebo de momento igual al real (EXPOSICION: sólo deriva alcista).
