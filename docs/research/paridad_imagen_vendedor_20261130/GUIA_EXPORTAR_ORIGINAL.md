# Guía: exportar el FUNDEDSYNCSTACK original, un módulo por archivo

Estado: VIGENTE — paso previo a completar la réplica (2026-12-22). Es verificación de paridad: no mide rentabilidad ni elige reglas.

- **Versión instalada:** 1.0.0.5, build `2026-10-29.1-FUNDEDSYNCSTACK`, la misma de la que salió `edgelab/research/fundedsyncstack`.
- **Por qué repetir:** las grillas de noviembre se corrieron con la PC en hora de Argentina y en modo cartera. Faltan T, Q y N porque
  vienen apagados de fábrica (`EnableFtm`, `EnableRampart`, `EnableNDay` = False) y las salidas no se podían comparar.

## Antes
1. Windows **y** NinjaTrader en `(UTC-06:00) Central Time (US & Canada)`; reiniciar NinjaTrader. Al terminar, volver a Buenos Aires.
2. Strategy Analyzer, sólo backtest. No activar la estrategia en ninguna cuenta.

## Configuración común
| Campo | Valor |
|---|---|
| Instrumento | NQ 12-26, 1 minuto, Merge back adjusted, horario ETH (CME US Index Futures ETH) |
| Fechas | 2024-01-01 → **2026-09-30** (nunca después: datos sellados) |
| Execution contract | NQ |
| Sizing profile | Custom |
| N-Day MNQ base qty | 1 (de fábrica es 0) |
| Enable FTM ORB / Rampart / N-Day | True |
| Block restricted-news windows | False |
| Comisión y slippage | 0 |
| Strategy test selection | un módulo por corrida |

## Corridas, en orden de valor
1. T (`FtmOrb`), Z (`ZetaTrendDay`), R (`AtrPhase`), A20 (`Absorb20Minute`), V (`VaultBreak`).
2. W (`VwapCross`), P (`NqPullback`), F (`FabioOrb`), O (`Overnight`), S (`Swas`).
3. Q (`Rampart5Minute`), N (`NDayLong`), A1 (`Absorb1Minute`), E (`EmaDivergence`), C (`CapstoneGap`).

Exportar la solapa **Trades** como CSV a `E:/DatosNT8/fundedsync_original/<modulo>.csv`.

## Comparar
`python tools/paridad_imagen_vendedor_20261130.py originales E:/DatosNT8/fundedsync_original`

Informa entradas en los dos sentidos, precio, salidas y las primeras diferencias por módulo. Rechaza archivos con operaciones desde
2026-10-01.
