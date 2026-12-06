# CRIPTO_OI_POSICIONAMIENTO: Open Interest, Top-Trader L/S y Crowding Minorista PIT (`2022–2026-09`, resultado)

Estado: RESULTADO — EF2 pre-registrado en [PREREGISTRO.md](PREREGISTRO.md) (`5` pruebas en [TRIAL_REGISTRY_GLOBAL.jsonl](../TRIAL_REGISTRY_GLOBAL.jsonl), BH `q <= 0,10`). **`HOLDOUT A5` (`18m`) y sesiones `>= 2026-10-01` SELLADOS (`NaN` / excluidos).** Herramienta: `tools/cripto_oi_posicionamiento_20261205.py`.

## Veredicto: NO CONFIRMA (`0/5` pasan BH `q <= 0,10`; `OI_Canasta_InvVol` queda vacía en `DESC`)

| Mecanismo (`20 bps + funding`, `42m DR`, `185` monedas / `174` métricas) | Rot/m | `DESC (32m) Sh / t` | `REP (10m) Sh / t` | `DR (42m) Sh / t` | `40 bps Sh` | `q_BH` | `top5_D` | `corr XSMOM` | `corr OFI1` | `corr CM4` | `beta BTC` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `OI1_SmartVsRetail_Div` | `0,76×` | `+0,10 / +0,17` | `+1,23 / +1,13` | **`+0,39 / +0,73`** | `+0,30` | `0,6222` | `5,944` | `+0,261` | `+0,233` | `−0,190` | `+0,041` |
| `OI2_CrowdedRetail_Fade` | `1,28×` | `−0,47 / −0,76` | `+1,32 / +1,21` | **`−0,11 / −0,21`** | `−0,22` | `0,7281` | `9,990` | `+0,166` | `+0,455` | `−0,251` | `+0,009` |
| `OI3_OI_Trend_Confirm` | `2,06×` | `−1,01 / −1,65` | `+0,82 / +0,75` | **`−0,63 / −1,18`** | `−0,76` | `0,8813` | `9,990` | `+0,153` | `−0,407` | `−0,505` | `+0,013` |
| `OI4_Leverage_Unwind` | `1,79×` | `+0,89 / +1,46` | `−2,15 / −1,96` | **`+0,36 / +0,68`** | `+0,19` | `0,6222` | `0,768` | `+0,159` | `+0,181` | `+0,608` | `−0,047` |
| **`OI_Canasta_InvVol`** (`0` miembros en `DESC`) | — | `0,00 / 0,00` | `0,00 / 0,00` | **`0,00 / 0,00`** | — | `0,7281` | — | — | — | — | — |

## Lectura económica
1. **Ninguno de los `4` mecanismos supera la regla causal de entrada en `DESC`:** para entrar a `OI_Canasta_InvVol` el pre-registro exigía `DESC usd_mes > 0` y `top5_days_share_DESC < 0,65`. Sólo `OI1` y `OI4` fueron positivos en `DESC`, pero ambos tuvieron concentración elevada en pocos días (`top5_D = 5,94` y `0,768`).
2. **Inestabilidad entre `DESC` (`32m`) y `REP` (`10m`):**
   - `OI4_Leverage_Unwind` lucía positivo en `DESC` (`+0,89`, `t = 1,46`), pero **colapsa en `REP` (`−2,15`, `t = −1,96`, `−426 USD/mes`)** y además correlaciona `+0,608` con `CM4`.
   - `OI2` y `OI3` pierden en `DESC` (`−0,47` y `−1,01`) y sólo repuntan en `10` meses de `REP`.
   - `OI1_SmartVsRetail_Div` es el único mecanismo con signo positivo en ambos tramos (`+0,10` DESC, `+1,23` REP; `DR +0,39`), mínima rotación (`0,76×/mes`), `delist_hits = 0` y baja correlación contra `XSMOM` (`+0,261`), `OFI1` (`+0,233`) y `CM4` (`−0,190`), pero sin significancia (`t = 0,73`, `q_BH = 0,622`).

Diagnóstico de grilla: cero grilla paramétrica (`4` señales fijas semanales los lunes + `1` canasta causal `DESC`). Datos reales descargados: `6.693` snapshots semanales `daily/metrics` de `174` perpetuos USDT-M PIT (`delist_hits = 0` en las `4` reglas).

## Siguiente
- **Cerrar `CRIPTO_OI_POSICIONAMIENTO` con rebalanceo semanal** como bloque independiente: no agrega ventaja neta suficiente sobre `OFI1` (`0,91`) y `CM4` (`1,38`) y **no** pasa a `HOLDOUT A5` ni a forward.
- En Binance USDT-M quedan vigentes los dos pilares ya `PROBABLE` con muestra limpia: **`OFI1`** (flujo agresor `taker`) y **`CM4`** (eficiencia direccional × aceleración de trades), junto a `CR3_XSMOM_21d`.
