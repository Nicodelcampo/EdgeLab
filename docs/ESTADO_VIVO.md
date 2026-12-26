# Estado vivo de EdgeLab (snapshot maestro de contexto)

Estado: VIGENTE
Fecha: 2026-12-26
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
- Pistas vivas (`PISTA_VIVA`): 133 | Palancas (`PALANCA_DE_DISENO`): 107
  - `F-VOLUMEN-EXTREMO-CONTRA-INDICES` (2026-12-26): Ir contra la sesión de ayer en índices cuando tuvo volumen extremo
  - `F-YEN-TRAS-FIX-TOKIO-25-Y-ULTIMO` (2026-12-25): Comprar yenes (6J) en el fix de Tokio, 09:55 de Tokio, el día 25 (o el viernes anterior) y…
  - `F-RUPTURA-NQ-MESETA-DESDE-2020-POR-COSTO` (2026-12-25): La ruptura intradía del Nasdaq con contexto es una meseta desde 2020, y antes ya ganaba en…
  - `F-REVERSION-DE-DIA-EXIGE-CAIDA-AL-CIERRE` (2026-12-25): Comprar índices de 09:31 a 15:55 tras sobreventa (IBS < 0,10 o PÁNICO amplio) sólo paga si…
  - `F-MIEDO-VIX22-PRENDE-REVERSIONES` (2026-12-25): Las reversiones de día en índices (DEVUELVE y REVERSION_DE_DIA) pagan con el VIX de la vísp…
  - `F-METALES-DEVUELVEN-REAPERTURA-V2` (2026-12-25): Metales: si entre 18:06 y 20:00 NY el precio se aparta 0,2 ATR del de 18:05, entrar en cont…
- Papel/forward, nivel PROBABLE (`docs/cartera/EDGES_PROBABLES.md`): CRIPTO_COMBO, TEMPORADA_INTL4, CARRIL2, PRIMAS_CANASTA, IBS_US2, OFI, CM4, MOTOR_V2, PRE_FOMC, MACRO_RP
- Retiradas por refutadas: carteras v2, v3 y B (`docs/cartera/CANASTAS_VIGENTES.md`)

