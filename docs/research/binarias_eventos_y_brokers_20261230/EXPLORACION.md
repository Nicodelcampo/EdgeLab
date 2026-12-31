# Eventos institucionales, flujo CME (`5–60 min`), Binaria vs Lineal y auditoría en vivo de brokers (2026-12-30)

Estado: EXPLORACION (sólo `DESC` A5 `< 2026-10-01`; cero `REP`, cero `HOLDOUT`).
Frecuencia: Gotobi cruces del yen `~3,4` días/mes `DESC`; fin de mes Londres `~0,5–0,8` días/mes `DESC`; flujo CME `20–100` ops/mes; cartera diaria `1 h–1 D` `1.238` días únicos en `2016–2026-09`.
Lectura en dos preguntas:
- **Pregunta 1 (¿gana neto con payouts REALES de broker?):** **NO** en flujo CME `5–60 min` (`72` celdas, máximo `t = +1,62`) ni en `EOQ` de `EURUSD`. **SÍ** en la extensión de **Gotobi `00:55 UTC` a `EURJPY`** (`POST_5m`: `59,64 %`, `t = +3,00`; `POST_15m`: `58,90 %`, `t = +2,67`, ambos positivos en `2016–17 / 2018–26` y pares/impares; en Deriv `frxEURJPY PUT 15m` paga hoy `74,90 %` → `EV ≈ +3,0 %` neto teórico), y como **pista exploratoria de muestra chica** en **`GBPUSD EOM POST_15m`** (`16:00 UK`, `n = 64`, `WR = 73,44 %`, `t = +3,77`). **PERO** la auditoría en vivo de Deriv (`03:00 UTC`) destruye el supuesto del `90 %` fijo: los payouts reales en FX/oro fueron **`65,7 %–81,9 %`**, sin `5 s–5 m` en divisas ni `CALLE/PUTE` (tie refund).
- **Pregunta 2 (¿de dónde sale?):** del mismo **flujo institucional obligado** (pago de importadores japoneses en `09:55 JST` y rebalanceo cambiario de fin de mes en `16:00 UK`). En `Bloque D`, `NOCHE_ARRIBA` (`skew = -6,12`) muestra exactamente cuándo una binaria sí supera al lineal: cuando hay cola izquierda fea y `WR > pBE` real (`56,12 %` vs `pBE = 78,2 %`).

Variantes miradas: `36` filas Bloque A (Gotobi 4 pares), `32` filas Bloque B (Londres EOM/EOQ), `72` filas Bloque C (flujo CME `60 s`, 6 activos × 3 reglas × 4 plazos), `7` reglas Bloque D (`1.238` días únicos), más captura en vivo de Deriv (`95` símbolos, `30` propuestas válidas) y Kalshi (`8` series). Corrida Colab CPU `--high-mem`: `91,7 s`, `0` sesiones activas.

---

## 1. Auditoría en vivo de brokers (`BROKER_AUDIT_LIVE.json`, `2026-12-31T03:00 UTC` / `22:00 NY`)

### Deriv v1 WebSocket (`wss://api.derivws.com/trading/v1/options/ws/public`, `rtt = 90–600 ms`)
- **Ningún par FX (`USDJPY, EURUSD, GBPUSD, EURJPY, GBPJPY, AUDJPY`) ofreció `5 t`, `1 m` ni `5 m`**: mínimo **`15 m`** (sólo `frxXAUUSD` ofreció `5 m`).
- **No se ofreció `CALLE/PUTE` (empate = devolución)**: sólo `CALL/PUT` estándar (empate = pérdida).
- **`1 d` rechazado** con `The contract must expire on a trading day`.

