# Inventario: qué tiene EdgeLab para sumar estrategias rentables y frecuencia sin esperar el forward (2026-12-09)

Estado: VIGENTE — inventario y plan (no es un resultado). Pedido de Nico, 2026-12-09: «revisá en edgelab, artefactos, módulos,
complementos, herramientas, técnicas, estrategias, motores, aprendizajes, generadores, simuladores que aporten, mejoren, encuentren nuevas
estrategias y mejoren la frecuencia. Y evitando tener que ir a forward. importante: mas estrategias rentables, mas frecuencia».
North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.

## 1. Qué se hizo hoy con este pedido
| Acción | Qué aportó | Dónde |
|---|---|---|
| **Combo cripto 1D + 4H al libro de evidencia** | Tenía HOLDOUT A5 confirmado (1,47) y pre-muestra spot (2,28) pero no estaba en el libro. Ahora es `CRIPTO_COMBO`: PROBABLE, media 0,95; vía cripto 0,61 → 0,99, vía de todo capital propio 0,97 → 1,26 | `LIBRO_EVIDENCIA.json`, `F-CRIPTO-COMBO-AL-LIBRO` |
| **Pre-muestra 2006–2010 de la canasta de primas** | Las fábricas cortaban en 2011: 39 meses DESC+REP nunca medidos. Canasta 0,73 (t 1,32, no concluyente) con 2008 adentro; posterior 0,49 → 0,53 | `primas_premuestra_20261209/RESULTADO.md` |
| **K68 en el Mini-Builder** | Su loader leía el continuo sin ajustar el roll (70 saltos ≈ 10× la barra de 1h). Corregido; REP se re-mide antes de abrir su holdout | `motor_mini_builder_k68_20261209/PREREGISTRO.md` |
| Primas y motor V3-C por HOLDOUT-A6 (antes) | Canasta de primas 1,02 en el holdout (PROBABLE); motor 1,10 (informativa) | `primas_holdout_a6_20261209`, `motor_v3c_20261208/RESULTADO_HOLDOUT_A6.md` |

## 2. De dónde sale la frecuencia con evidencia (lo que el repo ya midió)
- **Amplitud, no velocidad.** Lo que paga con frecuencia es operar muchos activos a la vez: combo cripto (226 perpetuos, rebalanceo diario y
  cada 4 horas), canasta de primas (posiciones diarias en 5 familias), Carril 2 (5 índices), motor V3-C (10 piezas). Cada una suma meses
  positivos sin depender de una operación.
- **Lo intradía de alta frecuencia sin mecanismo no paga neto.** Fábrica V4 de alta frecuencia (fade overnight, fixing de Londres, banda de
  ruido no-equity): las tres descartadas con Sharpe −1,1 a −2,2. Mini-Builder intradía con bloques: refutado. Grillas intradía masivas:
  `NO_REPETIR` (la fricción se come el bruto). No se repite.
- **Única fuente intradía de alta frecuencia con evidencia de proceso:** el Mini-Builder como motor en NQ/ES/YM (≈ 3–9 operaciones por día
  por índice en REP; eligió mejor que 39 nulas, p_Fisher 0,029). Hoy está bajo re-medición por K68; si sobrevive, es el próximo HOLDOUT A5.

