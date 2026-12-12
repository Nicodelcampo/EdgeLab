# Filtros masivos, lote 2: 66 filtros sobre A20, T, R, Z-banda y RQ5 (pre-registro, 2026-12-12)

Estado: PRE-REGISTRO. Familia `FILTROS_MASIVOS`, campaña `FILTROS_MASIVOS_LOTE2`. Etapa EF2 (DESC nomina; REP confirma una vez;
HOLDOUT A5 y TERMINAL no se tocan). North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Pedido de Nico (2026-12-12): seguir con el lote 2 (A20, RQ5 y el resto de FundedSync) después del lote 1. Mismo motor, mismos controles
y mismo nulo que el lote 1 corregido (`PREREGISTRO_LOTE1.md` + adenda del nulo en `RESULTADO_LOTE1.md`).

Antecedentes: FILTROS_CONTEXTO (2026-11-20): las mismas cinco estrategias con VIX, VVIX, GEX, DIX, SKEW, TERM y COT por terciles,
0/35 por BH (F-FILTROS-CONTEXTO-SIN-FILTRO, NO_REPETIR). F-A20-SOLO-CORTA-HOLDOUT-TERMINAL (PISTA_VIVA). A20_COBERTURA (cubre Carril 2).
Cambio respecto a falla previa: los seis filtros de volatilidad/opciones ya probados NO se repiten (vix_alto, vix_invertido, vix_bajo,
vix_cae, gex_negativo, dix_alto quedan fuera); entran sólo familias nunca probadas en estas estrategias (calendario, estado de
mercado por sesión, tendencia corta, gaps, horarios, literatura), sobre todo DESC (2008–2026; antes 2018–2025) con nulo de igual cobertura.
Potencia previa: 329 lados medibles; MDE (80 %, α 5 %, sd ≈ 1 R) de con − sin: p10 0,08 R, mediana 0,15 R, p90 0,39 R.
Diagnóstico de mecanismo: placebo de igual cobertura por permutación de bloques de 3 meses (2.000 réplicas, 50.000 si p <= 0,01);
horarios por permutación dentro del mes. Controles previos ya pasados en el lote 1 (ruido puro y filtros falsos desplazados).
Frecuencia: A20 ≈ 11 ops/mes, T ≈ 11, R ≈ 2, Z-banda ≈ 1,3, RQ5 ≈ 28 (4 índices).
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §0–§9; §4 sin selección (tabla completa); K60 sólo DESC; costos canónicos
(`embudo_runners.friccion` → `edgelab/costos.py`; EMD de RQ5 fuera porque su spread no está medido, K33, igual que el acta).
K68: no usa Carril 2.
Pregunta 1: ¿gana? El lado filtrado con media neta > 0 y t mensual > 0 en DESC; confirma REP (una vez) y forward.
Pregunta 2: ¿de dónde? Diferencia con − sin contra el placebo de igual cobertura.

## Qué se mide
- **Series** (R neto igual que `tools/filtros_contexto.py::operaciones`, sesión = fecha CME de la entrada, sólo DESC):
  A20-NQ (`A20_7_2_2.5_1.5`, sólo corta), T-NQ (`FS_OPS_T2008_NQ`), R-NQ (`R_21_100_2.5_660`, stop 0,25 ATR), ZB-NQ (banda de 9
  variantes Z promediada por sesión), RQ5 (`L60_m1_c689`, salida `P_obj_s0.45_tp2_stop_s0.45_tp2_fin`, NQ/ES/YM/RTY).
- **Filtros:** los 70 del lote 1 menos los 6 de volatilidad/opciones → 64 por serie más horarios; condiciones de cada mercado sólo DESC.
- **Controles, estadístico y nominación:** idénticos al lote 1 (BH q 0,10 sobre los 329 lados + media > 0 + t mensual > 0).
- A20: un filtro de tendencia sobre una estrategia sólo corta mide en parte cuándo estar corto en NQ (beta), no alfa; si se nomina,
  el resultado lo informa contra la exposición equivalente.

## Cómo podría refutarse
- Ningún lado sobrevive BH: sin filtro de efecto ≥ 0,1–0,4 R en estas cinco estrategias.
- Un filtro nominado con diferencia de signo opuesto en REP queda refutado.

## Justificación económica
La misma del lote 1 (`FILTROS.json`): concentrar una ventaja chica en el régimen donde existe, identificable antes de entrar.

## Desenlaces
`RESULTADO_LOTE2.csv` (todos los lados) y la lectura en `RESULTADO_LOTES.md`. MEDIDO/NO MEDIDO en el mismo commit.