| Símbolo | Plazo | `CALL` payout (`BE`) | `PUT` payout (`BE`) | Asimetría `PUT − CALL` |
|---|---|---:|---:|---:|
| `frxUSDJPY` | `15 m` | **`81,80 %`** (`55,01 %`) | **`76,20 %`** (`56,75 %`) | **`-5,60 pp`** |
| `frxUSDJPY` | `1 h` | `81,90 %` (`54,98 %`) | `81,80 %` (`55,01 %`) | `-0,10 pp` |
| `frxEURUSD` | `15 m` | `78,60 %` (`55,99 %`) | `74,70 %` (`57,24 %`) | `-3,90 pp` |
| `frxGBPUSD` | `15 m` | `78,60 %` (`55,99 %`) | `73,90 %` (`57,50 %`) | `-4,70 pp` |
| `frxEURJPY` | `15 m` | `81,90 %` (`54,98 %`) | **`74,90 %`** (`57,18 %`) | **`-7,00 pp`** |
| `frxGBPJPY` | `15 m` | `81,90 %` (`54,98 %`) | `74,00 %` (`57,47 %`) | `-7,90 pp` |
| `frxAUDJPY` | `15 m` | `81,90 %` (`54,98 %`) | `79,00 %` (`55,87 %`) | `-2,90 pp` |
| `frxXAUUSD` | `5 m` | `73,90 %` (`57,50 %`) | `72,20 %` (`58,07 %`) | `-1,70 pp` |
| `frxXAUUSD` | `15 m` | `74,00 %` (`57,47 %`) | **`65,70 %`** (`60,35 %`) | **`-8,30 pp`** |

### Kalshi v2 Read REST (`https://external-api-read.kalshi.com/trade-api/v2`, CFTC)
- **`KXWTI`** (`26DEC3118-T78.99`): **`bid 0,50 / ask 0,51` (`1 ¢` spread, `vol 7.396`)** → payout efectivo `~96,1 %` antes de fee.
- **`KXINXU`** (`EOD 16:00 EST`): `bid 0,49 / ask 0,52` (`3 ¢` spread); strikes horarios nocturnos: `12–14 ¢` (`vol 0`).
- **`KXUSDJPY`**: `0,38 / 0,43` (`5 ¢` spread, `vol 0` nocturno) | **`KXEURUSD`**: `0,23 / 0,32` (`9 ¢` spread, `vol 0`) | **`KXNASDAQ100U`**: `10–12 ¢` (`vol 0`).

### Quotex, IQ Option y Pocket Option (sin API pública oficial)
No se evaden Cloudflare/CAPTCHAs ni logins. Características verificadas: `Quotex` (desde `5 s`, hasta `98 %` promo/OTC, `tie = refund`), `Pocket Option` (desde `3 s`, hasta `92 %`, `tie = refund`), `IQ Option` (desde `1 m`, `90–95 %` promo, `tie = refund`). Los tres operan **OTC sintético** fuera de mercado (no backtesteable con Dukascopy) y prohíben bots en sus términos. Para medir su payout real en los 3 horarios clave (`00:55 UTC` Gotobi, `08:30 NY` macro, `10:00 NY` Londres–NY), quedó lista la plantilla CSV manual `scratch/brokers_manual_quotex_iq_pocket.csv`.

---

## 2. Bloque A — Gotobi (`00:55 UTC`, `lat = 1 min`) en cruces del yen (M1 `DESC`)

*(Nota: `USDJPY_m1.parquet` cubre `2023–2026-09` [`n=150`]; los 3 cruces cubren `2016–2026-09` [`n=444`].)*

