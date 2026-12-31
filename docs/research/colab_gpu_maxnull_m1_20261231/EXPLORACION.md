# Exploración `DESC` — Escaneo GPU `max_null` (`100 000` permutaciones) en 15 futuros CME `M1`

Estado: `EXPLORACION` (`DESC` A5, `2006-01-01 .. 2026-09-30`, `< 2026-09-30T22:00:00Z`, sin `K76`; **cero `REP`, cero `HOLDOUT`**).
Pre-registro: [IDEAS.md](IDEAS.md).
Script reproducible: [colab_gpu_maxnull_m1_desc.py](colab_gpu_maxnull_m1_desc.py) · Artefacto crudo: [RESULTADOS.json](RESULTADOS.json).

## 1. Resumen ejecutivo: **`0 / 840` sobrevivientes (`NO_REPETIR`)**
Se ejecutó en Colab GPU **`Tesla T4` (`14,6 GB VRAM`)** el escaneo completo de **`840` celdas** (`3 054` sesiones `DESC`, `15` futuros CME `M1` `2006–2026-09`) con fricción canónica `1×` y `2×`, evaluado contra un **`max_null` exacto por cambio de signo de `100 000` permutaciones** preservando la matriz de correlación completa entre las `840` celdas.

- **Validación técnica GPU (`cloud_kit` / paridad CPU-GPU):**
  - Paridad CPU vs GPU: **`PASS`** (`max_abs_diff = 1,43e-6`, `0,13 s` CPU vs `0,23 s` GPU en test reducido).
  - **`100 000` permutaciones `max_null` en `Tesla T4`:** **`4,28 s`** (`mean = 3,161`, **`q95 = 3,814`**, **`q99 = 4,193`**).
  - Cualquier grilla futura de `~840` celdas sobre `M1` CME de `20` años necesita **`z >= 3,81`** para superar ruido de búsqueda múltiple (`FWER = 5 %`).
- **Resultado económico:** **`0` celdas** superaron `q95 = 3,814` en dirección positiva (y ninguna superó `BH-FDR q <= 0,10` con `net1_r > 0` salvo un único candidato marginal `n = 103`, `z = +2,07`, `p_max_gpu = 0,99999`).

## 2. Top celdas positivas (`rows_pos_top30`, todas muy por debajo de `q95 = 3,814`)

| Familia | Activo / par | Config | `n` | Bruto (`R`) | Neto `1×` (`R`) | Neto `2×` (`R`) | `z` | `p_max_gpu` | `q_BH` | `ex5` | `ea / la` | `ev / od` |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |
| `M2_MOC_IMB` | `SI` | `1500_1530 thr=0.25 OVN_0930 CONT` | `103` | `+0,515` | `+0,370` | `+0,225` | `+2,07` | `0,99999` | `0,073` | `+0,186` | `+0,402 / +0,338` | `+0,299 / +0,431` |
| `M2_MOC_IMB` | `YM` | `1500_1530 thr=0.40 1555 CONT` | `93` | `+0,193` | `+0,132` | `+0,070` | `+1,77` | `1,00000` | `0,130` | `+0,031` | `+0,033 / +0,252` | `+0,189 / +0,052` |
| `M2_MOC_IMB` | `ES` | `1500_1530 thr=0.40 1555 CONT` | `95` | `+0,216` | `+0,129` | `+0,043` | `+1,74` | `1,00000` | `0,137` | `+0,031` | `+0,023 / +0,238` | `+0,225 / +0,023` |
| `M1_COMP_BO` | `RTY` | `0930 p=60 q=0.15 stop=0.50` | `177` | `+0,159` | `+0,130` | `+0,101` | `+1,73` | `1,00000` | `0,139` | `+0,055` | `— / +0,130` | `+0,042 / +0,214` |
| `M1_COMP_BO` | `RTY` | `0930 p=60 q=0.15 stop=1.00` | `177` | `+0,082` | `+0,068` | `+0,053` | `+1,64` | `1,00000` | `0,161` | `+0,030` | `— / +0,068` | `+0,013 / +0,120` |
| `M2_MOC_IMB` | `YM` | `1500_1530 thr=0.25 1555 CONT` | `241` | `+0,123` | `+0,065` | `+0,006` | `+1,60` | `1,00000` | `0,170` | `+0,023` | `+0,003 / +0,136` | `+0,127 / -0,012` |
| `M2_MOC_IMB` | `EMD` | `1500_1530 thr=0.25 1555 CONT` | `172` | `+0,137` | `+0,065` | `-0,008` | `+1,54` | `1,00000` | `0,189` | `+0,020` | `-0,015 / +0,166` | `+0,157 / -0,041` |
| `M1_COMP_BO` | `EMD` | `0930 p=30 q=0.15 stop=1.00` | `392` | `+0,080` | `+0,045` | `+0,011` | `+1,51` | `1,00000` | `0,197` | `+0,022` | `+0,036 / +0,056` | `+0,097 / +0,002` |

*(Nota: las filas con `z` más extremo en `top_40` son todas negativas — `z = -7,4` a `-13,5` — por fricción pura en `M3_PAIR_RS` (`ZB_ZN`, `YM_ES`, `NQ_ES`, `GC_SI`, `6E_6B`: bruto `≈ 0,00 R`) y `M1_COMP_BO` en `ZN/ZB/SI` a las `13:00`.)*

## 3. Cierre y lecciones
- **`M1_COMP_BO` (`08:30–13:00`):** `0` sobrevivientes; los únicos signos positivos débiles (`RTY`/`EMD 09:30`, `z ≈ +1,5..+1,7`) quedan muy lejos de `max_null q95 = 3,814`.
- **`M2_MOC_IMB` (`14:30–15:30`):** eco positivo débil en índices (`YM/ES/EMD 15:00–15:30 → 15:55`, `z ≈ +1,5..+1,8`) y `SI OVN` (`z = +2,07`, `n = 103`, `p_max_gpu = 0,99999`), todos consistentes con ruido bajo búsqueda múltiple.
- **`M3_PAIR_RS`:** completamente muerto en bruto (`≈ 0,00 R`, neto `-0,04..-0,14 R` pura fricción).
- **Veredicto:** **`NO_REPETIR`**. No gastar `REP` ni `HOLDOUT`. La infraestructura GPU `max_null` (`100k` permutaciones en `4,28 s` en `T4`) queda probada y lista para reutilizar en futuras grillas.
