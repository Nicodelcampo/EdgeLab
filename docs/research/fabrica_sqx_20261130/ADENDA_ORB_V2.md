# FABRICA_SQX — adenda ORB-V2: 48 estrategias de apertura multi-clase (diseño de Antigravity) — pre-registro, 2026-12-01

Estado: PRE-REGISTRO (adenda) — EF3. Se commitea antes de correr en SQX.
- **Diseño:** `PROPUESTA_SQX_ORB_V2.md` (Antigravity), con plan en `PLAN_ORB_V2.csv` (también en `PLAN_CORRIDAS.csv` para la ingesta) y código
  en `tools/sqx_plantillas_orb_v2.py` y `tools/sqx_tanda_orb_v2.py`.
- **Pruebas:** +48. Selección y lectura sin cambios (ADENDA_V3), informando también `V2_honesta`.
- **Pedido de Nico (2026-12-01):** que Claude la ejecute localmente.
- **North Star** sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- **Hermana de Kaggle:** ORB-V2-MC (`orb_v2_multiclase_20261201`, 8 pruebas, lanzada por Antigravity).

Antecedentes:
- `PROPUESTA_SQX_ORB_V2.md` §1 y el pre-registro de ORB-V2-MC: F-ORB5-BRUTO-ESTABLE, F-ORB-EMA20-NQ-STOP-OPUESTO, F-REELS-20261108 y
  F-SALIDA-TECNICA-REGALA-LA-GANANCIA. Todos NO_REPETIR o palanca.
- **Riesgo de repetir (lo declaro yo, Claude):** «ORB 5 min» está en NO_REPETIR por fricción.
  - Esta tanda cambia la causa raíz: piso de stop ≥ 0,70·ATR20 diario y salida al cierre nativo, en lugar de la mecha de 5 min.
  - Pero F-VENTAJA-EN-PUNTOS advierte que, si el bruto en puntos es constante, ensanchar el stop no cambia el neto. La lectura debe mirar
    el bruto en PUNTOS además de R.

Cambio respecto a falla previa: piso de riesgo estructural diario, aperturas nativas por clase (EQ 09:30, metales 08:20, energía 09:00,
FX 03:00 NY), salida al cierre de la clase, 12 mercados de 5 clases (no sólo índices de EE. UU.), futuros reales de NT8 para índices y
clones EST+07 para los símbolos UTC.

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v5 — §0–§8.
- K27/K49: potencia de canasta.
- K30: M1 sin ticks.
- K33/K34: spreads estimados de CL, NG, SI, HG y 6J.
- K48: D1 [1] y cierre de la M1 previa.
- K58: horas de NY en EST+07.
- K35/K37: puntos y R entre épocas.

Potencia previa:
- **Conteos esperados por año:** K01 ≈ 100–150 por mercado, K02 ≈ 20–40, K03 ≈ 40–80, K04 ≈ 30–60, K05 ≈ 10–30. La integridad se revisa
  sin P&L antes de los placebos.
- **La confirmación es de canasta (ADENDA_V3):** el multi-clase sube el N efectivo (ρ de mercado ≈ 0,15–0,29 fuera de los índices).

Diagnóstico de mecanismo:
- 5 familias × 8–12 mercados. Una celda por familia (u, k, g, ext y stop fijados en la propuesta).
- Se lee por familia agrupada en mercados, en puntos y en R.

## Familias (justificación económica | cómo podría refutarse)
| Familia | Regla | Por qué | Se refuta si |
|---|---|---|---|
| K01 | Impulso de los primeros 30 min desde la apertura nativa > 0,20·ATR → a favor hasta el cierre; stop 0,75·ATR | Descubrimiento de precio en la apertura de liquidez primaria | Neto ≤ 0 agrupado, o bruto en puntos ≈ 0 fuera de los índices de EE. UU. |
| K02 | K01 (u 0,15) sólo con ATR5 < 0,85·ATR20 | La compresión previa deja presupuesto de rango para el día | ídem; no supera a K01 |
| K03 | Ruptura Open ± 0,60·ATR (de apertura + 1 h a cierre − 2 h) → a favor; stop 0,70·ATR | Dual Thrust con piso diario y salida al cierre | ídem |
| K04 | Gap desde el cierre D1 previo > 0,15·ATR alineado con el impulso de 30 min → a favor; stop 0,70·ATR | Gap e impulso en la misma dirección: información persistente | ídem |
| K05 | Extensión de los 30 min desde el cierre previo > 0,90·ATR → en contra hasta el cierre; stop 0,75·ATR | Agotamiento de una apertura extendida | Neto ≤ 0 |

## Ejecución
- **Datos:** toda la historia de cada símbolo hasta 2026-09-29; índices sobre futuros de NT8.
- **Placebos:** 10 semillas modo barras, después de la integridad sin P&L.
- **Integridad:** aplica ADENDA_V4 §4 (huecos de datos > 72 h).
- **Comparación:** se compara con ORB-V2-MC (Kaggle) por mercado común.
