# Las plantillas de AlgoTradingHub que faltaban medir (2026-12-21)

Estado: EXPLORACION (sólo DESC; nada confirmado). Código: [medir.py](medir.py); números: `MEDIDAS.json`; operaciones: `OPS_*.csv.gz`.

**Qué se miró:** 3 reglas (Turnaround Tuesday DAX con media de 40 días, IBS Japón < 0,30 y la canasta IBS de 4 índices) y 4 controles del DAX. Dukascopy bid/ask, 74 meses DESC desde 2016 (Japón, desde 2018). Costo: spread real de cada operación.

| Regla | Ops | R neto | Con swap | Sharpe [IC 90 %] | p | Contra placebo |
|---|---:|---:|---:|---|---:|---|
| Turnaround Tuesday DAX | 48 | −0,004 | −0,014 | −0,01 [−0,49; 0,68] | 0,53 | el martes da lo mismo (+0,016) |
| IBS Japón | 161 | +0,114 | +0,103 | 0,70 [0,11; 1,36] | 0,045 | placebo +0,019, p 0,11 |
| Canasta de 4 | — | +0,297 R/mes | — | 1,15 [0,44; 2,00] | 0,001 | sin placebo propio |
| Canasta de 3 (EE. UU.), mismos meses | — | +0,313 R/mes | — | 1,00 [0,27; 1,86] | 0,005 | — |

**Lectura**
- **DAX:** sin potencia (mínimo detectable 0,32 R). La media de 40 días consume casi todos los tramos DESC; sólo quedan 48 operaciones. No es refutación.
- **Japón:** positivo, pero no se separa del placebo. Se mueve distinto de EE. UU. (correlación mensual −0,04 a 0,21).
- **Canasta:** la mejora viene casi toda de patas ya elegidas en DESC (NQ, ES). Sumar Japón sube el Sharpe de 1,00 a 1,15, dentro del ruido. Las patas de EE. UU. son futuros y la de Japón es CFD.
- Todas pasan la noche: no sirven para props intradía.

**Cambio durante la corrida:** la primera pasada exigía 20 sesiones para el ATR y dejaba 83 operaciones en Japón (+0,109 R). Con 5 de mínimo quedan 161. El ATR es sólo la unidad, no la señal.

**Código fuente:** el 2026-12-21 se bajaron las 19 plantillas por el conector a `E:/EdgeLab-rev1206/data/ath_plantillas_20261221/` (fuera de git: el texto es de ellos). Las otras 16 reglas ya estaban medidas en `ath_plantillas_20261209`. No se corrió ningún backtest en la plataforma, porque su historia incluye meses sellados.

**Qué sigue:** IBS Japón como candidata a pata del pilar IBS en cuenta swing. Antes de pedir REP, `potencia`.

K68: no aplica — CFD continuo.
Frecuencia: Japón 2,2 operaciones por mes; DAX 0,6 (recortada por los tramos DESC).
