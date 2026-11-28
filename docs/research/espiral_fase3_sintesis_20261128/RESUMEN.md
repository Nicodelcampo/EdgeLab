# Espiral Fase 3 — Confirmar, Descartar y Descubrir Sin Ir a Forward

Estado: VIGENTE — síntesis ejecutiva de la Fase 3 (`2026-11-28`) realizada **sin nuevas aperturas de `HOLDOUT A5`** y **sin leer `TERMINAL >= 2026-10-01`**.

![Resumen Espiral Fase 3](espiral_fase3_20261128.png)

## 1. Confirmado sin esperar forward (`N` limpio ampliado)

| Motor / Regla | Muestra limpia previa | Nueva muestra virgen | `N` limpio total | Métricas clave (`20 pb` RT) | Veredicto |
| :--- | :--- | :--- | :---: | :--- | :--- |
| **`OFI1_TakerFlow_21d_Stag5d`** | `HOLDOUT A5` `18m` (`z=1.249`) | Binance Spot `2018-05→2020-12` (`32m`, `89` pares) | **`50m`** | Pre `Sh=1.16 (t=1.89)`, `40pb Sh=1.02`, `corr_XSMOM=-0.034`, Stouffer **`z=2.262 (p=0.0119)`** | **`CONFIRMA`** |
| **`OFI_Canasta_InvVol`** (`0.5317/0.4683`) | `HOLDOUT A5` `18m` (`z=1.388`) | Binance Spot `2018-05→2020-12` (`32m`) | **`50m`** | Pre `Sh=0.93 (t=1.52)`, los 3 años `+` (`+3052/+1989/+555`), `corr_XSMOM=-0.028`, Stouffer **`z=2.049 (p=0.0203)`** | **`CONFIRMA`** |
| **`CM4_Flow_Efficiency_14d`** | *(51m `DR` perp `2021–2026-09`, `HOLDOUT 18m` aún sellado)* | Binance Spot `2018-05→2020-12` (`32m`, fórmula congelada, `1` prueba EF3) | **`32m` virgen** (+ `51m DR`) | Pre `Sh=1.49 (t=2.44, p=0.0073)`, `40pb Sh=1.24`, años `+` (`2018:+2418, 2019:+2207, 2020:+6999`), `corr_OFI1=-0.041`, `corr_XSMOM=+0.842` | **`CONFIRMA_PRE`** *(A5 `18m` sellado)* |

- **Lectura operativa:** EdgeLab suma un **segundo motor cripto independiente confirmado fuera de muestra (`50` meses limpios)** en `Cripto_OFI` (`corr(Carril2) = -0.145`, `corr(XSMOM) = -0.03`), y verifica que `CM4_Flow_Efficiency_14d` transfiere con éxito a Spot `2018–2020` (`Sh=1.49`) superando al control `XSMOM_21d` (`Sh=0.98`) con correlación casi nula contra `OFI1` (`-0.041`), aunque fuertemente emparentado en Spot con `XSMOM` (`+0.842`; en perps `DR 51m` la correlación con `XSMOM` es `+0.423` y con `OFI1` `+0.439`).

## 2. Nueva estrategia descubierta (`226` perpetuos PIT, `HOLDOUT A5 18m` sellado)

| Estrategia | `DESC (39m)` | `REP (12m)` | **`DR (51m)`** | `40 bps` | `corr BTC` | `corr XSMOM` | `corr OFI1` | Estado |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **`CM4_Flow_Efficiency_14d`** (`eff_14 * log1p(cnt_14/cnt_60)`) | `1.40 (t=2.52)` | `1.32 (t=1.32)` | **`1.38 (t=2.85, p=0.0022)`**, `+$414.3/m`, `MDD -$3,367` | `1.18 (t=2.43)` | `+0.023` | `+0.423` | `+0.439` | **`PISTA_VIVA` / `CONFIRMA_PRE`** (Spot `32m` OK; `A5 18m` sellado) |
| `CM2_Amihud_Illiq_Rev_5d` | `-1.09 (-1.96)` | `-0.76 (-0.76)` | **`-1.01 (-2.08)`** | `-1.23` | `+0.016` | `-0.280` | `-0.247` | **`NO_REPETIR`** |
| `CM3_ResidRev_5d_BTC` | `-1.19 (-2.14)` | `-0.41 (-0.41)` | **`-1.05 (-2.16)`** | `-1.29` | `+0.029` | `-0.299` | `-0.155` | **`NO_REPETIR`** |
| `CM1_Crowding_Unwind` | `0.0` | `0.0` | `0.0` | `0.0` | — | — | — | `SIN_DISPAROS_K53` (0 trades por filtro demasiado estricto) |

