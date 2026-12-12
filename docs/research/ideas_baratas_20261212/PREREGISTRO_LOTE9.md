# Lote 9: estrategias intradía que no son IBS — pre-registro (2026-12-12)

Estado: PRE-REGISTRO. 6 pruebas nuevas (una de las siete estrategias es re-costeo sin prueba). Familia nueva `LOTE9_INTRADIA`. Etapa
EF2 (DESC) para cinco; una (C2VZ_GLOBEX__STOP_ANCHO) va sólo a forward en papel, porque sus datos históricos ya están gastados.
North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Fecha: 2026-12-12. Rama `claude/ideas-baratas-relectura-20261212` (PR 224). Corre la ronda 2 (PR 211) en Kaggle como lote 9.
Pedido: Nico, 2026-12-12 03:56 — «También otras que no sean ibs, intradia en lo posible» (sobre «Basate en lo que ya funciona bien»).
Las decisiones de método son mías según el North Star (delegado por Nico el 2026-12-11). Cripto lo sigue un hilo aparte.
Definición congelada: `edgelab/generador_prior/lote9_intradia.py` (VERSION `lote9_intradia_20261212`), committeado con este
pre-registro; la lista, los descartes con su motivo, las cuentas y la potencia en `LOTE9.json`. Declarado sin haber visto ningún
resultado nuevo de estas siete en DESC.

## Justificación económica
Lo que ya funciona en intradía es la canasta T + R + Z-banda en NQ (F-CANASTA-T-R-ZBANDA-PROP: 24,5 operaciones por mes, +4,09 R por
mes, t mensual 6,3 en 2018–2025) y Franklin en NQ/ES. Su mecanismo es de régimen (la fricción relativa cayó y la ruptura de apertura
paga desde 2020, F-FRICCION-RELATIVA-REGIMEN) y no es propio del Nasdaq: el bruto de T ya se vio en ES (+0,10 R) y YM (+0,11 R) y el de
R en ES (+0,15 R neto). La mejor materia prima intradía, entonces, es llevar esas fábricas sin tocar a ES y YM; re-costear Franklin en
EMD (bruto +0,123 R en tres épocas); tomar la mañana del día FOMC (la deriva pre-FOMC de 24 h tiene t 2,40 en M1); y dos cambios que
la propia evidencia pide: salir a favor del día (el momentum de la última media hora existe, ≈ 0,01 R, pero como entrada lo come el
viaje; como salida no hay viaje) y un stop más ancho en C2VZ dentro de la sesión CME (la fricción se come 3/4 de su bruto; su factor
pide probarlo sólo en datos no usados).
En intradía el costo pesa más, así que manda la enmienda del PR 224: una estrategia sigue sólo si su propio bruto medido en DESC es
≥ 2 × su costo.

## Las siete estrategias (fijadas en `lote9_intradia.py`)
Costo: la fricción canónica de cada micro (`embudo_runners.friccion`), en R del riesgo de cada operación.
1. T__ES_YM (nueva): MES y MYM. Fábrica de T sin tocar (rango 09:30–09:45 NY, ruptura admitida por el KNN causal, riesgo inicial
   clip(rango × 1,25, 2, 100) puntos, salida de fábrica). Meses DESC desde 2021-02 (quiebre de T). Canasta de dos.
2. R_ATRPHASE__ES_YM (nueva): MES y MYM. Fábrica de R (EMA 21, umbral 100, VWAP 2,5 ATR, entrada hasta las 11:00 NY), stop de
   catástrofe 0,25 × ATR20 con el MAE. ES ya medido entra como dato; YM decide. Canasta de dos.
3. Z_BANDA__ES (nueva): MES. Centro de la banda de Z (fábrica Z_15_20_45), stop 0,25 × ATR20. Meses DESC desde 2018.
4. FRANKLIN_T__SALIDA_CON_EL_DIA (nueva): sobre las operaciones de Franklin (NQ, ES) y T (NQ) abiertas a las 15:30 NY: si van con el
   signo de r1 (cierre previo 16:00 → 15:29) siguen hasta su salida de fábrica; si van en contra, se cierran a las 15:30. No abre
   nada; costo adicional cero.
5. PRE_FOMC_INTRADIA (nueva): MES, MNQ, MYM, MGC. Compra 09:30 NY del día de comunicado programado, sale 13:55 NY, sin stop de
   precio (como la madre).
6. C2VZ_GLOBEX__STOP_ANCHO (nueva, sólo forward): MES, MNQ, MYM, M2K. Señal C2_VZ congelada, compra 18:00 ET, sale 09:30 ET, stop
   1,0 × ATR20 (antes 0,5).
