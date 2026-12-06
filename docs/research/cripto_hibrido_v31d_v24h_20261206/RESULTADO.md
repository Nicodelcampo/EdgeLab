# CRIPTO_HIBRIDO_V31D_V24H: Híbrido `50% V3_1D + 50% V2_4H` Re-Neutralizado + Calibración `Re-Peg 15m` (resultado, 2026-12-06)

Estado: RESULTADO — EF3 pre-registrada en [PREREGISTRO.md](PREREGISTRO.md) (`1` prueba, veredicto **`CONFIRMA`**, corrida `82.6s`). **`HOLDOUT A5` (`18m`) y `>= 2026-10-01` SELLADOS.**

- **Control de ingeniería (`bruto 1,00x` y neutralidad estricta):** `max |net_w|`: `1D=0.0`, `4H=0.0` (`< 1e-5`); bruto medio `1D V3=1.0`, `1D V2=1.0`, `4H=0.91`.

## 1. Calibración Empírica `Re-Peg 15m` (`DESC+REP 2024–2025`, `cap=25 bps`, `60m`)

| Frecuencia | Ventanas | `Fill Rate Maker` | `Cortes Early` | `Drift Maker` | `Adv 1h` | `Chase Fall` | `Binance BNB RT` | `Lighter RT` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`1D (00:00 UTC)`** | `7965` | `91.7%` | `8.3%` | `-4.24` bps | `0.42` bps | `58.45` bps | **`13.34` bps** | **`10.05` bps** |
| **`4H (6 aperturas/día)`** | `47790` | `92.0%` | `7.9%` | `-4.26` bps | `0.44` bps | `56.94` bps | **`12.71` bps** | **`9.43` bps** |

## 2. Perps PIT `DESC+REP` (`51m`, `$10k`): `HIBRIDO_50_50` vs `V2_COMBO_UNIT` y Costo Real

| Escenario (`$10k`) | Modelo | Sh `DESC` | Sh `REP` | Sh `DR` (`t` / Sh diario) | `Calmar` | `MDD USD` (`Intra`) | Costo `1D / 4H bps` | `corr BTC` |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `binance_taker` | **`HIBRIDO_50_50`** | `1.64` | `2.07` | **`1.71` (`3.53` / `1.58`)** | `1.74` | `-2597.0` (`-4337.0`) | `13.56 / 13.47` | `-0.0494` |
| `binance_taker` | **`V2_COMBO_UNIT`** | `1.62` | `1.71` | **`1.64` (`3.37` / `1.608`)** | `1.77` | `-2734.0` (`-4796.4`) | `13.57 / 13.47` | `-0.0092` |
| `binance_bnb_repeg15m` | **`HIBRIDO_50_50`** | `1.59` | `1.97` | **`1.66` (`3.42` / `1.531`)** | `1.65` | `-2649.0` (`-4353.7`) | `15.06 / 16.15` | `-0.0492` |
| `lighter_repeg15m` | **`HIBRIDO_50_50`** | `1.66` | `2.07` | **`1.74` (`3.58` / `1.601`)** | `1.77` | `-2586.0` (`-4316.1`) | `11.73 / 12.75` | `-0.0492` |
| `stress_40bps` | **`HIBRIDO_50_50`** | `1.16` | `1.41` | **`1.2` (`2.48` / `1.117`)** | `1.06` | `-3012.0` (`-4587.3`) | `35.99 / 35.82` | `-0.0493` |
| `F = 0 (sin funding)` | **`HIBRIDO_50_50`** | `1.53` | `1.47` | **`1.52` (`3.14` / `1.396`)** | `1.51` | `-2651.0` (`-4403.2`) | `13.56 / 13.47` | `-0.0476` |
| `sin clip |r|>2.5` | **`HIBRIDO_50_50`** | `1.64` | `2.07` | **`1.71` (`3.53` / `1.58`)** | `1.74` | `-2597.0` (`-4337.0`) | `13.56 / 13.47` | `-0.0494` |

