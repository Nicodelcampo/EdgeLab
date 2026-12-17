# Pre-registro: IBS por sesión, PRE_FOMC y TEMPORADA_INTL4 en FTMO Swing con costos de CFD (`FTMO_SWING_SIN_SWAP_20261216`, 2 pruebas)

Estado: PRE-REGISTRO
Fecha: 2026-12-16
Etapa del embudo: EF3, ejecución nueva de reglas congeladas. Sólo DESC y REP de A5; HOLDOUT y TERMINAL (desde 2026-10-01) no se leen.
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar TERMINAL; §3 costos canónicos `edgelab.costos`; §4/#11 lectura en dos preguntas y causalidad K61/K68).
Antecedentes: `F-IBS-SESION-CME` (IBS por sesión en futuros, Sharpe 1,04), `F-SWAP-CFD-COME-CARRIL2` (el swap anula Carril 2 en FTMO), `F-IBS-INTL6-M1-Y-XS-MN-NO` (IBS no va en CFD internacionales: acá sólo EE. UU.), TEMPORADA_INTL4 y PRE_FOMC confirmadas en otras corridas.
Cambio respecto a falla previa: Carril 2 dormía posición y pagaba swap; el IBS por sesión cierra 16:00 y reabre 18:05, y no lo paga.
Potencia previa: IBS por sesión con Sharpe cercano a 1 en unos 180 meses: t cercano a 4. Combinada desde 2016, unos 96 meses: con Sharpe 1,0, t 2,8; con 0,5, t 1,4 (poca).

## Reglas (congeladas, sin tocar señales)
- **IBS_SESION:** la de HUECOS_INTRADIA_PROP (ES, NQ, YM, RTY; IBS 0,20 → 0,50, tope 5; compra 18:05 y vende 16:00 cada sesión), 1/4 del riesgo por índice, en ATR.
- **PRE_FOMC:** ES, NQ, YM y RTY, compra 18:05 de la víspera y vende 13:55 del día del anuncio, 1/4 por índice, en ATR.
- **TEMPORADA_INTL4:** DAX, CAC, Nikkei y ASX, primer día de la semana a la apertura → último al cierre, 10 a 45 días después del fin de trimestre, 1/4 por índice.

## Costos de CFD (fijados antes)
- EE. UU.: ida y vuelta = media del spread a las 18:05 y a las 15:59 de `docs/research/spread_cfd_indices_20261216/RESULTADO.json` (`ida_y_vuelta_pb`), en pb del precio. Si falta la medición de algún índice, no se corre.
- Internacionales: spread propio de cada entrada y swap largo de hoy en FTMO (`config/propfirms/ftmo_indices_cfd.json`), en pb y constante para todos los años. Seis noches por semana: no está publicado qué día se cobra triple y se toma el peor caso.
- Estrés: el doble de todo. Son cotizaciones de Dukascopy, no de FTMO.

## Pruebas
1. `IBS_SESION_CFD`: suma mensual neta en ATR, DESC+REP, todo el historial.
2. `COMBO_FTMO`: las tres patas, cada una dividida por su desvío diario en DESC, a partes iguales; DESC+REP desde 2016-01.

## Cuenta (`python -m edgelab cuenta`, diagnóstico, no cuenta pruebas)
- Plan principal FTMO_DOS_PASOS; FTMO_UN_PASO sólo se informa (su precio no está verificado). Series: combo, e IBS solo.
- Mínimo del día pesimista: camino minuto a minuto del IBS + el de PRE_FOMC + la suma de los peores de cada índice de TEMPORADA más su pérdida flotante acumulada (FTMO mide el día contra el saldo, no contra el capital).
- Se informa el nocional sobre la cuenta contra el tope de 15 (9 en US2000).

## Decisión
- Señal apta: las dos pruebas pasan BH y el combo sigue positivo con el doble de costo.
- Cuenta apta: la regla fija del evaluador (P(primer cobro en 12 meses) ≥ 0,5 y neto a 12 meses mayor que cero y que sin ventaja, con la ventaja a la mitad).
- APTA si pasan las dos. Si no, se publica igual y no se cambian umbrales.

Población: días DESC y REP. Límite conocido: casi todos estos días ya se vieron en otras corridas; esto mide ejecución, no confirma ventaja.

## Justificación económica y cómo podría refutarse

- **Justificación económica:** el IBS cobra por dar liquidez después de un cierre débil; PRE_FOMC y TEMPORADA cobran por cargar riesgo de evento y de resultados. FTMO Swing tiene pérdida máxima fija del 10 %, lo que tolera mejor la cola del IBS que el piso chico de Lucid.
- **Cómo podría refutarse:** si el spread del CFD en cada reapertura se come el IBS, o si la cola rompe el límite diario antes de cobrar.

K68: excluye — ventanas con empalme descartadas en los futuros.
Diagnóstico de mecanismo: no aplica — reglas congeladas, cero perillas.
Pregunta 1: media mensual neta contra cero, BH (q = 0,10) sobre 2 pruebas.
Pregunta 2: contra la versión con costo de futuros (cuánto se lleva el CFD) y, en la cuenta, contra ventaja cero. El control de exposición del IBS ya se midió en HUECOS_INTRADIA_PROP.
Frecuencia: IBS unas 7,7 señales por mes entre 4 índices (1,6 tramos cada una); PRE_FOMC 8 fechas por año; TEMPORADA unas 5 semanas por trimestre.
