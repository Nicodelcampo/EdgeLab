# Cartera Operativa Calibrada en Vivo por Cuenta (`#6` de `PLAN_ESPIRAL_20261127.md`)

Estado: VIGENTE — asignación operativa con tamaños calibrados en vivo (`#6` de `PLAN_ESPIRAL_20261127.md`); sin pruebas nuevas ni apertura de holdout/`TERMINAL >= 2026-10-01`.

Generada con `python -u tools/cartera_operativa_20261127.py` sobre series congeladas hasta `2026-09-30` (`PESOS_CARRIL2_SELLADA.json`, `SERIE_CANONICA_CARRIL2.csv.gz`, `OPS_H3_PLACEBO.csv.gz`, `SERIES_MACRO_RP_DR.csv.gz`, `SERIES_CRIPTO_PIT_V3_DR.csv.gz`, `SERIES_CRIPTO_OFI_DR.csv.gz`, `SERIES_HOLDOUT_A5_NOCME_MENSUAL.csv.gz` y los caminos intradía K28 de `cartera_lucid.py` + `intradia_min_cartera.py`). **Cero** líneas agregadas a `TRIAL_REGISTRY_GLOBAL.jsonl` o `HOLDOUT_VENTANAS.jsonl`, **cero** lecturas de `TERMINAL >= 2026-10-01`, y **cero** poda/re-pesado post hoc.

---

## Resumen Ejecutivo — Qué va en cada cuenta hoy y a qué tamaño realista

### Creencias esperadas en vivo usadas (NO los Sharpes de backtest)
| Frente / Pata | Estado estadístico A5 | `Sh` backtest / HO ref | **`Sh` Base en vivo** | Rango (`Pesimista .. Optimista`) | Rol en la cartera |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **`Carril2_Sell16`** (16 pares congelados) | **`CONFIRMA`** (`63m HO p=0,0077`) | `1,06` (HO) / `0,86` (DR) | **`0,50`** | `0,35 .. 0,65` | **Motor principal** (única pata confirmada en `HOLDOUT A5`) |
| **`Macro_RP_Canasta`** (5 primas ETFs) | `NO_CONCLUYENTE` (`63m HO Sh=0,38`) | `0,37` (DR) / `0,38` (HO) | **`0,25`** | `0,10 .. 0,38` | Diversificador barato `corr 0,148` (`249m`) con Carril 2 |
| **`Cripto_v3_Canasta`** (`CR3_Canasta_InvVol`) | `NO_CONCLUYENTE` (`18m HO Sh=0,49`) | `1,29` (DR) / `0,49` (HO) | **`0,25`** | `0,00 .. 0,45` | Piloto desapalancado; `corr +0,026` vs Carril 2 |
| **`Cripto_OFI_Canasta`** (`OFI_Canasta_InvVol`) | `NO_CONCLUYENTE` (`18m HO Sh=1,13`) | `0,60` (DR) / `1,13` (HO) | **`0,35`** | `0,05 .. 0,55` | Flujo `taker`; `corr -0,145` vs Carril 2, `-0,009` vs `CR3` |
| **`CME Intradía`** (`T+R`, `INTRA8`, `DIV10`) | Vista por vendedor; `T` sin mecanismo externo | `2,49` (`CME_TRZV` dev) | **`0,40`–`0,60`** (grilla `0..1,10`) | `0,25 .. 0,80` | Opcionalidad convexa prop + vigilancia forward (`e-proceso`) |