## 4. Bloqueado / NO_REPETIR (257 vigentes en FACTORES.jsonl)
- `F-SEGUIR-AYER-BONOS-DIVISAS-NO` (2026-12-26): Seguir el movimiento de ayer en divisas y bonos con volatilidad propia alta
- `F-SALIDAS-RUPTURA-NQ-NO-MEJORAN` (2026-12-26): Cortar temprano, arrastrar, cubrir o sumar en la ruptura del Nasdaq con conte…
- `F-RUPTURA-NQ-TAMANO-FIJO-ATR` (2026-12-26): Cambiar el tamaño de la ruptura del Nasdaq con contexto según VIX, volatilida…
- `F-RUPTURA-NQ-MAS-ENTRADAS` (2026-12-26): Segunda entrada tras el stop, ruptura de la tarde y acuerdo de ES y RTY sobre…
- `F-METALES-VOL-PROPIA-NO` (2026-12-26): Rupturas y rezagado que alcanza en oro, plata y cobre con volatilidad propia…
- `F-EIA-GOLPE-1036-NO` (2026-12-26): Seguir o revertir el golpe de 10:30-10:35 de los inventarios de petróleo y ga…
- `F-CRUCES-HORAS-POR-VOLATILIDAD-NO` (2026-12-26): Un mercado anticipa a otro a escala de horas (bonos, petróleo, oro, rotación…
- `F-CANASTA-REVERSION-MIEDO` (2026-12-26): Votar o juntar REVERSION_DE_DIA, DEVUELVE y CAIDA_FUERTE con VIX>22
- `F-YEN-TOKIO-LIMITE-NO` (2026-12-25): Entrar con límite en el yen tras el fix de Tokio
- `F-W-DOLAR-FIXES-COSTO-BAJO-NO` (2026-12-25): Vaivén diario del dólar alrededor de los fix en 6E, 6B y oro
- `F-TEMPORADA-INTL-TRAS-CAIDA-SESION-V2` (2026-12-25): TEMPORADA de una sesión sólo tras cinco sesiones en baja
- `F-SWING-INDICES-EN-PRUEBAS-NO` (2026-12-25): Pasar pruebas de fondeo de CFD con IBS_US2 y PÁNICO
- `F-S2I-PRIMAS-LENTAS-NO` (2026-12-25): Volver intradía las primas lentas (bonos y metales, estación, crédito, MACRO_…
- `F-S2I-CRIPTO-CANASTAS-CIERRE-DIARIO-NO` (2026-12-25): Cerrar y reabrir cada día las canastas CRIPTO_COMBO, FC84 u OFI para volverla…
- `F-RUPTURA-NY-FUNDING-BAJO-V2` (2026-12-25): Filtrar RUPTURA_NY por funding de ayer bajo su mediana
- `F-REVERSION-INDICES-COMPUESTA-DIA-NO` (2026-12-25): La misma compuesta sólo de 09:31 a 15:55
- `F-NOCHE-CIERRE-VENDEDOR-EXTREMO-NO` (2026-12-25): Comprar índices de 18:30 a 09:25 tras un cierre con volumen muy vendedor
- `F-METALES-REAPERTURA-VARIANTES-NO` (2026-12-25): Variantes de la reapertura: par oro-plata, objetivo en la referencia, esperar…
- `F-METALES-REAPERTURA-UMBRAL-03-VISPERA` (2026-12-25): Filtro de víspera movida (rango de 1 ATR o más) sobre la reapertura con 0,3 A…
- `F-METALES-PUBLICADAS-SESIONES-CALENDARIO-NO` (2026-12-25): Impulso entre sesiones, noche de Shanghái, prima de volatilidad del oro, sept…
- `F-METALES-HUECOS-REPO-NO` (2026-12-25): ORB COMEX con contexto de NQ, sobreventa, tres caídas, noche comprada, golpe…
- `F-METALES-DESCARTES-A-PRECIO-DE-HOY-NO` (2026-12-25): Descartes viejos por costo en metales rehechos a precio de hoy: ventas a los…
- `F-MATERIAS-4-CONDICIONES-BRUTO-V2` (2026-12-25): Entradas a favor en GC, HG y SI con volumen relativo alto, empuje de 30 min,…
- `F-INDICES-ASIA-LONDRES-GOLPE-NO` (2026-12-25): Índices: ir contra un golpe de 0,2 ATR entre 23:00 y 01:30 NY
- `F-IDEAS-WEB-NEON-FUTUROS-NO` (2026-12-25): ETF apalancados de petróleo y gas, inventarios del miércoles, noche de Shangh…
- `F-HORAS-FLACAS-GENERAL-NO` (2026-12-25): Ir contra golpes de 0,5 ATR en cualquier hora de poco volumen, fuera de metal…
- Ver lista completa `NO_REPETIR` (257) en `docs/research/FACTORES.jsonl`

## 5. Holdout Consumido y Aperturas
- Familias con sesiones miradas: `AREAS_EXP_1_CRUZADO`<=20261022, `LUXIMB_FADE_VISOR`<=20261021
- Aperturas confirmatorias activas: 62 (ZONAS_GAPS:ZGAP-NQ-CANASTA, U1_RACIMOS_GRILLA_NQ:U1-RACIMOS-GRILLA-NQ, U1_ZONAS_BT2_NQ:U1-ZONAS-BT2-NQ, U1_ZONAS_BT2_ES:U1-ZONAS-BT2-ES, U1_RACIMOS_GRILLA_ES:U1-RACIMOS-GRILLA-ES)

## 6. Arranque y Cierre Obligatorios (4 comandos)
1. `python tools/estado.py`  2. `python tools/antecedentes.py "<idea>" --familia <FAM>`
3. `python tools/puerta_corrida.py --prereg <PREREG.md> --modulo <mod> --exigir-contada`  4. `python tools/cierre.py`
