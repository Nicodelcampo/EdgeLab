# GEN-INDICES1: 36 reglas elegidas por el generador viable (pre-registro BORRADOR)

Estado: BORRADOR — generado por `tools/generador_viable.py`; completar las líneas «COMPLETAR», commitear y recién ahí contar.
- **North Star** sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- **Familia:** `GEN_INDICES1`. **Plantillas:** `config/generador/plantillas_indices_v1.json`. **Etapas:** EF2 (compuertas sin signo, hechas) → EF3 DESC → EF4 REP.
- **Pruebas:** 84 generadas (todas cuentan; también las descartadas por las compuertas).
- **Corrida:** Kaggle `tools/tablas.py lanzar edgelab.research.gen.indices1_<inst> M1NT8:<INST>:20080102:20250731`.
- **Calibración:** `a5_campana.py calibrar_m1 / lanzar_ticks / calibracion` con `CAMPANA_<INST>.json`.

Antecedentes: COMPLETAR con `python tools/antecedentes.py "almuerzo_falso_quiebre asia_a_europa cierre_regular_reversion compresion_precio_noche dato_0830_indices londres_a_nueva_york momentum_intradia_tarde noche_vs_dia_continuacion noche_vs_dia_reversion quiebre_tarde" --familia GEN_INDICES1`. El generador ya rechazó los
mecanismos de `config/generador/no_repetir.json` (NO_REPETIR y contaminados).

Cambio respecto a falla previa:
- Ninguna regla llega a medirse si podía morir por costo, N o potencia. Las compuertas G1–G7 (VIABILIDAD.md) corren sin retornos con signo.
- Salida por hora en el motor (sin desfase por minutos faltantes).
- Decisiones causales: primera M1 de una ventana de 5 min.

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v5 — §0–§8. Aplican:
- K27/K29/K42/K49: potencia; G3/G4 la exigen antes;
- K30: calibración;
- K33: spreads estimados;
- K48: CBOE del cierre previo y ATR de sesiones cerradas;
- K58: zona horaria real por reloj.

Potencia previa: MDE de la lectura REP+HOLDOUT al nivel LORD++ con el desvío del R sin signo: VCN_NQ_u0p8 n_lectura≈297 MDE 0.0664, NDR_NQ_u0p3 n_lectura≈615 MDE 0.0819, NDC_NQ_u0p3 n_lectura≈615 MDE 0.0819, MIT_NQ_u0p2 n_lectura≈880 MDE 0.0413, AFQ_NQ n_lectura≈1067 MDE 0.0413, QTA_NQ n_lectura≈1009 MDE 0.0366, D0830_NQ_ladorev n_lectura≈113 MDE 0.0659, D0830_NQ_ladocont n_lectura≈113 MDE 0.0659, CRR_NQ n_lectura≈227 MDE 0.0693, VCN_ES_u0p7 n_lectura≈155 MDE 0.0827, VCN_ES_u0p8 n_lectura≈345 MDE 0.0637, NDR_ES_u0p3 n_lectura≈684 MDE 0.0748, NDC_ES_u0p3 n_lectura≈684 MDE 0.0748, MIT_ES_u0p2 n_lectura≈743 MDE 0.0485, AFQ_ES n_lectura≈1088 MDE 0.0417, QTA_ES n_lectura≈1060 MDE 0.0372, D0830_ES_ladorev n_lectura≈131 MDE 0.0661, D0830_ES_ladocont n_lectura≈131 MDE 0.0661, CRR_ES n_lectura≈203 MDE 0.0776, AEU_ES_ladorev n_lectura≈278 MDE 0.0657, AEU_ES_ladocont n_lectura≈278 MDE 0.0657, VCN_YM_u0p8 n_lectura≈307 MDE 0.0681, NDR_YM_u0p3 n_lectura≈674 MDE 0.074, NDC_YM_u0p3 n_lectura≈674 MDE 0.074, MIT_YM_u0p2 n_lectura≈785 MDE 0.0445, AFQ_YM n_lectura≈1074 MDE 0.0407, QTA_YM n_lectura≈988 MDE 0.0384, LNY_YM_ladocont n_lectura≈335 MDE 0.0846, LNY_YM_ladorev n_lectura≈335 MDE 0.0846, CRR_YM n_lectura≈189 MDE 0.0734, AEU_YM_ladorev n_lectura≈266 MDE 0.0651, AEU_YM_ladocont n_lectura≈266 MDE 0.0651, MIT_RTY_u0p2 n_lectura≈421 MDE 0.0568, AFQ_RTY n_lectura≈500 MDE 0.0593, QTA_RTY n_lectura≈416 MDE 0.0591, CRR_RTY n_lectura≈98 MDE 0.099.

