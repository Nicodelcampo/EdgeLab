# Resultado lectura única de `REP` — Cartera global congelada `SCHERMAN_S3 + S1`

Estado: `NO_CONCLUYENTE / EN_SEGUIMIENTO` (**`C3`**: `Sharpe +0,125`, no confirma; **`C4`**: `Sharpe -0,099`, `DESCARTA` por regla pre-registrada).
Autorización: Nico (`2026-12-31`), **una única lectura de `REP`** (`commit 4ecb1e7cc`, [PREREGISTRO_REP.md](PREREGISTRO_REP.md)). **CERO `HOLDOUT` tocado**, **cero parámetros cambiados**.
Colab CPU estándar: `86,3 s`, `0` sesiones activas, `199,90 CU`.

---

## 1. Veredicto contra la regla pre-registrada

| Endpoint | `n_days` (`REP`) | Ret `1× / 2×` | **Sharpe** | `t_daily` (`p_1s`) | MaxDD | Años `+` | Retención Sh | **Veredicto** |
|---|---:|---|---:|---:|---:|---:|---:|---|
| **`GLOBAL_50S3_50S1_C3`** *(primario)* | `450` | `+0,52 % / +0,32 %` | **`+0,125`** | `+0,17` (`0,4337`) | `-6,25 %` | `8/11` | `9,1 %` | **`NO_CONCLUYENTE / EN_SEGUIMIENTO`** |
| **`GLOBAL_50S3_50S1_C4`** *(primario)* | `450` | `-0,41 % / -0,69 %` | **`-0,099`** | `-0,13` (`0,5527`) | `-5,47 %` | `7/11` | `-7,7 %` | **`DESCARTA` (`Sharpe <= 0`, `2× <= 0`)** |
| `EQ5_REF_RONDA_D` *(sec.)* | `450` | **`+2,25 % / +2,09 %`** | **`+0,434`** | `+0,58` (`0,2809`) | `-6,55 %` | `8/11` | `39,5 %` | Positivo (`5/5` piernas `+`), sin `t>=1,65` |
| `S3_GLOBAL_ALL10` | `450` | `-0,68 % / -0,91 %` | `-0,130` | `-0,17` (`0,5688`) | `-9,35 %` | `8/11` | `-15,6 %` | Negativo (arrastrado por no-US) |
| `S3_NON_US_ALL6` | `450` | `-1,83 % / -2,11 %` | `-0,377` | `-0,50` (`0,6928`) | `-9,87 %` | `8/11` | `-46,1 %` | Negativo (`AUS/ESP/FRA/EUS`) |
| `S1_CORE3_YM_NQ_XAU` | `450` | `+1,72 % / +1,55 %` | `+0,272` | `+0,36` (`0,3579`) | `-10,92 %` | `8/11` | `21,2 %` | Positivo, baja retención |
| `S1_CORE4_INCL_XAG` | `450` | `-0,15 % / -0,47 %` | `-0,022` | `-0,03` (`0,5120`) | `-9,54 %` | `6/11` | `-2,0 %` | `XAG` resta |
| `BENCH_IBS_ES` *(ref.)* | `450` | **`+6,90 % / +6,14 %`** | **`+0,635`** | `+0,85` (`0,1982`) | `-10,47 %` | `7/11` | — | Ganó en los meses `REP` |
| `BENCH_PANICO_ES` *(ref.)* | `450` | `+3,47 % / +3,35 %` | `+0,564` | `+0,75` (`0,2253`) | `-5,86 %` | `3/11` | — | — |
| `FUT06_EQ4_FIXED` (`06–26`) | `886` | `+1,23 % / +1,13 %` | `+0,239` | `+0,45` (`0,3272`) | `-7,59 %` | `12/21` | `26,4 %` | Positivo, baja potencia |
| `FUT06_EQ4_VT20` (`06–26`) | `886` | `+0,52 % / +0,52 %` | `+0,159` | `+0,30` (`0,3828`) | `-4,16 %` | `12/21` | `17,1 %` | Recorta DD, baja Sharpe |
| `FUT06_IBS_ES` (`06–26`) | `886` | `+7,42 % / +6,70 %` | `+0,709` | `+1,33` (`0,0919`) | `-10,18 %` | `15/21` | — | — |

## 2. Desglose por las `14` piernas individuales en `REP` (`9/14 = 64,3 %` positivas netas)

*(Advertencia metodológica: `entry_REP` y el corte diario son los únicos **no sesgados**; `both_REP` excluye perdedoras largas que cruzan de mes y produce sesgo de truncamiento — se incluye sólo como sensibilidad.)*

