# META_SIMULADOR_EDGELAB_V2: el motor confirma en su HOLDOUT A5 medido en exceso de caja (Sharpe 0,84, t 1,73); diseñar una vez decae y regenerar cada año sostiene ≈ 0,6 hasta hoy (resultado, 2026-11-29)

> **Aviso K69 (2026-12-05): esta corrida usó el universo armado antes de corregir la fricción de USDJPY** (≈ 10.000 veces menor; corregida
> el 1-dic en `ea6de4ae6`).
> - Las cifras de DESC+REP, corregidas, bajan: V2 en exceso 0,56 → 0,33.
> - El HOLDOUT A5 (0,84, t 1,73) **no se recalculó**: hacerlo es leer de nuevo los meses HOLDOUT de una familia ya abierta, y decidirlo le
>   corresponde a Nico.
> - Hasta entonces, esa cifra queda «con código viejo». Ver `docs/research/motor_v4_primas_20261205/RESULTADO.md`.

Estado: RESULTADO — EF4. Pre-registros:
- [PREREGISTRO.md](PREREGISTRO.md): 1 prueba;
- [ADENDA_DISENO_EN_EL_PASADO.md](ADENDA_DISENO_EN_EL_PASADO.md): 1 prueba;
- [ADENDA_K66_FINANCIACION.md](ADENDA_K66_FINANCIACION.md): misma prueba, medida bien.

> **AFECTADO por K68 (2026-12-05)**: continuo de futuros NT8 sin ajustar el roll en tenencias de más de una sesión. Las cifras de abajo no sostienen evidencia ni ejecución mientras la carpeta figure en `config/errores_afectados.json`. (Aviso generado por `python tools/grafo_integridad.py avisos --write`.)

> **AFECTADO por K70 (2026-12-08)**: el pozo del motor (datos_v2) incluye CME sin ajuste de roll y H1 sin costo canónico; la mitad del Sharpe de V3-T era eso. Las cifras de abajo no sostienen evidencia ni ejecución mientras la carpeta figure en `config/errores_afectados.json`. (Aviso generado por `python tools/grafo_integridad.py avisos --write`.)

Detalles de la apertura:
- **Única apertura de la familia**, registrada en `HOLDOUT_VENTANAS.jsonl` antes de calcular.
- **K27** levantado por Nico por escrito: «autorizo levantar K27 para la apertura del motor. la idea es obtener carteras para aplicar
  ya» (2026-11-29).
- **TERMINAL sellado.** Paridad del universo regenerado contra el caché en DESC+REP: 0.
- Herramienta: `python tools/metasimu_v2_holdout.py leer|diseno_pasado|exceso`; salidas `RESULTADO.json` (retorno total, descartado
  por K66), `RESULTADO_DISENO_PASADO.json` (ídem) y **`RESULTADO_EXCESO.json` (vigente)**.

## 0. Error encontrado en el camino (K66)
- El motor V2 lleva cada activo al 10 % de volatilidad (apalancamiento hasta 3) y suma el retorno **total** de ETF ajustados por dividendos,
  sin restar la tasa corta. Una posición comprada y apalancada en un ETF de poca volatilidad gana la tasa de la caja multiplicada, sin
  acertar nada.
- SHY (bonos del Tesoro de 1–3 años, lev ≈ 2,5) entra en **todos** los orígenes, con 3 a 6 de las 10 estrategias.
- Corrección pre-registrada antes de recalcular: `r1 − p_daily × tasa a 13 semanas`, sólo en ETF. Futuros CME y FX al contado ya son
  exceso de caja.
- **Desarrollo:** 0,85 → **0,56** (t 1,93). Los números sin corregir de `RESULTADO.json` quedan descartados.

## 1. Apertura del HOLDOUT A5 (51 meses, 2010-01 → 2026-09; regla congelada, exceso de caja)
| Medida | Sharpe | t | Lectura |
|---|---|---|---|
| **Primario: total** | **0,84** (IC95 −0,11 a 1,79; efecto mínimo detectable con potencia 0,8: 1,21) | **1,73** (p 0,042) | **CONFIRMA** (umbral 1,645), por poco |
| Timing (aprox. con exposición igual) | 1,17 | 2,41 | El acierto de momento no depende de la caja |
| Sin reglas de Carril 2 (D7, TOM, TT, IBS) | 0,57 | 1,17 | Sin Carril 2 no se distingue de cero |
| Residuo contra Carril 2 (β ≈ 0, corr −0,12) | 0,98 | 2,02 | No es una copia mensual de Carril 2 |
| Stouffer DESC+REP y HOLDOUT | z 2,59 | — | Declarado; no decide |

- Sin corregir daba Sharpe 1,38 (t 2,85): **un tercio del resultado bruto era carry de la caja apalancado.**
- La confirmación es débil: el IC incluye cero en dos colas y la potencia era 0,22–0,55. Está en el umbral.

## 2. «Diseñar en el pasado y medir hasta hoy» (exceso de caja)
Diseño en cada 1-ene de 2010 … 2026 con lo que se sabía en ese momento, tamaño ex ante al 10 % de vol, y medición hasta el 2026-09-30.