### Mapa operativo por cuenta (escenario Base realista)
| Cuenta | Estrategia congelada | Tamaño recomendado | Capital / Margen mínimo | Expectativa realista en vivo | Freno operativo / Apagado |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **1. FTMO Swing 100K** | `Carril2_Sell16` | **`R_base = USD 300`** por `w=1,0` *(agresivo: `USD 400`)* | Fee `USD 580` · Margen pico `19,3%` (`lev p95 0,99x`) | **`+USD 23/mes`** (`EV +USD 559`, `P(cobro) 23,5%`, `Q_DLL 9,9%`; con `R=400`: `+USD 90/m`, `Q_DLL 34,9%`) | Reducir `-50%` si DD ≤ `-USD 6.000`; freno diario interno `-USD 3.500`; techo duro **`R <= 300`** ante gap `-5%` |
| **2. Propia Swing (ETFs/CFD)** | **`Bayes 75/25`** (`75% Carril 2 + 25% Macro RP` en vol) | **`8%` vol anual** (`R_base = USD 303` por cada `USD 100K`) | **`USD 10.000`** en ETFs fraccionados / CFD `0,01` *(CME micros exige `>= USD 150K`)* | **`+4,5%` mediano / año** (`Sh 0,537`, `P(>0) 73,0%` 1a / `84,7%` 3a, `MDD p95 -14,3%`) | Reducir `-50%` en `-10%` DD (`-30 wR` C2); pausa/auditoría en `-15%` DD (`-45 wR` C2) |
| **3. LucidFlex 150K (flat 16:40)** | **`INTRA8_2m`** o `INTRA8_1m` *(vs `TR_NUCLEO_2m`)* | **`1`–`2` micros** por estrategia (`<= 6%` anual en cuotas prop) | Fee `USD 214,25` (`DLL $2.700` intradía, `MLL $4.500`) | A `Sh=0,40`: `INTRA8_1m` **`+$54/mes`** (`P 19,2%`); `INTRA8_2m` **`+$90/mes`** (`P 10,0%`); `TR_NUCLEO_2m` **`+$26/mes`** (`P 18,6%`) | Pausar compras nuevas si `CANASTA_TR` cae debajo de `-26 R` o `e_fut >= 10` en `regimen_forward.py` |
| **3b. LucidFlex 25K (`LFE02575951920002`)** | **Solo modo rescate** (`1` micro máx.) | `1 MES` (`ES_Core`) o `1 MNQ` (`T`), `DLL $120` | Colchón actual `<= USD 270,10` | No admite carteras `8`/`10` (DLL intradía `$600` las liquida) | Parar bot si colchón restante < `USD 120` o en `08:30` / `14:00 ET` |
| **4. Binance Futures USDT-M** | **`Piloto_40_60`** (`40% CR3 + 60% OFI` en vol) | **`10%` vol anual** (**`0,46x` gross** total) | **`USD 2.500`–`3.500`** mínimos (por `MIN_NOTIONAL` en 5 cohortes) | **`+4,0%` mediano / año** (`Sh 0,401`, `P(>0) 64,7%` 1a, `MDD p95 -19,6%`) | Reducir `-50%` en `-20%` DD; pausa en `-30%` DD; piloto forward hasta `e_fut` o confirmación |

![Resumen gráfico cartera operativa](cartera_operativa_20261127.png)

---

## 1. Reconstrucción MTM de `Carril2_Sell16`, Concurrencia y Realidad de Stops (`2024–2026`)

Para simular cuentas reales (`FTMO Swing 100K` y `Cuenta Propia`) **no alcanza** con la serie realizada al cierre de trade (`SERIE_CANONICA_CARRIL2.csv.gz`): un trade abierto varios días oscila al cierre (`MTM`) y marca mínimos intradía (`low`) que disparan el `Daily Loss Limit` de una prop firm aunque el cierre termine positivo.

- **Verificación telescópica exacta (`3.740` operaciones, `5.353` días hábiles `2006–2026-09`):**
  - Suma `MTM diario` = `413,9855 wR` ≡ suma `OPS_H3_PLACEBO` (`error = 0,0`) ≡ suma `SERIE_CANONICA_CARRIL2` (`error = 0,0`).
  - Desviación diaria MTM = **`1,4706 wR/día`** (`vol anual = 23,35 wR/año` vs `17,12 wR` solo al cierre), peor día MTM al cierre = **`-11,37 wR`**, peor mínimo intradía diario = **`-17,78 wR`**, y drawdown MTM máximo histórico = **`-34,76 wR`**.
