# Pre-registro: ibs_rth_intl_motor_20261219 (`IBS_RTH_INTL_MOTOR`, `1` pruebas)

Estado: PRE-REGISTRO
Fecha: 2026-12-19
Etapa del embudo: EF2/EF3 (`DESC` de A5 primero; `REP` sólo si el motor nomina y la potencia lo justifica; `HOLDOUT` y `TERMINAL >= 2026-10-01` sellados).
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar TERMINAL; §3 costos; §4/#11 lectura en dos preguntas y causalidad K61/K68).
Antecedentes: `python -m edgelab buscar` (2026-12-19) sobre momentum de la última media hora (`F-EOD-MOM-M1-FRICCION`, NO_REPETIR), banda de ruido (RQ5), dato de las 08:30 (`F-IMPULSO-0830-BONOS-NO`, `F-ANUNCIOS-MACRO-DIAS`), inventarios de energía (`F-NG-EIA-CONTINUACION`) e IBS. Lo intradía de índices de EE. UU. está explorado; la única señal intradía apta para props con DESC y REP del mismo signo es el IBS cobrado en la sesión regular siguiente (`ibs_dia_siguiente_rth_20261217`: DESC neto 0,125 R, t 1,84; REP 0,131 R, t 0,99), sin potencia por falta de amplitud (N efectivo de los índices de EE. UU. 1,9, `docs/research/OPUS_V5_ORACULO_Y_ADAPTATIVO.md`). `F-IBS-DAX-DESC` (PISTA_VIVA): IBS de cierre a cierre funciona en el DAX en DESC. `ibs_global_sectores_20261214`: IBS de cierre a cierre en los 6 internacionales quedó DESCARTADA_EN_DESC (Francia y Reino Unido negativos); su REP nunca se abrió.
Cambio respecto a falla previa: (1) la ventana es la sesión local siguiente, de apertura a cierre, plana de noche (la parte que en EE. UU. lleva la ventaja), no de cierre a cierre; (2) la selección entre mercados y umbrales la hace la política del motor calibrada en el banco sintético (contraída o individual, con corte calibrado por placebo para el tamaño del menú), que puede dar peso cero a los mercados sin señal en vez de promediarlos.
Puerta previa (sin mirar ganancias): equivalente de `movimiento` para los CFD (el CLI no los cubre), DESC, desvío del retorno apertura→`p_ibs` contra 2 spreads medianos: DEU 0,020 sd, FRA 0,037, GBR 0,036, JPN 0,062, AUS 0,062, HKG 0,079 → HAY_LUGAR en los 6 (≤ 0,6). Sesiones DESC: 1.474–1.547 por mercado.
Potencia previa: (lápiz, sin resultados) `python -m edgelab potencia --t 2,0 --meses 74 --desde 2016-01`: meses DESC 74 / REP 22 / HOLDOUT 33; con Sharpe 0,8, potencia REP 42 %, HOLDOUT 52 %, REP+HOLDOUT 67 % (MDE 0,99). Con ≈ 25 señales por mes en los 6 mercados, REP ≈ 500 operaciones. REP sola no confirma un Sharpe 0,8; por eso la regla de decisión exige la potencia con el t medido antes de abrir.
Encaje: cuenta=intradia_prop; ops_mes=25; ops_rep=500; potencia_rep=0.42; bruto_sd=0.079

## Regla (fija)

1. Mercados: DEUIDXEUR, FRAIDXEUR, GBRIDXGBP, JPNIDXJPY, AUSIDXAUD, HKGIDXHKD (Dukascopy M1, precio medio bid-ask), sesión local de `INTL_6_CFG` de `tools/evaluar_ibs_global_sectores_20261214.py`, cargada con `edgelab.sdk.datos.cargar_sesiones_dukascopy_m1`.
2. IBS del día d = (c − l) / (h − l) de la sesión local (c = último precio antes del fin de ventana).
3. Celdas: mercado × umbral, umbral ∈ {0,10; 0,20} → 12 celdas. Si IBS(d) < umbral y la sesión d+1 es contigua (mismo bloque A5, hueco ≤ 4 días): compra la apertura de d+1 (primer precio de la ventana) y vende en `p_ibs` de d+1 (5 minutos antes del fin de la ventana, antes de la subasta).
4. 1 R = desvío del retorno apertura→`p_ibs` de las 120 sesiones previas del mismo mercado (sin la actual).
5. Costo: spread ask-bid medido (`spread` del cargador) en R. Adverso: 3 × spread, por el spread más ancho de la apertura que el cargador no mide.
6. Placebo (`NADA`): la misma compra de la sesión siguiente en los días sin señal de esa celda.

## Política del motor (sólo DESC)

- Serie mensual neta por celda (suma de R).
- **Individual:** la celda con mayor t mensual (error estándar con corrección AR(1)).
- **Contraída:** medias de las celdas contraídas hacia la media común (dispersión menos incertidumbre), pesos ∝ max(media contraída, 0) / varianza, suma 1; si todos son 0, no hay estrategia.
- **Cortes:** percentil 95 del t de cada política bajo 200 placebos que barajan el IBS dentro de cada mercado (conserva cantidad de señales, anidamiento de umbrales y calendario). Política doble: margen = max(t_ind − c_ind, t_con − c_con), con corte = percentil 95 del margen bajo los mismos placebos.
- **Nomina** si margen > corte y, además, el t de la estrategia elegida en los últimos 40 meses de DESC es > 1 (vigencia).

## Decisión

- Motor no nomina → resultado `NO_NOMINA`, no se arma ni se lee REP.
- Motor nomina → se calcula la potencia con `python -m edgelab potencia --t <t DESC de la elegida> --meses <meses DESC> --desde 2016-01`. Sólo si la potencia de REP+HOLDOUT ≥ 0,5 se arma REP con los pesos congelados y se corre `edgelab.sdk.regla_fija.correr` (BH q 0,10 sobre 1, bruto ≥ 2 costos, neto adverso > 0, placebo p ≤ 0,10; REP una lectura). La apertura de HOLDOUT queda para un pre-registro A6 propio.
- Si la potencia no alcanza: resultado `NOMINA_SIN_POTENCIA`, sin abrir REP.

## Justificación económica y cómo podría refutarse

- **Justificación económica:** el cierre local en el mínimo del día viene de ventas forzadas o liquidez agotada; los proveedores de liquidez cobran la reversión cuando vuelve la liquidez en la sesión siguiente. En EE. UU. ese cobro ocurre de día, no de noche (`ibs_dia_siguiente_rth_20261217`).
- **Cómo podría refutarse:** el motor no nomina bajo su corte calibrado; o nomina y en REP rinde neto ≤ 0, se anula con costo adverso o no supera su placebo.

K68: excluye — pares de sesiones no contiguas (hueco > 4 días o distinto bloque A5).
Diagnóstico de mecanismo: menú de 12 celdas con selección del motor; el corte calibrado por placebo es el control de la búsqueda.
Pregunta 1: serie neta mensual de la estrategia que elige el motor en DESC, contra su corte calibrado (y en REP con BH q 0,10 sobre 1 si se abre).
Pregunta 2: exceso frente al placebo `NADA` (400 sorteos de igual cantidad) y frente a los 200 placebos de IBS barajado.
Frecuencia: ≈ 25 operaciones por mes en 6 índices (contraída) o ≈ 4 (individual), una sesión cada una, plana de noche.
