# Exploración E0 DESC: `e0_lag_triangular_ticks_desc_20261231`

Estado: `EXPLORACION` (**sólo `DESC` A5**, `< 2026-09-30T22:00:00Z`; **cero `REP`, cero `HOLDOUT`, cero `EMBARGO`, cero `HOLDOUT_SELLADO`**).
Fecha: `2026-12-31`
Pre-registro: [IDEAS.md](IDEAS.md) (auditado con `tools/indagar_previo.py auditar --estricto`) · Script Colab: [colab_e0_lag_triangular_desc.py](colab_e0_lag_triangular_desc.py) (`262,8 s`, `25/25` meses `DESC` `2023-03..2026-07`, `0` sesiones residuales) · Datos crudos: [E0_RESULTADOS.json](E0_RESULTADOS.json).

---

## 1. Veredicto `E0` (con cautela de ejecución real)

1. **Spot FX lineal (los 3 triángulos): `NO_REPETIR`.** En todos los umbrales y horizontes `spot_net_bps` es fuertemente negativo (`-0,295` a `-2,546 pb`): el spread del cruce se ensancha justo cuando aparece la base.
2. **`EURJPY` y `GBPJPY` en binarias: `NO_REPETIR`.** Aunque `causal_p99` muestra `EV_80` crudo positivo en `+5 s` (`+4,27 %` / `+5,86 %`), **el movimiento medio es apenas `0,14–0,15 pb`**, por lo que al restar `-0,25 pb` de penalización de strike colapsa a **`-30,22 %` / `-26,76 %`**, y con `|b|>1,5 pb` también colapsa (`-34,87 %` / `-24,36 %`).
3. **`EURGBP` `|b(t)| > 1,5 pb` (`+5 s` y `+60 s`): `PISTA_VIVA` condicional a auditoría de feed en vivo (`~10 ops/mes` DESC).**
   - En `EURGBP_exact_1s` (`n=255`, `173 d`, `|b0|=2,100 pb`): **`+60 s` revierte `+1,024 pb` (`db=-2,032 pb`, mitad cruce / mitad sintético), `WR 69,36 %`, `tie 1,28 %`, `EV_80 +26,13 %`, `EV_80_pen025 +17,96 %`, `t_cl=+3,62`** (vs placebo `+0,002 pb`, `EV_80 -10,29 %`, `pen025 -29,26 %`).
   - **Advertencia crítica de microestructura:** en esos segundos **`spr_cross` sube a `3,65 pb`** (`4×` el normal `0,936 pb`), y además **es `100 %` no operable manualmente a `+5 s`**. Antes de pensar en `REP`, hace falta (a) chequear `ea/la` (`2023–2024` vs `2025–2026`), latencia `+1 s / +2 s` y distribución de horas/noticias en `EURGBP`, y (b) confirmar que el broker de binarias no suspende/desalinea el precio en esos picos de spread.

---

## 2. Distribución física y decaimiento (`exact_1s` — `0` forward-fill)

| Triángulo | `n_sec` | `spr_med` (pb) | `|b|` `p50 / p95 / p99 / p99.9` | `> spr+0,5` | `> 3 patas` |
|---|---:|---:|---|---:|---:|
| **`EURJPY`** | `7.228.976` | `0,668` | `0,089 / 0,706 / 3,166 / 4,674` | `3,3877 %` | `2,9198 %` |
| **`GBPJPY`** | `7.127.272` | `1,065` | `0,056 / 0,275 / 1,627 / 4,561` | `1,1653 %` | `0,7248 %` |
| **`EURGBP`** | `5.444.897` | `0,936` | `0,094 / 0,359 / 0,641 / 1,055` | `0,0055 %` | `0,0009 %` |

### Eventos (`cooldown 300 s`, sin solape, `exact_1s`)

