# Auditoría 1 a 1 de las 19 plantillas oficiales de AlgoTradingHub y medición en `DESC` de las 3 faltantes

Estado: EXPLORACION (`DESC` estricto por día; `REP` y `HOLDOUT` 100% vírgenes para las 3 nuevas mediciones).

Las 19 plantillas oficiales quedaron resguardadas **fuera del repo público** en `E:\EdgeLab-rev1206\data\ath_plantillas_20261221\` (ignorado por git; aquí no se cita código propietario).

## 1. Medición exacta en `A5 DESC` de las 3 plantillas faltantes

Indicadores diarios (`SMA40`, `ATR20`) calculados **exclusivamente dentro de tramos contiguos `DESC`** (sin rellenar jamás con velas `REP`, `EMBARGO` ni `HOLDOUT`), censurando operaciones abiertas al borde de tramo.

| Plantilla oficial | Datos | Ops DESC | Neto sin swap | Neto adverso | Con swap CFD | Sharpe (sin / swap) | p mes | 2022+ neto | Lectura |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| **Turnaround Tuesday DE40** (`SMA40` exacto) | `DEUIDXEUR` M1 Dukascopy | 43 (68/297 lun) | +0,070 R | +0,061 R | +0,052 R | 0,20 / 0,15 | 0,322 | +0,085 R (23 ops) | Sin potencia en `DESC` (`SMA20` diag: `89` ops, Sh `0,58` / swap `0,50`) |
| **IBS JP225** (`IBS < 0,30` exacto, `15:25 JST`, `ATR min 20`) | `JPNIDXJPY` M1→M5 Dukascopy | 146 | **+0,117 R** | +0,086 R | +0,082 R | 0,62 / 0,43 | 0,062 | **+0,165 R** (72 ops) | **Positiva y fuerte en `2022+`** (`ATR min 10`: `213` ops, **Sh `0,80`**, `p = 0,022`, swap `0,57`) |
| **IBS JP225 en futuro CME `NKD`** (sin swap, `2006–2026`) | `NKD` M1 NT8 | 302 | **+0,122 R** | +0,069 R | — | 0,42 (adv 0,24) | 0,079 | **+0,130 R** (87 ops) | Bruto `+0,241 R`, costo CME se lleva la mitad (`0,118 R/viaje`) |
| **Canasta IBS 4 índices** (`NQ<0,10`, `YM<0,20`, `ES<0,20`, `NKD<0,30`) | CME M1 `2006–2026` | 970 (`6,7/m`) | **+0,301 R/m** | +0,254 R/m | — | **1,05** (adv 0,89) | **0,0002** | `+0,077 R/op` (`247` ops) | 4/4 positivos (`ES 1,05`, `NQ 0,86`, `YM 0,74`, `NKD 0,42`); `NKD` carga `2022+` (`+0,130` vs `NQ +0,003`). **Swing (`2,4` d), no apta Lucid** |

## 2. Auditoría 1 a 1 de las 19 `.ath.txt` vs `tools/ath_plantillas.py` y `tools/ath_lote2.py`

- **Alta fidelidad general:** de las 17 ya medidas el 9/12, **8 son `EXACT`**, **6 `MINOR_DIFF`** (principalmente sizing nominal fijo vs `1 R` por ATR) y **sólo 3 tienen `MATERIAL_DIFF`**:
  1. `ATH_Internal_Bar_Strength_Index_Basket`: faltaba la 4.ª pata (`JP225 < 0,30`), ahora medida arriba.
  2. `ATH_TJR_Asian_Session_Sweep` (`TJR-NQ`, intradía): dos diferencias materiales — (a) `1/SL` infló fricción a `0,268 R` promedio frente a 2 lotes fijos, y (b) bug de reseteo a las `03:00 NY` donde la última vela asiática (`02:55–03:00`) disparaba barrida prematura y heredaba niveles del día previo. *Nota:* aun en bruto `2018–2026` dio `−0,043 R`, baja probabilidad de revertir el veredicto.
  3. `ATH_Daily_Range_Breakout` (`DRB-USDJPY`, intradía): `0,1` lotes fijos vs `1/rango` y cancelación OCO sólo al cierre H1; improbable que cambie porque el placebo de hora al azar ya lo superó (`+0,072` vs `+0,062 R`, `p = 0,91`).
- **Ningún error de traducción explica los veredictos negativos/nulos** de `FRMS-NQ` (`EXACT`, 2018–26 bruto plano `+0,023 R`), `ATR-Gold` (`EXACT`), `ATR-Exp` (`EXACT`), `RB-USDJPY` (`EXACT`), `RB-DE40` (`EXACT`), `4H-FU` (`MINOR_DIFF`), `Go-Long` (`MINOR_DIFF`) ni `RSI-EMA` (`MINOR_DIFF`).

Detalle completo en [MEDIDAS.json](MEDIDAS.json).

Aporte al referente: completa la auditoría oficial de las 19 plantillas ATH sin filtrar código propietario; incorpora `IBS JP225 (< 0,30)` como pata swing con buen desempeño reciente (`2022+ +0,13 a +0,16 R`) y confirma que el resto de las intradía ATH no fallaron por errores de traducción.