## 3. Descartado definitivamente sin esperar forward (`FLUJOS_INST_20Y`, `186m DESC+REP`, `HOLDOUT 63m` sellado)

| Flujo / Mecanismo TradFi 20y (`@10% vol`) | `DESC (144m)` | `REP (42m)` | **`DR (186m)`** | Placebo / Controles | Veredicto |
| :--- | :---: | :---: | :---: | :--- | :--- |
| `INST1_Pension_60_40_Rebal` (`SPY/TLT`) | `+0.056 (0.19)` | `+0.057 (0.11)` | **`+0.056 (0.22)`**, `2x=-0.074` | Placebo Mid-Month `DR=+0.193 (0.76)`, Intl `-0.286`, ES/TLT `+0.111` | **`NO_REPETIR`** |
| `INST2_OpEx_Cycle_Spread` | `-0.792 (-2.74)` | `+0.401 (0.75)` | **`-0.528 (-2.08)`**, `2x=-0.605` | Pre-OpEx Excess BH `-0.316 (-1.24)`, M1DK transfer `-0.332` | **`NO_REPETIR`** |
| `INST3_Gold_Metals_Ovn_vs_BH` (`GC`/`MGC`) | `-0.565 (-1.96)` (Excess Mini) | `+0.280 (0.52)` | **`-0.383 (-1.51)`** Mini, **`-0.541 (-2.13)`** Micro, `2x=-1.431` | Solo Mini `+0.108 (0.43)`, Ovn vs RTH `-0.449`, WTI Excess `-0.493`, `beta_C2C=0.449` (`XAUUSD` `2pb`: `+0.403`) | **`NO_REPETIR` (`DESCARTA_DERIVA_BH`)** |
| `INST4_CBOE_CrossIdx_eVRP_Neut` (`VIX/VXN/RVX`) | `-0.100 (-0.35)` | `+0.203 (0.38)` | **`-0.035 (-0.14)`**, `2x=-0.191` | Alineación `16:15 <= 17:00 NY` verificada K58-D1 | **`NO_REPETIR`** |

## 4. Mapa actualizado del núcleo limpio de EdgeLab (al 2026-11-28)

1. **Motores confirmados fuera de muestra (sin esperar forward):**
   - `Carril 2 Sellado (16 pares CME)` — confirmado en `63m HOLDOUT A5` (`Sh=1.06`, `corr SPY=-0.02`, K27 operativo en prop y swing).
   - `Cripto_OFI (OFI1 / OFI_Canasta)` — confirmado ahora en **`50m` limpios** (`32m` Spot `2018–2020` + `18m` `HOLDOUT A5`, Stouffer `z=2.26 / 2.05`, `p=0.0119 / 0.0203`), casi ortogonal a `XSMOM` (`corr=-0.03`) y `Carril 2` (`corr=-0.145`).
2. **En expansión / listo para evaluación limpia futura (sin tocar hoy):**
   - `CM4_Flow_Efficiency_14d` — `DR 51m Sh=1.38 (t=2.85)` + pre-muestra virgen Spot `32m` `Sh=1.49 (t=2.44)`, con **`HOLDOUT A5 18m` intacto y sellado**.
   - `Pool 20y TradFi 3F (MVC1 + MRV_PreFOMC + FXF3)` + `Macro_RP4` + `Cripto_XSMOM` — `HOLDOUT A5` (`63m` / `18m`) preservado intacto mientras madura el criterio de apertura conjunta.
3. **Cerrados limpiamente (no volver a gastar ciclos):**
   - `Pension 60/40`, `OpEx Cycle`, `Oro Overnight vs Buy&Hold (FXF2)` en CME `GC`/`MGC`, `eVRP cross-index CBOE`, `Amihud Illiq Rev 5d` (`CM2`), `ResidRev beta-BTC 5d` (`CM3`).

## Evidencia trazable
- [docs/research/cripto_ofi_pre_2017_2020_20261128/RESULTADO.md](../cripto_ofi_pre_2017_2020_20261128/RESULTADO.md)
- [docs/research/cripto_microestructura_20261128/RESULTADO.md](../cripto_microestructura_20261128/RESULTADO.md)
- [docs/research/cripto_cm4_pre_2017_2020_20261128/RESULTADO.md](../cripto_cm4_pre_2017_2020_20261128/RESULTADO.md)
- [docs/research/flujos_inst_20y_20261128/RESULTADO.md](../flujos_inst_20y_20261128/RESULTADO.md)

Aporte al referente: confirma `Cripto_OFI` en `50` meses limpios, descubre y pre-confirma `CM4_Flow_Efficiency_14d` en Spot `2018–2020` sin abrir `HOLDOUT A5`, y descarta 6 pistas sin esperar forward.