7. FRANKLIN__EMD_COSTO_REAL (sin prueba): la regla de Franklin en EMD re-costeada con la fricción de EMD medida con su spread de NT8.

Fuera, con lo que las saca (primera lista armada y descartada al releer FACTORES): momentum de la última media hora en EE. UU. y fuera
(F-EOD-MOM-M1-FRICCION: neto negativo en 12/12; vive como salida, estrategia 4), Z en RTY (F-Z-RTY-REP-COLAPSA), Franklin sólo con ATR
alto (F-FRANKLIN-FILTRO-ATR-NO-SIRVE-POR-MES), ORB de 30 min tras NR7 (F-MOTOR-PROP-RETIROS y F-DIA-TENDENCIA-CLASES-NUEVAS-NULAS),
reglas de apertura en Europa y Asia (F-TR-NO-TRANSFIERE-EUROPA, F-SOM-TRANSFER-NO; Hong Kong y Australia sin ninguna regla intradía con
bruto medido), RQ5/RQ6 con contrato fijo (era sesgo de nivel, TAMANO-K52), fade de LUX-IMB con stop ancho
(F-LUXIMB-EJECUCION-TIMING: el bruto cae a la par de la fricción al ensanchar, neto negativo en 44/44), oro de noche y 04:15, SOM en EMD/RTY, rebote de nivel de
sesión, ruptura de NY, temporada de resultados en un día, ORB o gap con VIX y cierre extremo (es IBS).

## Datos y frontera
- Sólo días DESC de `edgelab.holdout.a5_bloque`, filtrados dentro de Kaggle antes de leer, con un assert que corta si entra una fila
  de otro bloque. Nunca HOLDOUT, EMBARGO ni el bloque final; nada con meses reservados se baja a la nube de Duet. Ninguna estrategia de
  este lote lee REP.
- Todo sale de `edgelab-nt8-m1-futuros` (cuenta principal de Kaggle). Las fábricas se llaman desde el código existente
  (`tools/t_regimen.py`, `tools/neto_pistas.py`, `tools/z_pico.py`, `tools/pre_fomc_limpio_20261127.py`,
  `edgelab/research/estrategias_scrapeadas.py`), sin cambiar parámetros.
- C2VZ_GLOBEX__STOP_ANCHO no se mide en historia: se anota en papel desde la primera sesión después de este commit.
- K68: intrasesión — todas abren y cierran dentro de la misma sesión CME (C2VZ incluida: 18:00 → 09:30 ET), sin cruzar un empalme;
  además los días de empalme se excluyen, igual que en las madres.

## Cómo podría refutarse
- Puerta de costo (enmienda del PR 224), antes de mirar el neto: si el bruto medio por operación en DESC de una estrategia no llega a
  2 × su costo medio, sale sin más lectura.
- T__ES_YM y R_ATRPHASE__ES_YM: canasta de dos con igual riesgo; neto por mes ≤ 0 en DESC → la fábrica es propia de NQ y no se lleva.
- Z_BANDA__ES: neto ≤ 0 → Z queda sólo en NQ.
- FRANKLIN_T__SALIDA_CON_EL_DIA: diferencia pareada (salida nueva − salida de fábrica) ≤ 0 en las operaciones abiertas a las 15:30 →
  se descarta y la salida de fábrica queda.
- PRE_FOMC_INTRADIA: neto por evento ≤ 0, o R neto por mes menor que la madre de 24 h → queda la madre.
- C2VZ_GLOBEX__STOP_ANCHO: e-proceso del forward con la mitad del efecto previo; si a los 30 eventos el neto acumulado es ≤ 0, se
  cierra.
- FRANKLIN__EMD_COSTO_REAL: neto con fricción medida ≤ 0 → Franklin queda en NQ (y ES).