| Símbolo | Día | Ventana | `n` | Bruto (pb) | Neto est. (pb) | `t` pb | WR | `pBE` | `EV_90` (`t`) | `EV_85` | `ea / la` (`EV_90`) | `pares / impares` |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| **`USDJPY`** | `GOTOBI` | `POST_5m` | 150 | `+1,43` | `+0,95` | `+4,11` | **`68,00 %`** | `47,1 %` | **`+29,20 %`** (`+4,04`) | **`+25,80 %`** | `— / +29,2 %` | `+49,7 / +13,1 %` |
| `USDJPY` | `GOTOBI` | `POST_15m` | 150 | `+1,80` | `+1,32` | `+2,69` | `61,07 %` | `63,7 %` | `+15,93 %` (`+2,11`) | `+12,90 %` | `— / +15,9 %` | `+33,9 / +1,8 %` |
| `USDJPY` | `GOTOBI` | `PRE_0041_0055_L` | 150 | `-1,58` | `-2,06` | `-2,68` | `40,27 %` | `148,3 %` | `-23,33 %` (`-3,08`) | `-25,33 %` | `— / -23,3 %` | `-20,8 / -25,4 %` |
| **`EURJPY`** | **`GOTOBI`** | **`POST_5m`** | **443** | **`+0,75`** | `-0,15` | `+3,45` | **`59,64 %`** | **`67,7 %`** | **`+13,25 %` (`+3,00`)** | **`+10,28 %`** | **`+24,4 / +10,6 %`** | **`+19,6 / +8,2 %`** |
| **`EURJPY`** | **`GOTOBI`** | **`POST_15m`** | **444** | **`+1,60`** | **`+0,70`** | `+2,81` | **`58,90 %`** | **`69,8 %`** | **`+11,76 %` (`+2,67`)** | **`+8,85 %`** | **`+9,9 / +12,2 %`** | **`+13,4 / +10,4 %`** |
| `EURJPY` | `GOTOBI` | `POST_30m` | 444 | `+1,35` | `+0,45` | `+3,25` | `58,24 %` | `71,7 %` | `+10,63 %` (`+2,39`) | `+7,72 %` | `+8,6 / +11,1 %` | `+5,6 / +14,7 %` |
| `EURJPY` | `NON_GOTOBI` | `POST_TO_0700` | 1.162 | `-0,09` | `-0,99` | `-0,14` | `47,46 %` | `110,7 %` | `-9,82 %` (`-3,53`) | `-12,19 %` | `-14,9 / -8,6 %` | `-15,9 / -5,0 %` |
| `GBPJPY` | `GOTOBI` | `POST_30m` | 444 | `+1,59` | `+0,29` | `+2,61` | `58,37 %` | `71,3 %` | `+10,86 %` (`+2,45`) | `+7,95 %` | `+8,6 / +11,4 %` | `+8,4 / +12,8 %` |
| `GBPJPY` | `GOTOBI` | `POST_5m` | 444 | `+0,67` | `-0,64` | `+2,58` | `57,24 %` | `74,7 %` | `+8,72 %` (`+1,96`) | `+5,87 %` | `+18,8 / +6,4 %` | `+16,2 / +2,7 %` |
| `AUDJPY` | `GOTOBI` | `POST_5m` | 443 | `+0,75` | `-0,25` | `+2,42` | `55,45 %` | `80,3 %` | `+5,33 %` (`+1,19`) | `+2,57 %` | `+8,7 / +4,5 %` | `+3,2 / +7,0 %` |

- **Hallazgo real:** el flujo Gotobi **sí derrama a `EURJPY`** (y más débil a `GBPJPY`). En ejecución lineal el spread (`0,9–1,3 pb`) achica el neto en cruces, pero en **binaria `15 m` sobre `frxEURJPY`** (que hoy Deriv sí cotiza en `74,90 %` `PUT`) **`58,90 %` sigue dando `+3,0 %` EV teórico positivo** — sujeto a validar el payout real justo a las `00:55 UTC`.

## 3. Bloque B — Fix de Londres (`16:00 UK`) en fin de mes / trimestre (`EOM` / `EOQ`)

