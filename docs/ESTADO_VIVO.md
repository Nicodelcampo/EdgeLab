# Estado vivo de EdgeLab (snapshot maestro de contexto)

Estado: VIGENTE
Fecha: 2026-12-25
Fuente: generado por `python tools/contexto_vivo.py --write` (no editar a mano).

## 1. Anclas e Invariantes (fail-closed)
- North Star SHA-256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`
- Holdout A4/A5: frontera `2026-10-01 (20261001)` (`edgelab/holdout.py`); A5 `7 DESC / 2 REP / 3 HOLDOUT`
- Indice obligatorio: `docs/research/LEER_ANTES_DE_CADA_CORRIDA.md` v8 (2026-12-08)
- Contador global: `997` campanas / `538,668,476` pruebas registradas
- Edges promovidos: `ninguno` (`EDGES_DISCOVERED.md`)
- Enmiendas firmadas (`docs/incidents/`): HOLDOUT-A3, HOLDOUT-A4, HOLDOUT-A5, LECTURA-A1, HOLDOUT-A6, HOLDOUT-A7, MDE-A1, BOLETA-VIVA; lectura de resultados: LECTURA-A1 (Pregunta 1 y 2)
- Errores con resultados afectados (`config/errores_afectados.json`, `tools/grafo_integridad.py`): K68: 4 afectadas; K69: 5 afectadas; K70: 2 afectadas; K71: 5 afectadas; K72: 0 afectadas; K73: 8 afectadas; K66 (financiación de ETF) remedido en `k66_remedicion_20261130`

## 2. Guardas y Leyes Empiricas Activas
- Costos canonicos unicos: `edgelab/costos.py` (`config/costos/costos_canonicos.json`); prohibido tablas ad-hoc
- Medicion: unidad R sobre stop inicial (bruto+neto, mini+micro); causalidad por prefijo verificada
- Friccion relativa: no elegir micro-edges donde friccion/R > 0.08; stop amplio frente a friccion
- M1 (K40/K43): stop al nivel salvo hueco; toda familia M1 calibra contra ticks por `a5.calibrar_por_sesion`
- Cadena unica: `tools/tablas.py` / `edgelab/research/ejecucion.py`; K27 potencia>=0.8; K51 contado antes; K55/K56 grilla
- Memoria activa (`edgelab/research/memoria_activa.py`): proponer algo en NO_REPETIR exige `Cambio respecto a falla previa:`
- Puertas de salida: `puerta_kernel.py` (pre-push Kaggle AST/holdout/sintetico) y `tools/puerta_corrida.py`

## 3. Pistas Vivas y Canastas en Papel
- Pistas vivas (`PISTA_VIVA`): 134 | Palancas (`PALANCA_DE_DISENO`): 98
  - `F-YEN-TRAS-FIX-TOKIO-25-Y-ULTIMO` (2026-12-25): Comprar yenes (6J) en el fix de Tokio, 09:55 de Tokio, el día 25 (o el viernes anterior) y…
  - `F-REVERSION-DE-DIA-EXIGE-CAIDA-AL-CIERRE` (2026-12-25): Comprar índices de 09:31 a 15:55 tras sobreventa (IBS < 0,10 o PÁNICO amplio) sólo paga si…
  - `F-METALES-DEVUELVEN-REAPERTURA` (2026-12-25): Metales: si entre 18:06 y 20:00 NY el precio se aparta 0,2 ATR del de 18:05, entrar en cont…
  - `F-GAS-SIGUE-TRAS-LIQUIDACION` (2026-12-24): Gas natural: el movimiento de 14:30 a 16:55 mayor que 0,8 desvíos sigue de 18:30 a 14:25
  - `F-DEVUELVE-1530-1550-DIA-SIGUIENTE` (2026-12-24): Índices de EE. UU.: si ayer se movió más de 0,15 ATR de 15:30 a 15:50, hoy operar al revés…
  - `F-V-CONTEXTO-INDICES-18-ANOS` (2026-12-23): Módulo V (compra al romper la banda de ruido sobre el VWAP) sólo con 2 de 3 contextos (ayer…
- Papel/forward, nivel PROBABLE (`docs/cartera/EDGES_PROBABLES.md`): CRIPTO_COMBO, TEMPORADA_INTL4, CARRIL2, PRIMAS_CANASTA, IBS_US2, OFI, CM4, MOTOR_V2, PRE_FOMC, MACRO_RP
- Retiradas por refutadas: carteras v2, v3 y B (`docs/cartera/CANASTAS_VIGENTES.md`)

## 4. Bloqueado / NO_REPETIR (236 vigentes en FACTORES.jsonl)
- `F-W-DOLAR-FIXES-COSTO-BAJO-NO` (2026-12-25): Vaivén diario del dólar alrededor de los fix en 6E, 6B y oro
- `F-TEMPORADA-INTL-TRAS-CAIDA-SESION-V2` (2026-12-25): TEMPORADA de una sesión sólo tras cinco sesiones en baja
- `F-SWING-INDICES-EN-PRUEBAS-NO` (2026-12-25): Pasar pruebas de fondeo de CFD con IBS_US2 y PÁNICO
- `F-S2I-PRIMAS-LENTAS-NO` (2026-12-25): Volver intradía las primas lentas (bonos y metales, estación, crédito, MACRO_…
- `F-S2I-CRIPTO-CANASTAS-CIERRE-DIARIO-NO` (2026-12-25): Cerrar y reabrir cada día las canastas CRIPTO_COMBO, FC84 u OFI para volverla…
- `F-RUPTURA-NY-FUNDING-BAJO-V2` (2026-12-25): Filtrar RUPTURA_NY por funding de ayer bajo su mediana
- `F-NOCHE-CIERRE-VENDEDOR-EXTREMO-NO` (2026-12-25): Comprar índices de 18:30 a 09:25 tras un cierre con volumen muy vendedor
- `F-FUTUROS-NOCHE-DIA-Y-MEDIA-HORA-NO` (2026-12-25): Oro y plata de noche contra día, misma media hora de días previos entre 14 fu…
- `F-FLUJOS-HORA-FIJA-RESTO-NO` (2026-12-25): Duración de fin de mes en ZN y ZB dentro del día, subastas del oro y la plata…
- `F-DEVUELVE-EN-CUENTA-50K` (2026-12-25): Operar la devolución del cierre con 3 o 4 micros en una cuenta de 50K
- `F-DEVUELVE-CIERRE-NO-PASA-A-EUROPA` (2026-12-25): Devolución del movimiento de cierre fuera de EE. UU.
- `F-CRIPTO-REVERSION-MADRUGADA-NO` (2026-12-25): Entre 00 y 03 UTC, contra la moneda que se apartó 2 desvíos de la lista, 8 ho…
- `F-CRIPTO-INTRADIA-LISTA-ANCHA-NO` (2026-12-25): Perpetuos de Binance con toda la lista: en juego, precio por open interest, a…
- `F-CRIPTO-CUANDO-COMPRAR-BTC-NO` (2026-12-25): Señales de cuándo estar comprado: premio de Coinbase, DVOL contra volatilidad…
- `F-CRIPTO-CONTRATOS-NUEVOS-VENDER-NO` (2026-12-25): Vender contratos recién nacidos, días 2 a 8, cubierto con BTC
- `F-CRIPTO-COBRO-FUNDING-ES-DIVIDENDO` (2026-12-25): Entrar antes del cobro del funding extremo para cobrarlo
- `F-AMPLITUD-ACCIONES-INTRADIA-INDICES-NO` (2026-12-25): Amplitud, dispersión, concentración y volumen de unas 870 acciones cada 5 min…
- `F-ACCIONES-SALTO-REVERSION-MEDIA-HORA-NO` (2026-12-25): Salto nocturno, reversión de la primera hora, misma media hora de ayer y últi…
- `F-ACCIONES-ORB-EN-JUEGO-NO` (2026-12-25): Ruptura de los primeros 5 minutos en las acciones con más volumen relativo de…
- `F-VENTA-APURADA-CIERRE-INTERRUPTOR-NOCHE-NO` (2026-12-24): Volumen firmado por minuto 15:15–16:15 en el 20 % más vendedor como interrupt…
- `F-RTY-CONTRA-ES-ANTES-DE-FIN-DE-MES-NO` (2026-12-24): Corto RTY y largo ES por sesión en la semana previa al fin de mes, corrida po…
- `F-PANICO-EN-CRIPTO-NO` (2026-12-24): PANICO de indices llevado a BTC y ETH, solo o contra una venta de altcoins
- `F-ORB-CONTEXTO-SENAL-NO-MEJORA` (2026-12-24): Filtros nuevos de ruptura y de día sobre el ORB de NQ con contexto: volumen,…
- `F-ORB-CONTEXTO-GESTION-NO-MEJORA` (2026-12-24): Cambiar la gestión del ORB de NQ con contexto: salida, stop, reentrada, corte…
- `F-ORB-CONTEXTO-CANASTA-NO-DIVERSIFICA` (2026-12-24): Sumar ES, YM, RTY o EMD al ORB de NQ con contexto, elegir índice por fuerza u…
- Ver lista completa `NO_REPETIR` (236) en `docs/research/FACTORES.jsonl`

## 5. Holdout Consumido y Aperturas
- Familias con sesiones miradas: `AREAS_EXP_1_CRUZADO`<=20261022, `LUXIMB_FADE_VISOR`<=20261021
- Aperturas confirmatorias activas: 62 (ZONAS_GAPS:ZGAP-NQ-CANASTA, U1_RACIMOS_GRILLA_NQ:U1-RACIMOS-GRILLA-NQ, U1_ZONAS_BT2_NQ:U1-ZONAS-BT2-NQ, U1_ZONAS_BT2_ES:U1-ZONAS-BT2-ES, U1_RACIMOS_GRILLA_ES:U1-RACIMOS-GRILLA-ES)

## 6. Arranque y Cierre Obligatorios (4 comandos)
1. `python tools/estado.py`  2. `python tools/antecedentes.py "<idea>" --familia <FAM>`
3. `python tools/puerta_corrida.py --prereg <PREREG.md> --modulo <mod> --exigir-contada`  4. `python tools/cierre.py`