Antecedentes: `python tools/antecedentes.py` con «momentum ultima media hora cierre», «ORB rango apertura NR7 compresion», «Franklin
Europa DAX Asia VWAP», «pre FOMC intradia manana», «Z RTY replica», «Franklin dias volatiles YM EMD RTY», «T FundedSync ES YM
transferencia», «R AtrPhase ES YM», «fade LUXIMB stop amplio friccion», «C2VZ Globex stop ancho» y «salida 15:30 a favor del dia
Franklin». Resultado: F-EOD-MOM-M1-FRICCION (NO_REPETIR), F-Z-RTY-REP-COLAPSA (NO_REPETIR), F-FRANKLIN-FILTRO-ATR-NO-SIRVE-POR-MES
(NO_REPETIR), F-MOTOR-PROP-RETIROS (NO_REPETIR), F-TR-NO-TRANSFIERE-EUROPA (NO_REPETIR), F-SOM-TRANSFER-NO (NO_REPETIR),
F-REELS-20261108 (NO_REPETIR), F-ORB-EMA20-NQ-STOP-OPUESTO (NO_REPETIR), F-FILTROS-CONTEXTO-SIN-FILTRO (NO_REPETIR),
F-FF1-LETF-CIERRE-B (PISTA_VIVA), F-FUNDEDSYNC-T-KNN y F-T-REVISADO-EN-R (PISTA_VIVA), F-R-ATRPHASE-EN-R (PISTA_VIVA),
F-Z-SEVERIDAD-DOSIS-RESPUESTA (PISTA_VIVA), F-CANASTA-T-R-ZBANDA-PROP (PISTA_VIVA), F-M1-RELVAL-EVENTOS-20Y, F-PRE-FOMC-LIMPIO-20Y y
F-PRE-FOMC-HOLDOUT-A6 (PISTA_VIVA), F-LUXIMB-EJECUCION-TIMING (NO_REPETIR), F-AJUSTE-FINO-NO-PAGA y F-VENTAJA-EN-PUNTOS-NO-ESCALA (PALANCA_DE_DISENO),
F-CARTERAS-LOCALES-INTRADIA-REDUNDANTES (PISTA_VIVA: las intradía correlacionan 0,6–0,7 entre sí), F-C2VZ-GLOBEX-SESION-CME y F-C2VZ-GLOBEX-HOLDOUT-A6 (PISTA_VIVA),
F-FRANKLIN-OTROS-INDICES (PISTA_VIVA).
Cambio respecto a falla previa: el momentum de la última media hora falló como entrada porque el viaje de media hora costaba ≈ 0,05 R
contra un mecanismo de ≈ 0,01 R; acá es sólo una regla de salida sobre posiciones que ya pagaron su viaje (costo adicional cero). Z
falló en la REP de RTY; acá se mide en ES, con π bajado a 0,25 por ese antecedente. El filtro de ATR de Franklin, el ORB tras NR7 y las
reglas de apertura en Europa no se repiten. El fade de LUX-IMB con stop ancho ya se probó (F-LUXIMB-EJECUCION-TIMING) y no se repite. C2VZ cambia el
stop y por eso, como pide su factor, va sólo a datos no usados (forward). Ningún filtro de VIX ni de contexto diario se agrega a reglas
intradía.
Potencia previa: `presupuesto.potencia_lapiz(n_desc, n_rep, neto, sd=1, competidoras=1, publicado=None, mde_max=None)` por estrategia
nueva (en `LOTE9.json`): β 0,62 T__ES_YM, 0,63 R_ATRPHASE__ES_YM, 0,31 PRE_FOMC_INTRADIA, 0,14 Z_BANDA__ES, 0,13 FRANKLIN_T__SALIDA_CON_EL_DIA (subestimada: es una diferencia pareada con desvío mucho menor que 1). Ninguna
confirmable sola → SOLO_VALOR_ESPERADO (MDE-A1): la decisión es la cartera débil y el forward.
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §2 (sólo DESC, filtro dentro de Kaggle), §3 (fricción propia de cada mercado), §4
(valor esperado sin confirmación), §7 (el caso Z: perillas que no cambian nada y episodios), §10 (frecuencia por mes), §11 (dos
preguntas).
Diagnóstico de mecanismo: no hay perillas; cada estrategia cambia una sola cosa respecto de su madre (mercado, salida o stop). Se lee
con `edgelab.research.diagnostico_grilla`: operaciones por mes, número efectivo de pruebas con la ρ declarada con la madre y si el
resultado depende de uno o dos meses. T y R en ES/YM y Z en ES usan DESC donde ya se vio el bruto: su lectura es calibración del neto,
no descubrimiento, y se decide en el forward.
Frecuencia: ≈ 19 operaciones por mes por mercado en T, 3,1 en R, 2 en Z, 8 eventos FOMC por año por futuro, ≈ 31 posiciones por mes
que la salida a favor del día revisa y 16 en C2VZ dentro de la sesión CME. Se compara en R neto por mes y consistencia mensual contra la canasta T + R + Z-banda en NQ, que es
lo que ya está en papel.
Pregunta 1: ¿gana? neto por operación y por mes de cada estrategia en DESC contra cero (y contra la madre en 4 y 5); familia
LOTE9_INTRADIA de 6 con BH q 0,10 descriptiva; los meses no usados para elegir son el forward.
Pregunta 2: ¿de dónde? placebo de dirección (signo invertido), placebo de momento (la misma ventana en días sin señal, mismo lado) y
exposición equivalente (la misma franja horaria comprada todos los días). Reportado por estrategia; no mata.
