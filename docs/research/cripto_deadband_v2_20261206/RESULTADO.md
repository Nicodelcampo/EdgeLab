# CRIPTO_DEADBAND_V2: resultado (2026-12-06)

Estado: RESULTADO — **NO SE ADOPTA** ninguna banda (regla pre-registrada). Pre-registro: `PREREGISTRO.md` (2 pruebas).
Datos: `RESULTADO.json`, `SERIES_DESC_REP.csv.gz`.

| Banda | DESC Sharpe | DESC USD/mes ($10k) | REP Sharpe | Rotación 1D / 4H (×/mes) | Costos 51m (USD) | Neta máx. 1D / 4H | Bootstrap vs base (DESC) |
|---|---|---|---|---|---|---|---|
| 0 (base) | 1,62 | 411,5 | 1,71 | 2,83 / 6,96 | −4.862 | 0 / 0 | — |
| 0,01 | 1,64 | 415,5 | 1,70 | 2,64 / 6,23 | −4.410 | 0,044 / **0,060** | ΔSh +0,024, IC95 [−0,015; +0,073], P≤0 0,10 |
| 0,015 | 1,58 | 411,4 | 1,80 | 2,51 / 5,87 | −4.176 | 0,090 / 0,093 | ΔSh +0,005, P≤0 0,45 |

## Lectura
- **La banda 0,01 cumple Sharpe, USD y bootstrap, pero falla neutralidad:** la neta de la pata 4H llega a 0,060 (> 0,05).
- **El ahorro es chico:** ~450 USD en 51 meses sobre $10k (≈ 9 USD/mes de costo, +4 USD/mes neto). La rotación no es la palanca de
  retorno de esta cartera.
- **Variante con re-neutralización después de la banda:** no se prueba. El techo esperado (+0,02 de Sharpe) no justifica otra prueba.
