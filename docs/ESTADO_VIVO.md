# Estado vivo de EdgeLab (snapshot maestro de contexto)

Estado: VIGENTE
Fecha: 2026-12-29
Fuente: generado por `python tools/contexto_vivo.py --write` (no editar a mano).

## 1. Anclas e Invariantes (fail-closed)
- North Star SHA-256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`
- Holdout A4/A5: frontera `2026-10-01 (20261001)` (`edgelab/holdout.py`); A5 `7 DESC / 2 REP / 3 HOLDOUT`
- Indice obligatorio: `docs/research/LEER_ANTES_DE_CADA_CORRIDA.md` v8 (2026-12-08)
- Contador global: `997` campanas / `538,668,476` pruebas registradas
- Edges promovidos: `ninguno` (`EDGES_DISCOVERED.md`)
- Enmiendas firmadas (`docs/incidents/`): HOLDOUT-A3, HOLDOUT-A4, HOLDOUT-A5, LECTURA-A1, HOLDOUT-A6, HOLDOUT-A7, MDE-A1, BOLETA-VIVA; lectura de resultados: LECTURA-A1 (Pregunta 1 y 2)
- Errores con resultados afectados (`config/errores_afectados.json`, `tools/grafo_integridad.py`): K68: 4 afectadas; K69: 5 afectadas; K70: 2 afectadas; K71: 5 afectadas; K72: 0 afectadas; K73: 8 afectadas; K74: 0 afectadas; K75: 0 afectadas; K76: 0 afectadas; K66 (financiación de ETF) remedido en `k66_remedicion_20261130`

## 2. Guardas y Leyes Empiricas Activas
- Costos canonicos unicos: `edgelab/costos.py` (`config/costos/costos_canonicos.json`); prohibido tablas ad-hoc
- Medicion: unidad R sobre stop inicial (bruto+neto, mini+micro); causalidad por prefijo verificada
- Friccion relativa: no elegir micro-edges donde friccion/R > 0.08; stop amplio frente a friccion
- M1 (K40/K43): stop al nivel salvo hueco; toda familia M1 calibra contra ticks por `a5.calibrar_por_sesion`
- Cadena unica: `tools/tablas.py` / `edgelab/research/ejecucion.py`; K27 potencia>=0.8; K51 contado antes; K55/K56 grilla
- Memoria activa (`edgelab/research/memoria_activa.py`): proponer algo en NO_REPETIR exige `Cambio respecto a falla previa:`
- Puertas de salida: `puerta_kernel.py` (pre-push Kaggle AST/holdout/sintetico) y `tools/puerta_corrida.py`

## 3. Pistas Vivas y Canastas en Papel
- Pistas vivas (`PISTA_VIVA`): 138 | Palancas (`PALANCA_DE_DISENO`): 146
  - `F-ES-VETO-ENERGIA-23` (2026-12-29): Seguir presión NQ en ES, omitir si CL acompaña y su rango matinal supera 1 %
  - `F-ES-CL-SENSORES-18` (2026-12-29): Consenso externo subcosto en ES 10:32 con petróleo en sentido inverso
  - `F-RQ5-ES5N-REVISADAS` (2026-12-28): RQ5 (NQ y ES) y ES5N (ES) de fábrica con causas, salidas y entradas
  - `F-NOCHE-NQ-SIN-CONDICION` (2026-12-28): Comprar NQ todas las noches, 18:05 a 3:00 o a 9:30: la pieza que sostiene a O
  - `SOM_FRANKLIN_EN_PROP` (2026-12-27): Som y Franklin en una cuenta prop
  - `F-RUPTURAS-NQ-TRAS-BALANCE-GIGANTE` (2026-12-27): ORB_NQ y RUPTURA_PREVIA con contexto, el día después del balance de una gigante tecnológica
- Papel/forward, nivel PROBABLE (`docs/cartera/EDGES_PROBABLES.md`): CRIPTO_COMBO, TEMPORADA_INTL4, CARRIL2, PRIMAS_CANASTA, IBS_US2, OFI, CM4, MOTOR_V2, PRE_FOMC, MACRO_RP
- Retiradas por refutadas: carteras v2, v3 y B (`docs/cartera/CANASTAS_VIGENTES.md`)

## 4. Bloqueado / NO_REPETIR (374 vigentes en FACTORES.jsonl)
- `F-VOTOS-LOCALES-Y-ABSORCION-17` (2026-12-29): Unanimidad de presión, precio y volumen débiles o absorción en extremo
- `F-VIX-A-FAVOR-T-ORB-2020-2022-NO` (2026-12-29): VIX a favor de la operación desde las 09:30 como filtro de T y ORB_NQ
- `F-VACIO-APOYO-EXTERNO-26` (2026-12-29): Usar presión M1 del índice vecino para anticipar cruce de vacíos
- `F-TREINTA-MEJORES-BAJO-EL-AZAR-NO-SOBREVIVEN` (2026-12-29): Rescatar en grupo las mejores reglas que no superan el azar de su búsqueda
- `F-TRASLADO-LO-QUE-FALLA-EN-NQ-FALLA-AFUERA` (2026-12-29): Llevar a otros 15 futuros las 333 fichas y 13 módulos que fallan en NQ, con r…
- `F-TENDENCIA-DEL-DIA-NO-ESTA-EN-ACCIONES-SUELTAS` (2026-12-29): Banda de ruido, noche que se devuelve y tironeo entre día y noche en las 60 a…
- `F-RUPTURA-PAREJA-NUEVA-NQ-NO` (2026-12-29): Rupturas del Nasdaq después de las 11:00 o de madrugada que piden llegada par…
- `F-RESULTADO-DE-SUBASTA-EN-CINCO-MINUTOS` (2026-12-29): Parte de los operadores primarios y cola de cada subasta del Tesoro, contra l…
- `F-REPARTO-DE-TAMANO-ACOMPANADAS-NO` (2026-12-29): Más tamaño a T y ORB_NQ cuando van acompañadas y menos cuando van solas, con…
- `F-PETROLEO-ORO-CON-MOTIVO-NO` (2026-12-29): Ocho reglas intradía de petróleo, gas y oro con motivo previo: sorpresa y niv…
- `F-MINERAS-DE-ORO-BAJAR-COSTO-NO-ALCANZA` (2026-12-29): Banda de ruido en mineras de oro con menos costo: una entrada hasta el cierre…
- `F-MIEDO-RELATIVO-ENTRE-MERCADOS-NO` (2026-12-29): Comparar índices de volatilidad diarios entre sí (VXN, RVX, VXD, OVX y GVZ co…
- `F-MIEDO-PROPIO-PETROLEO-ORO-VALE-LO-QUE-CUESTA` (2026-12-29): Seguir el día hacia la liquidación de petróleo y oro cuando su propio índice…
- `F-HUECO-DOMINGO-Y-PRIMA-CBOE-CORREGIDOS` (2026-12-29): Contra el hueco del domingo y prima de volatilidad CBOE alta en índices, rehe…
- `F-GOLPE-SIN-AVISO-NO` (2026-12-29): Golpe de 5 minutos fuera de cuarto de hora (sorpresa) en 16 futuros: seguirlo…
- `F-FLUJO-OBLIGADO-POR-ACCION-VALE-LO-QUE-CUESTA` (2026-12-29): Flujo obligado con fecha u hora pública, acción por acción (dividendos, bloqu…
- `F-DISCURSOS-FED-NO` (2026-12-29): Discursos de la Junta de la Fed con hora anunciada: comprar antes, seguir la…
- `F-DIAS-BUENOS-NQ-NO-SE-COBRAN-AFUERA` (2026-12-29): Usar la entrada o la ganancia de T y ORB_NQ como aviso para operar metales, e…
- `F-CIERRE-NQ-CON-TENSION-REP-HOLDOUT-NO-CONCLUYE` (2026-12-29): Seguir al Nasdaq de 15:02 a 15:55 para el lado del día cuando el VIX previo c…
- `F-AVANCE-PAREJO-SOLO-NO` (2026-12-29): Avance parejo (orden grande partida en pedazos) contra salto, por precio M1:…
- `F-ATRAPADOS-RUSSELL-DOW-ORO-NO-PAGA` (2026-12-29): Russell, Dow y oro de 10:01 a 15:55: seguir contra fondos muy vendidos o gest…
- `F-VOLUMEN-CALIFICA-MOVIMIENTO-NO-PAGA` (2026-12-28): Usar el volumen M1 para decidir si un movimiento de horas (noche, apertura, m…
- `F-VIX-MINUTO-APERTURA-15-NO` (2026-12-28): El VIX por minuto confirma o desmiente los primeros 15 minutos del índice
- `F-VACIOS-VOLUMEN-M1-NO-PAGA` (2026-12-28): Entrar a una zona de poco volumen del perfil armado con velas M1 (con o sin z…
- `F-TRZ-SIN-COMPLEMENTO-CHICO` (2026-12-28): Agregar patas de pocas operaciones (oro y Russell de las 10:02, BCE_SIGUE, TE…
- Ver lista completa `NO_REPETIR` (374) en `docs/research/FACTORES.jsonl`

## 5. Holdout Consumido y Aperturas
- Familias con sesiones miradas: `AREAS_EXP_1_CRUZADO`<=20261022, `LUXIMB_FADE_VISOR`<=20261021
- Aperturas confirmatorias activas: 80 (ZONAS_GAPS:ZGAP-NQ-CANASTA, U1_RACIMOS_GRILLA_NQ:U1-RACIMOS-GRILLA-NQ, U1_ZONAS_BT2_NQ:U1-ZONAS-BT2-NQ, U1_ZONAS_BT2_ES:U1-ZONAS-BT2-ES, U1_RACIMOS_GRILLA_ES:U1-RACIMOS-GRILLA-ES)

## 6. Arranque y Cierre Obligatorios (4 comandos)
1. `python tools/estado.py`  2. `python tools/antecedentes.py "<idea>" --familia <FAM>`
3. `python tools/puerta_corrida.py --prereg <PREREG.md> --modulo <mod> --exigir-contada`  4. `python tools/cierre.py`
