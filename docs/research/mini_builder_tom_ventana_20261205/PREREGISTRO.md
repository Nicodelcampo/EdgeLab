# MINI_BUILDER_TOM_VENTANA: ¿el fin de mes corregido del catálogo v3 le gana a su placebo? (pre-registro, 2026-12-05)

Estado: PRE-REGISTRO — EF2. Calibración del constructor, no descubrimiento.
- Datos: meses **DESC** de A5 de ES, NQ, YM, RTY y EMD (M1NT8 a 1 h). REP, HOLDOUT A5 y TERMINAL no se leen.
- Familia `MINI_BUILDER_BLOQUES_NATIVOS` (la misma que la paridad anterior; esta prueba se suma a su contador).
- **Pruebas:** 1, con Fisher entre los 5 índices.
- North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- Pedido de Nico (2026-12-05): «seguí con todos en el orden que corresponda». Es el insumo del generador de
  `docs/research/proceso_generador_viable_20261205/RESULTADO.md`: materia prima de prima conocida.
- Módulo: `tools/mini_builder_tom_ventana_20261205.py`, commiteado antes de correr. Reutiliza la ejecución, el placebo y Fisher de
  `mini_builder_paridad_placebo_20261205.py`.
- Bloques: `GAT_TOM_VENTANA_LONG` (dispara el penúltimo día hábil) y `SAL_N_SESIONES` (sesiones = 4), del catálogo
  `config/mini_builder/catalogo_bloques_v3.json`.
- Costos estimados permitidos: EMD (K33).

Cambio respecto a falla previa: en MINI_BUILDER_BLOQUES_NATIVOS, `GAT_TOM_DIARIO_LONG` no superó al placebo (p 0,99). La causa raíz es que
entraba con 3 días hábiles por delante y salía a la sesión siguiente, así que medía el día −2, fuera de la ventana del cambio de mes. Ahora
entra al cierre del penúltimo día hábil y mantiene 4 sesiones: el último día hábil y los tres primeros del mes siguiente.

Antecedentes:
- MINI_BUILDER_BLOQUES_NATIVOS (RESULTADO.md, causa raíz de TOM).
- C2_TOM de Carril 2 (`tools/carril2.py`): cambio de mes en índices, medido en DESC y REP.
- F-CARRIL2-TRANSFIERE-Y-SUPERA-PLACEBO.
- Literatura: Ariel 1987 y Lakonishok-Smidt 1988.

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v6 — K1–K68:
- K34: fricción canónica.
- K68: la tenencia de 4 sesiones puede cruzar un roll trimestral. El continuo no está ajustado, así que el salto del roll entra en
  la operación. Es simétrico entre el real y el placebo (los dos usan los mismos días de los mismos meses). Se reporta como sesgo y no
  se corrige en esta prueba.
- Sesgo declarado: los meses DESC se solapan con el desarrollo de C2_TOM, así que es una calibración.
- Unidad: (puntos − fricción) / (2 ATR20 de 1 h), la misma escala que la paridad anterior, sin stop.

Potencia previa: `python tools/potencia_previa.py --conteo` con ≈ 123 disparos por índice en DESC (como TOM v2, uno por mes) × 5 ≈ 600
→ familia BH. Con una sd de la tenencia de 4 sesiones ≈ 3–4 unidades y un efecto de cambio de mes de la literatura de ≈ 0,4–0,6
unidades, la potencia es ≈ 0,8.

Diagnóstico de mecanismo: sin grilla, con un solo juego de parámetros (dias_restantes = 2, sesiones = 4). Por índice se reportan las
operaciones, el R/op real y el del placebo, el exceso, p, los años positivos y el R por año (los episodios).

## Prueba
- Placebo: una sesión al azar de cada mes con disparo, con la misma tenencia, 999 veces.
- p por índice = (1 + #placebo ≥ real) / 1.000, y Fisher entre los 5 índices.
- **Veredicto:**
  - SUPERA_PLACEBO si p_Fisher ≤ 0,10 y el exceso es > 0 en ≥ 4 de 5 índices.
  - NO_CONCLUYENTE si el exceso medio es > 0.
  - NO_SUPERA_PLACEBO en el resto.

## Justificación económica
Los aportes de nómina y planes de retiro, y el rebalanceo de fondos, compran en los últimos y primeros días hábiles del mes. Es el efecto
documentado del cambio de mes, y Carril 2 lo mide en índices.

## Cómo podría refutarse
- No supera al placebo en la ventana documentada. En ese caso el efecto no está en estos índices en DESC, o lo explica el sesgo del roll.
- Supera sólo en un índice.
