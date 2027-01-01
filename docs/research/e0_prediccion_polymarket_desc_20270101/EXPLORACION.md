# E0 `DESC` A5 — Mercados de predicción (`Polymarket` / `Kalshi`): spreads reales, FLB y reversión de shocks `24 h`

Estado: VIGENTE (**sólo `DESC` A5 `< 2026-09-30T22:00:00Z`** para toda calibración/retorno; cero `REP`, cero `HOLDOUT`, cero `HOLDOUT_SELLADO`).
Frecuencia: `~10–15` eventos/shocks por mes en el universo liquidado (`598/600` mercados `DESC` con serie diaria `data-api.polymarket.com/v2/prices-history`).
Lectura en dos preguntas:
- **Pregunta 1 (¿existen *favorite-longshot bias* o reversión de shocks `24 h` explotables *taker* en los `600` mercados más líquidos de Polymarket?):** **NO.**
  - **En `FLB` (`H = 7d, 3d, 1d`):** los `600` mercados más líquidos (`\$7,1M–\$1,53B`) **no** muestran sobrepago sistemático de *longshots*; de hecho en `H = 7d` *fade longshots* (`<= 0,15`) **pierde `-9,77 %` neto (`t_ev = -2,88`)** porque los *longshots* `0,02–0,10` ganaron `15,1 %` contra `5,0 %` implícito (`+10,12 pp`, `t = +2,40`). En `H = 3d` y `1d`, `FLB_ALL` da `-0,23 %` y `-0,77 %` netos. `BUY_FAV_GE85` es `n = 18..22` con `ex3 < 0` en los 3 horizontes (`t_ev` entre `-0,75` y `+0,30`).
  - **En shocks `24 h` (`|Δp| >= 15 ¢`, `n = 210` en `100` eventos):** el bruto es positivo y estable en ambos sub-períodos (`h = 1d`: **`+1,91 ¢`**, `t_ev = +1,37`, `ea/la = +1,35 / +0,74 ¢` neto `1×`), pero el spread *taker* (`1,0 ¢` RT) se come más de la mitad (`net1x = +0,91 ¢`, `t_ev = +0,77`, `ex3 = -0,41 ¢`; `net2x = -0,09 ¢`).
- **Pregunta 2 (¿qué aprendimos sobre dónde SÍ puede haber ventaja en predicción?):** **El top-`600` (`> \$7M` de volumen) ya está profesionalizado (`spread mediano = 1,0 ¢`).** En cambio, **Kalshi no-MVE** muestra spreads medianos de **`3,0 ¢` (`mid = 4,0 ¢`, `p75 = 8,25 ¢`, `p90 = 9,0 ¢`)**. El próximo E0 de predicción **no** debe repetir FLB *taker* en mega-mercados de Polymarket, sino enfocarse en: (a) **mercados medianos/chicos (`\$50K–\$1M`) + órdenes *maker* pasivas** (capturando el spread en vez de pagarlo en shocks `24 h`), y (b) **desacople *cross-venue* en vivo `Polymarket` vs `Kalshi` vs futuros CME**.

Ejecución local HTTP JSON (`76,0 s`, cero Colab; cache crudo fuera del repo en `scratch/polymarket_cache/`).
Artefactos: [IDEAS.md](IDEAS.md), [e0_polymarket_desc.py](e0_polymarket_desc.py), [E0_RESULTADOS.json](E0_RESULTADOS.json).

---

## 1. Bloque A — Microestructura real en vivo (sin PnL)

| Venue | Muestra (`0,05 <= mid <= 0,95`) | Spread mediano | Media | `p75` | `p90` | Profundidad mediana top bid / ask (`USD`) |
|---|---:|---:|---:|---:|---:|---|
| **Polymarket CLOB** | `31` (de top `60` `vol24h`) | **`1,0 ¢`** | `1,24 ¢` | `1,0 ¢` | `2,0 ¢` | `\$634` / `\$556` *(Fed/macro: `\$67K / \$120K`)* |
| **Kalshi no-MVE** | `15` (`vol24 >= 50`) | **`3,0 ¢`** *(mid `4,0 ¢`)* | `4,01 ¢` | `5,75 ¢` | `9,0 ¢` | No expuesto en listado resumen |

*Costos usados en Bloques B y C:* `tail_half_spread = 0,50 ¢` (`1×`), `mid_rt_spread = 1,00 ¢` (`1×`).

---

## 2. Bloque B — Calibración y *Favorite-Longshot Bias* (`598` mercados `DESC`, `244` eventos)

### 2.1 Estrategias explícitas (`BUY_FAV >= 0,85` y `FADE_LNG <= 0,15`)

