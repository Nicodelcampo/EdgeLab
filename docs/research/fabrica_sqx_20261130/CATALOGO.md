# Catálogo de la fábrica SQX v2 (71 familias, 440 estrategias)

Estado: VIGENTE (generado de `config/fabrica_sqx/ideas.json`; no editar a mano). Pre-registro: [PREREGISTRO.md](PREREGISTRO.md) y [ADENDA_V2.md](ADENDA_V2.md).

- **Totales por estado:** nueva 302, variante_de_medida 68, ancla 18, medida_refutada 52 estrategias.
- **Columnas:**
  - **Motor:** SQX lo genera la sesión local; EdgeLab, la nube.
  - **Opciones:** la grilla. En las reglas ambiguas del creador se prueban varias opciones.
  - **N:** estrategias (instrumentos × celdas).
  - **Estado:** sólo «nueva» entra a la prueba principal.

| ID | Idea | Origen | Motor | Tipo | Instrumentos | Opciones | N | Estado |
|---|---|---|---|---|---|---|---|---|
| F01 | Noche tras día bajista | EdgeLab (catálogo v1) | SQX | NOCHE | NQ, ES, YM, RTY | k: 0.0, 0.5, 1.0 | 12 | nueva |
| F02 | Noche dentro de la sesión CME tras día bajista | EdgeLab (catálogo v1) | SQX | NOCHE | NQ, ES, YM, RTY | k: 0.0, 0.5, 1.0 | 12 | nueva |
| F03 | Sesión europea según Asia | EdgeLab (catálogo v1) | SQX | SESION | NQ, ES, YM, RTY | sentido: cont, rev; u: 0.2, 0.4 | 16 | nueva |
| F04 | Pre-feriado | EdgeLab (catálogo v1) | SQX | CALENDARIO | NQ, ES, YM, RTY | h: 1, 2 | 8 | nueva |
| F05 | Reversión del lunes tras semana bajista | EdgeLab (catálogo v1) | SQX | CALENDARIO | NQ, ES, YM, RTY | k: 0.0, 1.0, 2.0 | 12 | nueva |
| F06 | Deriva posterior a la FOMC | EdgeLab (catálogo v1) | EdgeLab | EVENTO | NQ, ES, YM, RTY | h: 1, 2, 3 | 12 | nueva |
| F07 | Primeros 30 min del día de CPI | EdgeLab (catálogo v1) | EdgeLab | EVENTO | NQ, ES, YM, RTY | sentido: cont, rev | 8 | nueva |
| F08 | Previo al NFP | EdgeLab (catálogo v1) | EdgeLab | EVENTO | NQ, ES, YM, RTY | salida: 0829, cierre | 8 | nueva |
| F09 | Reversión tras pico de VIX | EdgeLab (catálogo v1) | EdgeLab | VOLATILIDAD | NQ, ES, YM, RTY | z: 1.5, 2.0; h: 3, 5 | 16 | nueva |
| F10 | Normalización de la curva VIX9D/VIX | EdgeLab (catálogo v1) | EdgeLab | VOLATILIDAD | NQ, ES, YM, RTY | h: 5, 10 | 8 | nueva |
| F11 | Reversión del diferencial NQ/ES | EdgeLab (catálogo v1) | EdgeLab | RELATIVO | NQ-ES | z0: 1.5, 2.0; h: 5, 10 | 4 | nueva |
| F12 | Reversión del diferencial RTY/ES | EdgeLab (catálogo v1) | EdgeLab | RELATIVO | RTY-ES | z0: 1.5, 2.0; h: 5, 10 | 4 | nueva |
| F13 | Fuerza relativa entre índices | EdgeLab (catálogo v1) | EdgeLab | RELATIVO | NQ-ES-YM-RTY | L: 20, 60 | 2 | nueva |
| F14 | Petróleo tras el inventario EIA | EdgeLab (catálogo v1) | SQX | EVENTO | CL | sentido: cont, rev; u: 0.0, 0.3 | 4 | nueva |
| F15 | Yen hacia el fixing de Tokio en días gotobi | EdgeLab (catálogo v1) | SQX | FLUJO | USDJPY | e: 03:00, 07:00 | 2 | nueva |
| F16 | Bonos largos a fin de mes | EdgeLab (catálogo v1) | SQX | CALENDARIO | ZB, ZN | entrada_dias_antes: 2, 3 | 4 | variante_de_medida (F-TESOROS-FIN-DE-MES-PREMUESTRA) |
| F17 | Oro en la apertura de Londres | EdgeLab (catálogo v1) | SQX | SESION | GC | sentido: cont, rev; u: 0.2, 0.4 | 4 | nueva |
| F18 | Euro en la apertura de Londres | EdgeLab (catálogo v1) | SQX | SESION | EURUSD | sentido: cont, rev; u: 0.2, 0.4 | 4 | nueva |
| F19 | Día siguiente a un rango ancho | EdgeLab (catálogo v1) | SQX | REVERSION | NQ, ES, YM, RTY | k: 1.5, 2.0; sentido: cont, rev | 16 | nueva |
| A_T | T | EdgeLab (catálogo v1) | EdgeLab | RUPTURA_APERTURA | NQ | — | 1 | ancla |
| A_R | R | EdgeLab (catálogo v1) | EdgeLab | ATR_FASE | NQ | — | 1 | ancla |
| A_Z | Z | EdgeLab (catálogo v1) | EdgeLab | TENDENCIA | NQ | — | 1 | ancla |
| A_C2_VZ | C2_VZ | EdgeLab (catálogo v1) | EdgeLab | VOLATILIDAD | NQ, ES | — | 2 | ancla |
| A_C2_IBS | C2_IBS | EdgeLab (catálogo v1) | EdgeLab | REVERSION | NQ, ES | — | 2 | ancla |
| A_C2_D7 | C2_D7 | EdgeLab (catálogo v1) | EdgeLab | REVERSION | NQ, ES | — | 2 | ancla |
| A_C2_TT | C2_TT | EdgeLab (catálogo v1) | EdgeLab | CALENDARIO | NQ, ES | — | 2 | ancla |
| A_C2_TOM | C2_TOM | EdgeLab (catálogo v1) | EdgeLab | CALENDARIO | NQ, ES | — | 2 | ancla |
| A_PRE_FOMC | PRE_FOMC | EdgeLab (catálogo v1) | EdgeLab | EVENTO | ES | — | 1 | ancla |
| A_C2VZ_GLOBEX | C2VZ_GLOBEX | EdgeLab (catálogo v1) | EdgeLab | NOCHE | NQ, ES, YM, RTY | — | 4 | ancla |
| D01 | Asia NQ 100–300 + EMA20 (ruptura en Londres o NY) | Nico (estrategia propia) | SQX | RUPTURA_SESION | NQ, ES | sesion: Londres_0200_0500, NY_0930_1100; sl: borde_opuesto, medio_rango; tp: 1x_rango, salida_1100 | 16 | variante_de_medida (F-ASIA-NQ-NOCHE-MOVIDA) |
| D02 | Asia sin filtros, ruptura en Londres (Italian 10A) | Italian Founder | SQX | RUPTURA_SESION | NQ, ES, GC, EURUSD | tp: 1x_rango, salida_0929 | 8 | nueva |
| D03 | Oro: fade del falso quiebre del almuerzo | Reel Gold Lunch-Hour | SQX | REVERSION | GC | manana: 0800_1200, 0930_1200; tp: extremo_opuesto, 1ATR_M5x10 | 4 | nueva |
| D04 | Oro: quiebre después del almuerzo | Reel Gold Lunch-Hour | SQX | RUPTURA_SESION | GC | tp: 1ATR_M5x10, cierre_1500 | 2 | nueva |
| D05 | Oro: quiebre del máximo de 08:00–08:15 | Reel Gold Morning High | SQX | RUPTURA_SESION | GC | tp: 1.5R, cierre_1000 | 2 | nueva |
| D06 | ORB 15 min con filtro de tamaño y de tendencia (TheAgent) | TheAgent Trades | SQX | RUPTURA_APERTURA | NQ, ES | ventana: 0915_0930, 0930_0945; filtro: VWAP, EMA20; tp: 1x_ORB, salida_1100 | 16 | variante_de_medida (F-ORB5-BRUTO-ESTABLE) |
| D07 | ORB 30 min + retroceso a la EMA20 de 2 min (FlexingJoe) | FlexingJoe | SQX | RUPTURA_APERTURA | NQ, ES | tp: 1.5R, 2R | 4 | medida_refutada (F-ORB-EMA20-NQ-STOP-OPUESTO) |
| D08 | Día siguiente a un movimiento de k sigmas (Ayaan) | AyaanTrades | SQX | REVERSION | NQ, ES, YM, RTY | k: 3, 4; sentido: fade, cont | 16 | nueva |
| D09 | VWAP dual: retroceso al VWAP a favor de los dos VWAP (RobotEdge) | Pablo RobotEdge | SQX | RETROCESO | NQ, ES | vwap2: dia_anterior, semanal; tp: 1.5R, maximo_dia | 8 | nueva |
| D10 | Cruce de la EMA9 con el VWAP de sesión (AlphaZone) | AlphaZone | SQX | CRUCE | NQ, ES | adx: sin, mayor_20; tp: 2R, cruce_inverso | 8 | variante_de_medida (F-REELS-20261108) |
| D11 | Viernes: vuelta desde los extremos de la semana (AlphaZone) | AlphaZone | SQX | REVERSION | NQ, ES | rango: semana_actual, viernes_anterior; tp: extremo_opuesto, mitad_rango | 8 | nueva |
| D12 | Gap de apertura: seguir o rellenar (Kemet) | Kemet Capital | SQX | GAP | NQ, ES | g: 0.15, 0.4; sentido: go, fill | 8 | medida_refutada (F-GAP-Y-RUPTURA-PREVIO-M1) |
| D13 | Retroceso a la EMA50 de 1 hora a favor de la tendencia (Italian 10B) | Italian Founder | SQX | RETROCESO | NQ, ES, GC, EURUSD | tp: 2R, 1.5R | 8 | nueva |
| D14 | Doble techo / doble piso (Italian 10C) | Italian Founder | SQX | PATRON | NQ, ES, GC, EURUSD | tol: 0.1, 0.25 | 8 | nueva |
| D15 | Cruce EMA9/EMA21 con filtro EMA50 (Italian 10D) | Italian Founder | SQX | CRUCE | NQ, ES, GC, EURUSD | tp: 1.5R, cruce_inverso | 8 | nueva |
| D16 | Sesgo del día (VWAP, EMA50, Asia) + retroceso a la EMA20 (DavidTrades) | DavidTrades | SQX | RETROCESO | NQ, ES | u: 2, 3 | 4 | nueva |
| D17 | Dos máximos / dos mínimos en Londres + VWAP (Franklin del reel) | Franklin (reel) | SQX | ESTRUCTURA | NQ, ES, EURUSD | sl: entre_altos, 1ATR_M15x10; tp: 1.5R, 1x_estructura | 12 | nueva |
| D18 | VP3: perfil de volumen con 2 o 3 confluencias (Myles) | Myles | EdgeLab | NIVEL | NQ, ES | c: 2, 3 | 4 | variante_de_medida (F-SQX-CATALOGO-NO) |
| D19 | Dos velas iguales (Juan José) | Juan José | SQX | MOMENTUM | NQ, ES | tol: 0.1, 0.2; tf: M5, M15 | 8 | medida_refutada (F-REELS-20261116-NO) |
| D20 | Quiebre del balance inicial (Drysdale 19A) | Drysdale | SQX | RUPTURA_APERTURA | NQ, ES | ib: 0930_1030, 0930_1000; tp: 1x_IB, salida_1200 | 8 | variante_de_medida (F-IB-MADONNA-NO-DEFIENDE) |
| D21 | Madonna: rechazo en el borde del balance inicial (Drysdale 19B) | Drysdale | SQX | REVERSION | NQ, ES | tp: 1x_IB, maximo_dia | 4 | medida_refutada (F-IB-MADONNA-NO-DEFIENDE) |
| D22 | Supertrend de 1 hora siempre en el mercado (HobbieCode) | HobbieCode | SQX | TENDENCIA | NQ, ES, GC, EURUSD | factor: 2.0, 3.0; filtro: sin, adx_20 | 16 | medida_refutada (F-HOBBIECODE-SUPERTREND-ORO) |
| D23 | Gann HiLo + quiebre de 51 velas, sólo compras (HobbieCode) | HobbieCode | SQX | RUPTURA | GC, NQ, EURUSD | lb: 20, 51; x: 5, 10 | 12 | medida_refutada (F-HOBBIECODE-GANN-HILO-ORO) |
| D24 | Oro tras el pico de VIX (QuantLabs Gold-VIX) | QuantLabsNet | EdgeLab | VOLATILIDAD | GC | v: 30, 40; h: 5, 20 | 4 | nueva |
| D25 | NQ y ES divergen en Asia: convergencia en Londres (QuantGuild 5) | QuantGuild | EdgeLab | RELATIVO | NQ-ES | z: 1.0, 1.5 | 2 | nueva |
| D26 | Volatilidad implícita baja + ADX alto: seguir la tendencia (QuantLabs 22A como filtro) | QuantLabsNet | EdgeLab | VOLATILIDAD | NQ, ES | p: 20, 30 | 4 | nueva |
| G01 | Venta nocturna tras día muy alcista | EdgeLab (catálogo v2, ampliación) | SQX | NOCHE | NQ, ES, YM, RTY | k: 1.0, 1.5 | 8 | nueva |
| G02 | Fin de año: compra los últimos 5 días hábiles de diciembre | EdgeLab (catálogo v2, ampliación) | SQX | CALENDARIO | NQ, ES, YM, RTY | h: 5, 3 | 8 | nueva |
| G03 | Cuatro cierres bajistas seguidos (índices, diario) | EdgeLab (catálogo v2, ampliación) | SQX | REVERSION | NQ, ES, YM, RTY | n: 3, 4 | 8 | variante_de_medida (F-CARRIL2-TRANSFIERE-Y-SUPERA-PLACEBO) |
| G04 | Almuerzo en índices: fade del falso quiebre | EdgeLab (catálogo v2, ampliación) | SQX | REVERSION | NQ, ES | tp: mitad_rango, extremo_opuesto | 4 | nueva |
| G05 | NQ contra ES a media mañana: reversión del diferencial hasta el cierre | EdgeLab (catálogo v2, ampliación) | EdgeLab | RELATIVO | NQ-ES | z: 0.5, 1.0 | 2 | nueva |
| G06 | Euro: fade del movimiento previo al fix de Londres (16:00 Londres) | EdgeLab (catálogo v2, ampliación) | SQX | FLUJO | EURUSD, GBPUSD | u: 0.15, 0.3 | 4 | nueva |
| G07 | Euro: fade dentro de la sesión asiática | EdgeLab (catálogo v2, ampliación) | SQX | REVERSION | EURUSD, USDJPY | k: 0.25, 0.5 | 4 | nueva |
| G08 | Dólar a fin de mes según las acciones del mes | EdgeLab (catálogo v2, ampliación) | EdgeLab | FLUJO | EURUSD | umbral: 0.0, 0.02 | 2 | nueva |
| G09 | Oro: tramo nocturno Asia/Londres | EdgeLab (catálogo v2, ampliación) | SQX | NOCHE | GC | salida: 0820, 0930 | 2 | variante_de_medida (F-FLUJOS-INST-20Y) |
| G10 | Compresión de la implícita del oro (GVZ), estilo C2_VZ | EdgeLab (catálogo v2, ampliación) | EdgeLab | VOLATILIDAD | GC | umbral: -1.0, -0.75 | 2 | variante_de_medida (F-CARRIL2-NO-TRANSFIERE-FUERA-DE-ACCIONES) |
| G11 | Miedo de 0DTE: VIX1D/VIX alto → compra al día siguiente | EdgeLab (catálogo v2, ampliación) | EdgeLab | VOLATILIDAD | ES, NQ | r: 1.1, 1.3 | 4 | nueva |
| G12 | Prima de miedo de las small caps (RVX − VIX) | EdgeLab (catálogo v2, ampliación) | EdgeLab | RELATIVO | RTY-ES | p: 80, 90 | 2 | nueva |
| G13 | Refugio y reversión: bonos arriba y acciones abajo | EdgeLab (catálogo v2, ampliación) | EdgeLab | INTERMERCADO | ES, NQ | k: 0.5, 1.0; h: 1, 3 | 8 | nueva |
| G14 | Cobre contra oro como señal de riesgo para NQ | EdgeLab (catálogo v2, ampliación) | EdgeLab | INTERMERCADO | NQ | L: 10, 20 | 2 | nueva |
| G15 | Gas natural tras el dato de inventarios (jueves 10:30) | EdgeLab (catálogo v2, ampliación) | SQX | EVENTO | NG | sentido: cont, rev | 2 | nueva |
| G16 | Plata contra oro: reversión del ratio | EdgeLab (catálogo v2, ampliación) | EdgeLab | RELATIVO | SI-GC | z0: 1.5, 2.0 | 2 | nueva |
