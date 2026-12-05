# MOTOR_MINI_BUILDER — Resultado de lectura única en REP (`NQ, ES, YM`, 2026-12-04)

Estado: RESULTADO — EF4 sobre `2008-01-02 .. 2025-07-31` (`M1NT8`, lectura única ciega en meses `REP` de A5; `HOLDOUT >= 2025-08-01` intocable).

## 1. Resumen cuantitativo (Top-30 elegidas en DESC vs 39 corridas nulas por bloques de 5 días)
| Símbolo | Días DESC / REP | Evaluables | Mediana `R/op` REAL (`t`, `PnL`) | Mediana `R/op` NULOS (máx) | Rango `REAL` vs 39 nulos | `p_motor` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`ES`** | 3,133 / 905 | 30/30 | **`+1.3094`** (`t=+2.16`, `+114.4R`, `4,453` tr) | `+0.2019` (`+0.3922`) | **1° / 40** (`0/39 >=`) | **`0.0250`** |
| **`YM`** | 3,135 / 897 | 30/30 | **`+0.2832`** (`t=+1.27`, `+33.8R`, `4,913` tr) | `+0.1701` (`+1.3225`) | **7° / 40** (`6/39 >=`) | `0.1750` |
| **`NQ`** | 3,134 / 905 | 30/30 | **`+0.2594`** (`t=+1.57`, `+95.8R`, `9,285` tr) | `+0.1786` (`+1.8511`) | **10° / 40** (`9/39 >=`) | `0.2500` |

- **Prueba combinada Fisher (`NQ, ES, YM`):** $\chi^2 = 13.636$, **`p_Fisher = 0.0340 <= 0.05`**.
- **Matiz estadístico honesto:** los 3 símbolos son índices bursátiles EE.UU. correlacionados en `REP`, por lo que `p_Fisher` nominal asume independencia y puede ser ligeramente optimista frente a activos ortogonales (`GC`, `6E`). Aun así, `3/3` índices superaron a la mediana de sus `39` corridas nulas y **`ES` quedó `1° de 40` (`0/39`)** con `t = +2.16` neto en `REP`.

## 2. Diversidad observada en lo elegido en DESC
- **`NQ`:** `ny_open + RUPTURA_RANGO_LONG(24)`, `EFICIENCIA_FLUJO_VOL + TSMOM_MULTI_HORIZONTE_LONG`, `ny_open + TURTLES_DONCHIAN_LONG`.
- **`ES`:** `EFICIENCIA_FLUJO_VOL + REBALANCEO_TOM_LONG`, `CALENDARIO_TOM_MACRO + IBS_EXTREMO_LONG`.
- **`YM`:** `COMP_ATR_BAJA + RUPTURA_RANGO_LONG`, `COMP_ATR_BAJA + FUERZA_RELATIVA_CROSS_LONG`, `COMP_ATR_BAJA + TURTLES_DONCHIAN_LONG`.

## 3. Veredicto
- **Pasa la compuerta pre-registrada (`p_Fisher = 0.0340`) como señal positiva a nivel motor** en índices EE.UU., habilitando probar el mismo protocolo sobre activos no correlacionados (`GC`, `6E`, `CL`) para confirmar transferencia fuera de renta variable EE.UU.
- No se ajustan parámetros ni se promueven reglas individuales sin seguir el ritual de cartera/forward.
