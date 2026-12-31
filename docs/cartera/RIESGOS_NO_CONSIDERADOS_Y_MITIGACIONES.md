# Riesgos no considerados y mitigaciones — Props intradía y Capital Propio `$100K` Swing

Estado: `VIGENTE`
Fecha: `2026-12-31`
Alcance: brecha entre backtesting y ejecución real (*backtest-to-live gap*) para cuentas **Prop intradía** (`Lucid Flex 50K`, `FundedNext`, `The5ers`, `FTMO`, `HyroTrader`) y para una cuenta de **capital propio `$100K` swing** (`A_SWING_PERSONAL` + `B_CRIPTO_PERPETUOS` en [EDGES_PROBABLES.md](EDGES_PROBABLES.md)).

> **Principio rector:** *no se descarta una estrategia rentable porque un evento extremo la golpee a tamaño 1×*; se **mapea el evento, se dimensiona con colchón de cola, se ponen frenos duros en servidor y se prueba con estrés** antes de arriesgar dinero real (`python -m edgelab cuenta <serie> --estres-vivo` o `--estres-propio --capital 100000`).

---

## Parte A — Cuentas Prop Intradía (8 vectores de desastre y mitigaciones)

| # | Evento no considerado en backtest | Ejemplo real / cómo rompe la cuenta | Mitigación concreta obligatoria |
| --- | --- | --- | --- |
| **1** | **Noticia / gap que atraviesa el stop o genera deslizamiento extremo** | Cuenta con `+5 %` acumulado y riesgo planeado `1 %`; un dato macro (CPI/NFP/FOMC) barre liquidez, saltea el stop y cierra en **`-3 % .. -6 %`** en un segundo → *breach* del límite diario. | **Blackout Tier-1 EE. UU.** (`T-5m` a `T+5m`: CPI, NFP, FOMC, PPI, GDP, ISM, discursos Fed; `"noticias": "afuera"` en fichas). **Nunca `Stop-Limit` ajustado** como stop protector (el gap lo deja desnudo): usar **`Stop-Market` en servidor del broker**. **Hard Daily Loss Limit (`DLL`)** en plataforma **`25–30 %` ADENTRO** del límite prop (ej. límite prop `5 %` → `DLL = 3,2–3,5 %`; límite `$2 000` → `DLL = $1 350`). Dimensionar asumiendo `gap_mult = 2,0×`: `riesgo_planeado <= limite_diario_prop / 2,5`. |
| **2** | **Ensanchamiento de spread, rollover (`17:00 ET`) y cambios de contrato (`K68`)** | En `16:55–17:30 ET` los spreads CFD se multiplican `5–15×` y saltan stops lejos del precio real. En futuros, entrar en día de *roll* mezcla precios falsos. | **Plano obligatorio `<= 16:45 ET`** en futuros intradía. No dejar stops abiertos cruzando rollover CFD `16:55–17:30 ET`. Bloqueo automático de calendario `K68` (cambio de contrato + día siguiente), feriados y medias ruedas. **Compuerta de spread:** no disparar entrada si `spread_actual > 2,5 × mediana_ventana`. |
| **3** | **Cláusulas ocultas de cuentas Prop** | DD flotante intradía que sube con ganancias no realizadas (no EOD); tope blando **`3 %` de riesgo abierto** en `FundedNext`; regla de consistencia (`30–50 %` ganancia máx. en un solo día); anulación retroactiva por operar noticias (`±2–5 min`); prohibición de EAs comerciales o copy-trading (`T+R+Z`); **riesgo de cierre/impago de la firma**. | Verificar cada cláusula en contrato oficial antes de comprar (`canon_cuentas.json`). Pedir confirmación **por escrito** antes de correr `T+R+Z` en prop; separar reglas propias (`ORB_NQ`, `RUPTURA_PREVIA`) en **`CTA2`**. Retirar apenas se habilita el mínimo; limitar el capital total arriesgado en evaluaciones (`Hyro`/`Lucid`/CFD). |
| **4** | **Shock de correlación y drawdown simultáneo** | En un latigazo macro, estrategias con `r = 0,42` (`TRZ` + `ORB_NQ` + `RUP`) tocan stop en la **misma vela**: en `1B` ([EXPLORACION.md](../research/arquitectura_prop_boletas_1a1b_20261231/EXPLORACION.md)), juntarlas en una `Lucid Flex 50K` hundió `neto12` de **`+$2 868` a `+$23`**. | Tope duro de **riesgo abierto agregado** (`<= 1,5–2,0 %` combinado en CFD; `<= 65 %` del DD diario en futuros). Arquitectura de **2 cuentas separadas (`CTA1` / `CTA2`)** y horarios escalonados (`B2` / `HIBRIDA_TRZ_ORO_YEN`). |
| **5** | **Fallas de infraestructura, feed, latencia y `DST`** | Corte de luz/PC/VPS/broker sin stop en servidor; fill parcial que deja stop huérfano; demora de `10 min` en feeds gratuitos (Yahoo); desfasaje de 2 semanas en cambio de horario `US vs UK/EU`. | Brackets **OCO siempre en servidor del broker** (nunca sólo en PC/EA local). Alerta de desconexión y plan B móvil para cierre manual. Corte duro de latencia (`30 min` en `boleta_t.py`, `60 s` en `WMR`). Verificar reloj `UTC/NY/UK` en cada cambio de `DST`. |
| **6** | **Errores de instrumento, multiplicador y lotaje** | Confundir `NQ` con `MNQ` (×10), o **`0,50` con `0,05` lotes de `NDX100`** (`1 L NDX100 = $10/pt = 5 MNQ`), quemando la cuenta en 60 segundos. | Tope duro de tamaño máximo por orden en plataforma (`NT8`/`MT5`). Prueba de humo con `1 micro` / `0,01 L` en toda cuenta nueva. Correr `python -m edgelab paridad ID archivo.csv` antes de pasar a real. |
| **7** | **Cambio de régimen y erosión de ventaja** | Edge post-2018 sin respaldo previo (`WMR_1600UK EOM`), o decaimiento normal fuera de muestra (conservación media `~30 %`). | Dimensionar siempre a **`0,5×`** y estresar a **`0×`**. Freno automático: si la curva real cae **`> 4 %` o `-2,5σ`** bajo lo esperado, reducir tamaño a la mitad y auditar *slippage* real vs supuesto cada `20–30` operaciones. |
| **8** | **Ilusiones de backtest** | Usar `close_only` en lugar de `lo_real_m1` (`+6..+8 pp` de sesgo optimista en `B4`), fills pasivos `mid` en vez de `fill-through`, o errores `K74/K75` (`S.c16`). | Correr obligatoriamente `python -m edgelab cuenta <serie> --plan <PLAN> --estres-vivo` antes de llevar cualquier estrategia o canasta a dinero real. |

