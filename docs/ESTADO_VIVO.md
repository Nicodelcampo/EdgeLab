# Estado vivo de EdgeLab (snapshot maestro de contexto)

Estado: VIGENTE
Fecha: 2027-01-02
Fuente: generado por `python tools/contexto_vivo.py --write` (no editar a mano).

## 1. Anclas e Invariantes (fail-closed)
- North Star SHA-256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`
- Holdout A4/A5: frontera `2026-10-01 (20261001)` (`edgelab/holdout.py`); A5 `7 DESC / 2 REP / 3 HOLDOUT`
- Indice obligatorio: `docs/research/LEER_ANTES_DE_CADA_CORRIDA.md` v8 (2026-12-08)
- Contador global: `997` campanas / `538,668,476` pruebas registradas
- Edges promovidos: `ninguno` (`EDGES_DISCOVERED.md`)
- Enmiendas firmadas (`docs/incidents/`): HOLDOUT-A3, HOLDOUT-A4, HOLDOUT-A5, LECTURA-A1, HOLDOUT-A6, HOLDOUT-A7, MDE-A1, BOLETA-VIVA; lectura de resultados: LECTURA-A1 (Pregunta 1 y 2)
- Errores con resultados afectados (`config/errores_afectados.json`, `tools/grafo_integridad.py`): K68: 4 afectadas; K69: 5 afectadas; K70: 2 afectadas; K71: 5 afectadas; K72: 0 afectadas; K73: 8 afectadas; K74: 0 afectadas; K75: 0 afectadas; K76: 0 afectadas; K77: 0 afectadas; K78: 0 afectadas; K79: 0 afectadas; K80: 0 afectadas; K81: 0 afectadas; K82: 0 afectadas; K83: 0 afectadas; K84: 0 afectadas; K85: 0 afectadas; K86: 0 afectadas; K66 (financiación de ETF) remedido en `k66_remedicion_20261130`

## 2. Guardas y Leyes Empiricas Activas
- Costos canonicos unicos: `edgelab/costos.py` (`config/costos/costos_canonicos.json`); prohibido tablas ad-hoc
- Medicion: unidad R sobre stop inicial (bruto+neto, mini+micro); causalidad por prefijo verificada
- Friccion relativa: no elegir micro-edges donde friccion/R > 0.08; stop amplio frente a friccion
- M1 (K40/K43): stop al nivel salvo hueco; toda familia M1 calibra contra ticks por `a5.calibrar_por_sesion`
- Cadena unica: `tools/tablas.py` / `edgelab/research/ejecucion.py`; K27 potencia>=0.8; K51 contado antes; K55/K56 grilla
- Memoria activa (`edgelab/research/memoria_activa.py`): proponer algo en NO_REPETIR exige `Cambio respecto a falla previa:`
- Puertas de salida: `puerta_kernel.py` (pre-push Kaggle AST/holdout/sintetico) y `tools/puerta_corrida.py`

## 3. Pistas Vivas y Canastas en Papel
- Pistas vivas (`PISTA_VIVA`): 175 | Palancas (`PALANCA_DE_DISENO`): 175
  - `F-HL-BN-53` (2027-01-02): Funding HL Binance 8h ALL y S1
  - `F-EXTREMO-GIRO-59` (2027-01-02): EXTREMO-GIRO con funding relativo
  - `F-BTC15-53` (2027-01-02): Kalshi BTC15 contra favorito
  - `F-ALL-RECOTIZAR-57` (2027-01-02): Recotizar una vez tras deterioro BN de medio spread HL
  - `F-YEN50` (2027-01-01): Fixing en ticks GBPJPY 30 s y spread previo de USDJPY a 300 s
  - `F-YEN49` (2027-01-01): EURJPY ticks y combinación con USDJPY en Tokio
- Papel/forward, nivel PROBABLE (`docs/cartera/EDGES_PROBABLES.md`): CRIPTO_COMBO, TEMPORADA_INTL4, CARRIL2, PRIMAS_CANASTA, IBS_US2, OFI, CM4, MOTOR_V2, PRE_FOMC, MACRO_RP
- Retiradas por refutadas: carteras v2, v3 y B (`docs/cartera/CANASTAS_VIGENTES.md`)

## 4. Bloqueado / NO_REPETIR (451 vigentes en FACTORES.jsonl)
- `F-SPREAD-8H-59` (2027-01-02): SPREAD-8H con funding relativo
- `F-HL-BN-ALL-TAKER-54` (2027-01-02): ALL demorada taker en ambas bolsas con una foto de libro
- `F-ALL-RELOJ-56` (2027-01-02): ALL esperar tras aviso HL y seguir agresor Binance 5s sin contexto
- `F-ALL-MAKER-55` (2027-01-02): ALL maker con tres fotos por moneda y cobertura diferida
- `F-ALL-ADAPTATIVA-58` (2027-01-02): ALL ejecución por intensidad de funding 3/6 y costos puntuales
- `F-TOKIO47` (2027-01-01): Filtros de subida, spread y últimos 60 controles para Tokio
- `F-LDN50` (2027-01-01): Reversión primera descarga GBPJPY EURGBP 08:01 Londres
- `F-HORAS52` (2027-01-01): Reversión de cierre internacional y continuidad confirmada GBPJPY
- `F-FREC51` (2027-01-01): Ampliar Tokio a días sin pago y reversiones de 30 s
- `F-E0-PCR30-MESETA-RTH-DESC` (2027-01-01): Meseta p75/p80/p85 y transferencia cross-asset de PCR30 (IWM->RTY, SPY->ES, Q…
- `F-CL50` (2027-01-01): CL contexto de OVX inventario y curva
- `F-CL48` (2027-01-01): CL primera perforación con volumen y rechazo
- `F-CL47` (2027-01-01): CL primera ruptura M1 del rango 09:30 a 09:59 NY en inicio de mes
- `F-SOFTS-COMMODITIES-CFD-NO` (2026-12-31): Reversion IBS extrema (M1) y ventana Goldman Roll bdom 5-9 (M2) en 8 CFDs Duk…
- `F-SETTLEMENT-CLOCKS-CME-NO` (2026-12-31): Cuatro relojes institucionales de settlement/fixing en 20 anos de M1 CME (CL…
- `F-PISTAS-NICO66FX-T2-T3-DESC` (2026-12-31): Pruebas DESC de Pista 2 (subastas DAX XETRA + HELIOS H1 Pullback/RE12/SC_FADE…
- `F-ORTOGONALES-PROPS-DESC` (2026-12-31): Cuatro familias intradia ortogonales para props: P1 bonos ZN/ZB (reversion y…
- `F-ORO-TOPE-42` (2026-12-31): Base 37 con oro hasta 16:30 sin reservar entradas de índices de 15:55
- `F-GOLD-REOPEN-SEC-NO` (2026-12-31): Fade de la reapertura del oro XAUUSD (18:05 NY -> 20:00 NY) hacia 60s/300s/90…
- `F-GESTION-DINAMICA-SL-TP-DESC` (2026-12-31): Modificar dinamicamente TP<->SL segun penetracion de precio, tiempo (fraccion…
- `F-FX-RUPTURAS-REGIMEN-MACRO-NO` (2026-12-31): Rupturas H4 Donchian (L=20) y H1 rango Londres 3h (07-10 UTC) en 13 pares FX…
- `F-FX-LIMITE-PASIVO-SELECCION-ADVERSA-NO` (2026-12-31): Ordenes limite pasivas (fill-through estricto) en reversiones intradia cortas…
- `F-FX-DN-VECINAS-JPY-NO` (2026-12-31): Generalizacion de spread dolar-neutral a otros cruces JPY (EURJPY_AUDJPY, GBP…
- `F-FX-CROSS-ASSET-OLS-L60-NO` (2026-12-31): Reversion multi-dia por residuo OLS causal L=60d entre FX y commodities/bonos…
- `F-FIXES-ECB-LBMA-Y-SWEEP-CONT-NO` (2026-12-31): Fixes ECB 14:15 CET, LBMA oro 10:30/15:00 UK y continuacion de barrida de ran…
- `F-E0-LETF-SALIDA-PROPS-NO` (2026-12-31): Diagnostico E0 de salida anticipada en 15:30 NY (costo marginal 0) para posic…
- `F-E0-EURGBP-TRIANGULAR-AUDIT-DESC` (2026-12-31): Auditoria quirurgica DESC de EURGBP |b(t)|>1,5 pb exact_1s (latencia 0..+5s,…
- `F-COLAB-GPU-MAXNULL-M1-NO` (2026-12-31): Escaneo GPU max_null (100.000 permutaciones sign-flip) sobre 840 celdas (M1_C…
- `F-BONOS-CONT-STOP-ANCHO-DESC` (2026-12-31): Continuacion matinal en bonos del Tesoro ZN/ZB (W1 08:00-09:45, W2 08:25-09:0…
- `F-BINARIAS-RELOJES-Y-MACRO-DESC` (2026-12-31): Cuatro familias de relojes institucionales y macro para binarias 5m/15m en ve…
- Ver lista completa `NO_REPETIR` (451) en `docs/research/FACTORES.jsonl`

## 5. Holdout Consumido y Aperturas
- Familias con sesiones miradas: `AREAS_EXP_1_CRUZADO`<=20261022, `LUXIMB_FADE_VISOR`<=20261021, `M2_WMR_DAILY_PREFIX`<=20260930
- Aperturas confirmatorias activas: 79 (ZONAS_GAPS:ZGAP-NQ-CANASTA, U1_RACIMOS_GRILLA_NQ:U1-RACIMOS-GRILLA-NQ, U1_ZONAS_BT2_NQ:U1-ZONAS-BT2-NQ, U1_ZONAS_BT2_ES:U1-ZONAS-BT2-ES, U1_RACIMOS_GRILLA_ES:U1-RACIMOS-GRILLA-ES)

## 6. Arranque y Cierre Obligatorios (4 comandos)
1. `python tools/estado.py`  2. `python tools/antecedentes.py "<idea>" --familia <FAM>`
3. `python tools/puerta_corrida.py --prereg <PREREG.md> --modulo <mod> --exigir-contada`  4. `python tools/cierre.py`
