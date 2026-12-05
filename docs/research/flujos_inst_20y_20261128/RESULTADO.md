# FLUJOS-INST-20Y: Pensiones 60/40, OpEx, Oro Overnight vs BH y eVRP CBOE (`2006–2026-09`, resultado)

Estado: RESULTADO — campaña EF2 pre-registrada en [PREREGISTRO.md](PREREGISTRO.md) (`5` pruebas en `TRIAL_REGISTRY_GLOBAL.jsonl`). **`HOLDOUT A5` (`63m`) y `>= 2026-10-01` SELLADOS (`NaN`).**

| Serie (`DESC 144m + REP 42m = 186m`, `@10% vol`) | `DESC Sh (t)` | `REP Sh (t)` | **`DR Sh (t)`** | `2x Stress` | `beta SPY` | `corr C2` | `corr FXF3` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `INST1_Pension_60_40_Rebal` | `0.056 (0.19)` | `0.057 (0.11)` | **`0.056 (0.22)`** | `-0.074` | `0.009` | `-0.005` | `-0.12` |
| `INST1b_Placebo_MidMonth` | `0.253 (0.88)` | `-0.037 (-0.07)` | **`0.193 (0.76)`** | — | `0.054` | `0.005` | `-0.048` |
| `INST1c_Transfer_Intl_IEF` | `-0.164 (-0.57)` | `-0.683 (-1.28)` | **`-0.286 (-1.13)`** | — | `0.01` | `0.035` | `-0.059` |
| `INST1d_Transfer_ES_TLT` | `0.109 (0.38)` | `0.115 (0.22)` | **`0.111 (0.44)`** | — | `0.011` | `-0.017` | `-0.094` |
| `INST2_OpEx_Cycle_Spread` | `-0.792 (-2.74)` | `0.401 (0.75)` | **`-0.528 (-2.08)`** | `-0.605` | `0.008` | `0.129` | `0.192` |
| `INST2b_PreOpEx_Excess_BH` | `-0.406 (-1.41)` | `-0.043 (-0.08)` | **`-0.316 (-1.24)`** | — | `-0.015` | `0.122` | `0.121` |
| `INST2c_Transfer_OpEx_M1DK` | `-0.518 (-1.79)` | `0.514 (0.96)` | **`-0.332 (-1.31)`** | — | `-0.009` | `0.221` | `0.12` |
| `INST3_GC_Ovn_Solo_Mini` | `-0.056 (-0.19)` | `0.813 (1.52)` | **`0.108 (0.43)`** | — | `0.018` | `0.02` | `0.1` |
| `INST3b_GC_Ovn_Excess_BH_Mini` | `-0.565 (-1.96)` | `0.28 (0.52)` | **`-0.383 (-1.51)`** | `-1.431` | `0.01` | `-0.036` | `0.025` |
| `INST3c_GC_Ovn_Excess_BH_Micro` | `-0.72 (-2.5)` | `0.109 (0.2)` | **`-0.541 (-2.13)`** | — | `0.01` | `-0.036` | `0.028` |
| `INST3d_GC_Ovn_vs_RTH_Mini` | `-0.635 (-2.2)` | `0.193 (0.36)` | **`-0.449 (-1.77)`** | — | `0.019` | `-0.044` | `0.011` |
| `INST3e_XAUUSD_Ovn_Excess_BH` | `0.082 (0.28)` | `2.085 (3.9)` | **`0.403 (1.58)`** | — | `0.002` | `-0.024` | `-0.109` |
| `INST3f_WTI_Ovn_Excess_BH` | `-0.554 (-1.92)` | `-0.244 (-0.46)` | **`-0.493 (-1.94)`** | — | `0.044` | `0.145` | `0.155` |
| `INST4_CBOE_CrossIdx_eVRP_Neut` | `-0.1 (-0.35)` | `0.203 (0.38)` | **`-0.035 (-0.14)`** | `-0.191` | `-0.076` | `0.006` | `0.024` |
| **`INST_Canasta_InvVol`** (ninguna) | `0.0 (0.0)` | `0.0 (0.0)` | **`0.0 (0.0)`** | — | — | — | — |

- **Veredicto Oro Overnight vs Buy&Hold (`beta=0.449`):** **`DESCARTA_DERIVA_BH`**.
- **Verificación K58:** `WTI Dukascopy vs USO` corr=`0.892`; CBOE `16:15 <= 17:00 NY` (`exigir_cierre_causal_diario` OK).

Diagnóstico de grilla: cero grilla paramétrica (`4` mecanismos institucionales fijos con transferencias y placebos + `1` canasta causal `DESC`).
Episodios: evaluado estrictamente sobre meses `DESC` (`144m`) y `REP` (`42m`); `HOLDOUT A5` (`63m`) en `NaN`.

Aporte al referente: mide 4 flujos institucionales de 20 años y audita definitivamente `Oro Overnight` frente a `Buy&Hold` y transferencia K58 con `63m` de holdout intactos.