| Diseñada en | Congelada hasta hoy: Sharpe / ret. anual / caída máx. | Regenerada cada 12 meses hasta hoy: Sharpe / ret. anual / acumulado / caída máx. |
|---|---|---|
| 2010 | 0,12 / 1,0 % / −29 % | **0,62 / 6,5 % / +173 % / −26 %** |
| 2012 | −0,02 / −0,2 % / −28 % | 0,57 / 6,3 % / +133 % / −26 % |
| 2014 | 0,64 / 8,4 % / −35 % | 0,71 / 7,8 % / +152 % / −26 % |
| 2016 | 0,41 / 3,8 % / −28 % | 0,74 / 7,6 % / +112 % / −21 % |
| 2018 | 0,90 / 8,8 % / −18 % | 0,84 / 9,2 % / +112 % / −21 % |
| 2020 | 0,45 / 7,0 % / −39 % | 1,03 / 11,9 % / +114 % / −21 % |
| 2022 | 0,46 / 5,5 % / −20 % | 0,77 / 8,6 % / +46 % / −21 % |
| 2023 | −0,17 / −1,8 % / −20 % | 0,33 / 3,4 % / +11 % / −20 % |
| 2024 | 0,92 / 8,6 % / −9 % | 0,74 / 6,8 % / +19 % / −9 % |
| 2025 | 1,45 / 11,1 % / −6 % | 1,12 / 8,5 % / +15 % / −8 % |
| 2026 (ene–sep) | −0,40 / −3,0 % / −8 % | (la misma) |

- **Curva por antigüedad del diseño**, promedio entre orígenes:
  - años 0–8: Sharpe 0,3–0,6;
  - año 9: 0,22;
  - años 10–11: ≈ 0;
  - años 12–16: negativa (−0,2 a −0,7).
- **Prueba contada:** promedio de los diseños de al menos un año: Sharpe 0,35 (t 1,40; IC95 −0,14 a 0,85; efecto mínimo detectable 0,63).
  **NO_CONCLUYENTE.** Lo diseñado no se sostiene solo.
- **Lectura:** la ventaja está en el **proceso** (rediseñar cada año), no en las reglas elegidas. Una cartera congelada decae en ≈ 9 años;
  la regenerada rinde ≈ 0,6 de Sharpe desde cualquier año de partida.
- **Diagnóstico** (sólo DESC+REP, no confirma): elegir por el t del exceso en lugar del total da 0,33 (t 1,13), peor. Se mantiene la regla
  congelada, medida en exceso.

## 3. Cartera vigente del motor (origen 2026, regla congelada)
Pesos iguales y 10 % de vol (apalancamiento de cartera 3,4). Ejecutada con futuros, el exceso de caja es automático.

| Estrategia | Activo (cómo ejecutarla) | Tipo |
|---|---|---|
| EMA20/100, Donchian 50, TSMOM 126 y EMA10/40, compra-venta | SHY → futuro del Tesoro a 2 años (ZT) o micro 2 años | Tendencia en tasas cortas |
| Donchian 20, sólo compra | SHY → ZT | Tendencia |
| Cambio de mes, compra | SHY, IEI → ZT, ZF | Rebalanceo de bonos a fin de mes |
| TSMOM 24 H1, compra-venta | USDJPY → 6J / MJY o FX | Tendencia |
| IBS, compra | NQ → MNQ | Reversión |
| Turnaround Tuesday, compra | XLK → XLK o MNQ | Calendario |

- **Concentración:** las 5 patas de tendencia sobre SHY aportan ≈ 70 % del riesgo y están muy correlacionadas entre sí. En la práctica son
  ≈ 4 apuestas: tasas cortas, fin de mes en bonos, yen y acciones tecnológicas.
- **En 2026:** −3 % (ene–sep).
- **Próxima regeneración: 2027-01-01.** Decisión de Nico: regenerar con datos hasta 2026-09-30 (preserva el TERMINAL como evidencia) o con
  todo hasta 2026-12-31 (el TERMINAL deja de ser evidencia del motor).

## 4. Para auditar primero
- **SHY gana sobre todo en los últimos dos días de cada mes** (2,8 pb contra 0,5 pb, t 3,9). Coincide con el efecto documentado de
  rebalanceo de índices de bonos, pero conviene verificarlo con una serie de retorno total independiente de Yahoo antes de operar.
- **K66 también afecta a Macro RP, MVC1 y FXF3:** miden el retorno total de ETF sin restar la tasa. En `vias_rentabilidad` llevan una quita
  declarada de 0,2 hasta remedirlas.
- **El timing en exceso es una aproximación:** resta la tasa por la diferencia de posición contra su media.

Diagnóstico de grilla: sin grilla. Regla única congelada; 17 orígenes; los secundarios y la adenda estaban declarados antes de leer; la
corrección K66 se declaró antes de recalcular.
Episodios:
- años de diseño negativos congelados: 2012, 2023 y 2026;
- regenerado: todos los orígenes positivos hasta hoy;
- holdout del congelado por origen: negativo en 2011, 2012, 2023 y 2026, mayor en 2025 (1,63).

Aporte al referente:
- El motor tiene una confirmación fuera de muestra, débil pero real, medida en exceso de caja: Sharpe 0,84, y ≈ 0,6 regenerado desde
  cualquier año.
- Se encontró y corrigió un error (K66) que inflaba un tercio del resultado y que también toca a las primas en ETF.
