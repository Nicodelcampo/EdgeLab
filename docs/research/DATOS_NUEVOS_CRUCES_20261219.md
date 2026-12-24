# Datos nuevos del 2026-12-19: para qué sirven y con qué cruzarlos

Estado: PROPUESTA — mapa de aplicaciones; no mide ganancias ni gasta pruebas. Los conteos de frecuencia citados son descriptivos.
Datos (todos fuera del repo, validados el 2026-12-19, corte 2026-09-30):

| Dataset | Ruta | Cobertura | Grano | Uso a tiempo (point-in-time) |
|---|---|---|---|---|
| Opciones QQQ (espejo MIT de Dubach) | `E:/QQQ_espejo_publico/qqq` | 2011-03 → 2025-12-15, 15,3 M filas | Foto 16:00 por contrato: OI, volumen, bid/ask, IV, griegas BSM | Foto de D−1 para decidir en D; el OI del día es dudoso (verificar) |
| COT desagregado + TFF (CFTC) | `E:/CFTC_COT_publico` (+ `2026_ene_sep`) | 2010 → foto 2026-09-22 | Semanal (martes), por clase de operador | Usar desde el lunes siguiente a la publicación (viernes) |
| N-PORT (SEC DERA) | `E:/SEC_NPORT_DERA_piloto` | 2019T4 → 2026T2, 27 trimestres | Por fondo; público ≈ 1 informe por trimestre | Desde la aceptación EDGAR + 1 día hábil; enmiendas desde su propia aceptación |
| ALFRED empleo (PAYEMS) | `E:/ALFRED_piloto` | 1955 → vintage 2026-09-30 | Mensual con todas las versiones | Cada valor desde su vintage |
| Futuros VIX (Cboe, archivo) | `E:/CBOE_VX_publico/archivo` | 2004 → 2018 (2014–18 sólo ene–ago) | Diario por contrato | Liquidación del día; termina en 2018 |

Lo ya cerrado con estos datos hoy: muros de GEX por GEX máximo (0,2 toques/mes, sin potencia) y FF1 con costo actual (sin potencia).

## 1. Opciones QQQ: lo que todavía no se usó
Antecedentes: el GEX **agregado** ya se probó como dirección y filtro (NO_REPETIR) y como magnitud del día (PISTA_VIVA); los muros
lejanos no se tocan. Lo que no existe en EdgeLab es la **estructura por strike y por vencimiento**.

| # | Cruce | Mecanismo y fuente | Con qué de EdgeLab | Frecuencia | Prioridad |
|---|---|---|---|---|---|
| A1 | **Pinning en días de vencimiento**: el precio se acerca al strike de mayor OI del vencimiento del día por la tarde | Cobertura de dealers con gamma alta cerca del vencimiento (Ni, Pearson y Poteshman 2005; Golez y Jackwerth 2012 en futuros del S&P) | M1 de NQ; ventana 14:00–15:55 en días con vencimiento QQQ; prop intradía | Viernes semanales desde 2011, ~3/semana desde 2021, diarios desde 2023 (conteo abajo) | **1** |
| A2 | Gamma local cerca del precio (no los muros): signo de la gamma de dealers en ±1 % del spot | Gamma negativa local amplifica el rango; positiva lo frena | Día de tendencia y rupturas (NQ_TR, Franklin: pistas vivas) | Diaria | 3 (cuidar: GEX agregado como filtro de T/RQ5 es NO_REPETIR) |
| A3 | Volatilidad implícita propia del NDX: plazo corto (≤ 7 días) contra 30 días, y skew | Hoy se usan VIX9D/VIX (S&P) para NQ; la del NDX es la propia | C2_VZ y F-COMPRESION-VOL-CRECE (PISTA_VIVA) en NQ | Diaria | 2 |
| A4 | Tamaño por volatilidad implícita en cuentas prop | Riesgo diario esperado del NDX antes de abrir | `python -m edgelab cuenta` con IBS_NQ / CARRIL2 en Phidias y Lucid | Diaria | 2 (dinero directo, no edge nuevo) |
| A5 | Cambio de OI por strike (posicionamiento nuevo) | Flujo informado de opciones (Pan y Poteshman); sin lado comprador, sólo aproximación | IBS_NQ (POSIBLE) como filtro de dirección | Diaria | 4 |

## 2. COT desagregado y TFF
Antecedentes: `F-COT-LIQUIDEZ-SEMANAL` (EN_SEGUIMIENTO) usa el COT legado (no comerciales); COT como filtro de T/RQ5 es NO_REPETIR.