| Estrategia | `n` (`ev`) | `hold_d` | `ROI` bruto | `net1×` (`2×`) | **`t_ev` (`1×`)** | `ex3_ev` | `ann_ex_rf` | `<=2024 / >=2025` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `FLB_ALL_H7D` | `102` (`63`) | `7,34` | `-7,12 %` | `-7,61 %` (`-8,10 %`) | **`-2,75`** | `-16,28 %` | `-382,9 %` | `-24,2 / -4,3 %` |
| `BUY_FAV_GE85_H7D` | `18` (`17`) | `7,54` | `+3,00 %` | `+2,44 %` (`+1,89 %`) | `+0,30` | `-1,15 %` | `+113,7 %` | `+8,3 / +0,8 %` |
| `FADE_LNG_LE15_H7D` | `84` (`57`) | `7,30` | `-9,29 %` | `-9,77 %` (`-10,24 %`) | **`-2,88`** | `-18,41 %` | `-492,8 %` | `-34,2 / -5,3 %` |
| `FLB_ALL_H3D` | `100` (`57`) | `3,38` | `+0,30 %` | `-0,23 %` (`-0,75 %`) | `-1,00` | `-5,08 %` | `-29,6 %` | `-7,2 / +1,2 %` |
| `BUY_FAV_GE85_H3D` | `22` (`21`) | `3,45` | `-4,11 %` | `-4,62 %` (`-5,12 %`) | `-0,75` | `-8,04 %` | `-493,4 %` | `-22,2 / +5,4 %` |
| `FADE_LNG_LE15_H3D` | `78` (`44`) | `3,36` | `+1,54 %` | `+1,00 %` (`+0,48 %`) | `-0,51` | `-3,25 %` | `+104,5 %` | `+6,0 / +0,3 %` |
| `FLB_ALL_H1D` | `92` (`50`) | `1,39` | `-0,25 %` | `-0,77 %` (`-1,29 %`) | `+0,10` | `-0,72 %` | `-205,9 %` | `+5,7 / -1,7 %` |
| `BUY_FAV_GE85_H1D` | `20` (`20`) | `1,43` | `+1,40 %` | `+0,86 %` (`+0,33 %`) | `+0,16` | `-1,87 %` | `+214,5 %` | `+5,6 / -0,7 %` |
| `FADE_LNG_LE15_H1D` | `72` (`39`) | `1,38` | `-0,70 %` | `-1,22 %` (`-1,74 %`) | `-0,02` | `-1,37 %` | `-326,8 %` | `+5,7 / -2,0 %` |

### 2.2 Curva de calibración destacada (`H = 7d` y `H = 1d`)
- **`H = 7d` (`n = 212`):** `0,02–0,10`: `avg 5,0 %` vs `real 15,1 %` (`+10,12 pp, t=+2,40`); `0,35–0,65`: `51,4 %` vs `63,3 %` (`+11,90 pp, t=+1,93`); `0,90–0,98` (`n=8`): `95,0 %` vs `100 %` (`+5,04 pp`).
- **`H = 1d` (`n = 211`):** `0,65–0,80` (`n=20`): `71,4 %` vs `90,0 %` (`+18,65 pp, t=+2,83`); `0,90–0,98` (`n=11`): `95,2 %` vs `100 %` (`+4,84 pp`). *(Sin regla fija ni potencia suficiente para extraer FLB robusto.)*

---

## 3. Bloque C — Reversión de shocks `24 h` (`|Δp| >= 15 ¢`, `p ∈ [0,15, 0,85]`, `vol >= \$250K`)

| Horizonte | `n` (`ev`) | Bruto (`¢`) | `net1×` (`¢`) | `net2×` (`¢`) | `t_ev` bruto / `1×` | `ex3_ev` (`1×`) | `<=2024 / >=2025` (`1×`) |
|---|---:|---:|---:|---:|---:|---:|---:|
| **`h = 1 d`** | `210` (`100`) | **`+1,91 ¢`** | `+0,91 ¢` | `-0,09 ¢` | `+1,37 / +0,77` | `-0,41 ¢` | `+1,35 / +0,74 ¢` |
| **`h = 3 d`** | `210` (`100`) | `+1,77 ¢` | `+0,77 ¢` | `-0,23 ¢` | `+0,77 / +0,30` | `-1,15 ¢` | `+2,00 / +0,30 ¢` |

---

## 4. Conclusión y próximo paso dentro de Frente 1
1. **Cerrar (`NO_REPETIR`):** FLB *taker* y reversión *taker* de shocks `24 h` en el **top-`600` (`> \$7M`)** de Polymarket.
2. **Qué SÍ sigue vivo dentro de Frente 1 (y qué no repetir):**
   - **No** buscar arbitraje *taker* en mercados mega-líquidos de `1 ¢` spread.
   - **Sí** probar (a) **tier mediano (`\$50K–\$1M`) + ejecución *maker*** (en los shocks `24 h` hay `+1,91 ¢` brutos consistentes en `<=2024` y `>=2025`), y (b) **Kalshi no-MVE (`3–9 ¢` spread)** y **desacople en vivo `Polymarket` vs `Kalshi` vs CME**.

---

## 5. Frente 1B — Tier mediano (`\$50K–\$1M`) y comparación *maker* `0 ¢` vs *taker* (`DESC` A5)