- **Concurrencia y riesgo de gap overnight:**
  - Peso total abierto al cierre: media `2,74`, `p95 = 6,50`, máximo histórico **`12,69`**.
  - Peso abierto en **índices de renta variable** (`ES+NQ+YM+RTY`, excluyendo `GC`): `p95 = 5,79`, máximo `11,65`. Un gap overnight extremo de `-5%` simultáneo en `p95` equivale a **`-11,73 wR`**.
- **Por qué NO operarlo en Micro Futuros CME debajo de `USD 150K–200K`:**
  | Instrumento (`2024–2026`) | Micro CME | `N` ops | Stop mediano (pts) | **Stop mediano `1` micro (USD)** | **Stop `p90` `1` micro (USD)** | Duración med. (días) |
  | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
  | `NQ` | `MNQ` | `173` | `673,4` | **`USD 1.346,8`** | `USD 2.097,9` | `4` |
  | `GC` | `MGC` | `59` | `115,0` | **`USD 1.149,9`** | `USD 2.954,0` | `7` |
  | `ES` | `MES` | `154` | `125,6` | **`USD 628,0`** | `USD 911,5` | `3` |
  | `YM` | `MYM` | `108` | `907,3` | **`USD 453,6`** | `USD 702,6` | `4` |
  | `RTY` | `M2K` | `34` | `84,7` | **`USD 423,4`** | `USD 594,5` | `8` |

  Con `R_base = USD 300`, `MNQ` (`USD 1.347` el `1` micro) o `MGC` (`USD 1.150` el `1` micro) quedan **4× por encima** de su peso (`0,75–1,45 R`), rompiendo toda proporcionalidad de riesgo. En cuentas `< USD 150K`, `Carril2_Sell16` debe ejecutarse vía **ETFs fraccionados / IBKR** o **CFDs Swing (`0,01` lote)**.

---

## 2. Cuenta 1 — `FTMO Swing 100K` (`Carril2_Sell16` MTM + Mínimo Intradía, `20.000` caminos)

Reglas exactas simuladas: fee `USD 580` (reembolsado en el 1er cobro), Fase 1 `+USD 10.000` (`>= 4` días), Fase 2 `+USD 5.000` (`>= 4` días), Fondeada `80%` split cada `10` sesiones (`>= USD 1.000`, hasta `6` retiros), **`DLL = -USD 5.000` intradía**, **`MaxLoss = -USD 10.000` fijo inicial intradía**, apalancamiento Swing `1:15`.

### Barrido en creencia Base (`Sh_vivo = 0,50`)
| `R_base` (USD) | `P(P1)` | `P(P2)` | `P(cobrar)` | **`EV` neto** | `EV / mes` | **`Ventaja / mes` (vs `Sh=0`)** | `Q_DLL` | `Q_ML` | `Lev p95` | Margen pico `1:15` |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `150` | `15,6%` | `1,3%` | `0,6%` | `-$566` | `-$20` | `+$1` | `0,0%` | `0,7%` | `0,50x` | `9,6%` |
| `200` | `34,2%` | `8,8%` | `5,1%` | `-$420` | `-$15` | `+$6` | `0,0%` | `4,4%` | `0,66x` | `12,8%` |
| `250` | `48,6%` | `21,0%` | `14,6%` | `-$2` | `-$0` | `+$20` | `0,0%` | `10,7%` | `0,83x` | `16,1%` |
| **`300` (rec. seguro)** | **`55,0%`** | **`30,3%`** | **`23,5%`** | **`+$559`** | **`+$23`** | **`+$39`** | **`9,9%`** | `18,7%` | `0,99x` | **`19,3%`** |
| `400` *(agresivo)* | `58,3%` | `39,7%` | `33,2%` | `+$1.618` | `+$90` | `+$86` | `34,9%` | `26,1%` | `1,33x` | `25,7%` |
| `500` *(excesivo)* | `51,9%` | `34,9%` | `28,8%` | `+$1.626` | `+$139` | `+$121` | `60,3%` | `22,9%` | `1,66x` | `32,1%` |

