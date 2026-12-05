# A20_COBERTURA: ¿A20 cubre a la cartera comprada de Carril 2? (pre-registro, 2026-11-30)

Estado: PRE-REGISTRO — EF2 (descriptivo de cartera sobre DESC+REP ya mirados; no es prueba de ventaja de A20). Familia nueva `A20_COBERTURA`
(padre `FUNDEDSYNC`). **Pruebas:** 1.
- North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- Pedido de Nico (2026-11-30): «dale con todos los pasos» (paso 7 de `revision_motor_20261130/REVISION.md`).

Cambio respecto a falla previa: `canasta_correlacion_20261120` midió A20 contra las intradía de NQ: no cubre, porque gana los mismos días
bajistas que ellas. Acá se mide contra **Carril 2**, que es comprada, swing, de reversión y de otra cuenta. No se había medido.

Antecedentes:
- `canasta_correlacion_20261120/RESULTADO.md`: A20 correlación −0,51 con NQ y +0,25 a +0,38 con T, R y RQ5.
- `filtros_contexto_20261120/RESULTADO_HOLDOUT_TERMINAL_A20.md`: n 29, NO_CONCLUYENTE.

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v5 — §0–§8:
- K60: sólo meses DESC+REP;
- K65: IC y efecto mínimo detectable.

Potencia previa: 70 meses comunes (2018-01 → 2025-07, DESC+REP). Error estándar de la correlación ≈ 0,12: una correlación de −0,3 se distingue
de 0 con potencia ≈ 0,8 (una cola, α 0,05).

Diagnóstico de mecanismo: sin grilla. Una prueba (la correlación mensual) y una cartera descriptiva con un peso fijado de antemano.

## Qué se mide
- **Series:**
  - A20: R diario, 1 R por operación (`canasta_correlacion_20261120/SERIES_DIARIAS_R.csv.gz`);
  - Carril 2: canasta sellada diaria (`supercartera_v3_20261127/SERIES_CLEAN63M_06_26_DR.csv.gz`).
- **Meses:** los comunes, todos DESC o REP; se excluye todo mes con un día HOLDOUT, EMBARGO o TERMINAL.
- **Prueba:** correlación mensual A20–Carril 2.
  - **CUBRE:** correlación ≤ 0 con t ≤ −1,645 (Fisher).
  - **NO_CONCLUYENTE:** correlación < 0 sin significancia.
  - **NO_CUBRE:** correlación ≥ 0.
- **Descriptivo:** Carril 2 sola contra Carril 2 + A20 con 20 % del riesgo (peso fijado ahora, a volatilidad igual). Se publican Sharpe, peor mes,
  caída máxima y retorno de A20 en los meses del peor quintil de Carril 2.
- **Cómo usarlo:** sólo si CUBRE se evalúa sumarlo como cobertura chica. Su ventaja propia sigue siendo POSIBLE como mucho (vista por el
  vendedor, n 29 en el terminal).

## Justificación económica
A20 es 100 % corta en NQ y gana en tendencias bajistas. Carril 2 es comprada y de reversión, y pierde cuando la caída sigue (los «cuchillos que
caen»). Si sus malos meses coinciden con los buenos de A20, A20 reduce la cola de la cartera.

## Cómo podría refutarse
Correlación ≥ 0: A20 pierde o gana en los mismos meses que Carril 2 y no cubre nada.
