# Exploración — Prioridad 1A y 1B: Spreads CFD reales, `STOP_RZ = 0,40 U`, arquitectura de 2 cuentas y boletas/lotajes adaptados (`DESC` A5)

Estado: `EXPLORACION` (sólo `DESC` A5, `2020-01 .. 2026-09`, `< 2026-09-30T22:00:00Z`, excluye `K68` roll+día siguiente y `K76`; **cero `REP`, cero `HOLDOUT`**).
Fecha: `2026-12-31`
Pre-registro: [IDEAS.md](IDEAS.md) · Script reproducible: [colab_prop_1a1b_boletas_desc.py](colab_prop_1a1b_boletas_desc.py) · Artefacto crudo: [RESULTADOS.json](RESULTADOS.json).

> **Criterio consultivo (`guia_prop`):** las etiquetas `APTA_PROP` / `RENTABLE_NO_DESCARTAR` son guía operativa de Monte Carlo (`25 000` caminos, `lo_real_m1`); **ninguna estrategia rentable se descarta por no encajar sola en una simulación específica**.

---

## 1. Spreads reales medidos en ticks Dukascopy (`DESC`, sin mirar retornos)

Se midieron los spreads `bid/ask` reales por ventana horaria exacta de cada regla (resolviendo el faltante de apertura/noche señalado en [fundednext_stellar_20261228](../fundednext_stellar_20261228/EXPLORACION.md)):

| Símbolo (`DESC` quotes) | Ventana (`NY`) | `n` quotes | Mediana (pt) | Media (pt) | `p90` (pt) | Mediana (bp) | `p90` (bp) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `USATECH` (`8,37 M`) | `OPEN_0930_0945` | `96 925` | **`1,417`** | `1,341` | `1,517` | **`0,709`** | `0,973` |
| `USATECH` | `EARLY_0945_1030` | `290 303` | `1,417` | `1,334` | `1,515` | `0,710` | `0,968` |
| `USATECH` | `MID_1030_1555` | `2 058 403` | `1,415` | `1,337` | `1,515` | `0,714` | `0,965` |
| `USATECH` | `CLOSE_1555_1600` | `31 090` | `1,416` | `1,339` | `1,515` | `0,714` | `0,969` |
| `XAUUSD` (`9,03 M`) | `ORO_IN_1505` | `19 136` | **`0,394`** | `0,444` | `0,670` | `1,570` | `1,937` |
| `XAUUSD` | `ORO_OUT_1630` | `16 419` | `0,440` | `0,494` | `0,707` | `1,673` | `2,302` |
| `XAUUSD` | `METALES_1805_2000` | `640 074` | `0,508` | `0,605` | `0,890` | `1,846` | `2,752` |
| `XAUUSD` | `NIGHT_OUT_0200` | `20 473` | `0,420` | `0,483` | `0,710` | `1,666` | `2,229` |
| `USDJPY` (`8,15 M`) | `YEN_FIX_1955_2105` | `427 266` | **`0,006`** | `0,006` | `0,009` | `0,416` | `0,630` |
| `USDJPY` | `YEN_OUT_0200` | `18 581` | `0,006` | `0,006` | `0,008` | `0,384` | `0,570` |
| `EURUSD` (`7,45 M`) | `BCE_IN_0930` | `31 832` | **`0,00003`** | `0,00003` | `0,00005` | `0,261` | `0,439` |
| `EURUSD` | `BCE_OUT_1555` | `16 078` | `0,00003` | `0,00003` | `0,00005` | `0,259` | `0,470` |

**Hallazgo clave:** en Dukascopy, el spread de apertura `USATECH 09:30–09:45 NY` (`1,417 pt`, `0,709 bp`) **NO** se ensancha de forma dramática respecto del resto de la sesión (`1,415 pt`). Como referencia conservadora, en el bloque 1A se usaron spreads round-trip ajustados (`NDX100_open_rt = 1,841 pt`, `NDX100_mid_rt = 1,837 pt`, `XAUUSD_day_rt = 0,549 pt`, `XAUUSD_night_rt = 0,664 pt`, `USDJPY_night_rt = 0,00609`, `EURUSD_rt = 0,00003`). Para comparar contra props CFD reales registradas: `FundingPips 1,00 pt`, `FTMO 1,45 pt`, `FundedNext 1,92 pt`, `The5ers 2,28 pt`.

