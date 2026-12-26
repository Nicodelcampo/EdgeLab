# Edges probables — qué se opera y con cuánto, por probabilidad posterior

Estado: VIGENTE (GENERADO por `python tools/edges_probables.py --write` de `config/cartera/edges_probables.json` y `docs/research/vias_rentabilidad_20261129/LIBRO_EVIDENCIA.json`; no editar a mano).

- **Qué es:** Nivel OPERATIVO, no de validación: ordena qué se opera y con qué tamaño según la probabilidad posterior de ventaja (libro de evidencia), en vez de un umbral binario confirmado/no confirmado. No cambia gates, FDR, holdout ni el protocolo de apertura. No es «promovido»: los edges promovidos siguen en 0 hasta pasar los gates. Operar con dinero real lo decide Nico.
- **PROBABLE:** P(Sharpe > 0) >= 0,85 y al menos una muestra limpia (holdout, pre-muestra, transferencia o forward) en el libro.
- **POSIBLE:** 0,65 <= P(>0) < 0,85, o P >= 0,85 sin muestra limpia: sólo en vehículos de pérdida acotada (cuenta prop, piloto) al tamaño mínimo.
- **PISTA:** P(>0) < 0,65: papel y forward, sin dinero.
- **Tamaño:** f = clip((P - 0,65) / 0,30, 0, 1): fracción del peso que le da su vía; con P 0,98 → 1, con P 0,86 → 0,7, con P 0,70 → 0,17.
- **Freno:** por pata: la mitad del tamaño con caída de −10 % de su presupuesto de vol anual, pausa con −15 %; las intradía siguen además su e-proceso (corte por caída).
- Por qué existe y qué se corrigió: `docs/research/vias_rentabilidad_20261129/REVISION_SEVERIDAD.md`.