### Sensibilidad de `R_base = 300` vs `400` a `Sh_vivo`
| `Sh_vivo` | `R=300`: `P(cobrar)` / `EV` / `Ventaja/mes` | `R=400`: `P(cobrar)` / `EV` / `Ventaja/mes` |
| :---: | :---: | :---: |
| `0,35` *(pesimista)* | `16,4%` / `+$161` / `+$23/mes` | `25,9%` / `+$1.023` / `+$54/mes` |
| **`0,50` *(base)*** | **`23,5%` / `+$559` / `+$39/mes`** | **`33,2%` / `+$1.618` / `+$86/mes`** |
| `0,65` *(optimista)* | `31,6%` / `+$1.075` / `+$60/mes` | `40,4%` / `+$2.284` / `+$122/mes` |

**Lectura honesta para FTMO Swing 100K:**
- A `Sh_vivo = 0,50`, un tamaño conservador (`R_base <= 250`) **no supera** el `EV = 0` por la dureza de Fase 1 `+10%` + Fase 2 `+5%`. Recién desde **`R_base = USD 300`** la evaluación tiene `EV` positivo (`+$559`, ratio `EV/fee = 0,96x`, `Q_DLL = 9,9%`), con una demora media larga (~`513` sesiones hábiles totales hasta completar el ciclo).
- Subir a `R_base = USD 400` sube el `EV` a `+$1.618` (`+$90/mes`), pero **35% de los intentos mueren por `DLL -USD 5.000`** (porque `-17,78 wR × 400 = -USD 7.112`, o un gap equity `-5%` en `p95` cuesta `11,73 × 400 = -USD 4.692` al filo del DLL). Conclusión: **`R_base = USD 300`** es el punto prudente para FTMO Swing (`+` un freno interno en `-USD 3.500` diarios si ya hay drawdown previo), teniendo claro que **una cuenta propia de `USD 100K` al mismo riesgo rinde `~USD 373/mes` mediano (`15×` más/mes) sin riesgo de perder por DLL**, mientras FTMO aporta opcionalidad asimétrica exponiendo solo `USD 580`.

---

## 3. Cuenta 2 — `Cuenta Propia Swing` (IBKR / ETFs / CFDs, `20.000` caminos)

Mezcla sobre días comunes (`5.218` días `2006–2026-09`, `corr diaria = +0,07` / mensual `249m = +0,148`): comparar `Solo Carril 2` (`100/0`) vs **`Bayes Calibrada 75/25`** (`75% Carril 2 + 25% Macro RP` en presupuesto de volatilidad) vs `Paridad Vol 50/50`.

### Comparación a `@ 8% vol` anual objetivo (Escenario Base: `C2 = 0,50`, `Macro = 0,25`)
| Composición | `Sh` vivo | `1a Ret p50` | `1a Ret p10` | `P(1a > 0)` | `MDD p50` | `MDD p95` | `P(3a > 0)` | Apalancamiento |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `Solo_Carril2_100_0` | `0,500` | `+4,23%` | `-5,36%` | `71,9%` | `-6,54%` | `-14,31%` | `83,6%` | `C2 p95 = 1,09x` |
| **`Bayes_Calibrada_75_25` (rec.)** | **`0,537`** | **`+4,48%`** | **`-5,23%`** | **`73,0%`** | **`-6,62%`** | **`-14,31%`** | **`84,7%`** | `C2 p95 = 1,00x + Macro 0,60x` |
| `Paridad_Vol_50_50` | `0,505` | `+4,08%` | `-5,63%` | `71,1%` | `-6,85%` | `-14,64%` | `82,6%` | `C2 p95 = 0,73x + Macro 1,33x` |