---

## 2. Impacto de `STOP_RZ = 0,40 U` (`R` y `Z`, escalado a `HOY = 28 402,75`, `1 MNQ`)

| Pata | `n` ops | Detenidas por `0,40 U` | Media neta escalada (`USD`) | Media histórica (`USD`) | Peor `MAE` escalado (`USD`) | `p5 MAE` escalado (`USD`) | Riesgo medio `0,40 U` (`USD`) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `T_RAW` | `852` | — | `+$54,4` | `+$28,6` | `-$900,1` | — | `$468,5` |
| `R_RAW` | `126` | `0` | `+$229,5` | `+$133,5` | **`-$3 286,5`** | `-$791,2` | `$445,1` |
| **`R_STOP040`** | `126` | `28` | **`+$202,9`** | `+$113,0` | **`-$1 168,6`** | `-$522,8` | `$445,1` |
| `Z_RAW` | `102` | `0` | `+$112,7` | `+$72,3` | **`-$2 007,9`** | `-$1 283,9` | `$473,8` |
| **`Z_STOP040`** | `102` | `18` | **`+$108,6`** | `+$66,4` | **`-$887,9`** | `-$651,3` | `$473,8` |

El stop de seguridad `0,40 × U_20d` recorta el peor `MAE` de **`R` en `64 %`** (`-$3 286,5 → -$1 168,6`) y de **`Z` en `56 %`** (`-$2 007,9 → -$887,9`), reteniendo **`88,4 %`** del promedio de `R` y **`96,4 %`** del de `Z`.

---

## 3. Bloque 1A — Props CFD (`lo_real_m1`, `25 000` caminos MC, spreads reales medidos)

| Escenario | `USD/mes` (`1×`) | Sharpe | Peor día (`lo`) | `%` días riesgo `> 3 %` | `neto12` (`0,5×`) | `P12` (`0,5×`) | `P_loss12` (`0,5×`) | `neto12` (`1×`) | `P12` (`1×`) | Guía consultiva |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `FN25K_TRZ_0.05L10K_HIST` | `$577` | `+2,94` | `-$383` | `0,4 %` | **`+$662`** | `53,8 %` | `46,5 %` | `+$2 717` | `94,3 %` | `APTA_PROP` |
| `FN25K_TRZ_0.05L10K_SCALED` | `$1 057` | `+2,89` | `-$710` | `4,7 %` | **`+$2 712`** | `82,2 %` | `20,3 %` | `+$6 991` | `99,1 %` | `APTA_PROP` |
| `FN25K_TRZ_0.06L10K_SCALED` | `$1 321` | `+2,89` | `-$888` | `7,8 %` | **`+$3 842`** | `88,3 %` | `14,9 %` | `+$9 263` | `99,6 %` | `APTA_PROP` |
| `FN25K_TRZ_0.07L10K_SCALED` | `$1 497` | `+2,89` | `-$1 006` | `10,8 %` | **`+$4 534`** | `90,8 %` | `12,8 %` | `+$10 741` | `99,7 %` | `APTA_PROP` |
| **`FN25K_HIBRIDA_TRZ_ORO_YEN`** | `$1 196` | **`+3,13`** | `-$1 024` | `6,8 %` | **`+$3 254`** | **`86,8 %`** | **`15,3 %`** | `+$8 268` | `99,7 %` | `APTA_PROP` |
| **`FN25K_ORB_RUP_0.07L10K`** *(propias)* | `$841` | `+1,54` | `-$1 845` | `13,0 %` | **`+$2 179`** | `76,2 %` | `30,2 %` | `+$4 824` | `93,2 %` | `APTA_PROP` |
| `FN25K_ORB_RUP_0.10L10K` *(propias)* | `$1 236` | `+1,54` | `-$2 713` | `26,2 %` | `+$2 910` | `83,5 %` | `27,8 %` | `+$5 968` | `94,5 %` | `APTA_PROP` |
| **`THE5_100K_B2_REAL_CFD`** *(propias)* | `$4 552` | `+1,76` | `-$8 284` | `21,2 %` | **`+$14 053`** | **`84,7 %`** | `18,2 %` | `+$28 649` | `97,0 %` | `APTA_PROP` |
| **`FN100K_B2_REAL_CFD`** *(propias)* | `$4 552` | `+1,76` | `-$8 284` | `21,2 %` | **`+$13 138`** | `82,5 %` | `20,8 %` | `+$27 376` | `96,2 %` | `APTA_PROP` |
| **`FTMO_100K_B2_REAL_CFD`** *(propias)* | `$4 552` | `+1,76` | `-$8 284` | `21,2 %` | **`+$11 800`** | `78,9 %` | `24,5 %` | `+$26 148` | `95,3 %` | `APTA_PROP` |
| `FTMO_100K_TRZ_0.06L10K` | `$5 283` | `+2,89` | `-$3 551` | `7,8 %` | **`+$14 384`** | `84,0 %` | `16,9 %` | `+$35 921` | `99,2 %` | `APTA_PROP` |