| Edge | Nivel | Sharpe en vivo (media) | P(>0) | Cuantil 20 % | Muestras limpias | Factor de tamaño | Dónde | Ejecución | Qué la refuta |
|---|---|---|---|---|---|---|---|---|---|
| CRIPTO_COMBO | **PROBABLE** | 0,95 | 1,00 | 0,65 | 2 | 1,00 | B_CRIPTO_PERPETUOS | Lighter Post-Only (0 bps maker) o Binance USDT-M Post-Only -> fallback taker 15m: 50% 1D + 50% 4H dollar-neutral (funding neto ~0%) | 12 m de forward <= 0 con costos reales de ejecución; Sharpe con 40 pb ya cae a 1,0: si el costo real supera 25 pb, reducir |
| TEMPORADA_INTL4 | **PROBABLE** | 0,59 | 0,99 | 0,39 | 2 | 1,00 | A_SWING_PERSONAL | IBKR ETFs (EWG/EWQ a 11:25 ET=17:25 CET; 1321.T/EWJ e IOZ.AX/EWA) o Micros con >=75K + SGOV (0% markup swap); semanas 10-45d post-trimestre | forward e-proceso TERMINAL por debajo de la banda o futilidad |
| CARRIL2 | **PROBABLE** | 0,47 | 0,98 | 0,27 | 2 | 1,00 | A_SWING_PERSONAL / D_FTMO_SWING | micros CME con >= 150K; si no, ETF o CFD (US500, US100, US30, US2000, XAUUSD) | forward por debajo de la banda de su e-proceso; media <= 0 en 12 meses de forward |
| PRIMAS_CANASTA | **PROBABLE** | 0,49 | 0,98 | 0,28 | 2 | 1,00 | A_SWING_PERSONAL | las 5 reglas de tools/forward_mensual.FABRICA_PRIMAS a pesos iguales (micros CME con roll ajustado + ETF), 1x; tamaño por la posterior; nunca elegir familias por su número en el holdout | 12 m de forward en exceso de caja <= 0 (tramo sellado en Kaggle, edgelab-holdout-sellado/primas_diarias) |
| IBS_US2 | **PROBABLE** | 0,56 | 0,97 | 0,30 | 1 | 1,00 | A_SWING_PERSONAL | Micros MYM/M2K + SGOV justo antes de las 17:00 NY con el rango de la sesión completa (<0.10 -> >0.50), que es lo confirmado; con ETF (DIA, IWM) a las 15:55 es otra regla, sin confirmar (docs/incidents/IBS_US2_HORA_DE_DECISION_2026-12-25.md); solapa parcialmente con CARRIL2 (ajustar riesgo conjunto) | forward e-proceso TERMINAL <= 0 o futilidad |
| OFI | **PROBABLE** | 0,49 | 0,91 | 0,19 | 2 | 0,88 | B_CRIPTO_PERPETUOS | Binance USDT-M (en perpetuos la pata vendida es operable) | 12 m de forward <= 0 |
| CM4 | **PROBABLE** | 0,54 | 0,91 | 0,21 | 1 | 0,88 | B_CRIPTO_PERPETUOS | contenida en CRIPTO_COMBO (corr 0,87): no se opera aparte | la de CRIPTO_COMBO (su HOLDOUT A5 ya se leyó dentro del combo) |
| MOTOR_V2 | **PROBABLE** | 0,42 | 0,91 | 0,16 | 2 | 0,86 | A_SWING_PERSONAL | cartera V3-C del origen 2026 (motor_v3c_20261208: sin CME sin ajuste de roll ni H1, K70; topes ≤ 2 por activo, ≤ 4 por arquetipo) en ETF, A MEDIO TAMAÑO 12 meses aunque la posterior dé más (regla pre-registrada de V3-C por K70; la relectura A6 del HOLDOUT A5, 1,10, es informativa y no cambia el tamaño); regenerar 2027-01-01 | 12 m de forward en exceso de caja <= 0; verificar antes SHY con retorno total independiente |
| PRE_FOMC | **PROBABLE** | 0,30 | 0,90 | 0,10 | 2 | 0,84 | A_SWING_PERSONAL / FTMO | ES/MES o US500 el día del comunicado | forward por calendario |
| MACRO_RP | **PROBABLE** | 0,30 | 0,89 | 0,09 | 1 | 0,78 | A_SWING_PERSONAL | ETF (RP4: rotación curva/crédito, casi neutral en exposición); K66 medido | 12 m de forward en exceso de caja <= 0 |
| MVC1 | **PROBABLE** | 0,24 | 0,88 | 0,07 | 2 | 0,77 | A_SWING_PERSONAL | ETF; casi redundante con el motor (corr 0,49) | 12 m de forward en exceso de caja <= 0 |
| SOM_FRANKLIN | **POSIBLE** | 0,27 | 0,83 | 0,03 | 1 | 0,60 | C_PROP_INTRADIA | NT8/MT5 | forward |
| TESOROS_FIN_MES_LARGO | **POSIBLE** | 0,25 | 0,80 | -0,00 | 0 | 0,49 | A_SWING_PERSONAL | ZN/ZF o TLT/IEF: comprar al cierre del antepenúltimo día hábil, vender al cierre del último | 12 m de forward <= 0 |
| IBS_NQ | **POSIBLE** | 0,26 | 0,79 | -0,01 | 1 | 0,48 | A_SWING_PERSONAL | IBKR ETF (QQQ) o MNQ >= 150K al cierre 15:55 NY con overnight (NO apta para props intradía flat 16:40 ET); correlaciona con CARRIL2/IBS_US2 | forward 12 m con R neto por mes <= 0 |
| C2VZ_GLOBEX | **POSIBLE** | 0,18 | 0,78 | -0,02 | 2 | 0,43 | C_PROP_INTRADIA | NT8: señal C2_VZ al cierre CBOE, compra 18:00 ET y sale 09:30 ET dentro de la sesión CME (no cruza el plano diario), stop 0,5 × ATR20, NQ/ES/YM/RTY; sólo papel (peso 0 en la vía) | 12 m de forward con R neto por mes <= 0; la fricción se come ≈ 3/4 del bruto: con stop más ancho sería otra regla (pre-registro nuevo) |
| NQ_TR | **POSIBLE** | 0,66 | 0,77 | -0,02 | 0 | 0,41 | C_PROP_INTRADIA | NT8, 1–2 micros MNQ por estrategia en una cuenta prop | corte por caída del e-proceso de regimen_forward (CANASTA_TR) |
| RQ5 | **POSIBLE** | 0,15 | 0,69 | -0,10 | 1 | 0,14 | C_PROP_INTRADIA | NT8 EdgeLabRQ5.cs | forward |
| CRIPTO_V3 | **PISTA** | 0,13 | 0,62 | -0,22 | 1 | 0,00 | B_CRIPTO_PERPETUOS | contenida en CRIPTO_COMBO (corr 0,59): no se opera aparte | forward |
| FXF3 | **PISTA** | 0,00 | 0,50 | -0,23 | 1 | 0,00 | A_SWING_PERSONAL | TLT/IEF fin de mes | HOLDOUT A5 |
| BONOS_GD30_AL30 | **PISTA** | -0,16 | 0,36 | -0,54 | 1 | 0,00 | F_BONOS_AR | Matriz/VetaFLAT | 3 meses grabados con costo de rueda |
