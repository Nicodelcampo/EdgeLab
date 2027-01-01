# E0 `DESC` A5 — Cripto multi-*venue* (`Hyperliquid` vs `Binance USDT-M`): arbitraje de *funding* y señal `DEX vs CEX`

Estado: VIGENTE (**sólo `DESC` A5 `2024-01-01 .. 2026-09-30T22:00:00Z`**; cero `REP`, cero `HOLDOUT`, cero `HOLDOUT_SELLADO`).
Frecuencia: `~5–20` entradas/mes agregadas en `23` perpetuos líquidos (`37 599` bloques `8 h` `DESC` alineados).
Lectura en dos preguntas:
- **Pregunta 1 (¿existe un diferencial real y persistente de *funding* entre `Hyperliquid` y `Binance` que sobreviva comisiones *maker* `7 bp` e incluso *taker* `19 bp`?):** **SÍ, de forma contundente (`t_day` entre `+8,3` y `+10,5` en `H = 72 h` y `7 d`).** Todas las celdas `H = 72 h / 7 d` con `thr >= 2 / 3 / 5 bp/8h` son positivas netas en `MAKER_MAKER` (`7 bp` RT), positivas en ambos tramos (`2024` y `2025–2026-09`), y **`ex3_day > 0`**. A **`H = 7 d`**, sobreviven incluso a **`TAKER_TAKER = 19 bp RT` (`+10,95` a `+40,50 bp`, `t_day = +1,98` a `+6,68`)**.
- **Pregunta 2 (¿es dinero gratis o qué falta auditar antes de gastar `REP`?):** **NO es dinero gratis — hay 3 salvedades reales obligatorias:**
  1. **Eficiencia de capital (`2×–4×` margen):** al estar largo en un *venue* y corto en otro, el capital total desplegado es al menos `2×` el nocional por pata (o `3×–4×` con colchón anti-liquidación). Por eso `+22,9 %` ann. por pata (`thr>=3, H=7d`) equivale a **`~5,7–11,5 %` ann. sobre capital total**, y en `2025–2026-09` bajó a la mitad (`+17,83 bp` en `7 d` = `~9,3 %` ann./pata → `~4,6 %` a `2×` margen, *salvo* que se filtre `thr >= 5 bp` o se use *leverage*/rebates *maker*).
  2. **Riesgo de base real (`mark_HL - mark_BN`) no medido aún:** acá se sumó como proxy la variación de `hl_prem` (`sd_basis = 7,5–13,0 bp`, que ayudó `+2 a +6 bp` por reversión). Falta medir el PnL exacto de las **dos patas de precio** (`mark_HL` vs `mark_BN`), slippage real en libro y riesgo de ADL/rebalanceo de margen entre *venues*.
  3. **Bono *cross-sectional* (`2A-2`):** `HL_MINUS_BN_FUNDING_24H MOM_LONG_HIGH` rinde **`+13,26 bp/día` bruto (`Sh = +1,04`, `t = +1,27`, `24/25 = +17,24 / +10,71 bp`)**, consistente pero aún sin potencia en `23` monedas; necesita ampliarse a `50–100` perpetuos antes de pensar en `REP`.

Ejecución local HTTP JSON (`936,4 s`, cero Colab; cache crudo fuera del repo en `scratch/hl_binance_cache/`). `23/25` monedas completadas (`SUI` e `INJ` omitidas por `HTTP 429`).
Artefactos: [IDEAS.md](IDEAS.md), [e0_hl_binance_funding_desc.py](e0_hl_binance_funding_desc.py), [E0_RESULTADOS.json](E0_RESULTADOS.json).

---

## 1. Distribución real de `|HL_8h - Binance_8h|` (`37 599` bloques `DESC`)
- Mediana: **`0,587 bp`** · Media: `1,122 bp` · `p75`: `1,316 bp` · `p90`: **`2,653 bp`** · `p95`: **`4,116 bp`**.
- `% >= 3 bp/8h`: **`8,35 %`** · `% >= 5 bp/8h`: **`3,45 %`** · `% >= 10 bp/8h`: `0,50 %`.
- `|hl_premium|`: mediana `4,046 bp`, `p75 5,936 bp`, `p90 8,607 bp`.

---

## 2. Bloque `2A-1` — Arbitraje delta-neutral de *funding* (`HL` vs `Binance`)

