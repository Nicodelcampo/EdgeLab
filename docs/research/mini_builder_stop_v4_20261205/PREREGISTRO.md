# MINI_BUILDER_STOP_V4: fábrica de órdenes STOP K28/K40 (SQX + AlgoCloud) medida como proceso en DESC (pre-registro, 2026-12-05)

Estado: PRE-REGISTRO — EF2. Sólo meses **DESC** de A5 (`M1NT8`, `2008-01-02 → 2025-07-31`); REP, HOLDOUT A5 y TERMINAL no se leen. Familia nueva `MINI_BUILDER_STOP_V4` (padres `MOTOR_MINI_BUILDER`, `PROCESO_GENERADOR_VIABLE`, `MOTOR_BUILDER`). **Pruebas:** 2 (`P1_V4_PROP`, `P2_V4_SWING`), BH `q <= 0,10`.
- North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- Pedido de Nico (2026-12-05): conectar lo que funciona de SQX (`STOP` + `ATR/BB/KC/Breakout HL`) y AlgoCloud `ORDERS STOP` hacia estrategias de alta frecuencia limpia, validado con lo existente y sin mandar prematuramente a forward.

Cambio respecto a falla previa:
- `MOTOR_MINI_BUILDER_INTRADIA` (`p_Fisher 0,88`) y `PROCESO_GENERADOR_VIABLE` (`Sharpe -0,70` / `-0,03`) usaban entradas a mercado con stops chicos destruidos por fricción o ranking por `t` crudo con combinaciones incoherentes (cortos de tendencia en tendencia alcista).
- Acá se transfieren las **órdenes `STOP` intrabarra K28/K40** enriquecidas en SQX (`20x–140x` en `2003–2011`), con stop amplio `SL = 2,0 ATR`, objetivo amplio `TP = 4,0 ATR` (filtro `friccion/R <= 0,08`, `F-STOP-GRANDE`), emparejamiento direccional coherente en `MACD` y evaluación causal como **proceso** por orígenes anuales `2010–2025` contra `20` placebos de dirección reales (`recorrer_salida` espejado K28).

Antecedentes:
- `docs/research/motor_builder_20261204/ANATOMIA_SQX_ALGOCLOUD_Y_BLUEPRINT_V3.md`.
- `docs/research/proceso_generador_viable_20261205/RESULTADO.md` (`PROCESO_GENERADOR_VIABLE`: `NO_LANZAR`).
- `docs/research/motor_mini_builder_intradia_20261205/RESULTADO.md` (`MOTOR_MINI_BUILDER_INTRADIA`: `REFUTA`).
- `F-STOP-GRANDE-FRENTE-A-FRICCION`, `F-SALIDA-TECNICA-REGALA-LA-GANANCIA`, `F-LUCID-SIN-OVERNIGHT` (`FACTORES.jsonl`).

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v6 — §0–§9:
- K28/K40: `bloques_stop.py` y `fase2_cpu_numba.simular_estado_stop_cpu` calibrados contra `simular_estado_cpu` en `config/simuladores_baseline.json`.
- K34: costos canónicos base medidos en los 6 instrumentos (`ES, NQ, YM, RTY, GC, 6E`, cero costos estimados).
- K58: reloj NY de `M1NT8` (`sqx_catalogo.barras_desde_m1`), sesiones CME L–V para `validador_proceso`.
- K68: roll ajustado (`roll_nt8.ajustar`, modo razón) en `P2_V4_SWING` (multi-barra hasta 24 h); `P1_V4_PROP` cierra dentro de la sesión (`<= 16:00 ET`).

Potencia previa: 16 orígenes anuales (`2010–2025`), `≈ 112` meses DESC de A5, error estándar del Sharpe anual `≈ 0,33`, MDE con potencia `0,8` `≈ 0,81` de Sharpe anual; `20` placebos de dirección reales dan resolución mínima `p = 1/21 ≈ 0,048`.

Diagnóstico de mecanismo: sin grilla de selector; parámetro fijo del validador (`K = 10`, topes `<= 2` por activo y `<= 4` por mecanismo, `|ρ| <= 0,5`, `edge_requerido <= 0,07`, `>= 160` días IS). Se reportan `ops/mes` del universo y de la última selección, cuántas pasan `edge_requerido`, `Sharpe` y `t` OOS, percentil contra los 20 placebos, compuerta del validador, episodios `2010–2025` y selección 2026.

## Variantes
1. **`P1_V4_PROP` (`sin_overnight=True`, cierre plano `16:00 ET`):** `SL = 2,0 ATR`, `TP = 4,0 ATR`, `max_barras = 16`, contextos `{BASE, ATR_EXPANDING, NY_OPEN, MACD_LONG/SHORT}` × niveles `{STOP_BREAKOUT_HL(12), STOP_HIGH_LOW_ATR(14, 0.25), STOP_BB_BAND(20, 2.0), STOP_KC_CHANNEL(20, 1.5)}` en `ES, NQ, YM, RTY, GC, 6E` (H1, DESC).
2. **`P2_V4_SWING` (`sin_overnight=False`, roll ajustado K68):** `SL = 2,0 ATR`, `TP = 4,0 ATR`, `max_barras = 24` (corte de huecos A5), contextos `{BASE, ATR_EXPANDING, COMP_ATR_BAJA, MACD_LONG/SHORT}` × los mismos 4 niveles STOP.

## Cómo se lee (decidido antes)
- Para habilitar paso a confirmación limpia en `REP`: la variante pasa **BH `q <= 0,10`** (con `p = (1 + #{placebos >= real}) / 21`), logra **Sharpe OOS > 0** y compuerta `PILOTO_CHICO` o `APROBADO_LANZAR` del validador de procesos.
- Si ninguna pasa, el generador STOP en H1 queda `NO_LANZAR` (o `NO_CONCLUYENTE` si Sharpe > 0 sin potencia) y los episodios/arquetipos elegidos guían si alguna pieza específica merece prueba propia.

## Justificación económica
Las órdenes `STOP` colocadas sobre rupturas de rango (`BREAKOUT_HL`), bandas de volatilidad (`BB_BAND`, `KC_CHANNEL`) o extremos + ATR actúan sólo cuando el flujo institucional confirma ruptura direccional en la dirección de la orden, reduciendo entradas contra-tendencia respecto a entrar a mercado al cierre de barra, mientras un stop `>= 2 ATR` mantiene la fricción bajo `0,08 R`.

## Cómo podría refutarse
- Ni `P1_V4_PROP` ni `P2_V4_SWING` superan a sus 20 placebos de dirección (`percentil < 0,90`, `q_BH > 0,10`) o dan Sharpe OOS `<= 0` en DESC.
- Las estrategias STOP no superan el umbral `edge_requerido <= 0,07` o muestran decaimiento de Sharpe hacia los orígenes recientes (`2020–2025`).