| Par | Día | Ventana | `n` | Bruto (pb) | `t` pb | WR | `EV_90` (`t`) | `ea / la` (`EV_90`) |
|---|---|---|---:|---:|---:|---:|---:|---|
| **`GBPUSD`** | **`EOM`** | **`POST_15m`** | **64** | `+1,75` | `+1,04` | **`73,44 %`** | **`+39,53 %` (`+3,77`)** | **`+16,9 / +45,3 %`** |
| `GBPUSD` | `EOM` | `POST_60m` | 64 | `+2,13` | `+0,98` | `64,06 %` | `+21,72 %` (`+1,91`) | `+2,3 / +26,7 %` |
| `GBPUSD` | `EOQ` | `POST_15m` | 23 | `+0,29` | `+0,07` | `69,56 %` | `+32,17 %` (`+1,76`) | `-24,0 / +47,8 %` |
| `GBPUSD` | `NON_EOM` | `POST_30m` | 1.367 | `+0,30` | `+1,18` | `51,69 %` | `-1,79 %` (`-0,70`) | `-1,4 / -1,9 %` |
| **`EURUSD`** | `EOM` | `POST_30m` | 61 | **`+3,58`** | **`+2,58`** | `59,02 %` | `+12,13 %` (`+1,01`) | `+42,5 / +4,7 %` |
| `EURUSD` | `EOQ` | `POST_15m` | 23 | `-0,06` | `-0,03` | `43,48 %` | `-17,39 %` (`-0,89`) | `-62,0 / -5,0 %` |
| `USDJPY` | `EOM` | `POST_15m` | 22 | `-1,48` | `-0,79` | `45,45 %` | `-13,64 %` (`-0,68`) | `— / -13,6 %` |

- **Lectura prudente:** `GBPUSD EOM POST_15m` es una pista muy llamativa (`WR 73,44 %`, `t = +3,77`, vs `NON_EOM 51,69 %`), pero tiene **`n = 64`** y el retorno lineal es bajo (`+1,75 bp`, `t = +1,04`). No escalar sin ampliar a `2007–2015` y medir en vivo el payout `PUT/CALL 15m` en fin de mes a las `16:01 UK`.

## 4. Bloque C — Order flow real CME `60 s` (`edgelab-flujo-60s-20261226`, `5–60 min`, `lat = 1 min`)

De `72` celdas (`NQ, ES, GC, 6E, 6B, 6J`), **ninguna alcanza `t >= 2,5`**. Mejores 3:
- `6E OF_ABSORPTION_FADE h=60m`: `n=226`, `WR 57,66 %`, `EV90 +9,38 % (t=+1,62)`, `ev/od +12,9 / +7,8 %`.
- `6E OF_EXHAUSTION_FADE h=60m`: `n=208`, `WR 57,64 %`, `EV90 +9,28 % (t=+1,35)`, `ev/od +18,4 / +5,8 %`.
- `6E OF_EXHAUSTION_FADE h=30m`: `n=238`, `WR 57,08 %`, `EV90 +8,03 % (t=+1,32)`, `ev/od +8,3 / +7,9 %`.
*(Sólo 1 año de `flujo_60s` [`2025-07..2026-09`]; insuficiente para habilitar una regla binaria.)*

## 5. Bloque D — Comparador «Binaria vs Lineal» (`1.238` días únicos `DESC`)

| Regla (proxy M1 + CBOE) | `n` | `/año` | WR | `pBE` | Lineal (pb, `t`) | `skew` | `EV_90` (`¼-Kelly DD`) | `EV_85` (`DD`) | `EV_80` | `EV_75` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`IBS_US2_PROXY`** | 311 | 28,3 | `55,95 %` | `78,7 %` | `+7,9` (`+0,97`) | `+0,96` | `+6,30 %` (`-23,8 %`) | `+3,50 %` (`-15,6 %`) | `+0,71 %` | `-2,09 %` |
| **`NOCHE_ARRIBA`** | 417 | 37,9 | `56,12 %` | `78,2 %` | **`-5,4`** (`-1,18`) | **`-6,12`** | **`+6,62 %`** (`-28,7 %`) | **`+3,81 %`** (`-19,3 %`) | `+1,01 %` | `-1,80 %` |
| `NOCHE_ARRIBA_MIEDO` | 162 | 14,7 | `48,77 %` | `105,1 %` | `-19,9` (`-1,83`) | `-4,39` | `-7,35 %` | `-9,78 %` | `-12,22 %` | `-14,66 %` |
| `PANICO_PROXY` | 65 | 5,9 | `55,38 %` | `80,6 %` | `+43,9` (`+1,08`) | `+0,29` | `+5,23 %` (`-11,9 %`) | `+2,46 %` (`-6,3 %`) | `-0,31 %` | `-3,08 %` |
| `SKEW_HIGH_PROXY` | 792 | 72,0 | `54,42 %` | `83,8 %` | `+0,8` (`+0,23`) | `+0,37` | `+3,40 %` (`-16,6 %`) | `+0,68 %` (`-4,3 %`) | `-2,04 %` | `-4,77 %` |
| `TESOROS_FIN_MES` | 131 | 16,4 | `51,54 %` | `94,0 %` | `+5,7` (`+1,18`) | `+0,10` | `-2,08 %` | `-4,65 %` | `-7,23 %` | `-9,81 %` |
| `YEN_PAGO` (`TO_0700`) | 150 | 37,5 | `52,00 %` | `92,3 %` | `+0,4` (`+0,19`) | `+0,47` | `-1,20 %` | `-3,80 %` | `-6,40 %` | `-9,00 %` |

