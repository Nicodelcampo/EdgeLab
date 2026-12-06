# CRIPTO_PRE2021_UNIVERSO_COMPLETO: resultado (2026-12-06)

Estado: RESULTADO — **SOBREVIVE** (regla pre-registrada: L/S 32m a 20 bps con `p ≤ 0,05`). Pre-registro: `PREREGISTRO.md` (1 prueba).
Datos: `RESULTADO.json`.

| V2_ENS_FAMILIA_NET, spot 2018-05 → 2020-12 | Universo a mano (89 pares) | **Universo completo (181 pares)** |
|---|---|---|
| L/S 20 bps: Sharpe / t / p | 1,37 / 2,24 / 0,013 | **1,52 / 2,48 / 0,007** |
| L/S 40 bps: Sharpe | 1,16 | 1,33 |
| Sólo compradora, exceso: Sharpe | 1,70 | 1,83 |
| Post-margen 17m: Sharpe | 1,44 | 1,70 |

## Lectura
- **La sospecha de sesgo de supervivencia queda refutada.** La lista a mano `CANDIDATOS` ya cubría casi todo el top-25 real. Con todos
  los pares USDT de Binance (vivos y muertos), sólo 6 monedas entran alguna vez al top-25 sin estar en la lista: DUSK, LEND, REN, TROY,
  WRX, YFII. El resultado mejora levemente.
- **La confirmación externa de V2 en spot 2018–2020 se mantiene.**

## Corrección durante la corrida (documentada)
- **Defecto:** la primera pasada dejó entrar `BULLUSDT` y `BEARUSDT`, tokens apalancados de BTC. El patrón `.+(UP|DOWN|BULL|BEAR)USDT$`
  exigía un carácter antes.
- **Corrección:** el pre-registro los excluía, así que se corrigió el patrón (`.*`) y se re-midió. Primera pasada: Sharpe 1,53, p 0,006.
  Pasada corregida: 1,52, p 0,007. Mismo veredicto.