> **Nota operativa FundedNext (`3 %` de riesgo abierto):** `100K_B2_REAL_CFD` muestra `21,2 %` de días con riesgo `> 3 %`; para operar `B2` en `FundedNext` sin arriesgar la regla de riesgo abierto, **escalar lotes a `~0,7×`** (mientras que `The5ers` y `FTMO` no tienen ese tope blando). En `25K`, **`FN25K_HIBRIDA_TRZ_ORO_YEN`** alcanza el mayor Sharpe (`+3,13`) manteniendo sólo `6,8 %` de días `> 3 %`.

---

## 4. Bloque 1B — Props Futuros `Lucid Flex 50K` (`<= 16:45 ET`, arquitectura 2 cuentas vs 1 cuenta)

| Escenario (`Lucid Flex 50K`) | `USD/mes` (`1×`) | Sharpe | Peor día (`lo`) | `%` días `> 3 %` | `neto12` (`0,5×`) | `P12` (`0,5×`) | `P_loss12` (`0,5×`) | `neto12` (`1×`) | `neto24` (`0,5×`) | Guía consultiva |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `CTA1_TRZ_RAW_1MNQ` | `$1 829` | `+2,97` | `-$3 302` | `3,3 %` | `+$2 392` | `76,1 %` | `24,4 %` | `+$7 733` | `+$5 380` | `APTA_PROP` |
| **`CTA1_TRZ_SAFE_040U_1MNQ`** | `$1 749` | `+2,87` | **`-$1 185`** | `3,3 %` | **`+$2 333`** | **`74,9 %`** | **`25,3 %`** | **`+$7 795`** | `+$5 290` | `APTA_PROP` |
| `CTA2_ORB_1MNQ` | `$532` | `+1,40` | `-$1 665` | `2,0 %` | `+$568` | `37,3 %` | `62,7 %` | `+$1 844` | `+$1 808` | `RENTABLE_NO_DESCARTAR` |
| `CTA2_RUP_1MNQ` | `$467` | `+1,33` | `-$853` | `0,0 %` | `+$276` | `23,9 %` | `76,1 %` | `+$1 140` | `+$1 061` | `RENTABLE_NO_DESCARTAR` |
| `CTA2_ORB_RUP_1MNQ` | `$998` | `+1,55` | `-$2 167` | `3,7 %` | `+$180` | `32,8 %` | `67,2 %` | `+$1 683` | `+$690` | `RENTABLE_NO_DESCARTAR` |
| **`CTA2_B2_FUTUROS_RTH`** | `$1 233` | `+1,87` | `-$2 167` | `4,8 %` | **`+$535`** | `44,2 %` | `56,3 %` | **`+$2 805`** | `+$1 440` | `RENTABLE_NO_DESCARTAR` |
| `COMBINADA_1CTA_TRZ_ORB_RUP` | `$2 748` | `+2,60` | `-$2 756` | `15,6 %` | **`+$23`** | `51,0 %` | **`53,3 %`** | `+$3 826` | `+$333` | `APTA_PROP` |

