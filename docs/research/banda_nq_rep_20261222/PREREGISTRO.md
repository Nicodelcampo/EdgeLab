# Pre-registro: banda_nq_rep_20261222 (`BANDA_RUIDO_INTRADIA`, `1` prueba)

Estado: PRE-REGISTRO
Fecha: 2026-12-22
Etapa del embudo: EF3 (`DESC` y **una sola lectura de `REP`** de A5, autorizada por Nico el 2026-12-22; `HOLDOUT` y `TERMINAL >= 2026-10-01` sellados).
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar TERMINAL; §3 costos canónicos `edgelab.costos`; §4/#11 lectura en dos preguntas y causalidad K61/K68).
Antecedentes: `buscar "banda de ruido"`. Parientes: F-RQ5-REGIMEN-ACTUAL, F-RQ5-REGIMEN-ROBUSTO, F-RQ5-HOLDOUT-NO-CONCLUYENTE, F-VENTAJA-EN-PUNTOS-NO-ESCALA.
Cambio respecto a falla previa: no viene de una falla. RQ5 usa la misma banda con una entrada por día y objetivo fijo; acá hay filtro de tendencia, reentradas y arrastre.
Potencia previa: remuestreo de los 60 meses DESC a los 18 meses de REP, a p <= 0,10: 0,77 con el efecto medido y 0,37 con la mitad. A un nivel de 0,025, 0,49 y 0,16.

## Justificación económica y cómo podría refutarse

- **Justificación económica:** cuando el precio se aleja de la apertura más de lo habitual para esa hora, quienes ajustan exposición (coberturas, fondos de tendencia, stops) empujan en el mismo sentido. El arrastre deja correr los pocos días grandes.
- **Cómo podría refutarse:** neto <= 0 o p > 0,10 en REP, o un neto que no supere al placebo de entradas a hora y lado al azar.

## Regla congelada (`regla.py`, sha256 `b7130cf9fff9b1c5…`)

- **Mercado:** NQ en velas de 5 minutos, costo de **MNQ**; 2018-01 a 2026-09; días con sesión completa.
- **Banda:** máximo (mínimo) entre la apertura de 9:30 y el cierre previo, más (menos) el movimiento medio de esa hora en los 14 días anteriores.
- **Entrada `BANDA_NQ`, única y primaria:** cierre fuera de la banda entre 9:40 y 14:55 NY, a favor de la media de 16 velas y su pendiente, rompiendo el extremo de 8 velas. Entra en la apertura siguiente. Para reentrar, un cierre dentro de la banda.
- **Salida:** stop de 2 ATR(14) de 5 minutos, arrastre de 3,5 ATR, plano 15:55. **Tras la primera pérdida neta del día no opera más.** 1 R = distancia al stop.
- **Datos:** NQ M1 corregido de hora, sha256 `b16f31a57b1ee245a60837136bbc4a700ade56163b3c833a325ec87ee6aec995`.

## Decisión declarada antes de leer

- `REPLICA`: neto > 0 y p mensual <= 0,10 en REP. `SIN_POTENCIA`: neto > 0 y p > 0,10. `NO_REPLICA`: neto <= 0.
- Si replica queda PISTA_VIVA y pasa a papel; no entra a cartera ni a una cuenta por esta lectura. Si falla no se ajusta ni se lee REP otra vez con vecinos (otro stop, arrastre, media, freno o índice).
- El rechazo de LORD++ de la familia es más exigente y se publica aparte.

## Lo que hay que saber para auditarla

- **Selección:** elegida en DESC entre 5 variantes de entrada, 4 índices y 6 formas de freno, dentro de una tanda con decenas de ideas más. El efecto medido está inflado.
- **No es evidencia independiente:** la banda de RQ5 ya se leyó en REP y HOLDOUT (NQ +0,077 R en HOLDOUT, p 0,06). Correlación con RQ5 0,48. Que gane algo es esperable; lo nuevo es cuánto.
- **2006-2017:** bruto +0,124 R y neto −0,104: antes no pagaba el costo. ES no gana; YM y RTY pierden.
- **Depende de pocos días grandes:** 40 % de aciertos.
- **Verificación:** `regla.py` sin freno reproduce las 1.106 operaciones de DESC con diferencia 0; el motor de NinjaTrader coincide en 43 de 46.

K68: excluye nada — cada operación abre y cierra en la misma sesión; el empalme sólo toca el cierre previo que entra en la banda.
Diagnóstico de mecanismo: no aplica — una regla fija, sin grilla en esta campaña.
Pregunta 1: neto mensual en REP contra cero; en DESC BH (q = 0,10) sobre la única prueba, y LORD++ en REP.
Pregunta 2: exceso sobre el placebo: hasta cuatro entradas por día a hora y lado al azar con las mismas salidas.
Encaje: cuenta=intradia_prop; ops_mes=14.5; ops_rep=260; potencia_rep=0.77; bruto_sd=0.2
Frecuencia: ~14,5 operaciones por mes; ~260 en REP.
