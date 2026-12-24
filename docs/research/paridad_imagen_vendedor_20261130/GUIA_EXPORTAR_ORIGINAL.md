# Guía: exportar el FUNDEDSYNCSTACK original

Estado: VIGENTE — paso previo a completar la réplica (2026-12-22). Es verificación de paridad: no mide rentabilidad ni elige reglas.

- **Versión instalada:** 1.0.0.5, build `2026-10-29.1-FUNDEDSYNCSTACK`, la misma de la que salió `edgelab/research/fundedsyncstack`.
- **Por qué repetir:** las grillas de noviembre se corrieron con la PC en hora de Argentina y en modo cartera. Faltan T, Q y N porque
  vienen apagados de fábrica (`EnableFtm`, `EnableRampart`, `EnableNDay` = False) y las salidas no se podían comparar.

## Antes
1. Hora central de EE. UU. en **los dos** lugares: Windows y NinjaTrader (Tools → Options → General → Time zone). Reiniciar NinjaTrader.
   Cambiar sólo Windows no alcanza: el 2026-12-22 la exportación salió con el gráfico en hora de Buenos Aires y hubo que descartarla.
2. Los datos M1 guardados también tienen que estar en hora central. Si se bajaron con otro huso, con NT8 cerrado mover
   `db/minute/NQ *` y `db/cache/*Central Standard Time` a otra carpeta, y dejar que NT8 los baje de nuevo.
3. Strategy Analyzer, sólo backtest. No activar la estrategia en ninguna cuenta.

## Configuración
El panel **no** deja elegir módulo, `Custom` ni prender T, Q o N (el vendedor los oculta): sale una sola corrida en modo cartera.

| Campo | Valor |
|---|---|
| Instrumento | NQ 12-26, Last, 1 minuto, horario del instrumento |
| Fechas | 2024-01-01 → **2026-09-30** (nunca después: datos sellados) |
| Execution contract / Sizing profile / Account stage | NQ / Lucid50K / Evaluation |
| Block restricted-news windows | destildado |
| Slippage y plantilla de comisión | 0 / vacía |

Exportar la solapa **Trades** como CSV a `E:/DatosNT8/fundedsync_original/`. Control rápido: la primera operación (A1) debe figurar el
2024-01-01 a las 19:02, no a las 22:02.

## Comparar
`python tools/paridad_imagen_vendedor_20261130.py originales E:/DatosNT8/fundedsync_original`

Informa entradas en los dos sentidos, precio, salidas y las primeras diferencias por módulo. Rechaza archivos con operaciones desde
2026-10-01.
