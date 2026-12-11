# USDJPY-RUPTURA-3H — ruptura genérica de rango de 3 h en USDJPY (pre-registro, 2026-12-11)

Estado: PRE-REGISTRO. 1 prueba. Familia nueva `USDJPY_RUPTURA_3H` (no hereda presupuesto de ATH_PLANTILLAS). Etapa EF3: confirmación en
REP de A5 (meses que nadie miró en USDJPY). HOLDOUT A5 no se toca. North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- Origen: el placebo de hora de RB-USDJPY (DESC) rindió +0,069 R neto, igual que la regla: la hora no importa, la ruptura sí.

Antecedentes: «ruptura de rango intradía USDJPY» — RESULTADO_RB_USDJPY.md y RESULTADO_RB_DE40_DRB.md (2026-12-11); F-REELS-20261108.
Cambio respecto a falla previa: la hipótesis ya no es la ventana del autor sino la ruptura a cualquier hora (estimand del placebo).
Potencia previa: DESC +0,07 R por operación, sd ≈ 1 R; REP ≈ 17 meses × 10 horas × 21 días ≈ 3.500 operaciones (correlacionadas por día:
el bootstrap es por mes) → MDE ≈ 0,05 R.
Diagnóstico de mecanismo: chequeo tick a tick (CHEQUEO_TICKS_RB_USDJPY.json): bruto M1 +0,120 vs tick +0,112, misma dirección 100 %.
Frecuencia: ≈ 210 operaciones por mes en total (10 horas de inicio).
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v6 — §0–§9:
- §4 sin selección: se mide la canasta entera de horas, no la mejor hora.
- DESC ya está mirado (es de donde salió la idea): no cuenta como evidencia. Decide sólo REP.
K68: excluye — no se usa código de Carril 2.
Pregunta 1: ¿gana en REP con LECTURA-A1 (R neto medio > 0, p unilateral < 0,05, bootstrap por mes)?
Pregunta 2: ¿de dónde? (no mata) placebo de momento = ya es la canasta de horas; placebo de dirección = lado al azar con el mismo rango y momento (equivale a promediar ruptura y desvanecimiento: ≈ −costo); exposición equivalente = R por lado (largos vs cortos: ¿es sólo la deriva alcista del USDJPY 2021–2024?).

## Regla (congelada)
Hora servidor = NY + 7 h. Para cada hora de cierre del rango m0 ∈ {03:00, 04:00, …, 12:00} servidor (10 horas) y cada día: rango =
máximo/mínimo bid de las 180 velas M1 previas; OCO buy stop (ask ≥ máximo) / sell stop (bid ≤ mínimo), stop en el lado opuesto, sin
objetivo, cierre y vencimiento 12 h después de m0. Llenados M1 conservadores (`tools/ath_rb_usdjpy.py::un_dia`). R = ancho del rango.
Canasta: promedio de todas las operaciones (cada hora es una cuenta independiente).

## Costos (con fuente)
FTMO, ftmo.com/en/symbols (consultado 2026-12-11): USDJPY comisión 5 USD/lote, contrato 100.000. Pip ≈ 6,5 USD/lote a 155.
Base: 5 USD por viaje ≈ 0,77 pip + slippage 0,2 pip por pata = 1,2 pip. Adverso: 5 USD por pata ≈ 1,55 pip + 0,4 = 1,95 pip. Spread: bid/ask del dato.

## Justificación económica
USDJPY tiene flujo direccional persistente intradía (carry y flujos de cobertura japoneses); una ruptura de 3 h con stop en el otro extremo
cobra la asimetría cuando el flujo continúa.

## Cómo podría refutarse
R neto ≤ 0 o p ≥ 0,05 en REP (con MDE publicado: si MDE > 0,07 queda SIN_POTENCIA, no muerta). Resultado adverso negativo = no operable.