| Pierna | `n` (`entry_REP`) | `WR` | `PF` | **`net_bps`** | `net2x_bps` | `t_net` | `both_REP` *(sesgada)* |
|---|---:|---:|---:|---:|---:|---:|---|
| **`S3_ES`** | `21` | `76,2 %` | `1,40` | **`+24,6`** | `+22,6` | `+0,57` | `n=18, +90,8` |
| **`S3_NQ`** | `25` | `52,0 %` | `1,55` | **`+30,9`** | `+28,9` | `+0,91` | `n=22, +67,8` |
| **`S3_EMD`** | `22` | `77,3 %` | **`2,55`** | **`+61,0`** | `+58,5` | `+1,77` | `n=19, +108,2` |
| **`S3_YM`** | `20` | `70,0 %` | `1,65` | **`+27,8`** | `+25,8` | `+0,79` | `n=18, +56,6` |
| **`S3_JPN`** | `19` | `73,7 %` | **`3,45`** | **`+86,6`** | `+82,6` | `+1,82` | `n=16, +131,3` |
| `S3_CHE` | `12` | `91,7 %` | `2,97` | `+49,7` | `+45,7` | `+1,32` | `n=10, +88,2` |
| `S3_AUS` | `11` | `36,4 %` | `0,43` | `-54,7` | `-58,7` | `-0,85` | `n=9, +2,3` |
| `S3_ESP` | `9` | `66,7 %` | `0,33` | `-68,3` | `-72,3` | `-0,89` | `n=7, -7,5` |
| `S3_EUS` | `12` | `66,7 %` | `0,89` | `-6,9` | `-10,9` | `-0,12` | `n=9, +71,4` |
| `S3_FRA` | `12` | `66,7 %` | `0,65` | `-37,2` | `-41,2` | `-0,54` | `n=8, +88,9` |
| **`S1_YM_VXD`** | `8` | `75,0 %` | **`4,37`** | **`+159,5`** | `+157,5` | `+1,55` | `n=7, +204,1` |
| **`S1_NQ_VXN`** | `11` | `54,5 %` | `1,64` | **`+43,0`** | `+41,0` | `+0,66` | `n=9, +64,0` |
| **`S1_XAU_GVZ`** | `13` | **`84,6 %`** | **`2,34`** | **`+68,2`** | `+64,2` | `+1,20` | `n=9, +12,3` |
| `S1_XAG_GVZ` | `18` | `66,7 %` | `0,95` | `-8,7` | `-14,7` | `-0,09` | `n=15, +0,9` |

## 3. Correlaciones diarias en `REP`
- **`S1_METALS` (`XAU+GVZ, XAG+GVZ`) sigue 100 % ortogonal:** `-0,083` vs `S3_US`, `-0,019` vs `S3_NON_US`, `+0,065` vs `S1_EQ`, `-0,027` vs `IBS_ES`, `-0,110` vs `PANICO_ES`.
- **`S1_EQ` vs `S3_US`: `+0,037`.**
- **Alerta importante:** en `REP`, la correlación de `S3_US` con `S3_NON_US` subió a **`+0,663`** y con `IBS_ES` a **`+0,573`** (mucho mayor que en `DESC`, donde era `0,27–0,28`).

## 4. Qué aprendimos (y qué **NO** hacer)
1. **No gastar `HOLDOUT` en la cartera global `C3/C4`:** `C4` dio negativo en `REP` y `C3` retuvo sólo `9,1 %` del Sharpe de `DESC`.
2. **El desgaste en `REP` vino de dos lugares muy claros:**
   - **Cola izquierda en caídas que cruzan frontera mensual** (notar la brecha `entry_REP` vs corte diario en `S3_ES/NQ/EMD/YM` y en `AUS/ESP/FRA/EUS`: en `REP`, **`4/5` perdedoras fueron Europa/Aus y `XAG`**).
   - **Correlación de estrés en `S3`:** cuando los mercados caen juntos, `S3` en índices europeos no diversifica a `S3_US` (`0,663`) ni a `IBS_ES` (`0,573`).
3. **Lo único que sí mantuvo signo limpio `5/5` (sin sobre-interpretar porque `EQ5_REF` ya no es virgen en `REP`):** **`EQ5_REF` (`S3_ES + S3_NQ + S1_YM_VXD + S1_NQ_VXN + S1_XAU_GVZ`, más `S3_EMD`, `S3_YM`, `S3_JPN`)**. **No** volver a elegirlas sobre `REP`; si se siguen, es únicamente en **forward en papel** (con e-proceso) manteniendo **`HOLDOUT` sellado** e intacto.
