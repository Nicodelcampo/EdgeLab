# Censo Unificado Swing + Intradía en Simuladores Prop (2026-12-06)

Estado: DIAGNÓSTICO OPERATIVO (`DESC+REP <= 2026-09-30`, `36.1s`). **CERO pruebas nuevas y `HOLDOUT A5` / `>= 2026-10-01` sellados.**

## 1. Frentes individuales en `2014-07 → 2026-09` (`2221` días / `109` meses `DESC+REP`, `N_eff = 3.61` / `3.66`)

| Frente | Sh histórico DR | `% meses +` | Peor racha no `+` | `MDD@10% vol` |
| :--- | :---: | :---: | :---: | :---: |
| `Carril2_Sell16` | `0.57` | `63.3%` | `3m` | `-14.44%` |
| `Global_VolComp_M1DK` | `0.294` | `48.6%` | `8m` | `-31.49%` |
| `MVC1_CTA_NonEq` | `0.135` | `45.9%` | `5m` | `-26.0%` |
| `RP5_NonEq_Trend` | `-0.067` | `44.0%` | `5m` | `-33.11%` |
| `RP_Canasta_InvVol` | `0.404` | `57.8%` | `4m` | `-19.87%` |
| `MRV3_PreFOMC` | `0.51` | `35.8%` | `8m` | `-21.54%` |

### Correlación diaria (`2014–2026 DESC+REP`)

| | C2 | GVC | MVC1 | RP5 | PreFOMC |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **C2** | `1.00` | `0.09` | `-0.03` | `-0.06` | `0.06` |
| **GVC** | `0.09` | `1.00` | `-0.01` | `-0.02` | `0.01` |
| **MVC1** | `-0.03` | `-0.01` | `1.00` | `0.95` | `-0.01` |
| **RP5** | `-0.06` | `-0.02` | `0.95` | `1.00` | `-0.02` |
| **PreFOMC** | `0.06` | `0.01` | `-0.01` | `-0.02` | `1.00` |

## 2. Correlación diaria incluyendo Intradía `CME_Div10` (`2020-01 → 2026-09` `1220` días `DESC+REP`, `N_eff = 4.6`)

| | C2 | GVC | MVC1 | RP5 | PreFOMC | Div10 | `Sh 20-26` | `% meses +` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **C2** | `1.00` | `0.10` | `-0.04` | `-0.08` | `0.09` | `0.10` | `0.459` | `61.7%` |
| **GVC** | `0.10` | `1.00` | `-0.01` | `-0.02` | `0.01` | `-0.06` | `0.806` | `53.3%` |
| **MVC1** | `-0.04` | `-0.01` | `1.00` | `0.95` | `-0.01` | `-0.06` | `-0.088` | `41.7%` |
| **RP5** | `-0.08` | `-0.02` | `0.95` | `1.00` | `-0.01` | `-0.07` | `-0.267` | `43.3%` |
| **PreFOMC** | `0.09` | `0.01` | `-0.01` | `-0.01` | `1.00` | `0.03` | `0.551` | `40.0%` |
| **Div10** | `0.10` | `-0.06` | `-0.06` | `-0.07` | `0.03` | `1.00` | `1.518` | `66.7%` |

## 3. Carteras Combinadas en FTMO Swing 100K y Lucid (con Creencias Calibradas en Vivo `Base_10x`)

Creencias Base usadas (`recentrar_serie` manteniendo colas/vol reales): `Carril2_Sell16=0.5`, `Global_VolComp_M1DK=0.45`, `MVC1_CTA_NonEq=0.3`, `RP5_NonEq_Trend=0.35`, `MRV3_PreFOMC=0.25`, `CME_Div10=0.4`.

