# Pre-registro: caida_fuerte_rep_20261221 (`CAIDA_FUERTE_SESION`, `3` pruebas)

Estado: PRE-REGISTRO
Fecha: 2026-12-21
Etapa del embudo: EF3 (`DESC` y **una sola lectura de `REP`** de A5, autorizada por Nico el 2026-12-21; `HOLDOUT` y `TERMINAL >= 2026-10-01` sellados).
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar TERMINAL; §3 costos canónicos `edgelab.costos`; §4/#11 lectura en dos preguntas y causalidad K61/K68).
Antecedentes: `buscar "comprar tras caida fuerte del dia anterior reversion indices"`. Parientes: F-IBS-SESION-CME, F-S2I-IBS-PREFOMC-CME-ST15-K73, F-IBS-SESION-SIGUIENTE-PROP. Ningún NO_REPETIR cubre esta regla.
Cambio respecto a falla previa: no viene de una falla. Era el control de reversión simple de `rebalanceo_60_40_20261221` y le ganó a la idea que controlaba.
Potencia previa: con el Sharpe de DESC (1,15) y 42 meses de REP, 0,81 a p <= 0,10 y 0,44 al nivel de LORD++ (~0,011). Con la mitad del efecto, 0,42 y 0,11. Con stop (Sharpe 0,91), 0,66 y 0,28.

## Justificación económica y cómo podría refutarse

- **Justificación económica:** tras una caída grande hay ventas forzadas (márgenes, control de riesgo, coberturas) y pocos dispuestos a comprar esa noche. Quien pone liquidez cobra una prima en la sesión siguiente.
- **Cómo podría refutarse:** la primaria da neto <= 0 en REP, o p > 0,10, o no supera a las sesiones sin señal.

## Reglas congeladas (`FICHAS.json`, motor `edgelab/sdk/fichas.py`)

- **Señal `CAIDA_FUERTE`:** retorno del ES de 16:00 a 16:00 NY (sin salto de roll) negativo, con tamaño mayor o igual que el percentil 67 de los tamaños (subas y bajas) de las 250 sesiones válidas anteriores, sin contarse. Se conoce antes de las 18:00.
- **Operación:** compra de MES, MNQ, MYM y M2K en la apertura de la vela de las 18:05; salida en la apertura de la vela de las 16:35 del día siguiente. Unidad: ATR de 20 sesiones. Costos canónicos.
- **Primaria, la única que decide:** `CAIDA_ES67`, sin stop.
- **Secundarias, descriptivas:** `CAIDA_ES67_ST15` (stop de 1,5 ATR, la versión para cuenta prop) y `CAIDA_ES67_SIN_IBS` (sin los días de IBS < 0,10).

## Decisión declarada antes de leer

- `REPLICA`: neto > 0 y p mensual <= 0,10 en REP. `SIN_POTENCIA`: neto > 0 y p > 0,10. `NO_REPLICA`: neto <= 0.
- **Confirmada** sólo si además LORD++ rechaza al nivel reservado. Si replica sin rechazo de LORD++, queda PISTA_VIVA y sigue en papel; no pasa a cartera.
- La lectura no se repite ni se ajusta la regla después de verla.

## Lo que hay que saber para auditarla

- **Selección:** la regla se eligió en DESC entre 97 variantes de su línea (126 en la tanda), más 24 canastas. Por eso la p de DESC no vale como evidencia y decide REP.
- **REP no es virgen para su pariente:** la sesión CME de IBS ya se leyó en REP y salió a favor, y el 58 % de los días de IBS caen en esta señal. `CAIDA_ES67_SIN_IBS` está para ver si el resultado se sostiene fuera de esos días.
- **Los cuatro índices se mueven juntos:** la prueba es mensual, no por operación.
- **Costo a las 18:05:** el canónico es de horario diurno; el spread de M2K a esa hora es cerca del doble. Mirar `neto_adverso`.

K68: excluye — la sesión con empalme y la siguiente quedan afuera, y el retorno del ES en el empalme no cuenta.
Diagnóstico de mecanismo: no aplica — tres reglas fijas, sin grilla en esta campaña.
Pregunta 1: neto mensual de la primaria en REP contra cero, con BH (q = 0,10) en DESC sobre las 3 y LORD++ en REP.
Pregunta 2: exceso sobre las sesiones sin señal (400 sorteos), con placebo de calendario en `canasta_REP`.
Encaje: cuenta=intradia_prop; ops_mes=9.1; ops_rep=380; potencia_rep=0.81; bruto_sd=0.05
Frecuencia: ~9 operaciones por mes entre los 4 índices, en ~2,8 días; ~380 operaciones en REP.