- **Patas individuales `taker` (`DR`):** `V3_1D_UNIT` = **`1.62`** (`t=3.35`, `Turn=2.73x/m`) vs `V2_1D_UNIT` = `1.5`; `V2_4H_CLEAN` = **`1.23`** (`Turn=6.96x/m`).
- **Capacidad `HIBRIDO_50_50` (`taker` → `bnb_repeg15m`):** `$10k={'usd_mes': 365.6, 't_mes': 3.53, 'p_una_cola': 0.0002, 'sharpe': 1.71, 'pct_meses_pos': 0.73, 'caida_max': -2597.0, 'meses': 51, 'sharpe_diario': 1.58, 'calmar': 1.74}→{'usd_mes': 354.5, 't_mes': 3.42, 'p_una_cola': 0.0003, 'sharpe': 1.66, 'pct_meses_pos': 0.71, 'caida_max': -2649.0, 'meses': 51, 'sharpe_diario': 1.531, 'calmar': 1.65}`, `$100k={'usd_mes': 3642.3, 't_mes': 3.52, 'p_una_cola': 0.0002, 'sharpe': 1.71, 'pct_meses_pos': 0.73, 'caida_max': -26012.0, 'meses': 51, 'sharpe_diario': 1.574, 'calmar': 1.73}→{'usd_mes': 3536.9, 't_mes': 3.41, 'p_una_cola': 0.0003, 'sharpe': 1.65, 'pct_meses_pos': 0.71, 'caida_max': -26518.0, 'meses': 51, 'sharpe_diario': 1.528, 'calmar': 1.65}`, `$500k={'usd_mes': 18088.8, 't_mes': 3.5, 'p_una_cola': 0.0002, 'sharpe': 1.7, 'pct_meses_pos': 0.73, 'caida_max': -130475.0, 'meses': 51, 'sharpe_diario': 1.563, 'calmar': 1.71}→{'usd_mes': 17613.2, 't_mes': 3.4, 'p_una_cola': 0.0003, 'sharpe': 1.65, 'pct_meses_pos': 0.71, 'caida_max': -132822.0, 'meses': 51, 'sharpe_diario': 1.522, 'calmar': 1.64}`, `$2M={'usd_mes': 71489.6, 't_mes': 3.45, 'p_una_cola': 0.0003, 'sharpe': 1.67, 'pct_meses_pos': 0.73, 'caida_max': -524887.0, 'meses': 51, 'sharpe_diario': 1.544, 'calmar': 1.68}→{'usd_mes': 69960.5, 't_mes': 3.37, 'p_una_cola': 0.0004, 'sharpe': 1.64, 'pct_meses_pos': 0.69, 'caida_max': -532950.0, 'meses': 51, 'sharpe_diario': 1.511, 'calmar': 1.62}`.

## 3. Muestra Externa Virgen Binance Spot `2018-05 → 2020-12` (`32m`) y Cartera Multi-Frente

- **`HIBRIDO_50_50` Spot `32m (20 bps)`:** Sharpe **`2.51` (`t = 4.1`, Sh diario `2.058`, ex-top5 `1.732`)** | `40 bps`: **`1.98`** | `L_only exceso`: `2.26` | `Post-Margen 17m`: `2.67` | Por año USD: `{'2018': 2339.8, '2019': 3549.1, '2020': 8460.5}` (vs `V2_COMBO_UNIT = 2.3`).
- **Cartera Multi-Frente `51m` (`10%` vol DESC):** `C2 + Hib_RePeg` `Sh=1.55` (`MDD=-7.16%`, `Calmar=1.45`); `3F 40/40/20 + Macro_MVC` (`Hib_RePeg`) **`Sh=1.667`, `MDD=-4.4%`, `Calmar=2.05`**.

**Aporte al referente:** consolida el híbrido limpio `50% V3_1D_AROON_NATR_NET (bruto 1,00x, |net|<1e-5) + 50% V2_4H_SQZ_BASE` y mide su ventaja operativa real tras calibrar `Re-Peg 15m` sobre aperturas `1D` y `4H` (`veredicto=CONFIRMA`).
