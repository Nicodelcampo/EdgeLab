# Mapa operativo de familias ortogonales y cupos de riesgo (anti-*decay*)

Estado: VIGENTE
Frecuencia: mixto (intradía en props futuros/CFD/cripto/binarias y swing multi-día en props swing / capital propio).
Lectura en dos preguntas:
- **Pregunta 1 (¿conviene elegir sólo las 1–2 mejores o sumar más estrategias decentes bajo incertidumbre y *decay*?):** **Sumar amplitud sólo a nivel de *familias independientes*, nunca de variantes correlacionadas.** En EdgeLab (`F-N-DILUYE-SOLO-CON-MECANISMOS-DISTINTOS`), sumar patas no-NQ (`ORO_MADRUGADA` + `BCE`) a `ORB_NQ + RUPTURA_PREVIA` (`PROP_B2_LIMPIA`) subió el Sharpe de `1,69` a **`1,95`** y el `neto12` bajo shock `2×` de `+\$637` a **`+\$1 425`**. Por el contrario, apilar reglas equity sin techo disparó la volatilidad a **`79,6 %`** y el `DD p95` bajo shock a **`99,9 %`**.
- **Pregunta 2 (¿cómo acotar el daño si una regla sufre *decay* o un shock real supera el backtest?):** Presupuesto de riesgo **por familia**, *shrinkage* **`0,5×`** sobre el EV histórico, frenos escalonados automáticos y separación estricta de *venues*.

> **Advertencia:** Documento operativo de organización de riesgo (`0` edges promovidos; operar dinero real lo decide Nico). Fuentes: [EDGES_PROBABLES.md](EDGES_PROBABLES.md), [RIESGOS_NO_CONSIDERADOS_Y_MITIGACIONES.md](RIESGOS_NO_CONSIDERADOS_Y_MITIGACIONES.md), [estres_vivo_carteras_limpias_20261231/EXPLORACION.md](../research/estres_vivo_carteras_limpias_20261231/EXPLORACION.md) y [arquitectura_prop_boletas_1a1b_20261231/EXPLORACION.md](../research/arquitectura_prop_boletas_1a1b_20261231/EXPLORACION.md).

---

## 1. Principio rector anti-*decay*

1. **Cupo por familia, no por estrategia:** cada familia independiente recibe un techo de riesgo simultáneo (`R_fam`). Si dentro de la misma familia coinciden `k` reglas en la misma dirección, se reparten `R_fam / k` en lugar de apilar `k × R_fam`.
2. ***Shrinkage* de arranque (`0,5×`):** dimensionar asumiendo que en vivo la ventaja rinde la mitad del backtest y los peores días se amplifican `2×` (intradía) o `2,5×` (overnight).
3. **Frenos escalonados por familia:**
   - DD acumulado **`-8` a `-10 R`** (o `-10 %` de su presupuesto de vol anual) → bajar tamaño a **`0,5×`**.
   - DD acumulado **`-15 R`** (o `-15 %` / corte e-proceso) → **pausa y revisión**; su cupo queda disponible para el resto (no se re-asigna a ciegas a la que viene ganando por suerte).
4. **Reglas de oro de exclusión:** no re-incluir reglas marcadas `NO_REPETIR` (`YEN_PAGO`, `METALES_03`, `PCR30`, `CBOE SKEW`, `BONOS ZN/ZB M1`, `APERTURA_ROBOT_nico66fx`, etc.) ni duplicar patas ya contenidas (`CM4` y `CRIPTO_V3` dentro de `CRIPTO_COMBO`; `MVC1` corr `0,49` con `MOTOR_V2`).

---

## 2. Prop Intradía (4 carriles separados por *venue* y riesgo)

Separar en carriles distintos diversifica también reglas de drawdown, fricción y contraparte.

### 2.1 Carril A — Prop Futuros Intradía (`LucidFlex / Topstep`, plano `< 16:40 NY`, micros `MNQ/MES/M2K`)
*`1 R = 0,40–0,50 %` · `DLL` propio **`3,5 %`** (bajo límite `5 %` de la prop) · Blackout Tier-1 `T-5m..T+5m` · Spread `<= 2,5×` · `Stop-Market` en servidor.*

