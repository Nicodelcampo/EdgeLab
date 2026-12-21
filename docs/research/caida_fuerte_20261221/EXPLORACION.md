# Comprar los índices después de una caída fuerte (2026-12-21)

Estado: EXPLORACION (sólo DESC; nada confirmado). Medido con `python -m edgelab explorar caida_fuerte_20261221`; tabla en `TABLA.md`.

> **Leída en REP el 2026-12-21: NO REPLICA** (−0,057 R, p 0,70; `caida_fuerte_rep_20261221`). Lo de abajo es lo que se vio en DESC antes de leer; las canastas que la incluyen tampoco valen.

**Regla:** si el ES cayó de 16:00 a 16:00 y esa caída supera el 67 % de los movimientos (subas y bajas) de las 250 sesiones previas, comprar ES, NQ, YM y RTY a las 18:05 y salir a las 16:35.

- **Cómo apareció:** era el control de la idea del rebalanceo 60/40 (`rebalanceo_60_40_20261221`) y le ganó. El bono casi no agrega (`huida_al_refugio_20261221`).
- **Qué se miró:** 97 variantes en los cuatro lotes de esta línea y 24 canastas en `contraste.py`.
- **Neto:** +0,161 R por día de señal, 2,8 días por mes, Sharpe 1,15 [0,70; 1,65], placebo 0,003, 4/4 índices, 18 de 21 años en positivo. Épocas: +0,12, +0,21 y +0,14 R.
- **Aguanta los vecinos:** los 10 cambios de umbral, ventana, unidad y caída propia dan positivo, Sharpe 0,55 a 1,18. El umbral 50 es el más flojo.
- **Se cobra de noche** (18:05 a 09:25: +0,095 R, Sharpe 1,02) y algo a la tarde; la mañana no da nada.
- **El stop le cuesta:** con 1,5 ATR, Sharpe 0,91; con 1 ATR, 0,51; con 0,5 ATR, 0,31. La entrada con giro y reentradas casi no lo mejora (0,55 y 0,32), al revés que en IBS.

**Relación con lo que ya hay**
- Es pariente de IBS: el 58 % de los días de IBS caen acá y la correlación mensual es 0,43. Fuera de IBS sigue pagando (acciones contra bonos, +0,136 R, Sharpe 0,80); IBS fuera de esto quedó en −0,058 R desde 2022.
- Fuera de IBS, C2_VZ y la prima a la vez queda poco: +0,031 R, p 0,29. Es una forma mejor de medir la misma reversión, no una pata independiente.
- Arriesgar 1 R por cada señal activa entre las cuatro da 8,8 días por mes y Sharpe 1,11 (0,94 con stop de 1,5 ATR), contra 0,85 (0,78) de las tres sin ella. El peor día sube a −2,6 R con stop.

**Lo que la debilita**
- Se eligió mirando, y los cuatro índices se mueven juntos: 4/4 no son cuatro pruebas.
- La reversión de un día es conocida; la novedad es la forma de medirla y la sesión entera.
- Costo a las 18:05: el spread de M2K a esa hora es 3,6 ticks contra 1,8 de día (`spread_no_equity_20261217`). Suma cerca de un tick por operación; no cambia la conclusión.

**Qué sigue:** nada. Cerrada por la lectura de REP.
