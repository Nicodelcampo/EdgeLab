# Curvas de las 15 mejores estrategias (2026-12-24)

Se genera con `python viz/curvas_top15.py`. Series ya publicadas, netas de costos, llevadas a 10 % de volatilidad anual. Sólo DESC y REP: HOLDOUT y TERMINAL no se dibujan; el Sharpe de HOLDOUT de la tabla es el ya publicado. No es una medición nueva ni cambia ningún estado.

`TEMPORADA_INTL4_DESC_REP.csv` rehace la regla congelada con `tools/ftmo_swing_sin_swap_20261216.py` (Alemania desde otra copia de Dukascopy, con spread fijo de 1 pb): Sharpe 0,25 con costo nocturno de CFD (0,26 publicado) y 0,57 sin él.

**Corrección (2026-12-25):** la primera versión dibujó como `IBS_US2` otra variante (IBS hasta 0,20 y tope de 5 sesiones, Sharpe 1,01). Ahora es la regla que pasó HOLDOUT (menor que 0,10, rango 09:30 a 15:55, tope de 10): Sharpe 0,52; 0,63 en DESC y 0,35 en REP.