Artefactos: [e0_polymarket_midtier_desc.py](e0_polymarket_midtier_desc.py), [E0_MIDTIER_RESULTADOS.json](E0_MIDTIER_RESULTADOS.json) (`78,4 s`, `454/458` series `v2`, `380` eventos; tope de paginación Gamma `offset = 2000 → HTTP 422`).

### 5.1 Spread real en vivo (`\$10K <= vol24h <= \$150K`, `n = 60` inciertos)
- **Spread mediano:** sigue siendo **`1,0 ¢`** (`p75 = 1,0 ¢`, `p90 = 2,0 ¢`; media **`2,07 ¢`**, en zona media `2,90 ¢`). Profundidad mediana top bid/ask: **`\$254,50 / \$227,50`**.

### 5.2 FLB tier mediano (*maker* `0 ¢` vs *taker* `0,5 ¢` entrada)

| Estrategia | `n` (`ev`) | `maker 0 ¢` | `t_ev` maker | `ex3` maker | `taker 1×` (`2×`) | `t_ev` `1×` | `<=2024 / >=2025` (`1×`) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `FLB_ALL_H7D` | `119` (`99`) | `-1,99 %` | `-0,88` | `-3,31 %` | `-2,51 %` (`-3,03 %`) | `-1,06` | `-1,04 / -2,74 %` |
| `BUY_FAV_GE85_H7D` | `20` (`20`) | `+2,49 %` | `+0,45` | `+0,47 %` | `+1,94 %` (`+1,40 %`) | `+0,36` | `+7,75 / -0,55 %` |
| `FADE_LNG_LE15_H7D` | `99` (`80`) | `-2,90 %` | `-1,07` | `-4,59 %` | `-3,41 %` (`-3,92 %`) | `-1,23` | `-6,32 / -3,09 %` |
| `FLB_ALL_H3D` | `156` (`135`) | **`-6,52 %`** | **`-2,43`** | `-8,12 %` | `-7,02 %` (`-7,51 %`) | **`-2,61`** | `-5,49 / -7,20 %` |
| `BUY_FAV_GE85_H3D` | `31` (`30`) | `-5,71 %` | `-0,68` | `-6,65 %` | `-6,22 %` (`-6,73 %`) | `-0,77` | `+9,98 / -11,86 %` |
| `FADE_LNG_LE15_H3D` | `125` (`106`) | **`-6,72 %`** | **`-2,35`** | `-9,09 %` | `-7,21 %` (`-7,70 %`) | **`-2,50`** | `-19,23 / -6,28 %` |
| `FLB_ALL_H1D` | `141` (`117`) | `-3,49 %` | `-1,38` | `-4,50 %` | `-4,00 %` (`-4,51 %`) | `-1,56` | `+2,21 / -5,03 %` |
| `BUY_FAV_GE85_H1D` | `26` (`25`) | `-0,90 %` | `+0,20` | `-1,07 %` | `-1,43 %` (`-1,96 %`) | `+0,09` | `+8,62 / -5,90 %` |
| `FADE_LNG_LE15_H1D` | `115` (`93`) | `-4,07 %` | `-1,53` | `-5,88 %` | `-4,58 %` (`-5,08 %`) | `-1,69` | `-2,07 / -4,87 %` |

### 5.3 Shocks `24 h` tier mediano (`|Δp| >= 15 ¢`, *maker* `0 ¢` vs *taker* `1,0 ¢`)

| Horizonte | `n` (`ev`) | `maker 0 ¢` | `t_ev` maker | `ex3` maker | `taker 1×` (`t_ev`) | `taker 2×` (`t_ev`) | `<=2024 / >=2025` (maker) |
|---|---:|---:|---:|---:|---:|---:|---:|
| **`h = 1 d`** | `180` (`96`) | `+3,55 ¢` | `+0,51` | **`-0,39 ¢`** | `+2,55 ¢` (`-0,18`) | `+1,55 ¢` (`-0,86`) | `+5,23 / +3,02 ¢` |
| **`h = 3 d`** | `178` (`94`) | `+4,08 ¢` | `+0,53` | **`-0,78 ¢`** | `+3,08 ¢` (`+0,14`) | `+2,08 ¢` (`-0,26`) | `+3,69 / +4,21 ¢` |

### 5.4 Veredicto Frente 1B: **`NO_REPETIR` FLB ni shocks diarios en Polymarket (`top-600` y `tier mediano`)**
- En **`1 052` mercados resueltos** (`top-600` + `454` medianos), el **FLB no existe ni como *maker* `0 ¢`** — vender *longshots* (`<= 0,15`) pierde de forma repetida (`H=3d` `-6,72 %, t=-2,35`).
- En shocks `24 h` medianos, el promedio por operación sube (`+3,55 / +4,08 ¢`), pero **no sobrevive ni clusterización por evento ni `ex3`** (`t_ev_maker = +0,51 / +0,53`, `ex3 < 0`).
- **Único ángulo remanente en Frente 1:** **Kalshi no-MVE (`3–9 ¢` spread)** o **arbitraje en vivo *cross-venue* (`Polymarket` vs `Kalshi` vs CME)**, con colector de libros en tiempo real.