| Serie / Filtro | `n` (`días`) | `|b0|` / `spr0` | `+1s` `rc` | `+5s` `rc` / `EV80` / `pen` / `spot` | `+60s` `rc` / `EV80` / `pen` / `t80` / `spot` | `+300s` `rc` / `EV80` |
|---|---:|---|---:|---|---|---|
| **`EURGBP >1,5 bp`** | `255 (173)` | `2,100 / 3,650` | `+0,601` | `+0,908` / `+22,71 %` / **`+10,04 %`** / `-2,546` | **`+1,024`** / **`+26,13 %`** / **`+17,96 %`** / **`+3,62`** / `-1,584` | `+0,641` / `+5,07 %` |
| `EURGBP ffill15 >1,5 bp` | `259 (174)` | `2,098 / 3,656` | `+0,602` | `+0,890` / `+25,95 %` / `+11,89 %` / `-2,526` | `+0,973` / `+23,78 %` / `+13,28 %` / `+3,56` / `-1,608` | `+0,796` / `+6,87 %` |
| `EURGBP causal_p99` | `17.053 (532)` | `0,446 / 0,925` | `+0,102` | `+0,109` / `+8,30 %` / `-41,93 %` / `-0,882` | `+0,106` / `-4,54 %` / `-20,37 %` / `-4,17` / `-0,873` | `+0,093` / `-7,23 %` |
| *Placebo:* `EURGBP <=p50` | `52.966 (540)` | `0,051 / 0,905` | `+0,000` | `-0,002` / `-8,18 %` / `-63,67 %` / `-0,941` | `+0,002` / `-10,29 %` / `-29,26 %` / `-12,50` / `-0,934` | `-0,027` / `-11,57 %` |
| `EURJPY >1,5 bp` | `2.115 (222)` | `2,556 / 1,102` | `+0,343` | `+0,356` / `-3,78 %` / `-34,87 %` / `-0,950` | `+0,272` / `-5,29 %` / `-16,63 %` / `+1,07` / `-0,854` | `+0,783` / `-2,10 %` |
| `EURJPY causal_p99` | `20.419 (513)` | `0,577 / 0,594` | `+0,135` | `+0,151` / `+4,27 %` / `-30,22 %` / `-0,512` | `+0,173` / `-3,78 %` / `-15,13 %` / `-2,24` / `-0,493` | `+0,205` / `-7,56 %` |
| `GBPJPY >1,5 bp` | `1.470 (211)` | `2,249 / 1,877` | `+0,361` | `+0,514` / `+3,28 %` / `-24,36 %` / `-1,664` | `+0,096` / `-5,43 %` / `-15,39 %` / `-0,90` / `-1,786` | `+0,179` / `-0,77 %` |
| `GBPJPY causal_p99` | `23.353 (529)` | `0,436 / 1,011` | `+0,138` | `+0,144` / `+5,86 %` / `-26,76 %` / `-0,950` | `+0,165` / `-2,46 %` / `-12,74 %` / `-2,17` / `-0,929` | `+0,228` / `-6,10 %` |

*(En `EURGBP >1,5 bp`, `exact_1s` y `ffill_15s` coinciden casi idéntico: `255` vs `259` eventos — no es un artefacto de quote congelado, sino un desvío simultáneo con widening de spread a `3,65 pb`.)*

---

## 3. Auxiliar Carril C — Spreads reales `bid/ask` por hora (`DESC` `2023–2026-09`, bps)

| Símbolo | `00:00 UTC` (rollover) | `08:00 UTC` (Londres) | `13:00 UTC` | `16:00 UK` (WMR) | `08:00–17:00 UK` | `n_days` |
|---|---:|---:|---:|---:|---:|---:|
| **`GBPJPY`** | `1,280` (med `1,207`) | `1,056` (med `0,994`) | `0,987` (med `0,988`) | `0,922` (med `0,936`) | **`0,984`** (med `0,991`) | `541–542` |
| **`EURJPY`** | `0,836` (med `0,764`) | `0,696` (med `0,677`) | `0,617` (med `0,629`) | `0,543` (med `0,552`) | **`0,625`** (med `0,628`) | `541–542` |
| **`EURGBP`** | `1,225` (med `1,077`) | `1,047` (med `0,934`) | `0,913` (med `0,932`) | `0,876` (med `0,908`) | **`0,914`** (med `0,930`) | `541–543` |

*(Cerrada la deuda de medición del spread real de `GBPJPY` de Carril C: a las `08:00 UTC`, `EURJPY + GBPJPY = 1,752 pb` RT, menor que los `2,4 pb` asumidos en M1. Igualmente, `F-FX-DN-EURJPY-GBPJPY-REP` ya fue leído como `NO_CONCLUYENTE` por caída del bruto `+20,3 -> +7,2 pb`, así que no se gasta `HOLDOUT`.)*