| Familia independiente | Estrategias (dividen el cupo si coinciden) | Cupo simultáneo | Nivel / Nota operativa |
|---|---|---:|---|
| **F1. Momentum apertura `NQ`** | `ORB_NQ` + `RUPTURA_PREVIA` *(y/o `T + R + Z` con `STOP_RZ = 0,40 U`, que recorta el peor MAE `56–64 %`; satélites `SOM_FRANKLIN`, `RQ5`)* | **`1,0 R` compartido** *(máx. `0,5 R` si ya hay otra igual abierta)* | `POSIBLE` (`P 0,69–0,83`). Evita multiplicar `3 R` en el mismo movimiento del Nasdaq. |
| **F2. Metales / Oro intradía** | `ORO_MADRUGADA` | **`0,50–0,75 R`** | `ROBUSTA_A_COLAS` en estrés vivo (`peor lo = -0,55 %`). Totalmente descorrelacionada de `F1`. |
| **F3. FX / Macro intradía** | `BCE / EURUSD` + `PRE_FOMC` | **`0,50 R`** | `PRE_FOMC` `P(>0) = 0,90`; spread real `EURUSD` muy bajo (`0,26 bp`). |
| **F4. Reversión / miedo índices** *(opcional si encaja horario)* | `PANICO` / `C2VZ_GLOBEX` | **`0,50–0,75 R` total repartido entre índices** | **Prohibido** abrir 4 índices a `0,5 %` cada uno (`PRIMA_QQQ` sin recorte tuvo peor día `-8,81 %`). |

*Exclusiones duras en Carril A:* `YEN_PAGO` (`NO_REPETIR`), `METALES_03` (`-0,013 R` afuera), `PRIMA_QQQ` sin `factor_2x = 0,227`, y `IBS_NQ` overnight (no cruza el corte diario de `16:40 NY`).

### 2.2 Carril B — Prop CFD Intradía (`FTMO / FundingPips`)
- Mismo esquema de familias **F1–F3** (`PROP_B2_LIMPIA`: `Sh +1,95`, `BASE +\$2 972`, `X2 +\$1 425` en MC `FTMO_DOS_PASOS`).
- **Sin overnight de `CARRIL2`:** el swap CFD destruye la mitad o más de la ventaja (`F-SWAP-CFD-COME-CARRIL2`).

### 2.3 Carril C — Prop Cripto (`HyroTrader`, 100 % ortogonal a futuros US)
- **`FCARRY_42_K4H10_8H`**: `3/4` criterios en `HOLDOUT` (`Sh10 = +0,748`, `Sh20 = +0,508`, `4/5` años `+`, `APTA=True` `10/20 bps`).
- **Cupo:** tamaño mínimo (`0,25–0,50×`) hasta completar auditoría de `1H_EXT`, liquidez/slippage real top-42 y riesgo de *delisting*. No operar `TRIPLE` (cayó a `2/5+` en `HOLDOUT`).

### 2.4 Carril D — Binarias manuales aparte (`M2_WMR_DAILY_PREFIX`)
- **Regla:** `16:01 → 16:06 UK` (`HOLDOUT 4/4` confirmado), `EURUSD / USDJPY / EURGBP`, **FX real no-OTC**, payout `>= 80 %`, **100 % manual sin bots ni autoclickers**.
- **Cupo:** riesgo fijo independiente (`0,5–1,0 %` por operación); auditar en vivo las primeras `10–20` sesiones reales antes de escalar.

---

## 3. Prop Swing vs Capital Propio Swing (`\$100K`)

### 3.1 Prop Swing (`FTMO Swing / Axi Select`) — *cupo estricto por gap overnight y swap*
- **Máximo `2–3` familias ortogonales**, volatilidad anual objetivo **`<= 8 %`**, techo nocional neto en acciones **`<= 1,0×`**, tamaño ajustado por peor día `× 2,5` (`factor_2x`).
- Candidatas limpias:
  1. `CARRIL2` / `IBS_US2` *(comparten techo equity; `P 0,97–0,98`)* — vigilar swap CFD antes de activar.
  2. `PRE_FOMC` *(calendario puntual; `P 0,90`)*.
  3. `TESOROS_FIN_MES_LARGO` *(duración `ZN/ZB` o `TLT/IEF`; `P 0,80`)* / `ORO`.

