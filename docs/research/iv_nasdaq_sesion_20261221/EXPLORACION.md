# Volatilidad implícita propia del Nasdaq y sesión siguiente (2026-12-21)

Estado: EXPLORACION (sólo DESC; nada confirmado). Medido con `python -m edgelab explorar iv_nasdaq_sesion_20261221`; tabla en `TABLA.md`.

- **Qué se miró:** 20 variantes en NQ (4 estados de las opciones de QQQ más un control con VIX9D/VIX × 4 ventanas).
- **Curva invertida: nada** que no dé también un día cualquiera, ni con QQQ ni con el control del S&P.
- **Asimetría cara:** +0,025 R netos a la mañana (p 0,18, placebo 0,065). Débil.
- **Prima alta** (IV de 30 días al cuadrado menos varianza de 20 días, quintil superior de un año): +0,146 R netos en la sesión entera, Sharpe 1,03, p 0,001, q 0,028, placebo 0,003. Sigue en `prima_nasdaq_canasta_20261221`.
