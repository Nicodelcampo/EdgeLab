# METASIMU_FUTUROS: el motor del MetaSimu sobre 14 futuros CME ajustados por roll, sin ETF (pre-registro, 2026-12-05)

Estado: PRE-REGISTRO — EF3 (desarrollo en DESC+REP de A5; HOLDOUT A5 y TERMINAL sin leer). Familia nueva `METASIMU_FUTUROS` (padre
`MOTOR_V3`). **Pruebas:** 1.
- North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- Pedido de Nico (2026-12-05): «medilo en futuros». Aprobó los pasos 1 y 2 del plan
  (`auditoria_descartes_20261205/AUDITORIA.md` §3).

Cambio respecto a falla previa:
- El universo V2/V3 tenía 4 índices casi iguales (ρ 0,87, N efectivo ≈ 1,1) y el resto en ETF (financiación K66, pesos cruzados).
- Sus futuros CME se leían del M1 de NT8 **sin ajustar el roll** (K68): un comprado en GC ganaba +2,5 %/año que no se cobra.
- Acá el universo son 14 futuros de cinco clases, todos ajustados por roll (`roll_nt8.ajustar`, modo razón), sin ETF.

Antecedentes:
- `motor_v3_20261130/RESULTADO.md`: V3-T 0,66 (t 2,30) y V2_ref 0,56 en exceso, DESC+REP, orígenes 2010–2025, universo ETF + 6 CME + 5 Dukascopy.
- `metasimu_v2_holdout_20261129/RESULTADO.md`: V2 confirma en su HOLDOUT A5 (0,84 en exceso).
- `DISENO_MOTOR_Y_GENERADOR_UNIFICADO_20261201.md` §2.4: la palanca es el número de clases independientes, no de estrategias.
- `auditoria_descartes_20261205/AUDITORIA.md` §1: detector de roll y su tamaño por producto.

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v6 — §0–§9:
- K68: roll ajustado;
- K66: los futuros ya están en exceso de caja, no se resta la tasa;
- K33: costos estimados declarados abajo;
- K60: sólo DESC+REP; K28: sin simulador nuevo (mismo `backtest_single_v2`);
- K67: el motor es una canasta de K = 10.

## Qué se corre
- **Universo:** ES, NQ, YM, RTY, EMD, ZN, ZB, 6E, 6B, GC, SI, HG, CL y NG.
  - Fuente: M1 de NT8 (`data/m1nt8`, `tools/datos.py`), de 2006 (2008 en metales y energía) a la sesión del 2026-09-30.
  - Cada uno en D1 de sesión y en H1 (28 series), con el lector `edgelab/metasimu/datos_fut.py`.
- **Reglas:** el mismo generador fechado y simétrico de V2 (`_rules_d1_ohlc_v2`, `_rules_h1_v2`), sin las reglas de pesos cruzados de ETF.
- **Costos:** `edgelab/costos.py`, escenario base, sobre el precio real sin ajustar. Estimados (K33), permitidos por este pre-registro: EMD,
  ZN, ZB, SI, HG, CL, NG.
- **Selección:** cada origen anual y = 2010…2025 sobre los días DESC+REP anteriores a y-01-01; K = 10, pesos iguales, regenerar cada 12 meses.
  - **V3-T (prueba única):** Top-10 por t del retorno, con topes de ≤ 2 por serie y ≤ 4 por arquetipo
    (`motor_v3_20261130.seleccionar_con_topes`).
  - **V2_ref (descriptivo):** Top-10 sin topes.
- **Medida:** retorno mensual de la canasta en los días DESC+REP del año del origen. Se publican el Sharpe anual, t, timing (`r_timing`),
  series y clases distintas por origen.
- **Sensibilidad K68 (descriptiva):** el mismo proceso sobre los futuros sin ajustar el roll.

## Cómo se lee (decidido antes)
- **t de V3-T ≥ 1,645** (p de una cola ≤ 0,05): MOTOR_FUNCIONA_EN_FUTUROS. Pasa a pre-registrar la apertura de su HOLDOUT A5 con plan de
  potencia, o el forward en papel si la potencia no alcanza.
- **Sharpe > 0 con t < 1,645:** NO_CONCLUYENTE.
- **Sharpe ≤ 0:** NO_FUNCIONA_EN_FUTUROS; la ventaja del motor V2 dependía de las ETF (tasas, sectores) y no de los futuros.
- La comparación con el universo ETF (0,66 / 0,56) es descriptiva: son universos distintos y no se elige entre ellos con estos números.
- No se cambia K, los topes ni las reglas después de mirar.

Potencia previa: 16 orígenes, ≈ 144 meses DESC+REP. El error estándar del Sharpe anual es √(12/144) ≈ 0,29. Con el Sharpe de V3-T del
universo ETF (0,66) como efecto, t esperado ≈ 2,3 y potencia ≈ 0,77 para t ≥ 1,645; con 0,45 (el V3-T corregido por 6J de la auditoría del
1-dic), potencia ≈ 0,45. Efecto mínimo detectable con potencia 0,8: 0,72.

Diagnóstico de mecanismo: sin grilla; una variante primaria y una de referencia. Se publican el número de series y clases distintas por
origen, la cartera del origen 2026 y el retorno por origen (episodios).

## Justificación económica
Las reglas del generador capturan primas conocidas: tendencia en futuros (Moskowitz–Ooi–Pedersen), reversión de corto plazo en índices y
estacionalidad de sesión. El motor elige cada año dónde rinden. En futuros de cinco clases las primas de tendencia son más
independientes entre sí que en cuatro índices de EE. UU., así que el mismo proceso tiene más N efectivo.

## Cómo podría refutarse
- V3-T con Sharpe ≤ 0 o t < 1,645 en futuros: la ventaja medida en V2 venía de las ETF.
- La sensibilidad sin ajustar da mucho más que la ajustada en metales y energía: lo que se elegía antes era la deriva del roll.
