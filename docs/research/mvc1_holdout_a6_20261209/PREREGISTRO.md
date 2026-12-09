# MVC1_HOLDOUT_A6: lectura informativa del HOLDOUT A5 de MVC1 (tendencia CTA no-equity) (pre-registro, 2026-12-09)

Estado: PRE-REGISTRO — EF4 (datos no usados: HOLDOUT A5 de `MACRO_CTA_VRP_20Y`, ≈ 63 meses 2006–2026-09; TERMINAL sin leer). Familia
`MACRO_CTA_VRP_20Y` (primera lectura; nunca abierta: `HOLDOUT_VENTANAS.jsonl`). Familia de la prueba en el contador: `MVC1_HOLDOUT_A6`
(linaje: padre `MACRO_CTA_VRP_20Y`). **Pruebas: 1.**
North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Herramienta: `tools/mvc1_holdout_a6.py` (`potencia` ya corrida sobre DESC+REP: `POTENCIA.json`; `leer` registra la apertura y recién
después calcula).
Autorización: HOLDOUT-A6 §A6-2 (lectura informativa sin potencia, firmada por Nico el 2026-12-09); pedido de Nico del 2026-12-09 («más
estrategias rentables… evitando tener que ir a forward»), ítem 2 de `inventario_frecuencia_20261209/INVENTARIO.md`.
Cambio respecto a falla previa: es la primera lectura de datos no usados de MVC1; mide en exceso de caja (K66), que bajó DESC+REP de
0,43 a 0,24. No es rescate de una regla muerta ni una relectura.

## Regla congelada
`MVC1_CTA_NonEq_MultiHorizon` tal como está en `tools/macro_cta_vrp_20261127.py::compute_mvc_daily`: tendencia multi-horizonte (21, 63,
126 y 252 días, tanh del z de cada horizonte) sobre 15 ETF no-equity, pesos 1/vol normalizados a bruto 1, escalonados en 5 días, 5 bps por
viaje, préstamo 50 bps no-equity. Retorno en exceso de caja con `k66_remedicion_etf_20261130._eval_exceso` (exposición neta ejecutada ×
tasa a 13 semanas del día anterior). Nada se cambia: el runner importa esas dos funciones.

## Qué se lee
Pregunta 1: Sharpe anual de la serie mensual neta en exceso de caja en los meses HOLDOUT A5 (no usados para elegir:
`no_usados_para_elegir=True`), contra cero, α 0,05 una cola, prueba única (sin familia de BH: 1 prueba). Se publican el IC 90 %, el MDE, los
meses positivos y el retorno por año.
Pregunta 2: no aplica en esta lectura. MVC1 cobra la prima de tendencia por exposición direccional (largo o corto según la tendencia) y, por
LECTURA-A1, eso no la mata; la pregunta 2 (placebos de dirección) queda para el forward si la posterior la vuelve operable.

## Potencia (POTENCIA.json, antes de leer)
Potencia previa: DESC+REP en exceso de caja Sharpe 0,237 (t 0,93, 186 meses). Con 63 meses el error estándar del Sharpe es 0,44: potencia
0,135 con el efecto completo y 0,085 con la mitad; MDE al 80 % 1,09. No llega a 0,8, así que la lectura es **informativa (A6-2)**: alimenta
la posterior del libro de evidencia y no confirma ni refuta por sí sola.

## Cómo se usa (decidido antes)
- Entra al libro de evidencia como `holdout` de la candidata `MVC1` (meses leídos, h 0), y se regenera la posterior.
- Si la posterior pasa el umbral de PROBABLE, MVC1 entra a la vía de swing personal a tamaño de la posterior; si no, sigue POSIBLE sin
  tamaño. Sale el pendiente «HOLDOUT A5 sellado».
- La apertura se gasta: no se relee salvo por un error de integridad registrado (A6-1).

Antecedentes: «tendencia no-equity / CTA» — `macro_cta_vrp_20261127/RESULTADO.md` (MVC1 DR 0,43, t 1,68), `k66_remedicion_20261130/
RESULTADO.md` (exceso de caja 0,24), `tendencia_no_equity_20261127` (TSMOM 14 ETF, 0,09 tras K66 declarado),
`auditoria_claude_20261128/REVISION_ESPIRAL_ANTIGRAVITY.md` (sólo MVC1 es candidata a alfa, débil).
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §0, §2 (A5), §3 (K66 exceso de caja; K68 no aplica: ETF diarios, sin futuros continuos), §4,
§11 (dos preguntas, K70).
Diagnóstico de mecanismo: no aplica — sin grilla; una regla fija con 4 horizontes promediados (no elegidos), sin perillas libres.
Frecuencia: rebalanceo diario escalonado (rotación ≈ 9 veces por año); es una prima de swing personal, no compite con variantes más
frecuentes; se compara por retorno por mes y % de meses positivos.

## Justificación económica
Prima de tendencia de series de tiempo (Moskowitz, Ooi y Pedersen 2012; Hurst, Ooi y Pedersen 2017): los participantes reaccionan tarde a
la información y los coberturistas pagan por transferir riesgo, así que las tendencias en bonos, metales, materias primas y monedas
persisten de semanas a meses. Se aplica sólo a no-equity para no duplicar la exposición a acciones de Carril 2.

## Cómo podría refutarse
Sharpe ≤ 0 en los meses HOLDOUT en exceso de caja: con DESC+REP ya en 0,24 (IC 95 % −0,26 a 0,74), la posterior caería cerca de cero y
MVC1 saldría de las vías.
