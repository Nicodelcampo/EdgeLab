# IBS_US2: la boleta no usa el mismo rango que la regla confirmada (2026-12-25)

Estado: ABIERTO. Decide Nico; no se cambió la boleta.

- **Confirmada en HOLDOUT** (`tools/evaluar_holdout_a6_ibs_donch.py`): IBS con el rango de 09:30 a 15:55 NY y precio de las 15:55.
- **Boleta y seguimiento** (`edgelab/live_swing/senales.py`, `vivo.py`, `tools/forward_nucleo3p_eproceso.py`): rango de toda la sesión, de 18:00 al cierre de las 17:00, y precio de ese cierre.

| DESC, YM y RTY | Operaciones | Neto por operación (ATR) | Sharpe mensual |
|---|---:|---:|---:|
| Confirmada | 198 y 92 | 0,096 y 0,160 | 0,64 |
| Boleta | 212 y 88 | 0,236 y 0,162 | 1,01 |

En DESC la versión de la boleta no es peor, pero no es la que se validó, y elegirla por este número sería elegir con los datos ya vistos. Medido con `ibs_diaria` de `viz/curvas_top15.py`.

**Opciones:** pasar la boleta a la regla confirmada (recomendada), o anotar las dos en papel.