- **Correlaciones entre señales diarias:** `IBS_US2` vs `NOCHE_ARRIBA` = **`-0,381`** (operan en días opuestos); `NOCHE_ARRIBA` vs `NOCHE_ARRIBA_MIEDO` = `+0,544`; `YEN_PAGO` y `TESOROS_FIN_MES` son ortogonales (`-0,09` a `+0,001`).
- **Conclusión práctica:** con los payouts reales de Deriv hoy (`74–82 %`), **ninguna** de las reglas diarias de equity de Bloque D gana en binarias salvo que el broker/exchange pague **`>= 80–85 %`** (p. ej. Kalshi `KXWTI` o futuros/lineal cuando la skewness es positiva como `IBS_US2` y `PANICO`).

---

## 6. Validación al segundo — `GBPUSD` Fix de Londres `16:00 UK EOM` (`2018–2026-09 DESC`)

Corrida en Colab CPU (`212,2 s`, `0` sesiones activas) combinando `nicolasbuttaro/edgelab-forex-s1-20261230` (`2018-01..2022-12`) + `edgelab-dukascopy-6b-gbpusd` (`2023-01..2026-09`): `1.299` ventanas `DESC` (`59` días `EOM` operables vs `1.234` `NON_EOM`), `0,0 %` empates en `EOM`, spread real `0,54–0,57 pb`. Ver `GBPUSD_EOM_SEC_RESULTADOS.json`.

| Grupo | Regla | `lat` | `h` | `n` | `WR` | Spread (pb) | Lineal neto (pb, `t`) | **`EV_90` (`t`)** | **`EV_74`** | `ea / la` (`EV_90`) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **`EOM`** | **`SHORT_FIX_1600`** | `1 / 5 / 60s` | **`1800s`** | **59** | **`69,5 %`** | `0,54–0,57` | `+1,20 / +0,96 / +0,40` (`+0,88`) | **`+32,0 %` (`+2,79`)** | **`+20,9 %`** | **`+22,9 / +44,4 %`** |
| **`EOM`** | **`FADE_PREFIX_15M`** | **`60s`** | **`900s`** | **59** | **`67,8 %`** | `0,57` | **`+2,85`** (`+2,02`) | **`+28,8 %` (`+2,47`)** | **`+18,0 %`** | **`+22,9 / +36,8 %`** |
| `EOM` | `SHORT_FIX_1600` | `5s` | `300s` | 59 | `66,1 %` | `0,54` | `+1,20` (`+1,44`) | `+25,6 %` (`+2,17`) | `+15,0 %` | `+28,5 / +21,6 %` |
| `NON_EOM` *(ctrl)* | `SHORT_FIX_1600` | `1 / 5 / 60s` | `1800s` | 1.234 | `47,2–48,5 %` | `0,56–0,58` | `-0,98 a -1,07` (`-3,69 a -3,95`) | **`-7,8 a -10,3 %`** (`-2,87 a -3,82`) | `-15,5 a -17,9 %` | neg / neg |
| `NON_EOM` *(ctrl)* | `FADE_PREFIX_15M` | `60s` | `900s` | 1.234 | `53,6 %` | `0,56` | `-0,21` (`-1,05`) | `+2,2 %` (`+0,81`) | `-6,4 %` | `+3,7 / +0,0 %` |