**Conclusión estructural (`split` de 2 cuentas vs 1 combinada):**
- Correlación diaria `TRZ_SAFE` vs `ORB_RUP` = **`0,429`**; vs `B2_FUTUROS_RTH` = **`0,417`**.
- **2 cuentas separadas (`CTA1_TRZ_SAFE_040U_1MNQ` + `CTA2_B2_FUTUROS_RTH`):** `neto12` suma **`+$2 868`** (`neto24 = +$6 730`) vs **`+$23`** (`neto24 = +$333`) si se meten juntas en una sola `Lucid Flex 50K` de \$2 000 trailing EOD. **Separar en 2 cuentas multiplica ×125 el neto esperado a `0,5×`** y reduce `P_loss12` de la pata principal de `53,3 %` a `25,3 %`.

---

## 5. Tablas de referencia listas para usar — Boletas y lotajes adaptados

### 5.1. Reglas y stops operativos (`HOY = 28 402,75`, `U_20d` de 20 días)

| Regla | Activo | Horario (`NY`) | Stop obligatorio | Propiedad / cuenta sugerida |
| --- | --- | --- | --- | --- |
| **`T`** | `NQ` / `MNQ` / `NDX100` | Apertura / señal `TRZ` (ver boleta `T`) | Stop nativo de `T` (`1×`; `1,5×` si `>= 7` causas cuando va sola) | `CTA1` (futuros) o CFD `TRZ` |
| **`R (0,40 U)`** | `NQ` / `MNQ` / `NDX100` | Según señal `R` | **`STOP_RZ = 0,40 × U_20d`** fijo barra a barra `M1` | `CTA1` (futuros) o CFD `TRZ` |
| **`Z (0,40 U)`** | `NQ` / `MNQ` / `NDX100` | Según señal `Z` | **`STOP_RZ = 0,40 × U_20d`** fijo barra a barra `M1` | `CTA1` (futuros) o CFD `TRZ` |
| **`ORB_NQ`** *(propia)* | `NQ` / `MNQ` / `NDX100` | RTH apertura | **`0,40 × U_20d`** | `CTA2` (futuros) o CFD `B2` / propias |
| **`RUPTURA_PREVIA`** *(propia)* | `NQ` / `MNQ` / `NDX100` | RTH | **`0,15 × U_20d`** | `CTA2` (futuros) o CFD `B2` / propias |
| **`ORO_MADRUGADA`** *(propia)* | `MGC` / `XAUUSD` | `15:05 → 16:30 NY` / `02:00 NY` | Según boleta `B2` | `CTA2` (`1 MGC`) o CFD `HIBRIDA` / `B2` |
| **`YEN_PAGO`** *(propia)* | `USDJPY` | `19:55–21:05 → 02:00 NY` | Según boleta `B2` | CFD `HIBRIDA` / `B2` |
| **`BCE_SIGUE`** *(propia)* | `M6E` / `EURUSD` | `09:30 → 15:55 NY` | Según boleta `B2` | `CTA2` (`1 M6E`) o CFD `B2` |

### 5.2. Lotajes CFD por tamaño de cuenta (referencia `NDX100`, `0,05–0,07 L / 10K`)