Diagnóstico de mecanismo:
- Reglas fijas de 10 mecanismos: almuerzo_falso_quiebre, asia_a_europa, cierre_regular_reversion, compresion_precio_noche, dato_0830_indices, londres_a_nueva_york, momentum_intradia_tarde, noche_vs_dia_continuacion, noche_vs_dia_reversion, quiebre_tarde.
- Los pares cont/rev del mismo evento son los DOS canales de una población, no dos hallazgos.
- Se publican episodios por mes.

## Reglas elegidas (justificación económica | cómo podría refutarse)
| Regla | Mecanismo | Justificación económica | Cómo podría refutarse | Apta prop |
|---|---|---|---|---|
| VCN_NQ_u0p8 | compresion_precio_noche | Volatilidad comprimida → deriva alcista que se cobra de noche (C2VZ-Globex, PISTA_VIVA, con la compresión medida en el precio) | Neto ≤ 0 o no supera a la misma compra nocturna sin condición | sí |
| NDR_NQ_u0p3 | noche_vs_dia_reversion | Tira y afloje noche/día: la sesión regular corrige lo que movió la noche (inventario de dealers) | Neto ≤ 0 en reversión y continuación (dos canales) | sí |
| NDC_NQ_u0p3 | noche_vs_dia_continuacion | Canal opuesto de NDR (dos canales, CLAUDE.md) | ídem NDR | sí |
| MIT_NQ_u0p2 | momentum_intradia_tarde | Momentum intradía (Gao, Han, Li y Zhou): la primera hora anticipa la tarde (rebalanceo tardío y cobertura de gamma) | Neto ≤ 0 | sí |
| AFQ_NQ | almuerzo_falso_quiebre | Con poca liquidez al mediodía, la ruptura del rango de la mañana que vuelve adentro es un falso quiebre (pista «oro al almuerzo» llevada a índices) | Neto ≤ 0 | sí |
| QTA_NQ | quiebre_tarde | Quiebre del rango del día después del almuerzo: información que entra tarde (flujo institucional del cierre) | Neto ≤ 0 | sí |
| D0830_NQ_ladorev | dato_0830_indices | Sobrerreacción (rev) o asimilación (cont) del dato macro de las 08:30 antes de la apertura regular | Los dos canales ≤ 0 | sí |
| D0830_NQ_ladocont | dato_0830_indices | Sobrerreacción (rev) o asimilación (cont) del dato macro de las 08:30 antes de la apertura regular | Los dos canales ≤ 0 | sí |
| CRR_NQ | cierre_regular_reversion | Tras un día extendido, el cierre de posiciones de la última hora corrige parte del movimiento | Neto ≤ 0 | sí |
| VCN_ES_u0p7 | compresion_precio_noche | Volatilidad comprimida → deriva alcista que se cobra de noche (C2VZ-Globex, PISTA_VIVA, con la compresión medida en el precio) | Neto ≤ 0 o no supera a la misma compra nocturna sin condición | sí |
| VCN_ES_u0p8 | compresion_precio_noche | Volatilidad comprimida → deriva alcista que se cobra de noche (C2VZ-Globex, PISTA_VIVA, con la compresión medida en el precio) | Neto ≤ 0 o no supera a la misma compra nocturna sin condición | sí |
| NDR_ES_u0p3 | noche_vs_dia_reversion | Tira y afloje noche/día: la sesión regular corrige lo que movió la noche (inventario de dealers) | Neto ≤ 0 en reversión y continuación (dos canales) | sí |
| NDC_ES_u0p3 | noche_vs_dia_continuacion | Canal opuesto de NDR (dos canales, CLAUDE.md) | ídem NDR | sí |
| MIT_ES_u0p2 | momentum_intradia_tarde | Momentum intradía (Gao, Han, Li y Zhou): la primera hora anticipa la tarde (rebalanceo tardío y cobertura de gamma) | Neto ≤ 0 | sí |
| AFQ_ES | almuerzo_falso_quiebre | Con poca liquidez al mediodía, la ruptura del rango de la mañana que vuelve adentro es un falso quiebre (pista «oro al almuerzo» llevada a índices) | Neto ≤ 0 | sí |
| QTA_ES | quiebre_tarde | Quiebre del rango del día después del almuerzo: información que entra tarde (flujo institucional del cierre) | Neto ≤ 0 | sí |
| D0830_ES_ladorev | dato_0830_indices | Sobrerreacción (rev) o asimilación (cont) del dato macro de las 08:30 antes de la apertura regular | Los dos canales ≤ 0 | sí |
| D0830_ES_ladocont | dato_0830_indices | Sobrerreacción (rev) o asimilación (cont) del dato macro de las 08:30 antes de la apertura regular | Los dos canales ≤ 0 | sí |
| CRR_ES | cierre_regular_reversion | Tras un día extendido, el cierre de posiciones de la última hora corrige parte del movimiento | Neto ≤ 0 | sí |
| AEU_ES_ladorev | asia_a_europa | Europa corrige (o continúa) lo que movió Asia en futuros de EE. UU. | Los dos canales ≤ 0 | sí |
| AEU_ES_ladocont | asia_a_europa | Europa corrige (o continúa) lo que movió Asia en futuros de EE. UU. | Los dos canales ≤ 0 | sí |
| VCN_YM_u0p8 | compresion_precio_noche | Volatilidad comprimida → deriva alcista que se cobra de noche (C2VZ-Globex, PISTA_VIVA, con la compresión medida en el precio) | Neto ≤ 0 o no supera a la misma compra nocturna sin condición | sí |
| NDR_YM_u0p3 | noche_vs_dia_reversion | Tira y afloje noche/día: la sesión regular corrige lo que movió la noche (inventario de dealers) | Neto ≤ 0 en reversión y continuación (dos canales) | sí |
| NDC_YM_u0p3 | noche_vs_dia_continuacion | Canal opuesto de NDR (dos canales, CLAUDE.md) | ídem NDR | sí |
| MIT_YM_u0p2 | momentum_intradia_tarde | Momentum intradía (Gao, Han, Li y Zhou): la primera hora anticipa la tarde (rebalanceo tardío y cobertura de gamma) | Neto ≤ 0 | sí |
| AFQ_YM | almuerzo_falso_quiebre | Con poca liquidez al mediodía, la ruptura del rango de la mañana que vuelve adentro es un falso quiebre (pista «oro al almuerzo» llevada a índices) | Neto ≤ 0 | sí |
| QTA_YM | quiebre_tarde | Quiebre del rango del día después del almuerzo: información que entra tarde (flujo institucional del cierre) | Neto ≤ 0 | sí |
| LNY_YM_ladocont | londres_a_nueva_york | Nueva York continúa (información) o corrige (liquidez) el movimiento de la sesión europea | Los dos canales ≤ 0 | sí |
| LNY_YM_ladorev | londres_a_nueva_york | Nueva York continúa (información) o corrige (liquidez) el movimiento de la sesión europea | Los dos canales ≤ 0 | sí |
| CRR_YM | cierre_regular_reversion | Tras un día extendido, el cierre de posiciones de la última hora corrige parte del movimiento | Neto ≤ 0 | sí |
| AEU_YM_ladorev | asia_a_europa | Europa corrige (o continúa) lo que movió Asia en futuros de EE. UU. | Los dos canales ≤ 0 | sí |
| AEU_YM_ladocont | asia_a_europa | Europa corrige (o continúa) lo que movió Asia en futuros de EE. UU. | Los dos canales ≤ 0 | sí |
| MIT_RTY_u0p2 | momentum_intradia_tarde | Momentum intradía (Gao, Han, Li y Zhou): la primera hora anticipa la tarde (rebalanceo tardío y cobertura de gamma) | Neto ≤ 0 | sí |
| AFQ_RTY | almuerzo_falso_quiebre | Con poca liquidez al mediodía, la ruptura del rango de la mañana que vuelve adentro es un falso quiebre (pista «oro al almuerzo» llevada a índices) | Neto ≤ 0 | sí |
| QTA_RTY | quiebre_tarde | Quiebre del rango del día después del almuerzo: información que entra tarde (flujo institucional del cierre) | Neto ≤ 0 | sí |
| CRR_RTY | cierre_regular_reversion | Tras un día extendido, el cierre de posiciones de la última hora corrige parte del movimiento | Neto ≤ 0 | sí |

## Decisión
- **DESC:** BH q 0,10 sobre el R bruto; nominación con `a5.nominar` (calibra, R bruto > 0, ≥ 60 % de años positivos). Se publica también
  el neto con mini y con micro, y el contraste contra su control cuando la regla tiene lado fijo.
- **REP:** sólo las nominadas con potencia ≥ 0,80 en días (K49).
- **Prop firms:** las aptas (G5) se simulan después con `strategy_viability`/`mandate` contra el catálogo `config/propfirms`. Sólo las
  confirmadas, o marcadas SIN CONFIRMAR.

COMPLETAR: decisión de lanzar, y cualquier antecedente que cambie el diseño.
