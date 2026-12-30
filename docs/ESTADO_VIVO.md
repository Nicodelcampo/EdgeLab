# Estado vivo de EdgeLab (snapshot maestro de contexto)

Estado: VIGENTE
Fecha: 2026-12-30
Fuente: generado por `python tools/contexto_vivo.py --write` (no editar a mano).

## 1. Anclas e Invariantes (fail-closed)
- North Star SHA-256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`
- Holdout A4/A5: frontera `2026-10-01 (20261001)` (`edgelab/holdout.py`); A5 `7 DESC / 2 REP / 3 HOLDOUT`
- Indice obligatorio: `docs/research/LEER_ANTES_DE_CADA_CORRIDA.md` v8 (2026-12-08)
- Contador global: `997` campanas / `538,668,476` pruebas registradas
- Edges promovidos: `ninguno` (`EDGES_DISCOVERED.md`)
- Enmiendas firmadas (`docs/incidents/`): HOLDOUT-A3, HOLDOUT-A4, HOLDOUT-A5, LECTURA-A1, HOLDOUT-A6, HOLDOUT-A7, MDE-A1, BOLETA-VIVA; lectura de resultados: LECTURA-A1 (Pregunta 1 y 2)
- Errores con resultados afectados (`config/errores_afectados.json`, `tools/grafo_integridad.py`): K68: 4 afectadas; K69: 5 afectadas; K70: 2 afectadas; K71: 5 afectadas; K72: 0 afectadas; K73: 8 afectadas; K74: 0 afectadas; K75: 0 afectadas; K76: 0 afectadas; K77: 0 afectadas; K78: 0 afectadas; K79: 0 afectadas; K80: 0 afectadas; K81: 0 afectadas; K82: 0 afectadas; K83: 0 afectadas; K84: 0 afectadas; K66 (financiación de ETF) remedido en `k66_remedicion_20261130`

## 2. Guardas y Leyes Empiricas Activas
- Costos canonicos unicos: `edgelab/costos.py` (`config/costos/costos_canonicos.json`); prohibido tablas ad-hoc
- Medicion: unidad R sobre stop inicial (bruto+neto, mini+micro); causalidad por prefijo verificada
- Friccion relativa: no elegir micro-edges donde friccion/R > 0.08; stop amplio frente a friccion
- M1 (K40/K43): stop al nivel salvo hueco; toda familia M1 calibra contra ticks por `a5.calibrar_por_sesion`
- Cadena unica: `tools/tablas.py` / `edgelab/research/ejecucion.py`; K27 potencia>=0.8; K51 contado antes; K55/K56 grilla
- Memoria activa (`edgelab/research/memoria_activa.py`): proponer algo en NO_REPETIR exige `Cambio respecto a falla previa:`
- Puertas de salida: `puerta_kernel.py` (pre-push Kaggle AST/holdout/sintetico) y `tools/puerta_corrida.py`

## 3. Pistas Vivas y Canastas en Papel
- Pistas vivas (`PISTA_VIVA`): 131 | Palancas (`PALANCA_DE_DISENO`): 166
  - `F-PRIMAS-CANASTA-HOLDOUT-CORREGIDO` (2026-12-30): PRIMAS_CANASTA en HOLDOUT con la regla completa, los seis fondos de bonos y metales (K77)
  - `F-ES-VETO-ENERGIA-23` (2026-12-29): Seguir presión NQ en ES, omitir si CL acompaña y su rango matinal supera 1 %
  - `F-ES-CL-SENSORES-18` (2026-12-29): Consenso externo subcosto en ES 10:32 con petróleo en sentido inverso
  - `F-RQ5-ES5N-REVISADAS` (2026-12-28): RQ5 (NQ y ES) y ES5N (ES) de fábrica con causas, salidas y entradas
  - `SOM_FRANKLIN_EN_PROP` (2026-12-27): Som y Franklin en una cuenta prop
  - `F-RUPTURAS-NQ-TRAS-BALANCE-GIGANTE` (2026-12-27): ORB_NQ y RUPTURA_PREVIA con contexto, el día después del balance de una gigante tecnológica
- Papel/forward, nivel PROBABLE (`docs/cartera/EDGES_PROBABLES.md`): CRIPTO_COMBO, TEMPORADA_INTL4, CARRIL2, PRIMAS_CANASTA, IBS_US2, OFI, CM4, MOTOR_V2, PRE_FOMC, MACRO_RP
- Retiradas por refutadas: carteras v2, v3 y B (`docs/cartera/CANASTAS_VIGENTES.md`)

## 4. Bloqueado / NO_REPETIR (406 vigentes en FACTORES.jsonl)
- `F-Z-RTY-SE-CIERRA` (2026-12-30): Z en Russell (RTY) con sus parámetros de fábrica
- `F-VENDER-SEGURO-DE-BOLSA-ES-BOLSA` (2026-12-30): Prima por vender protección del S&P todos los meses (índice PUT de CBOE)
- `F-UN-MERCADO-ARRASTRA-A-OTRO-NO` (2026-12-30): Seguir en un futuro lo que ya hicieron otros (Asia a Europa, cobre a Russell,…
- `F-ROTACION-NASDAQ-DOW-RUSSELL-NO` (2026-12-30): Seguir al Dow o al Russell cuando a las 10:30 van al revés que el Nasdaq
- `F-RETROCESO-EN-TENDENCIA-SE-APAGO` (2026-12-30): Comprar bonos, materias primas o divisas en tendencia de seis meses después d…
- `F-REGLAS-POCO-TRABAJADAS-ENTRADA-Y-SALIDA-NO-MEJORAN` (2026-12-30): Diez reglas intradía poco trabajadas (cierre que se devuelve, sobreventa, ene…
- `F-REFUGIO-ESCRITO-A-MANO-NO-PAGA-EN-ORO` (2026-12-30): Oro como refugio por regla: derrumbe del S&P, noche siguiente, puntaje de sei…
- `F-RECOMPRAS-Y-VEDA-INTRADIA-NO` (2026-12-30): Comprar la caída de la mañana con la ventana de recompras de acciones abierta…
- `F-PISTAS-INTRADIA-SIN-LEER-AGOTADAS` (2026-12-30): Reordenar por neto las reglas intradía con ficha que nunca se leyeron afuera
- `F-ORO-SIGUE-EL-ALMUERZO-NO-SE-REPITE` (2026-12-30): Oro: seguir a las 05:30 UTC lo que corrió 0,1 rangos o más mientras Shanghái…
- `F-ORO-SHANGHAI-MINUTO-FIJO-NO` (2026-12-30): Oro en el minuto en que salta el volumen, todos los días: 05:30 UTC (02:30 de…
- `F-ORO-REFUGIO-0301-SE-DESCARTA` (2026-12-30): Oro a las 03:01 con todos los factores juntos, versión original (LA FIJA)
- `F-ORO-0301-REP-HOLDOUT-NO` (2026-12-30): Oro a las 03:01 de Nueva York con unos 250 factores juntos, promedio de cinco…
- `F-ORO-0301-ADAPTARSE-MAS-RAPIDO-EMPEORA` (2026-12-30): Reaprender cada mes, olvidar lo viejo y pesar 42 maneras por su acierto recie…
- `F-NQ-VENTANAS-LIBRES-CINCO-NO` (2026-12-30): NQ 03:01-08:15 y 15:01-15:55: seguir la tarde que Europa no operó, el premerc…
- `F-NO-CERRAR-15-55-NO-AGREGA` (2026-12-30): Sostener hasta otra sesión las diez reglas intradía poco trabajadas, todas o…
- `F-MOTIVOS-LENTOS-NO-DICEN-EL-DIA-DEL-ORO` (2026-12-30): Tasa real, dólar, VIX, bono, bolsa a 20 días y riesgo geopolítico para la dir…
- `F-MORDIDA-TAMPOCO-CON-CONTEXTO` (2026-12-30): Mordida en campana buena según 14 contextos, el estado del día y 180 cruces d…
- `F-MORDIDA-EN-CAMPANA-NO-ATRAE` (2026-12-30): Campana muy buena del perfil de volumen con un pedazo sin volumen, reconocida…
- `F-JAPON-NOCTURNO-SE-CIERRA` (2026-12-30): Yen nocturno en contra y Nikkei menos ES a favor como aviso de la sesión regu…
- `F-INDICE-ATRASADO-CONTRA-OTROS-MERCADOS-NO` (2026-12-30): Operar RTY, YM y ES hacia lo que piden bonos, petróleo y euro (relación de 60…
- `F-IBS-LIMITE-NO-AGREGA` (2026-12-30): Entrar en la compra de IBS con orden límite 0,25 rangos debajo de la apertura…
- `F-GOLPE-DE-APERTURAS-Y-FIJACIONES-NO` (2026-12-30): Ir en contra de un golpe de 0,15 rangos tras las aperturas y fijaciones de pr…
- `F-FLUJOS-ANUNCIADOS-INDICES-NO-PAGAN` (2026-12-30): Flujos conocidos antes en índices: vender el día o la semana de salidas a bol…
- Ver lista completa `NO_REPETIR` (406) en `docs/research/FACTORES.jsonl`

## 5. Holdout Consumido y Aperturas
- Familias con sesiones miradas: `AREAS_EXP_1_CRUZADO`<=20261022, `LUXIMB_FADE_VISOR`<=20261021
- Aperturas confirmatorias activas: 81 (ZONAS_GAPS:ZGAP-NQ-CANASTA, U1_RACIMOS_GRILLA_NQ:U1-RACIMOS-GRILLA-NQ, U1_ZONAS_BT2_NQ:U1-ZONAS-BT2-NQ, U1_ZONAS_BT2_ES:U1-ZONAS-BT2-ES, U1_RACIMOS_GRILLA_ES:U1-RACIMOS-GRILLA-ES)

## 6. Arranque y Cierre Obligatorios (4 comandos)
1. `python tools/estado.py`  2. `python tools/antecedentes.py "<idea>" --familia <FAM>`
3. `python tools/puerta_corrida.py --prereg <PREREG.md> --modulo <mod> --exigir-contada`  4. `python tools/cierre.py`