- Bajo creencias extremas para `Bayes_Calibrada_75_25 @ 8%`: **Pesimista (`0,35 / 0,10`)** `Sh=0,353`, `1a p50 = +3,0%`, `MDD p95 = -15,2%`, `P(3a>0) = 75,1%`; **Optimista (`0,65 / 0,38`)** `Sh=0,715`, `1a p50 = +5,9%`, `MDD p95 = -13,6%`, `P(3a>0) = 91,1%`.
- **Por qué `75/25` y `@ 8% vol`:** la solución Bayesiana (`w ∝ Sh`) con incertidumbre por no tener confirmación `HOLDOUT` en `Macro_RP` pone 3× más presupuesto de riesgo en el único motor confirmado (`Carril 2`), mejora el `Sh` esperado (`0,500 → 0,537`) y mantiene apalancamiento bruto bajo (`~1,0x` C2 + `0,60x` Macro = `~1,6x` gross p95).

### Implementabilidad real por capital (`Bayes 75/25 @ 8% vol`)
| Capital (USD) | `R_base` C2 (`w=1`) | Retorno Base `1a` | `MDD p95` (USD) | Micro CME viable | Vehículo recomendado |
| :---: | :---: | :---: | :---: | :---: | :--- |
| `10.000` | `USD 30,3` | `+USD 448` | `-USD 1.431` | No | ETFs IBKR fraccionados / CFDs `0,01` |
| `25.000` | `USD 75,7` | `+USD 1.120` | `-USD 3.578` | No | ETFs IBKR fraccionados / CFDs `0,01` |
| `50.000` | `USD 151,3` | `+USD 2.240` | `-USD 7.155` | No | ETFs IBKR / CFDs regulados |
| `100.000` | `USD 302,7` | `+USD 4.480` | `-USD 14.310` | No | ETFs IBKR (`SPY,QQQ,DIA,IWM,GLD` + RP) |
| `200.000` | `USD 605,4` | `+USD 8.960` | `-USD 28.620` | **Sí** (excepto `MGC`/`MNQ` amplios) | Micro Futuros CME (`MES,MYM,M2K`) + ETFs |

---

## 4. Cuenta 3 — `LucidFlex 150K` (flat `16:40 ET`, `DLL intradía $2.700`, `10.000` caminos)

Sensibilidad completa bajo **Sharpes netos reales rebajados** (`Sh_vivo = 0,00 .. 1,10`), usando el camino minuto a minuto `K28` (`cota extremo` de `intradia_min_cartera.py`), fee `USD 214,25`, consistencia `40%`, objetivo `USD 9.000`, `MLL = USD 4.500`:

