# Pre-registro: orb_contexto_nq_rep_20261223 (`ORB_CONTEXTO`, `1` prueba)

Estado: PRE-REGISTRO
Fecha: 2026-12-23
Etapa del embudo: EF3 (`DESC` y **una sola lectura de `REP`** de A5, autorizada por Nico el 2026-12-23; `HOLDOUT` y `TERMINAL >= 2026-10-01` sellados).
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar TERMINAL; §3 costos canónicos `edgelab.costos`; §4/#11 lectura en dos preguntas y causalidad K61/K68).
Antecedentes: `buscar "ORB contexto noche a favor"`. Parientes: F-ORB-CONTEXTO-SUPERA-FECHAS-CORRIDAS, F-CONTEXTO-NOCHE-AYER-EN-MODULOS, F-DIA-CON-AIRE-COMBINADA, F-RUPTURA-VIVE-DEL-DIA-DE-TENDENCIA, F-REELS-20261108.
Cambio respecto a falla previa: el ORB directo ya se descartó (F-REELS-20261108) y acá también pierde sin contexto. Lo nuevo es operar sólo con 2 de 3 contextos y salir por VWAP.
Potencia previa: remuestreo de los 60 meses DESC a los 18 meses de REP, a p <= 0,10: 0,99 con el efecto medido y 0,62 con la mitad; sin efecto, 0,09. Con p <= 0,025: 0,92 y 0,35.

## Justificación económica y cómo podría refutarse

- **Justificación económica:** la ruptura del rango inicial paga cuando el día tiene recorrido. Si la noche ya empujó en ese sentido y ayer el precio no avanzó, hay posiciones por ajustar y la ruptura sigue; si no, vuelve al rango.
- **Cómo podría refutarse:** neto <= 0 o p > 0,10 en REP, o un neto que no supere a la misma ruptura en días sin contexto.

## Regla congelada (`regla.py`, sha256 `6d731ec706870584…`)

- **Mercado:** NQ en velas de 5 minutos, costo de **NQ** (mini); adverso, el mayor entre NQ y MNQ adversos. 2018-01 a 2026-09-29; días con sesión completa.
- **Disparo:** primer cierre fuera del rango de los primeros 15 minutos y, aparte, del de los primeros 60, desde 9:30 NY y hasta las 15:00. Entra en la apertura del minuto siguiente. Una posición por vez.
- **Contexto, al menos 2 de 3, conocido a las 9:30:** (1) ayer el precio tocó la media de 20 velas de 15 minutos más veces que la mediana de 250 sesiones; (2) el último cambio diario del VIX está por debajo de su percentil 60 de 250 sesiones; (3) la noche (18:00 a 9:30) se movió más de 0,1 ATR en el sentido de la ruptura.
- **Salida:** stop de 0,4 ATR de 20 sesiones; dos cierres de 5 minutos del otro lado del VWAP de la sesión; plano 15:55. 1 R = distancia al stop.
- **Datos:** NQ M1 corregido de hora, sha256 `b16f31a57b1ee245a60837136bbc4a700ade56163b3c833a325ec87ee6aec995`; VIX diario, sha256 `93d3d880249be838726916abcc2eb63354bd7229b9da675f7c3b00b6d038806f`.

## Decisión declarada antes de leer

- `REPLICA`: neto > 0 y p mensual <= 0,10 en REP. `SIN_POTENCIA`: neto > 0 y p > 0,10. `NO_REPLICA`: neto <= 0.
- **El contexto** se lee aparte: neto con contexto contra neto de la misma ruptura sin contexto (p placebo <= 0,10).
- Si replica queda PISTA_VIVA y pasa a papel; no entra a cartera ni a una cuenta por esta lectura. Si falla no se ajusta ni se lee REP otra vez con vecinos (otro rango, contexto, stop, salida o índice).
- El rechazo de LORD++ de la familia es más exigente (nivel cercano a 0,011) y se publica aparte.

## Lo que hay que saber para auditarla

- **Selección:** elegida en DESC entre unas 130 variantes de V, ORB y PÁNICO, y antes entre muchas ideas. El efecto medido está inflado.
- **A favor:** el contexto le gana a 196 versiones con fechas corridas, y mejora el bruto donde no se eligió (NQ 2008–2017, ES e YM). También mejora 12 de 14 módulos.
- **En contra:** cuatro lecturas anteriores de REP no confirmaron, y la última (banda de ruido del NQ) también era una ruptura del Nasdaq. De 2008 a 2017 esta regla no pagaba el costo.
- **REP no es del todo virgen:** módulos de FundedSync con rupturas de NQ ya se vieron en esos meses. Esta regla y este contexto, no.
- **Verificación:** `regla.py` no importa el código exploratorio; en DESC reproduce 817 de 847 operaciones con diferencia 0. Las 30 restantes son feriados y medias sesiones, excluidas por calendario.

K68: excluye nada — cada operación abre y cierra en la misma sesión, y contextos y ATR usan movimientos dentro de cada sesión.
Diagnóstico de mecanismo: no aplica — una regla fija, sin grilla en esta campaña.
Pregunta 1: neto mensual en REP contra cero; en DESC BH (q = 0,10) sobre la única prueba, y LORD++ en REP.
Pregunta 2: exceso sobre el placebo: la misma ruptura, con la misma salida, en días con 0 o 1 contexto.
Encaje: cuenta=intradia_prop; ops_mes=13.6; ops_rep=245; potencia_rep=0.99; bruto_sd=0.17
Frecuencia: ~13,6 operaciones por mes; ~245 en REP.
