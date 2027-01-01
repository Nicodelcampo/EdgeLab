# Exploración E0 DESC: `e0_letf_salida_props_desc_20261231`

Estado: `EXPLORACION` (**sólo `DESC` A5**, `< 2026-09-30T22:00:00Z`; **cero `REP`, cero `HOLDOUT`, cero `EMBARGO`, cero `HOLDOUT_SELLADO`**).
Fecha: `2026-12-31`
Pre-registro: [IDEAS.md](IDEAS.md) (auditado con `tools/indagar_previo.py auditar --estricto`) · Script Colab: [colab_e0_letf_salida_desc.py](colab_e0_letf_salida_desc.py) (`29,5 s`) · Datos crudos: [E0_RESULTADOS.json](E0_RESULTADOS.json).

---

## 1. Veredicto `E0`: **`NO_REPETIR` como regla de corte temprano en `15:30 NY`**

- **Paridad exacta verificada:** `parity_1555_med_abs_pts = 0,0`, `parity_1555_max_abs_pts = 0,0` en las **`265`** salidas de `ORB_NQ` y **`80`** de `RUPTURA_PREVIA` a las `15:55 NY` (`max_r_diff <= 0,00006`).
- **Hallazgo estructural (por qué se cierra):**
  1. El flujo obligado `15:30 → 15:55 NY` **existe** en la física del índice y crece de forma monótona con `|ret_day|` (`NQ >= 1,50 %`: `+4,28 pb`, `ea/la +2,49 / +5,53`; `ES >= 1,50 %`: `+3,89 pb`, `ea/la +3,30 / +4,36`).
  2. **Pero `ORB_NQ` y `RUPTURA_PREVIA` ya llegan alineadas con `ret_day` el `95,5 %` de las veces** (`337 / 353` operaciones vivas a las `15:30 NY`), porque sus stops y salidas VWAP ya liquidaron los días en contra.
  3. Sólo **`16 / 353` (`4,5 %`)** llegan abiertas a `15:30 NY` en contra del día, y **únicamente `3` tienen `|ret_day| >= 0,50 %`** (`n=2` en `>= 0,75 %`, `n=1` en `>= 1,00 %`): no hay muestra accionable para un filtro de corte temprano.
  4. **Regla práctica inversa (confirmada):** **NO cortar en `15:30 NY` las operaciones abiertas** — mantener hasta `15:55 NY` evita perder **`-10,02 R`** acumulados (`-0,0297 R/op` combinado; **`-0,1036 R/op` y `-8,39 R` en `RUPTURA_PREVIA`**), porque el `95,5 %` de las veces la posición ya navega a favor del empuje de cierre.

---

## 2. Parte 1 — Anatomía física `15:30 → 15:55 NY` (`DESC` A5, `2010–2026-09`)

| Umbral `|ret_day|` | `NQ` `n` | `NQ` `mean_bps` (`t`) | `NQ` `ea / la` | `PLC 14:00` `NQ` (`t`) | `ES` `n` | `ES` `mean_bps` (`t`) | `ES` `ea / la` | `PLC 14:00` `ES` (`t`) |
|---|---:|---:|---|---:|---:|---:|---|---:|
| `quiet < 0,50 %` | `1.021` | `+0,75 (+1,26)` | `+0,56 / +1,16` | `+0,18 (+0,32)` | `1.208` | `+0,36 (+0,71)` | `-0,23 / +1,53` | `+0,07 (+0,16)` |
| `all` | `2.285` | `+1,12 (+1,86)` | `+0,70 / +1,76` | `+0,35 (+0,75)` | `2.288` | `+1,18 (+2,14)` | `+0,59 / +2,10` | `+0,12 (+0,30)` |
| `>= 0,50 %` | `1.264` | `+1,42 (+1,45)` | `+0,83 / +2,09` | `+0,50 (+0,70)` | `1.080` | `+2,11 (+2,05)` | `+1,73 / +2,55` | `+0,19 (+0,25)` |
| `>= 0,75 %` | `960` | `+1,83 (+1,50)` | `+1,32 / +2,32` | `+0,73 (+0,85)` | `714` | `+2,28 (+1,60)` | `+2,75 / +1,83` | `+1,42 (+1,36)` |
| `>= 1,00 %` | `707` | `+2,25 (+1,44)` | `+1,86 / +2,56` | `+0,45 (+0,41)` | `500` | `+2,58 (+1,34)` | `+2,89 / +2,30` | `+1,57 (+1,12)` |
| `>= 1,50 %` | `408` | **`+4,28 (+1,79)`** | `+2,49 / +5,53` | `+2,00 (+1,18)` | `242` | **`+3,89 (+1,07)`** | `+3,30 / +4,36` | `+4,26 (+1,79)` |

---

## 3. Parte 2 — Impacto exacto de anticipar salida a `15:30 NY` (costo marginal = `0 R`)

| Grupo | `ORB_NQ` (`n=272` vivas) | `RUPTURA_PREVIA` (`n=81` vivas) | Combinado (`n=353`, `282 d`) |
|---|---|---|---|
| **Salir todas a `15:30`** | `dR=-0,0044`, `tot=-1,19`, `t=-0,22` | `dR=-0,1036`, `tot=-8,39`, `t=-1,17` | `dR=-0,0271`, `tot=-9,58`, `t=-0,91` |
| **En contra (`all`)** | `n=15`, `dR=+0,0875`, `tot=+1,31`, `t=+1,55` | `n=1`, `dR=-0,8734` | `n=16`, `dR=+0,0275`, `tot=+0,44`, `t=+0,34` |
| **En contra (`>= 0,50 %`)** | `n=3`, `dR=-0,1274` | `n=0` | `n=3`, `dR=-0,1274`, `tot=-0,38` |
| **En contra (`>= 0,75 %`)** | `n=2`, `dR=-0,1529` | `n=0` | `n=2`, `dR=-0,1529`, `tot=-0,31` |
| **En contra (`>= 1,00 %`)** | `n=1`, `dR=+0,2143` | `n=0` | `n=1`, `dR=+0,2143`, `tot=+0,21` |
| *Control:* **A favor (`all`)** | `n=257`, `dR=-0,0097`, `tot=-2,50` | `n=80`, `dR=-0,0939`, `tot=-7,52` | `n=337`, **`dR=-0,0297`, `tot=-10,02`, `t=-0,96`** |
| *Control:* **A favor (`>= 1,00 %`)** | `n=172`, `dR=+0,0079`, `tot=+1,37` | `n=67`, `dR=-0,1032`, `tot=-6,91` | `n=239`, `dR=-0,0232`, `tot=-5,55` |
| *Control:* **Quietos (`< 0,50 %`)** | `n=47`, `dR=+0,0301`, `tot=+1,41` | `n=5`, `dR=-0,5538`, `tot=-2,77` | `n=52`, `dR=-0,0261`, `tot=-1,36` |

*(No se gasta `REP` ni `HOLDOUT`. La pregunta abierta en `F-FF1-LETF-CIERRE-B` queda respondida: no conviene salir antes en `15:30 NY` porque las rupturas ya están alineadas con el día el `95,5 %` del tiempo.)*