---

## Parte B — Mapa de eventos de cola para Capital Propio `$100K` Swing

A diferencia de una prop (donde el peor escenario es perder el *fee* de la evaluación), en **`$100K` de capital propio** operando `A_SWING_PERSONAL` + `B_CRIPTO_PERPETUOS` (`IBS_US2`, `TEMPORADA_INTL4`, `CARRIL2`, `PRIMAS_CANASTA`, `MOTOR_V2`, `PRE_FOMC`, `MACRO_RP`, `PANICO`, `CRIPTO_COMBO`), **el evento de cola golpea patrimonio real**.

### B.1. Vectores de riesgo específicos del swing `$100K` y sus mitigaciones

| # | Evento posible en `$100K` Swing | Impacto si no se mitiga | Mitigación concreta en arquitectura de cartera |
| --- | --- | --- | --- |
| **1** | **Gap overnight / fin de semana / *circuit breakers* NYSE (`-7 % / -13 % / -20 %`)** | Un shock geopolítico, bancario o pandémico abre `-8 % .. -15 %` el lunes **sin ningún stop ejecutable** durante la noche ni el fin de semana. | **Techo duro de exposición neta equity agregada `<= 1,0×` (`<= $100K` nominal total)** sumando todas las patas equity simultáneas. Caja ociosa remunerada en **`SGOV`** (T-Bills líquidos como colateral). **`Excess Liquidity >= 60 %`** en IBKR para eliminar *margin call* y liquidación forzada en el piso del pánico. Pérdida simulada bajo Cisne Negro (`-15 %` equity / `-40 %` cripto en 24h) **`<= -$15K` (`-15 %` del patrimonio)**. |
| **2** | **Solapamiento oculto de patas equity en pánico (`corr → 0,95`)** | En un crash (marzo 2020, agosto 2024), `IBS_US2` + `CARRIL2` + `PANICO` + `TEMPORADA_INTL4` + `MOTOR_V2` pueden quedar **largas bolsa todas a la vez**, multiplicando la exposición real por `2×–3×` justo cuando el mercado se cae. | **Presupuesto de riesgo por bloque de factor** (nunca sumar pesos ingenuamente): Bloque 1 Equity Swing/Mean-Rev **`<= 55–65 %`** del riesgo total; Bloque 2 Cripto Neutral **`<= 15–20 %`** del capital; Bloque 3 Bonos/Macro/Primas no-equity **`>= 20 %`**. Tope nominal equity duro `<= 1,0×` incluso si se activan 4 señales el mismo día. |
| **3** | **Los 4 desastres propios de `CRIPTO_COMBO` (`Lighter` / `Binance USDT-M`)** | **(a) Liquidación asimétrica de una sola pata:** deja el portafolio 100 % direccional en el peor segundo. **(b) `ADL` (Auto-Deleveraging):** el exchange cierra la pata ganadora y deja abierta la perdedora. **(c) Contraparte / hack / smart-contract / congelamiento de retiros / *de-peg* de `USDT` o `USDC`.** **(d) Salto de costo Post-Only → Taker (`30–80 pb`) y funding extremo** (`> 25–40 pb` destruye el Sharpe neto). | **Techo duro `<= 15–20 %` de los `$100K` (`$15K–$20K`) en venues cripto**, repartido en **`>= 2` venues** distintos. **Cross-margin con apalancamiento efectivo `<= 1,5×–2,0×`** (nunca 5×+). Alerta/cierre automático si `|net_delta| > 15 %`. Colateral dividido (`USDT` + `USDC`). Retiro mensual de ganancias excedentes por encima del techo. |
| **4** | **Fricciones y trampas de ejecución Swing (`IBKR` / Micros CME / ETFs)** | **(a)** Liquidez delgada en `16:55–16:59 NY` (`IBS_US2` en `MYM`/`M2K` justo antes del corte CME `17:00 ET`). **(b)** Riesgo **FX no cubierto** (`EUR/USD`, `JPY/USD`, `AUD/USD`) y **feriados cruzados** en `TEMPORADA_INTL4` (`EWG/EWQ`, `1321.T/EWJ`, `IOZ.AX/EWA`). **(c)** **Retención fiscal `30 %` sobre dividendos de ETFs US** para no residentes, costos de margen y *borrow fees* en cortos. **(d)** Confusión `IBS_US2` ETF `15:55` vs futuros `16:59` ([IBS_US2_HORA_DE_DECISION_2026-12-25.md](../incidents/IBS_US2_HORA_DE_DECISION_2026-12-25.md)). | Usar **órdenes límite con techo** en el cierre (`16:55–16:59` o `MOC` controlado). Evaluar ETFs **UCITS** o micros CME (donde no aplica retención del `30 %` sobre dividendos). Respetar calendario de roll `K68` y verificar si el feriado de Tokio/Sídney/Frankfurt cierra una pata antes de operar `TEMPORADA_INTL4`. |
| **5** | **Freno de patrimonio global y preservación de capital (`$100K`)** | Sin frenos globales, una racha mala + cambio de régimen puede hundir `-30 %..-40 %`, exigiendo `+43 %..+67 %` para recuperar. | **Freno por pata** ([EDGES_PROBABLES.md](EDGES_PROBABLES.md): `-10 %` vol anual → `0,5×`; `-15 %` → pausa) + **freno global de cartera** (**`-10 %` = `-$10K`** → `0,5×` global; **`-18 %` = `-$18K`** → pausa total y auditoría forense). Separación de cuentas (`IBKR LLC` SIPC separado de cripto y props). Validación previa obligatoria con `python -m edgelab cuenta <serie> --estres-propio --capital 100000`. |

