# IBS en 11 ETF con ejecución real y control de exposición (resultado, 2026-12-15)

Estado: RESULTADO de [PREREGISTRO.md](PREREGISTRO.md) (`IBS_EJECUCION_REAL_20261215`, 2 pruebas). Sólo DESC+REP de A5; HOLDOUT y terminal sin leer.
Herramienta: `python tools/ibs_ejecucion_real_20261215.py` → `RESULTADO.json`, `OPS_ETF11.csv.gz`, `OPS_FUT4.csv.gz`.

**Veredicto por la regla pre-registrada: OPERABLE_EN_PAPEL.** La señal no es sólo exposición, pero hay que comprar al cierre: esperar a la apertura siguiente se lleva más de la mitad.

Lectura en dos preguntas: ¿gana? CONFIRMA en DESC+REP (no es evidencia nueva de mercado: los datos ya estaban leídos); ¿de dónde? de la señal, por encima del control de exposición, con margen chico si se entra a la apertura.

| Prueba | Meses | Ops | R/op | Sharpe | t | p | BH |
|---|---|---|---|---|---|---|---|
| 1. 11 ETF, apertura siguiente, exceso sobre el control, desde 2009 | 159 | 4.868 | +0,052 | 0,50 | 1,82 | 0,031 | pasa |
| 2. ES/NQ/YM/RTY, señal 15:50 y operación 16:00 | 186 | 1.491 | +0,144 | 1,04 | 4,10 | <0,001 | pasa |

Anticipar la señal 10 minutos conserva el 105 % del R por operación ideal (0,144 contra 0,138): en futuros no cuesta nada medible.

Descripción (11 ETF desde 2009, no decide):

| Ejecución | R/op | Sharpe | Exceso sobre control | Sharpe del exceso |
|---|---|---|---|---|
| Al cierre (ideal) | +0,123 | 1,09 | +0,110 | 0,96 |
| Apertura siguiente | +0,065 | 0,61 | +0,052 | 0,50 |

## Límites
- La prueba 1 pasa justo, y por REP: en DESC solo, desde 2009, el exceso a la apertura es +0,033 R (t 0,99, p 0,15); en REP +0,124 (t 2,23).
- La versión al cierre de los ETF no se pudo medir con señal anticipada (no hay datos intradía de ETF). Que en futuros no cueste es un indicio, no una medición en ETF.
- Contraste con `carril2_etf_20261209` (NO_CONFIRMA): allí el IBS era una de cinco reglas, con otro umbral y stop, y daba 0,02 de t en REP en sectores. No se contradicen punto por punto, pero obliga a no tratar el IBS en ETF como un edge nuevo: es la misma apuesta que IBS_US2 (correlación de cola 0,97), con tope de riesgo conjunto.

Frecuencia: 11 ETF ≈ 31 ops/mes y +0,18 R/mes por ETF promedio a la apertura; futuros ≈ 8 ops/mes y +0,33 R/mes promedio por índice.
Diagnóstico de grilla: cero perillas (regla congelada).
K68: ventanas con empalme excluidas en los futuros.