| Cuenta CFD | Perfil `TRZ` conservador (`0,05 L/10K`) | Perfil `TRZ` equilibrado (`0,06 L/10K`) | Perfil `TRZ` activo (`0,07 L/10K`) | `ORB_NQ + RUP` (`0,07 L/10K`)* | Notas operativas |
| --- | ---: | ---: | ---: | ---: | --- |
| **`15K`** | `0,07–0,08` L/regla | `0,09` L/regla | `0,10–0,11` L/regla | `0,10` L/regla | Redondear al paso `0,01` L del broker |
| **`25K`** | `0,12` L/regla | `0,15` L/regla | `0,17` L/regla | `0,17` L/regla | Recomendada **`FN25K_HIBRIDA_TRZ_ORO_YEN`** (`Sh +3,13`) |
| **`50K`** | `0,25` L/regla | `0,30` L/regla | `0,35` L/regla | `0,35` L/regla | Vigilar tope `3 %` de riesgo abierto en FundedNext |
| **`100K`** | `0,50` L/regla | `0,60` L/regla | `0,70` L/regla | `0,70` L/regla | En `FundedNext 100K` usar `~0,7×` en `B2` para respetar tope `3 %` |

*\*Los lotes de `XAUUSD`, `USDJPY` y `EURUSD` se escalan proporcionalmente por `1/vol` respecto de la simulación base en [RESULTADOS.json](RESULTADOS.json).*

### 5.3. Micros en Futuros `Lucid Flex 50K` (plano obligatorio `<= 16:45 ET`)

| Cuenta | Estrategias incluidas | Contratos | Peor día (`lo` escalado) | `neto12` (`0,5×`) | `neto12` (`1×`) |
| --- | --- | --- | ---: | ---: | ---: |
| **`CTA1` — `TRZ_SAFE`** | `T + R(0,40 U) + Z(0,40 U)` | `1 MNQ` c/u | `-$1 185` | **`+$2 333`** (`P12 74,9 %`) | `+$7 795` (`P12 97,9 %`) |
| **`CTA2` — `B2_FUTUROS_RTH`** | `ORB_NQ + RUPTURA_PREVIA + ORO_MADRUGADA + BCE_SIGUE` | `1 MNQ` (`ORB`/`RUP`), `1 MGC`, `1 M6E` | `-$2 167` | **`+$535`** (`P12 44,2 %`) | `+$2 805` (`P12 79,3 %`) |
| **Total 2 cuentas separadas** | `CTA1 + CTA2` *(no mezclar en 1 cuenta)* | — | Independiente por cuenta | **`+$2 868`** (`neto24 +$6 730`) | `+$10 600` |

---

## 6. Adenda de depuración post-auditoría (`2026-12-31`)

Tras cruzar las patas usadas en `1A/1B` contra el estado real fuera de muestra (`REP + HOLDOUT`) en `FACTORES.jsonl` y [PANORAMA.md](../../PANORAMA.md):
- **`YEN_PAGO` queda REMOVIDA de las recomendaciones operativas** (`F-YEN-PAGO-HOLDOUT-CASI-NADA`, **`NO_REPETIR`**: `HOLDOUT +0,030 R`, `p = 0,30`, desde 2020 `+0,009 R`). La variante `FN25K_HIBRIDA_TRZ_ORO_YEN` pasa a operarse **sólo como `TRZ_SAFE + ORO_MADRUGADA`** (sin `USDJPY` `YEN_PAGO`).
- **`METALES_03` queda REMOVIDA de las recomendaciones operativas** (`-0,013 R` afuera y spread real Dukascopy `1,85 bp`, `p90 = 2,75 bp`). La canasta limpia **`B2` (`PROP_B2_LIMPIA`)** queda compuesta **únicamente por `ORB_NQ + RUPTURA_PREVIA + ORO_MADRUGADA + BCE_SIGUE`** (`ORO_MADRUGADA` conserva margen fino `+0,028 R` afuera).
- El estrés cuantitativo de brecha backtest→vivo (`--estres-vivo` y `--estres-propio --capital 100000`) sobre estas carteras **ya depuradas** se registra en [estres_vivo_carteras_limpias_20261231/EXPLORACION.md](../estres_vivo_carteras_limpias_20261231/EXPLORACION.md).