| Plan | `Sh=0,00` (`V/m` / `P(cob)`) | **`Sh=0,25`** (`V/m` / `EV` / `P(cob)`) | **`Sh=0,40`** (`V/m` / `EV` / `P(cob)`) | **`Sh=0,60`** (`V/m` / `EV` / `P(cob)`) | **`Sh=0,80`** (`V/m` / `EV` / `P(cob)`) | `Sh=1,10` (`V/m` / `EV`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `TR_NUCLEO_1m` | `+0` / `0,7%` | `+$1` / `-$197` / `1,2%` | `+$2` / `-$189` / `1,8%` | `+$4` / `-$171` / `2,7%` | `+$7` / `-$141` / `4,4%` | `+$13` / `-$71` |
| `TR_NUCLEO_2m` | `+0` / `10,4%` | `+$16` / `+$41` / `15,0%` | **`+$26` / `+$112` / `18,6%`** | `+$42` / `+$238` / `24,3%` | `+$59` / `+$382` / `30,6%` | `+$92` / `+$682` |
| **`INTRA8_1m`** | `+0` / `11,2%` | `+$31` / `+$144` / `16,2%` | **`+$54` / `+$243` / `19,2%`** | `+$84` / `+$389` / `24,1%` | `+$117` / `+$564` / `29,5%` | `+$186` / `+$958` |
| **`INTRA8_2m`** | `+0` / `6,5%` | `+$55` / `+$78` / `8,7%` | **`+$90` / `+$138` / `10,0%`** | **`+$158` / `+$265` / `12,5%`** | `+$241` / `+$451` / `16,0%` | `+$359` / `+$739` |
| `DIVERSIFICADA10_2m` | `+0` / `4,1%` | `+$68` / `+$36` / `5,9%` | `+$120` / `+$111` / `7,1%` | `+$176` / `+$204` / `8,8%` | `+$246` / `+$330` / `11,3%` | `+$381` / `+$608` |

*(Cota optimista `cierre` en `INTRA8_2m` a `Sh=0,40`: `V = +$93/mes`; a `Sh=0,60`: `+$164/mes` — diferencia mínima).*

**Lectura operativa y cruce con la realidad de hoy:**
- **Si CME intradía conserva `Sh >= 0,40` en vivo:** `INTRA8_1m` (`P(cobro) 19,2%`, `EV +$243`, `+$54/m` ventaja) y **`INTRA8_2m`** (`P(cobro) 10,0%`, `EV +$138`, `+$90/m` ventaja) dominan a `TR_NUCLEO_2m` (`+$26/m`) porque diversifican mejor contra la consistencia del `40%`. Debajo de `Sh = 0,25`, `INTRA8_2m` deja apenas `+$55/mes` con `91%` de intentos perdidos.
- **Tope de gasto prop:** no dedicar más de **`<= 6%` anual** del capital total líquido a evaluaciones `LucidFlex 150K` / `FTMO` hasta que `CANASTA_TR` cruce `e >= 20` en `seguimiento_forward.py`.
- **Sobre `LucidFlex 25K` activa (`LFE02575951920002`, colchón `<= USD 270,10`):** NO soporta carteras `INTRA8` ni `DIVERSIFICADA10`; mantener exclusivamente en modo rescate (`1` micro `MES` o `1 MNQ`, `DLL $120`, evitar `08:30` y `14:00 ET`), separado de la asignación de cartera.

---

## 5. Cuenta 4 — `Binance Futures USDT-M` (Piloto Cripto, `20.000` caminos)

Mezcla diaria `DESC+REP` (`1.531` días comunes `<= 2026-09-30`, escala `USD 10.000` `1.0x` gross; `corr diaria = -0,004` entre `CR3` y `OFI`): **`Piloto_40_60`** (`40% CR3_Canasta_InvVol + 60% OFI_Canasta_InvVol` en vol, reflejando creencias `0,25 / 0,35` y `corr -0,009` mensual). *Nota de gobernanza: no se saca `BAB` de `CR3` post hoc tras ver 2020/HO; usar `XSMOM`-solo se registra aparte si se decide abrir otra prueba forward.*

| Configuración `@ 10% vol` | Escenario | `Sh` vivo | **`Gross Lev`** | `1a Ret p50` | `1a Ret p10` | `P(1a > 0)` | `MDD p95` | `Peor día p99` | `P(3a > 0)` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `Solo_CR3` | Base (`0,25`) | `0,250` | `0,45x` | `+2,29%` | `-9,83%` | `59,9%` | `-18,74%` | `-3,02%` | `66,3%` |
| `Solo_OFI` | Base (`0,35`) | `0,350` | `0,30x` | `+3,46%` | `-10,64%` | `62,7%` | `-21,12%` | `-3,66%` | `72,0%` |
| `Piloto_50_50` | Base | `0,393` | `0,49x` | `+3,94%` | `-9,12%` | `65,1%` | `-19,19%` | `-2,98%` | `75,3%` |
| **`Piloto_40_60` (rec.)** | Pesimista (`0,00/0,05`) | `0,039` | `0,46x` | `+0,39%` | `-12,48%` | `51,5%` | `-22,10%` | — | `52,4%` |
| **`Piloto_40_60` (rec.)** | **Base (`0,25/0,35`)** | **`0,401`** | **`0,46x`** | **`+4,05%`** | **`-9,22%`** | **`64,7%`** | **`-19,58%`** | **`-2,93%`** | **`75,6%`** |
| **`Piloto_40_60` (rec.)** | Optimista (`0,45/0,55`) | `0,659` | `0,46x` | `+6,58%` | `-6,93%` | `73,8%` | `-18,00%` | — | `87,1%` |

- **Desapalancamiento real:** `1,0x` gross en `CR3` y `OFI` corre en ~`22%–33%` de volatilidad anual, así que apuntar a **`10%` vol** implica operar a **`0,46x` gross exposure total** (margen utilizado ~`5%–10%` en Futures, prácticamente inmune a liquidación salvo crash extremo simultáneo de las 2 patas neutralizadas).
- **Piso de capital operativo (`MIN_NOTIONAL`):** al repartir `0,46x` entre `5` cohortes y `~8` patas activas por estrategia (`top-4/bot-4`), cada orden elemental de rebalanceo mueve ~`1/40` del nocional bruto. Para no distorsionar pesos con el mínimo de orden (`USD 10–15`) en Binance Futures USDT-M, el **capital mínimo sano es `USD 2.500–3.500`**.

---

## 6. Cartera Maestra Integrada y Kelly Fraccionario Bayesiano (`@ 8% vol` anual)

Usando la matriz de correlaciones limpia (`249m` para `Carril2–Macro = +0,148`; `69m` para el resto: `C2–CR3 = +0,026`, `C2–OFI = -0,145`, `Macro–CR3 = -0,144`, `Macro–OFI = +0,030`, `CR3–OFI = -0,009`) regularizada `95% + 5% I`:
- **Pesos analíticos `Kelly Bayesiano` (`w ∝ Σ^{-1} μ_base`, normalizados):** `Carril2 37,1%`, `Macro RP 14,3%`, `Cripto v3 19,0%`, `Cripto OFI 29,7%`.
- Como **sólo Carril 2 confirmó `HOLDOUT A5`** mientras Macro y Cripto quedaron `NO_CONCLUYENTE` por falta de potencia/años, la asignación recomendada práctica es **`Maestra_Conservadora_4F`** (`50% Carril 2 / 15% Macro RP / 15% Cripto v3 / 20% Cripto OFI`) para no sobreponderar Cripto todavía.

| Cartera (`@ 8% vol` anual, bloques `3m`, `20k` caminos) | `Sh` Base | `1a p50` (Pes .. Opt) | `1a p10` (Base) | `MDD p95` (Base) | `P(1a > 0)` Base | `3a p50` Base | **`P(3a > 0)` Base** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `Solo_Carril2` (`100/0/0/0`) | `0,500` | `+4,26%` (`+2,8..+5,4`) | `-6,16%` | `-13,07%` | `69,9%` | `+12,17%` | `81,7%` |
| `Core_Swing_75_25` (`75/25/0/0`) | `0,531` | `+4,40%` (`+3,0..+5,8`) | `-4,81%` | `-11,03%` | `72,6%` | `+13,51%` | `85,5%` |
| **`Maestra_Conservadora_4F` (`50/15/15/20`)** | **`0,690`** | **`+5,74%` (`+2,9..+7,9`)** | **`-4,70%`** | **`-11,92%`** | **`75,7%`** | **`+16,88%`** | **`88,7%`** |
| `Maestra_VolParity_4F` (`25/25/25/25`) | `0,691` | `+5,68%` (`+2,3..+8,4`) | `-4,85%` | `-11,89%` | `75,0%` | `+17,22%` | `88,5%` |
| `Maestra_Bayes_Kelly` (`37/14/19/30`) | `0,725` | `+5,86%` (`+2,9..+8,7`) | `-4,91%` | `-12,13%` | `75,4%` | `+17,56%` | `89,2%` |

- **Fracción de Kelly implícita:** a `Sh = 0,69`, el Kelly completo es `vol = 69%`; operar a **`8%` vol anual es `~1/8` de Kelly** (conservador frente a incertidumbre de estimación, manteniendo `MDD p95` en `-11,9%` y subiendo `P(3 años > 0)` de `81,7%` a **`88,7%`** sin aumentar la cola negativa respecto a `Solo_Carril2` en el escenario pesimista!).

---

## 7. Protocolo Congelado de Forward (`EProceso` + Frenos Operativos)

Compatibilidad verificada directamente contra `edgelab.funnel.secuencial.EProceso` (`piso < mu0 < mu_util < techo`, `TERMINAL >= 2026-10-01` sigue sellado para evaluación hasta que Nico decida correr la primera revisión oficial de forward):

| Serie vigilada (mensual) | Unidad | `mu0` | `mu_util` (`Sh_util`) | Cotas `[piso, techo]` | Reducir `50%` | Pausa / Auditoría | Años teóricos `e >= 20` a `Sh` base |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`Carril2_Sell16_mensual`** | `wR / mes` | `0,0` | `0,5918` (`0,40`) | `[-23,06, +23,06]` | `-30,0 wR` | `-45,0 wR` | `~24 años` (ya pasó `HOLDOUT A5`) |
| **`Macro_RP_8pct_mensual`** | `% / mes` | `0,0` | `0,1667` (`0,25`) | `[-15,78, +18,28]` | `-16,0%` | `-24,0%` | `~96 años` (solo guardrail de deriva) |
| **`Cripto_Piloto_40_60_10pct`** | `% / mes` | `0,0` | `0,2917` (`0,35`) | `[-12,99, +13,95]` | `-20,0%` | `-30,0%` | `~49 años` (solo guardrail de deriva) |
| **`CME_CANASTA_TR`** *(ya vigente)* | `R / ses.` | `0,0` | `0,13` | `[-6,0, +16,0]` | — | `-26,0 R` | `~14,5–33 meses` (`ESTADO_DEL_EDGE.md`) |

**Conclusión metodológica clave del simulador de `EProceso`:**
- Con el calibrado previo más apretado (`-30 wR` pausa), `Carril 2` cortaba el `79,9%` de los caminos ganadores a `15` años (`-30 wR` es apenas `1,28x` su vol anual MTM de `23,35 wR`); por eso la reducción al `50%` va en `-30 wR` y la pausa/auditoría dura en **`-45 wR`**.
- Aun sin ningún corte, en series mensuales de `Sh = 0,25–0,50` la tasa de información es `0,06–0,25/año` (`p_edge_20` a `15` años es `0%–4,3%` para `Sh = 0,25–0,50`, `13,9%` a `0,65`). **El rol del `EProceso` en estas 3 patas ya operables no es re-descubrir en 1 año lo que Carril 2 ya probó en 20,7 años**, sino vigilar **integridad de ejecución, futilidad prolongada y colas fuera de cotas (`LIMITE_VIOLADO`)**. Donde el `EProceso` **sí** decide en horizonte corto (`1–3` años) es en `CME_CANASTA_TR` (`regimen_forward.py`), porque ahí la duda previa obliga a depender del forward antes de escalar tamaño.

Episodios: no aplica — calibración operativa sobre series congeladas hasta 2026-09-30 (sin reglas nuevas declaradas apagadas).

Aporte al referente: traduce todas las certezas y rebajas de confianza de EdgeLab a tamaños exactos en dólares, apalancamiento bruto y capitales mínimos por cuenta real/prop (`FTMO Swing 100K` en `R=300 USD`, `Propia` en `75/25 @ 8%` vía ETFs/CFD bajo `150K USD`, `LucidFlex 150K` consciente de su equilibrio real con `DLL` intradía, y `Binance` en `0,46x` gross desde `2.500 USD`), congelando además un protocolo de vigilancia `EProceso` sin consumir pruebas ni tocar `TERMINAL`.
