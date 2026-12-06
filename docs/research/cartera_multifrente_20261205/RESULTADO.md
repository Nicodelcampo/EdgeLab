# CARTERA_MULTIFRENTE: Cripto `1D+4H` + Carril 2 + Macro CTA (resultado, 2026-12-05)

Estado: RESULTADO — Síntesis de frentes a `10%` de volatilidad objetivo anual (`corrida 0.10s`). **`HOLDOUT A5` de `Macro_MVC` sigue intacto (`NaN`); `HOLDOUT A5` `18m` solo evalúa los dos frentes ya abiertos (`Cripto 1D+4H` + `Carril 2`). `TERMINAL >= 2026-10-01` SELLADO.**

## 1. Solape `DESC+REP` (`2021–2026`, `51m`, `10%` vol objetivo causal en `DESC`)

| Frente / Cartera (`10%` vol objetivo) | Meses | `Sharpe` | `t` | `Ret anual` | `MDD` | `Calmar` | `% meses +` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`Cripto_1D_4H`** | `51` | **`1.645`** | `3.39` | `15.55%` | `-6.67%` | `2.33` | `68.6%` |
| **`Carril2`** | `51` | **`0.569`** | `1.17` | `5.19%` | `-11.08%` | `0.47` | `62.7%` |
| **`Macro_MVC`** | `51` | **`0.393`** | `0.81` | `3.68%` | `-14.87%` | `0.25` | `47.1%` |
| **`Cartera_2F_Cripto_C2`** | `51` | **`1.592`** | `3.28` | `10.37%` | `-6.21%` | `1.67` | `68.6%` |
| **`Cartera_3F_DESC_REP`** | `51` | **`1.624`** | `3.35` | `8.14%` | `-4.39%` | `1.85` | `66.7%` |

## 2. Validación en `HOLDOUT A5` (`18m`, solo frentes con apertura registrada: `Cripto` + `Carril 2`)

| Frente / Cartera (`10%` vol DESC) | Meses | `Sharpe HO` | `t HO` | `p 1-cola` | `Ret anual` | `MDD` | `Calmar` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`Cripto_1D_4H`** | `18` | **`1.467`** | `1.8` | `0.03615` | `13.55%` | `-3.69%` | `3.67` |
| **`Carril2`** | `18` | **`1.451`** | `1.78` | `0.03775` | `12.46%` | `-6.05%` | `2.06` |
| **`Cartera_2F_Cripto_C2`** | `18` | **`1.85`** | `2.27` | `0.01172` | `13.0%` | `-2.52%` | `5.15` |

## 3. Correlaciones Mensuales (`2021–2026`)

- **`DESC+REP (51m)` Cripto vs Carril 2:** `-0.017` | **Cripto vs Macro_MVC:** `-0.138` | **Cripto vs Macro_MVC1:** `-0.005`.
- **`HOLDOUT A5 (18m)` Cripto vs Carril 2:** `0.243`.
- **Demo dry-run `PlanificadorRepeg` (Binance GTX, `cap=25 bps`):** `4` órdenes neteadas planificadas (`{'BTCUSDT': {'lado': -1, 'usd': 200.0, 'estado': 'LLENA_MAKER', 'motivo': 'fill_postonly'}, 'DOGEUSDT': {'lado': -1, 'usd': 600.0, 'estado': 'LLENA_MAKER', 'motivo': 'fill_postonly'}, 'ETHUSDT': {'lado': 1, 'usd': 1200.0, 'estado': 'POST_ONLY', 'motivo': 'repeg_1'}, 'SOLUSDT': {'lado': 1, 'usd': 400.0, 'estado': 'TAKER_FALLBACK', 'motivo': 'cap_chase_33.3bps'}}`).

**Aporte al referente:** cuantifica el salto de diversificación y Calmar al combinar Cripto `1D+4H` confirmado con `Carril 2` y `Macro CTA`, y valida de punta a punta la interfaz `dry-run` de ejecución `Re-Peg`.
