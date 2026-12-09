# CARRIL2_ETF: las reglas de Carril 2, congeladas, en 21 ETF nunca usados para ellas (pre-registro, 2026-12-09)

Estado: PRE-REGISTRO — EF4 de transferencia (datos limpios para estas reglas: DESC y REP de A5 se leen juntos, una vez). Familia
`CARRIL2_ETF` (padre `CARRIL2_A5`). **Pruebas: 2** (P1 sectores, P2 países; BH q 0,10). North Star sha256
`16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Herramienta: `tools/carril2_etf.py bajar → potencia → commit → correr`. Pedido de Nico (2026-12-09): «Dale» (Carril 2 ampliado a más
activos para subir la frecuencia).
Cambio respecto a falla previa: CONFIANZA_SIN_FORWARD H1 (8 índices extranjeros) y CARRIL2_EMD ya midieron la transferencia y mostraron
que desde 2009 afuera no le gana al control. Acá no se re-mide nada visto: sólo ETF donde estas reglas nunca corrieron, y el criterio
«desde 2009 > 0 y por encima del control N» se exige de antemano para confirmar.

## Mercados, reglas y datos
- P1 (SECT): XLB, XLE, XLF, XLI, XLP, XLU, XLV, XLY, IYR. Reglas C2_IBS, C2_D7, C2_TT, C2_TOM, C2_VBB (VIX de EE. UU.).
- P2 (PAIS): EWA, EWC, EWG, EWH, EWJ, EWP, EWS, EWT, EWU, EWW, EWY, EWZ. Las mismas reglas sin VBB (K61: el VIX de EE. UU. no mide su
  volatilidad; en H1 dio negativo).
- Excluidos: SPY y XLK (piezas del motor V3), EMD/RTY e índices extranjeros (ya vistos), ROT (razón ES/GC).
- Reglas sin tocar del módulo carril2 (`_senales`, `_senales2`; sus lectores de M1 no se usan), motor calibrado `sqx_catalogo.simular` vía `confianza_sin_forward._operar` (sin M1: peor
  caso, stop antes que objetivo). OHLC diario de Yahoo sin ajustar (`data/carril2_etf/PROCEDENCIA.json`, sha256 por archivo).
- K68: excluye — ETF de contado, sin roll; los dividendos caen como gap de apertura y castigan a los largos (conservador).
- Costos ESTIMADOS y declarados (K34, no hay componente canónico de ETF): 3 pb ida y vuelta en sectores, 5 pb en países; estrés al doble.
- Sólo operaciones con entrada y salida en DESC o REP (`holdout.mascara_a5_limpia`), descartadas apenas salen del motor; nada del HOLDOUT
  A5 ni del terminal.

## Qué se lee (una vez)
Pregunta 1: ¿gana? Canasta mensual (promedio de las series regla-mercado) en DESC+REP, t de una cola, BH q 0,10 sobre P1 y P2. Confirma
sólo si además la media desde 2009 es > 0 y la diferencia regla − control N desde 2009 es > 0.
Pregunta 2: ¿de dónde? Control N de cada regla (misma exposición, sin la señal) y la diferencia regla − control; se informan DESC y REP
por separado, por mercado, por regla y con costos de estrés (descriptivo, no cambia pesos ni elige mercados).
Potencia previa: `POTENCIA.json` (sólo cuenta meses): DESC+REP 250 y 270 meses → potencia 0,48–0,51 con Sharpe 0,35 y 0,74–0,77 con 0,50.
El HOLDOUT solo (84 y 91 meses) tiene 0,24–0,39: no se abre aislado; si P1 o P2 confirma, su apertura se pre-registra combinada (A6) con
la lectura de DESC+REP como estrato previo. Un nulo no cierra la familia.

## Si confirma
El grupo pasa como pieza de Carril 2 en ETF de contado (≈ 6 operaciones por mes por mercado), con tamaño de nivel POSIBLE hasta su
HOLDOUT; no se elige ningún subconjunto de mercados ni reglas con estos datos.

Antecedentes: CONFIANZA_SIN_FORWARD H1 (8 índices extranjeros, Sharpe 0,50, t 3,02; desde 2009 0,24), CARRIL2_EMD (no supera al control),
CARRIL2_MULTICLASE (no transfiere fuera de acciones), Carril 2 HOLDOUT A5 (CONFIRMA, Sharpe 1,06, t 2,42).
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §0, §2 (A5, embargo), §3 (K68/K72; K34 costos estimados declarados), §4, §10, §11.
K68: excluye — ETF de contado sin roll.
Diagnóstico de mecanismo: cero perillas nuevas: las reglas, umbrales y stops de Carril 2 sin barrido; 21 mercados declarados de
antemano; 2 pruebas.
Frecuencia: ≈ 6,6 operaciones por mes por mercado (IBS 2,2, D7 1,7, TT 1,7, TOM 1,0): ≈ 60 por mes en sectores, ≈ 80 en países. Se
evalúa por R neto por mes de la canasta.

## Justificación económica
Las reglas de Carril 2 cobran la prima por dar liquidez tras ventas de corto plazo (reversión), el flujo de fin de mes y el sesgo de los
martes. Son mecanismos del mercado de acciones en general, no de un índice: deberían aparecer en sectores y en países, con menos fuerza
donde el arbitraje con el índice es más barato.

## Cómo podría refutarse
Media ≤ 0 o sin significancia tras BH en DESC+REP, o positiva pero sin ganarle al control N desde 2009: las reglas no transfieren a ETF,
o transfieren sólo la exposición. Se publica el MDE.
