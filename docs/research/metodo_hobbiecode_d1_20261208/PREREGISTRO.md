# METODO_HOBBIECODE_D1: el mismo método en velas diarias con roll ajustado (pre-registro, 2026-12-08)

Estado: PRE-REGISTRO — EF2. Sólo meses **DESC** de A5 (futuros D1 de sesión, roll ajustado por razón, 2006-01 → 2025-07); REP,
HOLDOUT A5 y TERMINAL no se leen.
- Familia nueva `METODO_HOBBIECODE_D1` (padre `METODO_HOBBIECODE`).
- **Pruebas:** 2, BH q 0,10.
- North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- Pedido de Nico: «Continuá», tras el resultado H1 (`metodo_hobbiecode_20261208/RESULTADO.md`). La única variante que ese resultado
  dejó con chance era la de horizonte largo.
- Módulo: `tools/metodo_hobbiecode.py --tf D1` (función `operaciones_instrumento_d1`), commiteado antes de correr.

## Por qué esta variante

- En H1 el proceso perdió (Sharpe −1,47) porque la fricción era 0,21 R por operación contra +0,007 R bruto.
- En D1, con la misma tenencia de 7 barras (≈ 1,5 semanas), la fricción cae a ≈ 0,02 R. Es el dato de la prueba de construcción en NQ:
  mediana 0,022 R, sólo conteos y costos, sin retornos.
- hobbiecode opera de H1 a H8, y su cuenta H8 no cambió de robots desde 2023.

## Hipótesis

- **Justificación económica:** si la selección tiene información de dirección o captura primas de tendencia y reversión de varios
  días, sin la fricción de H1 debería verse por encima de sus placebos.
- **Cómo podría refutarse:** el proceso real dentro de la distribución de sus placebos. Si le gana al placebo de dirección pero no al
  de timing con el mismo lado, lo que gana es exposición (beta), no acierto.

## Diseño (igual al de H1 salvo lo indicado)

- **Datos:** `edgelab.metasimu.datos_fut.barras_futuro(sym, "D1", …)`, D1 de sesión CME ajustado por roll (razón, K68).
  - Se fecha por sesión y se filtra a meses DESC de A5.
  - Los cruces de ZB y del hermano se arman igual, alineados sólo hacia adelante.
- **Materia prima:** mismo catálogo (`config/mini_builder/catalogo_bloques.json`), 990 reglas por instrumento en los mismos 14 futuros.
  - Los contextos de ventana de sesión intradía y los parámetros en barras pasan a significar días.
  - Se declara: es el mismo universo «sin restringir» aplicado a D1, no un catálogo diario diseñado.
- **Ejecución:**
  - Entra en la apertura de la sesión siguiente a la señal y sale al cierre de la 7.ª sesión.
  - Una operación a la vez por regla.
  - No cruza huecos entre bloques A5.
  - R = neto / ATR(20) D1.
  - Fricción canónica (`edgelab/costos.py`, base) convertida a puntos ajustados con `fric_rt_pct` × precio ajustado de la barra de
    señal.
  - **Estimados declarados (K33): EMD, ZN, ZB, SI, HG, CL, NG.**
- **Filtros de hobbiecode:** como puntaje relativo, igual que en H1. **Cambio único: el mínimo de operaciones previas baja de 200 a 60.**
  - Con 7 sesiones sin solape y sólo meses DESC hay ≈ 20 operaciones por año. 200 no se alcanza antes de 2018.
  - Mediana en NQ: 38 operaciones en todo DESC, por regla.
  - Los otros 5 filtros no cambian.
- **Proceso:** el mismo validador, con orígenes 2010–2025, K = 10, topes 2 y 4, |ρ| ≤ 0,5 y 160 días previos. Un origen sin
  elegibles no opera.

## Pruebas (k = 2, BH q 0,10)

1. **P1 DIRECCIÓN:** 20 placebos de lado al azar. p = (1 + #placebos ≥ real) / 21.
2. **P2 TIMING:** 20 placebos con el mismo lado, el mismo día de registro y el movimiento de 7 sesiones de otra sesión válida al azar
   del mismo año e instrumento.

Descriptivos: el proceso sin filtros, la referencia larga, Sharpe por origen, la curva por antigüedad y la fricción en R.

## Lectura previa, antecedentes y potencia

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v6 — §0 estado y factores, §2 datos A5 (sólo DESC), §3 R y escala K35–K39 (R por ATR D1), §5
conteo K32 y potencia K27; K28 (motor del Mini-Builder y validador sin cambios), K33 (costos estimados), K66 (sin apalancamiento ni
tasa: R por operación), K68 (roll ajustado por razón).

Antecedentes:
- `F-METODO-HOBBIECODE-H1-FRICCION` (NO_REPETIR en H1, con alcance: no cubría D1).
- `F-PROCESO-GENERADOR-V3-SIN-VENTAJA`.
- `metasimu_futuros_20261205` (reglas genéricas H1 pierden contra el costo; D1 con roll ajustado es su universo conectado).
- `F-STOP-GRANDE-FRENTE-A-FRICCION` (palanca: fricción chica en R).
- `tools/antecedentes.py "entrada salida fija por tiempo N barras builder cartera regenerada anual placebo dirección beta multiactivo"`.

Cambio respecto a falla previa: la falla H1 fue la fricción (0,21 R). Acá la tenencia es de días y la fricción ≈ 0,02 R; nada más cambia
salvo el mínimo de operaciones.

Potencia previa:
- La serie mensual fuera de muestra tiene hasta ≈ 112 meses (menos si los primeros orígenes no tienen elegibles).
- MDE del Sharpe con potencia 0,8: ≈ 0,82.
- Una ventaja del tamaño de las cuentas auditadas (0,2–0,5) no se detectaría: un p alto es NO_CONCLUYENTE.
- La resolución del p es 1/21.

Diagnóstico de mecanismo:
- Sin grilla: un juego de selector y tenencia fija.
- Se reporta:
  - reglas con operaciones, operaciones por regla, fricción media en R y fracción de largos;
  - elegibles y umbral por origen;
  - Sharpe por origen (episodios), activos distintos y curva por antigüedad.

## Qué NO se hace

- No se cambian tenencia, catálogo, filtros ni selector después de ver resultados.
- Si algo pasa, la lectura siguiente es REP con la regla congelada, pre-registrada aparte.
- No se mira REP, HOLDOUT ni TERMINAL.
