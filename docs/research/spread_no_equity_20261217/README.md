# Spread medido de ZN, ZB, CL, NG, HG y SI (2026-12-17)

Estado: MEDICIÓN DE COSTO (sin P&L). Datos: ticks de NT8 descargados por Nico (`E:/DatosNT8/spread_no_equity`, contratos 09-26, 2026-07-27 → 2026-08-18, días DESC y REP).
Criterio: media de ask − bid en ticks, 08:30–15:00 CT, el mismo de los demás mercados. CL se corta el 2026-08-14 por el vencimiento. Números por sesión y por hora: `RESULTADO.json`.

Cargado en `config/costos/costos_canonicos.json` en lugar de los estimados: la K33 ya no frena estos seis. Los resultados anteriores con costo estimado no se recalculan; los que usaron NG estaban castigados de más y los de CL y SI, de menos.

Límites: dos a tres semanas de un solo verano; la media sube fuera del horario regular, sobre todo a las 17:00 CT y en SI y HG. El deslizamiento sigue siendo el supuesto de 1 tick por lado.

Reproducir: `python tools/medir_spread_ticks_nt8.py E:/DatosNT8/spread_no_equity docs/research/spread_no_equity_20261217/RESULTADO.json`