| Umbral | Hold | `ops` (`días`) | Bruto (`% ann/pata`) | `Z2` (`2 bp`) | **`M7` (`7 bp`)** | **`t_day` (`M7`)** | `ex3` (`M7`) | `T19` (`19 bp`) | `M7 + basis` (`t`) | `2024 / 2025–26` (`M7`) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `>= 2 bp` | `24 h` | `1 906` (`411`) | `+7,96` (`+29,1 %`) | `+5,96` | `+0,96` | `-5,43` | `-1,53` | `-11,04` | `+2,86` (`+0,49`) | `+2,10 / -1,95` |
| `>= 2 bp` | `72 h` | `979` (`363`) | `+17,30` (`+21,1 %`) | `+15,30` | **`+10,30`** | **`+9,14`** | `+5,94` | `-1,70` | `+13,15` (`+12,78`) | `+14,04 / +3,30` |
| `>= 2 bp` | `7 d` | `624` (`292`) | `+29,95` (`+15,6 %`) | `+27,95` | **`+22,95`** | **`+8,85`** | `+14,18` | **`+10,95`** | `+26,74` (`+10,91`) | `+31,54 / +9,93` |
| `>= 3 bp` | `24 h` | `1 068` (`249`) | `+10,38` (`+37,9 %`) | `+8,38` | `+3,38` | `+1,54` | `+0,51` | `-8,62` | `+6,04` (`+5,50`) | `+4,11 / -0,20` |
| **`>= 3 bp`** | **`72 h`** | `553` (`208`) | **`+24,26` (`+29,5 %`)** | `+22,26` | **`+17,26`** | **`+10,46`** | **`+11,17`** | `+5,26` | **`+20,91` (`+13,15`)** | **`+19,65 / +8,09`** |
| **`>= 3 bp`** | **`7 d`** | `362` (`181`) | **`+43,88` (`+22,9 %`)** | `+41,88` | **`+36,88`** | **`+9,87`** | **`+26,43`** | **`+24,88`** | **`+41,21` (`+11,92`)** | **`+42,73 / +17,83`** |
| `>= 5 bp` | `24 h` | `422` (`125`) | `+14,34` (`+52,3 %`) | `+12,34` | `+7,34` | `+3,35` | `+4,00` | `-4,66` | `+10,79` (`+5,06`) | `+8,17 / +0,08` |
| **`>= 5 bp`** | **`72 h`** | `239` (`102`) | **`+31,77` (`+38,6 %`)** | `+29,77` | **`+24,77`** | **`+8,34`** | **`+20,99`** | **`+12,77`** | **`+30,39` (`+10,12`)** | **`+27,03 / +11,14`** |
| **`>= 5 bp`** | **`7 d`** | `169` (`83`) | **`+59,50` (`+31,0 %`)** | `+57,50` | **`+52,50`** | **`+8,83`** | **`+44,09`** | **`+40,50`** | **`+58,30` (`+10,47`)** | **`+57,71 / +25,10`** |

*(Nota: los retornos están en `bps` por nocional de pata; en capital total desplegado con margen en 2 *venues*, dividir por `2×` a `4×`. La compresión `2024 → 2025–26` es ~`50 %`.)*

---

## 3. Bloque `2A-2` — Señal *cross-sectional* direccional (`TOP5 vs BOT5`, `24 h`, `d = 545`)

| Señal | Modo | Bruto (`bp/d`) | `Sh` bruto | `t` bruto | `net7` | `net19` | `2024 / 2025–26` (bruto) |
|---|---|---:|---:|---:|---:|---:|---:|
| **`HL_MINUS_BN_FUNDING_24H`** | **`MOM_LONG_HIGH`** | **`+13,26`** | **`+1,04`** | `+1,27` | **`+6,26`** | `-5,74` | **`+17,24 / +10,71`** |
| `HL_MINUS_BN_FUNDING_24H` | `CONTRA_SHORT_HIGH` | `-13,26` | `-1,04` | `-1,27` | `-20,26` | `-32,26` | `-17,24 / -10,71` |
| `HL_PREMIUM_24H` | `MOM_LONG_HIGH` | `+0,40` | `+0,03` | `+0,04` | `-6,60` | `-18,60` | `+7,61 / -4,22` |

---

## 4. Próximo paso recomendado (`PISTA_VIVA`, **NO** gastar `REP` todavía)
1. **Validar ejecución real en `DESC` antes de `PREREGISTRO_REP`:**
   - Descargar `markPrice` real de **ambos** *venues* (`Hyperliquid` candles + `Binance` mark klines) para medir el **PnL exacto de la pata de base** (no sólo el proxy `hl_prem`), truncar salidas estrictamente dentro de `DESC`, e incluir **retorno sobre capital total (`ROE` con `2×` y `3×` margen)**.
   - Ampliar el universo de `23` a **`60–100` perpetuos comunes** (con `sleep` más suave para evitar `429`), lo cual también dará potencia real a la pista `2A-2` (`MOM_LONG_HIGH`, `Sh +1,04`).
2. **Evaluar sumar `Lighter` (`0 bps` maker) / `Bybit`** para comprimir la fricción de `7 bp` a `0–3 bp`.

---

## 5. Frente 2B — Pata real `mark_HL - mark_BN`, `ROE` (`2×`/`3×` margen) y réplica `HL vs Bybit` (`DESC` A5 estricto)

Artefactos: [e0_hl_bn_2b_desc.py](e0_hl_bn_2b_desc.py), [E0_2B_REAL_BASIS.json](E0_2B_REAL_BASIS.json) (`222,4 s`, entrada **y** salida truncadas estrictamente dentro de `DESC` A5, `23` monedas, spread en vivo `Binance BTCUSDT = 0,020 bp`). *Nota: `mainnet.zklighter.elliot.xyz` no resolvió DNS en esta red.*

