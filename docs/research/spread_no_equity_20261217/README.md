# Spread medido de ZN, ZB, CL, NG, HG y SI (2026-12-17)

Estado: MEDICIÓN DE COSTO (sin P&L). Datos: ticks de NT8 descargados por Nico (`E:/DatosNT8/spread_no_equity`, contratos 09-26, 2026-07-27 → 2026-08-18, días DESC y REP).
Criterio: media de ask − bid en ticks, 08:30–15:00 CT, el mismo de los demás mercados. CL se corta el 2026-08-14 por el vencimiento. Números por sesión y por hora: `RESULTADO.json`.

Cargado en `config/costos/costos_canonicos.json` en lugar de los estimados: la K33 ya no frena estos seis. Los resultados anteriores con costo estimado no se recalculan; los que usaron NG estaban castigados de más y los de CL y SI, de menos.

Límites: dos a tres semanas de un solo verano; la media sube fuera del horario regular, sobre todo a las 17:00 CT y en SI y HG. El deslizamiento sigue siendo el supuesto de 1 tick por lado.

Reproducir: `python tools/medir_spread_ticks_nt8.py E:/DatosNT8/spread_no_equity docs/research/spread_no_equity_20261217/RESULTADO.json`

## Lote 2 (2026-12-17): 6J, MCL, MHG, NKD, SIL, EMD, M2K, QG
Bajado por Nico con el AddOn (09-26, 2026-07-27 a 2026-08-18). `RESULTADO_LOTE2.json` remide también el lote 1 (mismos valores).
Ticks medios 08:30–15:00 CT: 6J 1,11 · MCL 1,63 · MHG 2,67 · NKD 2,20 · SIL 1,69 · EMD 3,89 · M2K 1,76 · QG 1,12 (sólo 3 sesiones:
se conserva el estimado de 2). Pasados a `config/costos/costos_canonicos.json` con `spread_anterior` (los pre-registros previos usan
`costos_al`). MCL se corta el 2026-08-14 como CL. EMD cuesta casi el doble de lo estimado.
