# Temporada de balances: contraste del DAX/CAC intradía y búsqueda del mecanismo

Estado: EXPLORACION (sólo DESC; ningún día REP, HOLDOUT ni >= 2026-10-01). Unos 608 cortes mirados, 142 con p: ninguno pasa BH (mejor q = 0,78). Sin candidatos.

Datos: velas de 30 min armadas desde M1 (bid/ask real de Dukascopy 2016+, futuros NT8 2006+ con costo de micro) y diarios Yahoo 2006-2015. R = ATR de 20 sesiones. Salidas a la hora en punto (22:00 CET), no 21:55.

## 1. DAX/CAC 15:30-22:00 CET, stop 1,5 ATR (`e1_dias.py`, `E1.json`)

| Días de temporada | Bruto | Neto | Sharpe | Sin 3 mejores meses | 2022+ | p | p calendario al azar |
|---|---:|---:|---:|---:|---:|---:|---:|
| DAX, todos | +0,030 | +0,021 | 0,71 | 0,42 | 1,14 | 0,042 | 0,074 |
| CAC, todos | +0,025 | +0,011 | 0,34 | 0,01 | 1,01 | 0,21 | 0,047 |
| DAX+CAC, todos | +0,027 | +0,015 | 0,50 | 0,20 | 1,11 | 0,11 | 0,060 |

- El filtro lun/mar/vie no aguanta: p 0,013 (DAX) sin corregir y **0,14** al descontar que se eligió entre 31 combinaciones (CAC 0,16; juntos 0,15). El lunes del DAX rinde igual o más fuera de temporada (+0,049 contra +0,037).
- Sólo el martes del DAX aguanta esa corrección (p 0,030), pero es una de tres canastas y 1,7 operaciones por mes. En 2006-2015 el patrón de días no está en ES, YM ni NQ de 09:30 a 16:00 NY (mar+vie, temporada menos resto: 0,00 / +0,01 / -0,02 R; |t| < 0,5).
- Placebo no solapado (días 52-87): DAX -0,018, CAC -0,042. La diferencia viene tanto de que el resto del trimestre es malo como de que la temporada sea buena.

## 2. Mecanismo (`e2`, `e3`)

- El exceso no se concentra en noche, mañana europea, EE.UU. ni salto entre sesiones: ningún tramo de 10 mercados llega a t = 2 a favor.
- El calendario propio de balances no lo explica: Australia feb/ago t dif 0,88; cierre anual europeo (15 feb-mar) **negativo**; Japón días 25-45 t dif 0,73.
- Relativo a EE.UU. (semana, con o sin beta): t dif entre -1,1 y 1,4. No hay ventaja internacional separada.
- **Regla madre semanal en DESC**: INTL4 2016+ +0,068 R neto, Sharpe 0,29, p 0,24, sin 3 mejores meses -0,05, 6/11 años. INTL4 2006-2015 (diario): -0,006 R, Sharpe -0,01, p 0,52, y fuera de temporada +0,073. EE.UU. 2006-2015: -0,068 contra +0,214 fuera. El apoyo de este pilar viene de REP, HOLDOUT y pre-2006, no de DESC.
- Primera parte (días 10-24): 2006-2015 fuerte (INTL4 +0,48 R, Sharpe 1,09, p 0,0055, 9/10 años), pero en 2016+ no se repite: CAC +0,006, Japón -0,18, DAX +0,17 y Australia +0,16 con t < 1. La segunda parte cambia de signo entre épocas.

## 3. Intradía con otro mecanismo (`e4`, `e5`, `e6`)

| Idea | Neto R en temporada | Sharpe | Lectura |
|---|---:|---:|---|
| ES/NQ/YM/RTY 18:30-16:00, días 10-24 | +0,010 (bruto +0,048) | 0,11 | 2016+ -0,012 |
| Seguir o revertir la reacción al cierre de EE.UU. (16:00-17:00) | -0,021 a -0,048 | < 0 | pierden los dos lados |
| Seguir o revertir la reacción antes de la apertura (US4 y DAX/CAC) | -0,064 a -0,007 | < 0 | pierden los dos lados |
| Seguir la primera media hora u hora | -0,036 a +0,009 | hasta 0,23 | sin ventaja |
| Largo DAX+CAC, corto NQ 09:30-16:00 NY | +0,025 (bruto +0,051) | 0,51 | p 0,11; sin 3 mejores meses 0,10; entrar 10:00 da +0,001 |
| Australia 19:30-02:00 NY | +0,028 | 0,69 | falso: con reloj de Sydney, 18 vecinos entre -0,025 y +0,004 |
| Temporada como multiplicador de IBS < 0,10 | RTY y ES mejor; NQ e YM peor | - | signos cruzados |

## Queda / se descarta

- Descartar la elección lun/mar/vie y mar/vie, y no gastar REP en ella. El par DAX+CAC contra NQ es descriptivo: no alcanza para candidato.
- Pendiente para quien lleve la cartera: revisar el peso de TEMPORADA_INTL4, porque DESC casi no la respalda.
- Límites: en Japón se exigen 20 velas por sesión, quedan 94 semanas contra 110 del estudio original (que da +0,127 en DESC contra +0,011 acá). Sin candidato, no se midió correlación con IBS10. No se probó con fechas reales de balances: no se encontró un calendario local.