- **Hallazgo real:** **2.ª candidata verificada al segundo en EdgeLab para binarias** (junto a `F-TOKIO-GOTOBI-AL-SEGUNDO`): en fin de mes (`EOM`), `SHORT_FIX_1600` (`30m`) mantiene **`WR 69,5 %`** tanto entrando a `+1s` como a `+60s`, **`+20,9 %` EV teórico incluso al `74 %` PUT real de Deriv**, frente a **`47,2–48,5 %` (`EV90 -7,8 a -10,3 %`)** en días `NON_EOM` (`+21 pp` de brecha!). Falta validar en vivo el payout real `16:00 UK` de fin de mes antes de operar.

---

## 7. Comparación en vivo: Asia (`03:00 UTC`) vs Pre-Londres (`05:31 UTC`)

Capturas contra endpoints públicos documentados (`BROKER_AUDIT_LIVE.json` y `BROKER_AUDIT_LIVE_PRELONDON.json`). **Hallazgo operativo clave:** en Deriv v1 los payouts de **`15m` oscilan `±10 a ±17 pp` y hasta invierten la asimetría `CALL/PUT`** entre sesiones:

| Contrato (Deriv v1) | Asia `03:00 UTC` (`CALL / PUT`) | Pre-Londres `05:31 UTC` (`CALL / PUT`) | Δ (`CALL / PUT`) |
|---|---|---|---|
| `frxUSDJPY 15m` | `81,8 % / 76,2 %` | `88,7 % / 66,6 %` | **`+6,9 / -9,6 pp`** |
| `frxEURJPY 15m` | `81,9 % / 74,9 %` | `66,7 % / 88,3 %` | **`-15,2 / +13,4 pp`** |
| `frxGBPUSD 15m` | `78,6 % / 73,9 %` | `66,7 % / 88,2 %` | **`-11,9 / +14,3 pp`** |
| `frxEURUSD 15m` | `78,6 % / 74,7 %` | `67,6 % / 87,8 %` | **`-11,0 / +13,1 pp`** |
| `frxGBPJPY 15m` | `81,9 % / 74,0 %` | `68,4 % / 86,3 %` | **`-13,5 / +12,3 pp`** |
| `frxAUDJPY 15m` | `81,9 % / 79,0 %` | `73,9 % / 82,6 %` | `-8,0 / +3,6 pp` |
| `frxXAUUSD 15m` | `74,0 % / 65,7 %` | `62,9 % / 82,8 %` | **`-11,1 / +17,1 pp`** |
| `frxUSDJPY / EURJPY / GBPUSD 1h` | `81,8–81,9 %` / `78,6 %` | `78,5–78,7 %` (simétrico) | `0 a -3,3 pp` |

- **Kalshi v2 (`03:00 → 05:31 UTC`):** `KXINXU-26DEC31H1600` cerró spread a **`0,50/0,51` (`1¢`, `vol = 1.090`)**; `KXWTI` **`0,50/0,51` (`1¢`, `vol = 7.746`)**; `KXBTC` **`0,27/0,28` (`1¢`, `vol = 736`)**; `KXEURUSD`/`KXUSDJPY` siguen anchos (`7–10¢`, `vol = 0`).
- **Regla práctica antes de operar:** cualquier ejecución real de `USDJPY Gotobi` (`00:55 UTC`), `EURJPY Gotobi` (`00:56 UTC`) o `GBPUSD EOM` (`16:00 UK`) en Deriv **debe verificar el payout `PUT 15m` vivo en ese instante** y abortar si cae debajo del mínimo rentable.