### B.2. Asignación defensiva orientativa (`$100K` Capital Propio Swing)

| Bloque | Patas incluidas | Techo nominal / capital | Vehículo / custodia | Golpe extremo simulado (Cisne Negro) |
| --- | --- | --- | --- | ---: |
| **1. Equity Swing & Mean-Rev** | `IBS_US2` (`MYM`/`M2K`) + `CARRIL2` + `TEMPORADA_INTL4` + `PRE_FOMC` + `MOTOR_V2` (`0,5×` por `K70`) | **Exposición neta total `<= $100K` (`1,0×`)**; presupuesto de riesgo `<= 55–65 %` | `IBKR LLC` (micros CME + ETFs / UCITS) | `-15 %` equity en gap overnight → **`<= -$9K .. -$12K`** (con tope `<= 0,8×` simultáneo) |
| **2. Cripto Market-Neutral** | `CRIPTO_COMBO` (`50 % 1D + 50 % 4H` dollar-neutral; contiene `CM4`/`OFI`) | **`$15K–$20K` (`15–20 %`)** en `>= 2` venues, apalanc. `<= 1,5–2,0×` | `Lighter` + `Binance USDT-M` (`USDT`/`USDC`) | *Hack / de-peg / ADL* `-40 %` de 1 venue → **`<= -$3K .. -$4K`** (si se reparte en 2 venues) |
| **3. Macro / Bonos / Primas / Caja** | `PRIMAS_CANASTA` + `MACRO_RP` + reserva **`SGOV`** (T-Bills) | **`>= 20 %` colateral líquido / no-equity**; **`Excess Liquidity >= 60 %`** | `IBKR LLC` (`SGOV` + micros ajustados por roll) | Estabilizador anti-*margin call* y rendimiento de tasa libre de riesgo |

