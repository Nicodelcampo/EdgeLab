# Exploración — Estrés backtest→vivo sobre carteras limpias (`DESC` A5)

Estado: `EXPLORACION` (sólo `DESC` A5, `2018-01-01 .. 2026-09-30`, `1 306` días hábiles / `60` meses `DESC`; **cero `REP`, cero `HOLDOUT`**).
Fecha: `2026-12-31`
Script reproducible: [correr_estres_carteras_desc.py](correr_estres_carteras_desc.py) · Artefacto crudo: [RESULTADOS.json](RESULTADOS.json).
Exclusiones aplicadas por auditoría: **`YEN_PAGO`** (`NO_REPETIR`, `F-YEN-PAGO-HOLDOUT-CASI-NADA`) y **`METALES_03`** (`-0,013 R` afuera).

> **Criterio consultivo (`guia_prop` / `estres_ejecucion` / `estres_capital_propio`):** ningún veredicto descarta estrategias rentables; indica cuánto reducir tamaño, qué `DLL` fijar y qué colchón de liquidez sostener.

---

## 1. Estrés vivo en Prop (`FTMO_DOS_PASOS`, `1 R = 0,5 %`, `4 000` caminos MC)

| Cartera (`DESC` A5) | `ops/m` | Sharpe `1×` | Peor `lo` base | Shock `2×` vs `5 %` | `neto12` `BASE 0,5×` | `neto12` `X2` | `neto12` `SLIP+LAT` | `factor_2x` | `DLL` sugerido | Veredicto consultivo |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| **`PROP_B2_LIMPIA`** *(ORB+RUP+ORO+BCE)* | **`24,80`** | **`+1,954`** | `-1,87 %` | `-3,73 %` | **`+$2 972`** (`P12 44,5 %`) | **`+$1 425`** | `-$468` | **`1,000`** | `3,5 %` | `FRAGIL_A_SLIPPAGE` |
| `PROP_PROPIAS_NQ` *(ORB+RUP)* | `19,65` | `+1,694` | `-1,41 %` | `-2,83 %` | `+$1 852` (`P12 35,8 %`) | `+$637` | `-$780` | `1,000` | `3,5 %` | `FRAGIL_A_SLIPPAGE` |
| `ORO_MADRUGADA_SOLA` | `4,58` | `+1,052` | `-0,55 %` | `-1,11 %` | `-$580` (`P12 0,0 %`) | `-$591` | `-$687` | `1,000` | `3,5 %` | `ROBUSTA_A_COLAS` |
| **`PRIMA_QQQ_SOLA`** *(4 índices)* | `17,35` | `+0,859` | **`-8,81 %`** | **`-17,62 %`** | `+$799` | **`-$2 144`** | `-$2 934` | **`0,227`** | `3,5 %` | **`VULNERABLE_A_BREACH_NOTICIA`** |

**Lecturas clave para Props:**
1. **Incluso sin `YEN_PAGO` ni `METALES_03`, `PROP_B2_LIMPIA` supera ampliamente a `PROP_PROPIAS_NQ`** (`Sh +1,95` vs `+1,69`, `BASE +$2 972` vs `+$1 852`, `X2 +$1 425` vs `+$637`).
2. **`FRAGIL_A_SLIPPAGE` no la descarta — exige disciplina de ejecución:** si la fricción real diaria crece (`SLIP+LAT`), `neto12` pasa a `-$468`; por eso son obligatorios el blackout Tier-1 (`T-5m..T+5m`), la compuerta de spread (`<= 2,5×`), `Stop-Market` en servidor y `DLL = 3,5 %`.
3. **`PRIMA_QQQ_SOLA` en prop (`-8,81 %` peor día a `0,5 %` por índice porque abre 4 índices a la vez):** bajo shock `2×` cruza el límite diario y dispara `evals24` de `2,68` a `10,37`! Por eso debe recortarse a `factor_2x = 0,227` o dejarse **sólo en capital propio swing**.

---

## 2. Estrés Capital Propio `$100K` Swing (`4 000` caminos, Cisne Negro `-15 %`)

| Cartera (`DESC` A5) | Vol anual | Sharpe `1×` | `BASE 0,5×` `neto24` | `BASE` `DD p95` | `GAP 2,5×` `DD p95` | `CISNE -15 %` `DD med` | `factor_dd20` | Veredicto consultivo |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| **`SWING_100K_EQUITY_APILADA_15PCT_SIN_TOPE`** | **`79,6 %`** | `+1,133` | `+$113 107` | **`86,0 %`** | **`99,9 %`** | `62,0 %` | `0,200` | **`REVISAR_COLA_Y_PESOS`** *(ruina por apilamiento)* |
| `SWING_100K_EQUITY_TOPE_1X_VOL10` | `10,0 %` | `+0,904` | `+$8 849` | `22,9 %` | `53,1 %` | `22,0 %` | `0,376` | `REVISAR_COLA_Y_PESOS` |
| `SWING_100K_DIVERSIFICADA_LIMPIA_VOL10` | `10,0 %` | **`+1,125`** | **`+$11 388`** | `21,8 %` | `50,3 %` | `21,6 %` | `0,397` | `REVISAR_COLA_Y_PESOS` |
| **`SWING_100K_DIVERSIFICADA_LIMPIA_VOL08`** | **`8,0 %`** | **`+1,125`** | `+$9 021` | **`17,7 %`** | `42,5 %` | **`20,3 %`** | **`0,470`** | `REVISAR_COLA_Y_PESOS` |

**Lectura clave para `$100K` Capital Propio:**
1. **El error mortal de apilar patas equity (`SIN_TOPE`):** al sumar `NOCHE_ARRIBA_CON_MIEDO + PRIMA_QQQ + PANICO + SKEW25 + IBS_CON_MIEDO` sobre 4 índices sin techo, la volatilidad real salta a **`79,6 %`** y bajo `GAP 2,5×` la cuenta queda **prácticamente liquidada (`DD p95 = 99,9 %`)**.
2. **Diversificar + acotar a `<= 1,0×` equity y vol `8–10 %`:** `DIVERSIFICADA_LIMPIA` (añadiendo `ORO_MADRUGADA` + `SIGUE_FED` + `TESOROS_FIN_MES`) sube el Sharpe de **`+0,904` a `+1,125`**, baja `DD p95` base a **`17,7 %` (vol `8 %`)**, y marca claramente la necesidad de **mantener frenos duros (`-$10K` → `0,5×`, `-$18K` → pausa), `SGOV` / `Excess Liquidity >= 60 %` y sumar las patas no-equity de `EDGES_PROBABLES.md` (`CRIPTO_COMBO`, `PRIMAS_CANASTA`, `MACRO_RP`)** para bajar aún más el `DD p95` bajo gaps extremos `2,5×`.