### 5.1 `HL vs Binance` con **pata real de precio `mark_HL - mark_BN`**

| Umbral | Hold | `ops` (`d`) | `fund` (`bp`) | **`px_leg` (`sd`, `p5`)** | **`M7` (`7 bp`)** | **`t_day`** | `ex3` | `T19` | **`ROE 2× / 3×`** | `2024 / 2025–26` (`M7`) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `>= 2 bp` | `72 h` | `935` (`346`) | `+17,14` | `+2,47` (`10,36`, `-13,60`) | **`+12,61`** | `+10,28` | `+8,24` | `+0,61` | `+7,7 % / +5,1 %` | `+16,62 / +5,23` |
| `>= 2 bp` | `7 d` | `556` (`257`) | `+30,23` | `+2,79` (`10,28`, `-14,16`) | **`+26,02`** | `+9,50` | `+17,00` | `+14,02` | `+6,8 % / +4,5 %` | `+34,78 / +12,93` |
| **`>= 3 bp`** | **`72 h`** | `528` (`202`) | `+23,70` | **`+1,90`** (`10,66`, `-15,41`) | **`+18,60`** | **`+10,75`** | **`+13,26`** | `+6,60` | **`+11,3 % / +7,5 %`** | **`+21,17 / +9,28`** |
| **`>= 3 bp`** | **`7 d`** | `326` (`164`) | `+41,14` | **`+2,77`** (`11,13`, `-14,36`) | **`+36,90`** | **`+9,82`** | **`+27,65`** | **`+24,90`** | **`+9,6 % / +6,4 %`** | **`+41,85 / +21,44`** |
| **`>= 5 bp`** | **`72 h`** | `224` (`98`) | `+30,56` | **`+3,58`** (`13,66`, `-17,79`) | **`+27,14`** | **`+8,66`** | **`+24,64`** | **`+15,14`** | **`+16,5 % / +11,0 %`** | **`+29,20 / +15,65`** |
| **`>= 5 bp`** | **`7 d`** | `152` (`75`) | `+53,30` | **`+3,93`** (`13,45`, `-16,47`) | **`+50,23`** | **`+8,38`** | **`+44,68`** | **`+38,23`** | **`+13,1 % / +8,7 %`** | **`+54,60 / +29,08`** |

- **La pata real de base (`mark_HL - mark_BN`) *SUMA* `+1,90` a `+3,93 bp` en las 6 celdas** (el *venue* con *funding* más alto entra con ligera prima y converge hacia el otro), con cola `p5` contenida (`-13,6` a `-17,8 bp`).
- **Incluso con `3×` de margen total (colchón anti-liquidación incluido), `thr >= 3/5 bp` supera claramente la tasa libre de riesgo (`4,5 %`)**: **`+6,4 %` a `+11,0 %` ann. neto `M7` (`+9,6 %` a `+16,5 %` a `2×`)**.

### 5.2 Réplica independiente en **`HL vs Bybit`** *(sólo pata de funding)*

| Umbral | Hold | `ops` (`d`) | `fund` (`bp`) | **`M7` (`7 bp`)** | **`t_day`** | `ex3` | `T19` | `ROE 2× / 3×` | `2024 / 2025–26` (`M7`) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `>= 3 bp` | `72 h` | `444` (`194`) | `+20,99` | **`+13,99`** | **`+11,31`** | `+10,30` | `+1,99` | `+8,5 % / +5,7 %` | `+16,71 / +7,67` |
| `>= 3 bp` | `7 d` | `293` (`161`) | `+35,42` | **`+28,42`** | **`+10,27`** | `+22,32` | `+16,42` | `+7,4 % / +4,9 %` | `+34,93 / +15,65` |
| `>= 5 bp` | `72 h` | `162` (`84`) | `+28,03` | **`+21,03`** | **`+11,19`** | `+18,65` | `+9,03` | `+12,8 % / +8,5 %` | `+24,77 / +9,21` |
| `>= 5 bp` | `7 d` | `115` (`68`) | `+48,78` | **`+41,78`** | **`+10,10`** | `+37,56` | `+29,78` | `+10,9 % / +7,3 %` | `+49,23 / +22,46` |

### 5.3 Veredicto Frente 2B: **`LISTA PARA PREREGISTRO_REP` (espera OK explícito de Nico)**
- **Supera los 4 criterios de `IDEAS.md`** tanto en `HL vs Binance` (con base real) como en `HL vs Bybit`, y tanto en `2024` como en `2025–2026-09`.
- **Siguiente paso:** pedir autorización explícita de Nico para redactar `PREREGISTRO_REP.md` y correr la **lectura única congelada de `REP` A5** (`thr >= 3 bp / H = 72 h` y `thr >= 3 bp / H = 7 d`, **`HL vs Binance`**, pata real `mark_HL - mark_BN`, **`CERO HOLDOUT`**).