| Cartera (`Base_10x`) | `Sh vivo` | `% meses +` | Racha no `+` | `FTMO 100K` mejor `EV/m` (`sd`) | `P(cobro)` / `Q_DLL` | `Lucid 50K sd_400 EV/m` (`p_ganar`) | `Lucid 150K sd_600 EV/m` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`A_Solo_Carril2`** | **`0.5`** | **`63.3%`** | `3m` | **`$235/m`** (`sd_1250`) | `0.165` / `0.805` | `$61/m` (`0.151`) | `$65/m` |
| **`B_Swing_4F_Limpio`** | **`0.662`** | **`54.1%`** | `5m` | **`$354/m`** (`sd_1500`) | `0.131` / `0.863` | `$143/m` (`0.228`) | `$91/m` |
| **`C_Swing_5F_Eventos`** | **`0.703`** | **`55.0%`** | `5m` | **`$387/m`** (`sd_1250`) | `0.217` / `0.677` | `$128/m` (`0.239`) | `$90/m` |
| **`D_Hibrida_70_30`** | **`0.788`** | **`56.7%`** | `4m` | **`$582/m`** (`sd_1500`) | `0.203` / `0.713` | `$150/m` (`0.237`) | `$112/m` |

### Detalle FTMO Swing 100K por tamaño diario (`sd_USD`) en `Base_10x` vs `Pesimista_07x` vs `Nulo_00x`

| Cartera | `sd` diario | `Base EV/m` (`P(cobro)` / `Q_DLL`) | `Pesimista 0.7x EV/m` (`P(cobro)`) | `Nulo 0.0x EV/m` |
| :--- | :---: | :---: | :---: | :---: |
| `A_Solo_Carril2` | `sd_750` | `$169/m` (`0.316` / `0.529`) | `$126/m` (`0.269`) | `$18/m` |
| `A_Solo_Carril2` | `sd_1000` | `$164/m` (`0.174` / `0.824`) | `$113/m` (`0.145`) | `$17/m` |
| `A_Solo_Carril2` | `sd_1250` | `$235/m` (`0.165` / `0.805`) | `$174/m` (`0.146`) | `$39/m` |
| `A_Solo_Carril2` | `sd_1500` | `$196/m` (`0.128` / `0.847`) | `$118/m` (`0.108`) | `$-26/m` |
| `B_Swing_4F_Limpio` | `sd_750` | `$258/m` (`0.409` / `0.370`) | `$195/m` (`0.336`) | `$77/m` |
| `B_Swing_4F_Limpio` | `sd_1000` | `$334/m` (`0.275` / `0.569`) | `$256/m` (`0.232`) | `$103/m` |
| `B_Swing_4F_Limpio` | `sd_1250` | `$324/m` (`0.165` / `0.809`) | `$240/m` (`0.144`) | `$66/m` |
| `B_Swing_4F_Limpio` | `sd_1500` | `$354/m` (`0.131` / `0.863`) | `$242/m` (`0.112`) | `$-4/m` |
| `C_Swing_5F_Eventos` | `sd_750` | `$248/m` (`0.421` / `0.375`) | `$181/m` (`0.337`) | `$59/m` |
| `C_Swing_5F_Eventos` | `sd_1000` | `$306/m` (`0.264` / `0.619`) | `$220/m` (`0.209`) | `$64/m` |
| `C_Swing_5F_Eventos` | `sd_1250` | `$387/m` (`0.217` / `0.677`) | `$271/m` (`0.170`) | `$72/m` |
| `C_Swing_5F_Eventos` | `sd_1500` | `$382/m` (`0.152` / `0.819`) | `$270/m` (`0.128`) | `$55/m` |
| `D_Hibrida_70_30` | `sd_750` | `$310/m` (`0.527` / `0.246`) | `$230/m` (`0.428`) | `$81/m` |
| `D_Hibrida_70_30` | `sd_1000` | `$487/m` (`0.418` / `0.434`) | `$371/m` (`0.343`) | `$113/m` |
| `D_Hibrida_70_30` | `sd_1250` | `$492/m` (`0.253` / `0.644`) | `$367/m` (`0.212`) | `$125/m` |
| `D_Hibrida_70_30` | `sd_1500` | `$582/m` (`0.203` / `0.713`) | `$449/m` (`0.172`) | `$138/m` |

**Aporte al referente:** cuantifica el efecto real de combinar los bloques Swing + Macro + Intradía existentes de EdgeLab bajo creencias conservadoras en vivo, mostrando la ganancia en Sharpe, `%` de meses positivos, acortamiento de rachas y `EV/mes` en FTMO Swing y Lucid.