---

## Parte C — Checklists Pre-Vuelo obligatorios

### C.1. Prop Intradía (10 puntos antes de activar dinero real)
1. [ ] Corrí `python -m edgelab cuenta <serie> --plan <PLAN> --estres-vivo` y revisé `factor_tamano_seguro_x2` y `veredicto_estres`.
2. [ ] `DLL` automático del broker configurado **`25–30 %` adentro** del límite diario de la prop.
3. [ ] Todos los stops son **`Stop-Market` en servidor** (nunca `Stop-Limit` ajustado ni sólo local).
4. [ ] Blackout de noticias Tier-1 EE. UU. (`T-5m` a `T+5m`) activo y plano obligatorio `<= 16:45 ET` (futuros) / antes de `16:55 ET` (CFD).
5. [ ] Bloqueo `K68` (rollover de contrato + día siguiente), feriados y medias ruedas cargado.
6. [ ] Compuerta de spread activo (`<= 2,5 × mediana_ventana`).
7. [ ] Tope duro de tamaño máximo por orden configurado en `NT8`/`MT5` (evita error `NQ`/`MNQ` o `0,50`/`0,05`).
8. [ ] Paridad verificada (`python -m edgelab paridad ID archivo.csv`) y prueba de humo con `1 micro / 0,01 L`.
9. [ ] Reglas escritas de la firma verificadas (DD intradía vs EOD, `3 %` riesgo abierto, consistencia, noticias, uso de `T+R+Z`).
10. [ ] Plan B móvil listo, alerta de desconexión activa y verificación de huso horario `DST` (`US/UK/EU`).

### C.2. Capital Propio `$100K` Swing (10 puntos antes de escalar tamaño)
1. [ ] Corrí `python -m edgelab cuenta <serie> --estres-propio --capital 100000` y revisé `max_dd_p95_pct` y `factor_tamano_max_dd20`.
2. [ ] Exposición neta equity agregada (todas las patas sumadas) limitada a **`<= 1,0×` (`<= $100K`)**.
3. [ ] Caja ociosa en **`SGOV`** y **`Excess Liquidity >= 60 %`** en `IBKR` (cero riesgo de *margin call*).
4. [ ] Pérdida máxima bajo Cisne Negro (`-15 %` equity / `-40 %` 1 venue cripto) **`<= -$15K`**.
5. [ ] Capital en cripto acotado a **`<= 15–20 %` (`$15K–$20K`)**, repartido en **`>= 2` venues** y `USDT`/`USDC`.
6. [ ] `CRIPTO_COMBO`: cross-margin `<= 1,5–2,0×`, alerta `|net_delta| > 15 %`, auditoría semanal de *funding* y *taker fallback*.
7. [ ] Verificado impacto fiscal (retención `30 %` dividendos ETF US vs UCITS/micros), *borrow fees* y riesgo FX no cubierto.
8. [ ] Feriados cruzados y calendario `K68` revisados antes de cada rebalanceo de `TEMPORADA_INTL4` y `PRIMAS_CANASTA`.
9. [ ] Frenos activos y escritos: por pata (`-10 %` vol → `0,5×`, `-15 %` → pausa) y global (`-$10K` → `0,5×`, `-$18K` → pausa).
10. [ ] Custodia separada (`IBKR LLC` / venues cripto / props) y política de retiro mensual de excedentes cripto activa.