### 3.2 Capital Propio Swing (`\$100K` IBKR + Binance/Lighter) — *máximo beneficio de amplitud*
Aquí **NO** hay `DLL` ni swap abusivo de CFD, por lo que sí conviene sumar todas las familias `PROBABLE`/`POSIBLE` independientes con **pesos por riesgo igualado (`1 / vol` o `HRP`)**:

| Bloque independiente | Presupuesto de riesgo | Estrategias (`EDGES_PROBABLES.md`) | Regla de no-duplicación |
|---|---:|---|---|
| **B1. Cripto perpetuos neutrales** | **`25–30 %`** | `CRIPTO_COMBO` (`P 1,00`, `f 1,00`) + `OFI` (`P 0,91`, `f 0,88`) | **No** operar aparte `CM4` (corr `0,87`) ni `CRIPTO_V3` (corr `0,59`). |
| **B2. Equity reversión / estacionalidad** | **`25–30 %`** *(TECHO DURO **`<= 1,0×`** nocional neto)* | `TEMPORADA_INTL4` (`P 0,99`) + `CARRIL2` (`P 0,98`) + `IBS_US2` (`P 0,97`) + `PRE_FOMC` (`P 0,90`) | `CARRIL2`, `IBS_US2` e `IBS_NQ` solapan fuerte: **comparten el mismo techo `<= 1,0×`**. |
| **B3. Primas multi-clase y macro** | **`25–30 %`** | `PRIMAS_CANASTA` (`P 0,98`, 5 familias) + `MACRO_RP` (`P 0,89`, RP4 curva/crédito) + `TESOROS_FIN_MES_LARGO` (`P 0,80`) | Medir siempre en exceso de caja (`K66`). |
| **B4. Motor sistemático** | **`10–15 %`** *(a medio tamaño 12 m por `K70`)* | `MOTOR_V2` (`V3-C`, `P 0,91`) | **No** duplicar `MVC1` (corr `0,49` con el motor). |

*Colchón y frenos obligatorios en `\$100K`:*
- Volatilidad objetivo total **`8–10 %`** (`DD p95` base `17,7 %` al `8 %` en estrés limpio).
- **`>= 60 %` en liquidez / `SGOV`** (`Excess Liquidity` para absorber *margin calls* y gaps `2,5×`).
- **Frenos duros de cartera:** `-\$10K` (`-10 %`) → `0,5×`; `-\$18K` (`-18 %`) → pausa y revisión.
- *En seguimiento (no ocupan cupo todavía):* `S1_DIV_VOL` / núcleo `EQ5` de Scherman (`REP` sin confirmar exceso estadístico `t_ex = +0,23`, sólo seguimiento pasivo si se retoma).

---

## 4. Matriz rápida de decisión ante *decay*

| Situación observada | Diagnóstico probable | Acción pre-definida |
|---|---|---|
| Cae 1 regla dentro de **F1** (`-8 R`), pero sus hermanas de **F1** y **F2/F3** siguen bien | *Decay* específico o mala racha de esa entrada | Bajar esa regla a `0,5×`; **no** subir el tamaño de las otras de `F1`. |
| Cae toda una **familia** (`-10 R` en `F1` o `-10 %` en `B2`) | Cambio de régimen o pérdida de prima en esa clase | Toda la familia baja a `0,5×`; a `-15 R` / `-15 %` pausa y revisión. |
| La fricción real supera **`2×`** el backtest o `SLIP+LAT` pone `neto12 < 0` | Problema de ejecución / *venue*, no de señal | Activar blackout más amplio, bajar frecuencia/ventana o migrar de *venue* (ej. CFD → Micros). |
| Una regla `POSIBLE` confirma en vivo + otro *venue* sigue sano | Evidencia nueva genuina | Recién ahí revisar subir el factor `f` desde `0,5×` (nunca más de `1,0×` en el techo de su familia). |