| # | Cruce | Mecanismo | Con qué | Frecuencia | Prioridad |
|---|---|---|---|---|---|
| B1 | **Provisión de liquidez por clase**: ir contra el cambio semanal de *managed money* (desagregado: CL, NG, GC, SI, HG) y de *leveraged funds* (TFF: ES, NQ, RTY, 6E, 6J, 6B, ZN, ZB) | Kang, Rouwenhorst y Tang (2020): los que demandan liquidez pagan prima a la semana siguiente; separar clases limpia la señal del COT legado | M1 NT8 de esos 16 futuros; swing semanal → Phidias Premium | ~16 mercados × 4 semanas | **2** |
| B2 | *Swap dealers* (flujo de fondos indexados) en CL/NG/GC | Tamaño del roll de commodities | Sin segundo contrato no hay spread; sólo dimensiona | Semanal | 5 |
| B3 | *Asset managers* en ES/NQ como régimen lento | Posicionamiento extremo y reversión | IBS_US2 / CARRIL2 | Semanal | 4 |

## 3. N-PORT
| # | Cruce | Mecanismo | Con qué | Prioridad |
|---|---|---|---|---|
| C1 | **Flujo forzado nuevo: fondos que venden calls** (QYLD/XYLD, JEPQ/JEPI y similares) | Ruedan sus calls en fechas fijas; su tamaño (N-PORT) dice cuánta gamma larga reciben los dealers; tablas de derivados del N-PORT traen strike y vencimiento de lo vendido | Pinning (A1) y volatilidad del NDX alrededor de la fecha de rueda | 3 |
| C2 | Patrimonio de ETF apalancados para escalar FF1 | Dosis del rebalanceo | FF1 (sin potencia aislado) | 6 |

## 4. ALFRED
| # | Cruce | Uso | Prioridad |
|---|---|---|---|
| D1 | **Auditoría de mirar el futuro** en patas macro (MACRO_RP, MVC1, PRE_FOMC): ¿usaron datos revisados? | Re-armar sus variables macro con el valor que existía cada día | 3 (integridad de lo vivo, no edge nuevo) |
| D2 | Sorpresa de empleo (primera publicación contra tendencia) | Ya hay NO_REPETIR en reacción intradía a datos; sólo como régimen swing | 6 |

## 5. Futuros de VIX (2004–2018)
| # | Cruce | Uso | Prioridad |
|---|---|---|---|
| E1 | Base VX1 − VIX (contango/backwardation) como régimen de IBS y CARRIL2 | Termina en 2018: sirve para calibrar un sustituto diario (VIX3M/VIX del índice de Cboe) que llegue a 2026 | 4 |

## 6. Orden de trabajo propuesto
1. **A1 pinning**: contar eventos (hecho, abajo) → pre-registro con una regla fija (dirección hacia el strike a las 14:00, salida 15:55) y
   placebo de strike movido.
2. **B1 COT por clase**: extiende un factor EN_SEGUIMIENTO con clases limpias en 16 futuros; swing semanal apto para Phidias.
3. **A3 + A4 volatilidad implícita del NDX**: transferencia de C2_VZ con la vol propia del NDX y tamaño de cuentas prop.
4. **C1 fondos de calls cubiertas** y **D1 auditoría con ALFRED**.

## Hallazgo de calidad: series ajustadas en las opciones de QQQ
- Hay strikes no estándar (p. ej. 34,63; 44,63; 129,78; 409,78): son **series ajustadas por la OCC** tras distribuciones especiales, con
  entregable distinto de 100 acciones. Peso: 34 % de las filas en 2014, 11 % en 2015, 27 % en 2024, 9 % en 2025; ≈ 0 el resto.
- **Regla para todo uso:** excluir strikes que no sean múltiplos de 0,5 (o filtrar por `contract_id` estándar). Sin esto, el OI por strike
  y el GEX quedan contaminados. El conteo de muros de GEX de hoy no aplicó este filtro: su conclusión (muros lejanos, sin frecuencia) se
  sostiene porque los muros por GEX máximo son estándar en 2016–2023, pero hay que repetir el conteo con el filtro antes de reusarlo.

## Conteo A1 (sin ganancias, strikes estándar, vencimientos de 1–4 días)
- Strike de mayor OI del vencimiento, foto del día anterior: mediana de distancia al cierre previo ≈ 2 % (suele ser un put fuera del dinero).
- Vencimientos con ese strike a ≤ 1 % del cierre previo: **2,5 por mes** en 2011–2025; **5,1 por mes desde 2022** (vencimientos diarios).
  A ≤ 1,5 %: 3,6 por mes.
- Ojo: este conteo usó todos los meses 2011–2025, incluidos los de HOLDOUT A5 intercalados (sólo fechas de vencimiento y precio de QQQ,
  sin resultados de NQ). El pre-registro debe contar y medir sólo DESC.
- Lectura: hay eventos suficientes desde 2022 para una regla intradía; antes de 2022 son pocos. El pre-registro debería medir el pinning
  con el strike de mayor OI **cerca del precio** (por ejemplo, el de mayor OI dentro de ±1 % a las 14:00), no el máximo absoluto.