## 3. Evidencia sin forward que queda, ordenada por valor
| # | Fuente | Candidata | Qué haría | Estado |
|---|---|---|---|---|
| 1 | Re-medición por integridad + HOLDOUT A5 sin abrir | Mini-Builder NQ/ES/YM (frecuencia alta) | Si REP con roll ajustado pasa Fisher: apertura del HOLDOUT A5 (≈ 54 meses 2008–2026, miles de operaciones: potencia alta) | **REFUTADA**: Fisher 0,249 (ES −0,061, NQ +0,069, YM −0,027 R/op); la v2 era artefacto del roll; no se abre el holdout — `motor_mini_builder_k68_20261209` |
| 2 | HOLDOUT A5 sin abrir, lectura informativa (A6-2) | `MACRO_CTA_VRP_20Y` (MVC1) | 63 meses; posterior hoy 0,15 | **hecho**: Sharpe 0,55 (t 1,26), NO_CONCLUYENTE, posterior 0,24; peso ≈ 0 (corr 0,49 con el motor) — `mvc1_holdout_a6_20261209` |
| 3 | HOLDOUT A5 sin abrir, A6-2 o A6-3 | `PRE_FOMC_LIMPIO_20Y` + `FAM_EVENTOS_FOMC_DRIFT` (mismo mecanismo) | lectura combinada de los eventos FOMC del holdout | **hecho PRE_FOMC sola** (roll ajustado, K68): Sharpe 0,79, t 1,73, p 0,042 (informativa) → posterior 0,13 → 0,30 PROBABLE — `pre_fomc_holdout_a6_20261209`; FOMC_DRIFT sin abrir (runner sin revisar por K71) |
| 4 | HOLDOUT A5 sin abrir | `EXTERNAS_ESCALA_A5` (Gaussian Trend H4 en índices y oro) | A6-3 combinando instrumentos del mismo mecanismo; RTY/EMD reservados como transferencia | pendiente |
| 5 | HOLDOUT A5 sin abrir | `C2VZ_INTRADIA` (C2_VZ dentro de la sesión CME, apto prop) | REP 4/4 índices positivos, neto +0,034 R | **hecho** (con roll corregido antes de leer, K68): HOLDOUT +0,018 R/op en 767 ops (bruto +0,068), NO_CONCLUYENTE, posterior 0,18, peso 0 — `c2vz_globex_holdout_a6_20261209` |
| 6 | Transferencia a instrumentos nunca medidos | Canasta de primas (más metales/energía, más regiones de dual momentum); combo cripto en más monedas | amplía N por mes y suma evidencia independiente | pendiente |
| 7 | Revisión de que cada holdout leído esté en el libro | todas | el combo cripto estaba afuera; puede haber otros | **hecho**: faltaba sólo la lectura A5 de `NQ_LARGOS_APERTURA` (SOM+Franklin, 21 m, t 1,32 → Sharpe 1,0): SOM_FRANKLIN pasa de 0,15 a 0,27 (POSIBLE). Las aperturas terminales del 16-nov (T/Z/R, SOM, Franklin) son el forward mismo, ≈ 1,5 meses sin potencia: no se cargan como holdout |

Reglas que no cambian: cada apertura se registra antes de leer, una por familia (A6 permite relectura sólo por un error de integridad),
y nunca se elige con el holdout.

## 4. Lo que el repo dice que NO aporta (no repetir)
- Elegir por la curva de los últimos meses («2 meses → 3ro»): sin ganancia en 5 niveles de rigor (`F-DOS-MESES-TERCERO-SIN-GANANCIA`).
- Builder SQX en FX y mejoras de selección del Mini-Builder sobre DESC (`F-MOTOR-BUILDER-REP-FX`, `F-MOTOR-MINI-BUILDER-MEJORAS-DESC`).
- Elegir la familia de primas ganadora del momento: el ranking rota entre períodos (calendario 1,22 / −0,44 / 1,30).
- Motor intradía unificado y motor swing para prop (`F-MOTOR-PROP-RETIROS`, `F-MOTOR-SWING-PROP`).

## 5. Carteras al día (posterior del libro, `docs/cartera/EDGES_PROBABLES.md`, después de las lecturas del 2026-12-09)
PROBABLE: CRIPTO_COMBO 0,95 · PRIMAS_CANASTA 0,53 · OFI 0,49 · CARRIL2 0,47 · MOTOR (V3-C, medio tamaño) 0,42 · PRE_FOMC 0,30 (antes 0,13) ·
MACRO_RP 0,30 · MVC1 0,24 (antes 0,15). POSIBLE: NQ_TR 0,66 · SOM_FRANKLIN 0,27 (antes 0,15) · TESOROS_FIN_MES_LARGO 0,25 · C2VZ_GLOBEX 0,18
(nueva) · RQ5 0,15.
Vías: todo capital propio 1,30 (P(>0) 1,00) · cripto 0,99 · swing personal 0,84 · prop intradía 0,71 · FTMO swing 0,57. Operar con dinero
real lo decide Nico.

## 6. Balance de la tanda sin forward (2026-12-09, tarde)
- **Suman:** PRE_FOMC confirma su signo en el holdout (0,79, p 0,04); MVC1 0,55 y SOM+Franklin (lectura que faltaba en el libro) suben su
  posterior.
- **No suman frecuencia neta:** C2VZ_GLOBEX (16 operaciones por mes, +0,02 R/op: la fricción se come el bruto) y el Mini-Builder (refutado
  con el roll ajustado).
- **Integridad:** K68 apareció en dos lectores más (C2VZ y PRE_FOMC). Ambos se corrigieron antes de leer, sin resultados de desarrollo
  afectados. La lista `config/lectores_nonadj_sin_revisar.json` baja en 3.
- **Lo que queda sin forward:** EXTERNAS_ESCALA_A5 en índices y oro (primero revisar su lector por K68: es swing H4 y cruza rolls);
  FAM_EVENTOS_FOMC_DRIFT (revisar su runner por K71); transferencias de primas y del combo cripto a instrumentos nuevos.

Aporte al referente: ordena lo que queda para sumar estrategias y frecuencia con datos que ya tenemos, y suma hoy dos candidatas PROBABLE
(combo cripto, canasta de primas) sin forward.
