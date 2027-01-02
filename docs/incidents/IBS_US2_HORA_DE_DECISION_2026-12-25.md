# IBS_US2 se confirmó con el cierre de las 16:59 y la ficha operativa decía 15:55 (2026-12-25)

Estado: ABIERTO. Falta que Nico elija qué versión se opera. Ningún resultado publicado cambia.

- **Lo confirmado** (`tools/forward_nucleo3p_eproceso.py`): IBS con el rango de la sesión completa y el último cierre, 16:59 NY, que es también el precio de compra. Decidir y comprar con el mismo precio no se puede hacer.
- **Lo que decía la cartera:** «al cierre 15:55 NY». Es otra regla.

| Versión, YM y RTY, DESC, neto en R por operación | Ops | Neto | t |
|---|---:|---:|---:|
| decide 16:58, compra 16:59 (futuros), la más parecida | 162 | +0,221 | 2,7 |
| decide 16:55, compra 16:56 | 165 | +0,238 | 3,0 |
| decide 15:55, compra 15:56, rango de la sesión | 191 | +0,128 | 1,9 |
| decide 15:55, compra 15:56, rango desde 09:30 | 186 | +0,189 | 2,9 |

Con futuros se puede hacer casi lo confirmado. Con ETF no: la bolsa cierra 16:00, así que con DIA e IWM se opera otra regla, sin confirmación propia.
Las cuatro se miraron en DESC: sirven para saber que la idea aguanta el cambio de hora, no para elegir la mejor.

**Recomendación:** futuros micro, decidir 16:55. En el catálogo están `IBS_US2` (16:58) e `IBS_US2_1555`.
