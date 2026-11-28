# Pre-registro — CRIPTO_OFI_PRE_2017_2020: Confirmación Pre-Muestra de Flujo Taker (`OFI1` y `OFI_Canasta`) en Binance Spot (`2017-08 → 2020-12`)

Estado: PREREGISTRO — EF3 prueba pre-muestra congelada sobre `CRIPTO_OFI_PRE_2017_2020`. North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v5 — §0–§8 (K32, K51 conteo previo, K60 muestra congelada pre-registrada sin excluir meses en cero post hoc, K62 esquema Spot Binance `klines/1d` col 7=`qvol`, 8=`count`, 10=`taker_qvol` verificado HTTP 200 en 2018-06 y 2020-06).
Antecedentes: «OFI taker flow spot 2017 2020» — familias parecidas: CRIPTO_ORDERFLOW_PIT, CRIPTO_XSMOM_SPOT_PRE, CRIPTO_BINANCE; NO_REPETIR: F-CRIPTO-FUNDING-CARRY-PIT; evidencia previa: docs/research/cripto_ofi_20261127/RESULTADO.md, docs/research/cripto_xsmom_spot_2017_2019_20261127/RESULTADO.md, docs/research/holdout_a5_nocme_20261127/RESULTADO.md.
Cambio respecto a falla previa: `F-CRIPTO-OFI-HOLDOUT-A5` quedó `NO_CONCLUYENTE` en `HOLDOUT A5` (`18m`: `OFI_Canasta Sh=1,133 t=1,39`, `OFI1 Sh=1,02`) únicamente por baja potencia (`N=18`), y `F-CRIPTO-XSMOM-SPOT-PRE` dejó sin medir la era `2017-08 → 2020-12` con campos no-OHLC de flujo agresor (`taker_buy_quote_volume`, `count`). Aquí aplicamos exactamente `OFI1_TakerFlow_21d_Stag5d` y `OFI_Canasta_InvVol` (pesos congelados `0,5317 / 0,4683` de `CRIPTO_ORDERFLOW_PIT`) sobre `~40` meses vírgenes `2017-08 → 2020-12` (`dt < 2021-01-01`) para multiplicar `N` limpio sin ir a forward.
Diagnóstico de mecanismo: no aplica — cero grilla paramétrica (`2` pruebas primarias congeladas: `OFI1_TakerFlow_21d_Stag5d` y `OFI_Canasta_InvVol` sobre universo PiT mensual `top-25` por `qvol(t-1)`, `vol60 >= 25%`, `>= 8` activos elegibles, `top-4 / bot-4` `inv_vol`, escalonado `5d`, costo base `20 pb` RT, sensibilidad `10/20/30/40 pb`).
Potencia previa: ventana virgen `2017-08 → 2020-12` (`~38` meses activos con `>= 8` activos elegibles), que combinada por Stouffer ponderado (`sqrt(n)`) con los `18` meses limpios de `HOLDOUT A5` lleva la muestra limpia total fuera de `DESC+REP` a **`~56` meses** (potencia `~0,70` a `Sh=0,80` y `> 0,85` a `Sh=1,0`).

## Justificación económica
1. En el mercado spot cripto temprano (`2017–2020`), anterior al auge masivo de perpetuos USDT-M en Binance (`2021+`), el desequilibrio neto de compradores agresores (`taker_buy - taker_sell`) reflejaba flujo direccional minorista e institucional previo a la entrada de arbitrajistas de perp-spot.
2. Si `OFI1` y `OFI_Canasta` son un mecanismo genuino del flujo agresor y no un episodio puntual de 2021–2026, deben conservar signo positivo y coherencia temporal en `2017-08 → 2020-12` (`20 pb` RT) manteniendo baja correlación con `XSMOM_21d` (`< 0,50`) y baja `beta_BTC`.

## Regla de decisión pre-registrada (`2` pruebas)
- **Muestra primaria:** todos los meses desde el primer mes con `>= 8` activos elegibles hasta `2020-12` inclusive (sin excluir meses en cero post hoc, K60).
- **Veredicto:**
  - **`CONFIRMA`** si a `20 pb` RT en muestra primaria `z_pre > 0` **y** `z_Stouffer_pre_plus_HO18 >= 1,96` (`p <= 0,025` unilateral; `BH q <= 0,10` sobre `2` pruebas) **y** mantiene signo positivo en el sub-tramo `2018-01 → 2020-12` (no sólo burbuja `2017`).
  - **`DESCARTA`** si `z_pre <= 0` en muestra primaria o `z_Stouffer < 1,0` tras multiplicar `N`.
  - **`NO_CONCLUYENTE`** en caso intermedio (`z_pre > 0` pero `z_Stouffer < 1,96`).

## Cómo podría refutarse
- Si `OFI1` o `OFI_Canasta` dan `t_mes <= 0` en `2017-08 → 2020-12` a `20 pb` RT, si las ganancias existen únicamente en `2017` y `2018–2020` resulta `<= 0`, o si `z_Stouffer` combinado con `HOLDOUT 18m` queda debajo de `1,96`.
