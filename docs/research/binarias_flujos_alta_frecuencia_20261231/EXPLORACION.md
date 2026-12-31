# Exploración — `binarias_flujos_alta_frecuencia_20261231` (`>= 4 ops/mes`, ticks reales de 6 pares)

Estado: `EXPLORACION` (**sólo `DESC` A5**, `< 2026-09-30T22:00:00Z`; **cero `REP`, cero `HOLDOUT`, cero `HOLDOUT_SELLADO`**).
Fecha: `2026-12-31`
Pre-registro: [IDEAS.md](IDEAS.md) (`Encaje: cuenta=intradia_prop; ops_mes=15; ops_rep=300; potencia_rep=0.75; bruto_sd=0.25`) · Script reproducible: [colab_binarias_alta_frec_desc.py](colab_binarias_alta_frec_desc.py) · Artefacto crudo: [RESULTADOS.json](RESULTADOS.json).

**Cobertura `DESC` real cargada (incluye Tanda 2 `GBPJPY` y `EURGBP`):**
- `USDJPY`: `1 607` días `tok` / `1 603` `pm` (`2016–2026-09`)
- `EURUSD` y `GBPUSD`: `1 299` días `pm` (`2018–2026-09`)
- `EURJPY`, `GBPJPY`, `EURGBP`: `541–543` días (`2023–2026-09`)
- **Control de multiplicidad global (`max_null`, `10 000` permutaciones `sign-flip` agrupadas por día):** `K = 144` celdas primarias, `D = 1 212` días unión, **`q95 = 3,386`**, **`q99 = 3,878`**, **`22` sobrevivientes `> q95`**.

---

## 1. **`M2_WMR_DAILY_PREFIX_REVERSAL_TICKS`** *(HALLAZGO PRINCIPAL — `17,5 ops/mes`, `5/5` pares positivos)*

**Regla estrictamente causal:** en el fix diario **`WMR 16:00 UK`**, si `|ret 15:45:00 → 15:59:55 UK| > rolling_60d_p75` (`shift(1)` estricto), entrar **`FADE_PREFIX`** a las `16:01:00 UK` (`lat = 60 s`) por `h = 300 s` (`16:01 → 16:06 UK`).
**Por qué funciona (sin lookahead):** la ventana de fijación `WM/Refinitiv` concentra órdenes hasta `16:00:30–16:01:00 UK`; entrar a `16:01:00 UK` captura el rebote inmediato al agotarse el flujo forzado (a `lat = 5 s` ya da `WR = 58,0 %`, `t_cl = +4,07`; a `lat = 60 s` salta a `WR = 62,6 %`, `t_cl = +7,31`).

| Celda (`DESC` A5, `L60`, `H300`) | `n` (`ops/m`) | `WR` (`tie`) | `EV_80` | `EV_90` | `t_cl` (`p_max`) | Spot `raw` | Spot `+\$5/L` | Spot `cons` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **`M2_WMR_FADE_BASKET`** *(5 pares)* | **`1 312` (`17,5`)** | **`62,6 %`** (`0,4 %`) | **`+13,2 %`** | **`+19,4 %`** | **`+7,31`** (`0,0001`) | `+0,47 bp` | `+0,02 bp` | `-0,48 bp` |
| **`M2_WMR_FADE_USDJPY`** | `397` (`5,3`) | **`66,0 %`** (`0,2 %`) | **`+19,0 %`** | **`+25,6 %`** | **`+5,68`** (`0,0001`) | `+0,94 bp` | `+0,49 bp` | `+0,05 bp` |
| **`M2_WMR_FADE_EURUSD`** | `332` (`5,4`) | **`64,2 %`** (`0,3 %`) | **`+15,8 %`** | **`+22,2 %`** | **`+4,44`** | `+0,91 bp` | `+0,46 bp` | `-0,02 bp` |
| **`M2_WMR_FADE_EURGBP`** *(Tanda 2)* | `133` (`5,1`) | **`62,4 %`** (`0,8 %`) | **`+13,1 %`** | **`+19,3 %`** | `+2,43` | `-0,07 bp` | `-0,52 bp` | `-0,78 bp` |
| **`M2_WMR_FADE_GBPJPY`** *(Tanda 2)* | `125` (`4,8`) | **`60,8 %`** (`0,0 %`) | `+9,4 %` | `+15,5 %` | `+1,86` | `-0,61 bp` | `-1,06 bp` | `-2,02 bp` |
| `M2_WMR_FADE_GBPUSD` | `325` (`5,3`) | `57,9 %` (`0,6 %`) | `+4,7 %` | `+10,5 %` | `+2,03` | `+0,09 bp` | `-0,36 bp` | `-0,89 bp` |
| *Control:* `M2_WMR_WEAK_BASKET` (`<= p75`) | `3 856` (`51,4`) | `53,2 %` (`0,5 %`) | `-3,7 %` | `+1,6 %` | `+1,53` | `-0,20 bp` | `-0,65 bp` | `-1,19 bp` |
| *Placebo:* `M2_PLC14UK_BASKET` (`14:00 UK`) | `1 287` (`17,2`) | **`50,6 %`** (`0,4 %`) | **`-8,6 %`** | **`-3,5 %`** | **`-0,93`** | `-0,78 bp` | `-1,23 bp` | `-1,71 bp` |

**Salvedad operativa clave:** en **spot FX prop** no alcanza (costo conservador `1,2–2,4 bp` se come los `+0,47..+0,94 bp` brutos-spread). **Es exclusivamente una pista de opciones binarias `5 min` (`16:01 → 16:06 UK`)**, condicionada a verificar en cuenta real que el broker permita abrir a las `16:01 UK` con payout `>= 80 %` y sin demora/slippage adverso de strike.

---

## 2. **`M1_GOTOBI_CRUCES_TICKS`** *(HALLAZGO CONFIRMATORIO EN `DESC` — `9,9 ops/mes`, `3/3` cruces JPY positivos)*

| Celda (`DESC` A5, `00:55:00 UTC SHORT`) | `n` (`ops/m`) | `WR` (`tie`) | `EV_80` | `EV_90` | `t_cl` (`p_max`) | Spot `raw` | Spot `+\$5/L` | Spot `cons` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **`M1_GOTOBI_BASKET_L1_H300`** | **`744` (`9,9`)** | **`64,1 %`** (`0,5 %`) | **`+15,9 %`** | **`+22,4 %`** | **`+5,51`** (`0,0001`) | `+0,88 bp` | `+0,43 bp` | `-0,10 bp` |
| **`M1_GOTOBI_USDJPY_L1_H300`** | `444` (`5,9`) | **`64,9 %`** (`0,7 %`) | **`+17,4 %`** | **`+23,9 %`** | **`+5,58`** (`0,0001`) | **`+1,16 bp`** | **`+0,70 bp`** | `+0,36 bp` |
| `M1_GOTOBI_EURJPY_L1_H300` | `150` (`5,8`) | **`64,7 %`** (`0,7 %`) | **`+17,1 %`** | **`+23,5 %`** | `+3,18` | `+0,93 bp` | `+0,48 bp` | `-0,61 bp` |
| `M1_GOTOBI_GBPJPY_L1_H300` *(Tanda 2)* | `150` (`5,8`) | **`61,3 %`** (`0,0 %`) | `+10,4 %` | `+16,5 %` | `+2,18` | `-0,00 bp` | `-0,45 bp` | `-0,99 bp` |
| **`M1_GOTOBI_BASKET_L1_H1800`** | `743` (`9,9`) | **`63,5 %`** (`0,7 %`) | **`+15,0 %`** | **`+21,4 %`** | **`+5,14`** (`0,0001`) | **`+2,08 bp`** | **`+1,62 bp`** | **`+1,08 bp`** |
| **`M1_GOTOBI_USDJPY_L1_H1800`** | `444` (`5,9`) | **`62,6 %`** (`0,9 %`) | `+13,6 %` | `+19,9 %` | **`+4,58`** (`0,0001`) | **`+2,32 bp`** | **`+1,87 bp`** | **`+1,53 bp`** |
| **`M1_GOTOBI_EURJPY_L1_H1800`** | `149` (`5,7`) | **`66,4 %`** (`0,0 %`) | **`+19,6 %`** | **`+26,2 %`** | **`+3,56`** | **`+2,16 bp`** | **`+1,71 bp`** | **`+0,58 bp`** |
| *Control:* `M1_NOGOTOBI_BASKET_L1_H300` | `1 948` (`26,0`) | **`50,4 %`** (`0,9 %`) | **`-8,5 %`** | **`-3,4 %`** | **`-1,45`** | `-0,40 bp` | `-0,85 bp` | `-1,48 bp` |

**Diferencia clave vs `WMR_DAILY`:** en `H1800` (`30 min`), **`M1_GOTOBI` sobrevive incluso al escalón más conservador de spot FX prop (`USDJPY +1,53 bp`, `EURJPY +0,58 bp`, `BASKET +1,08 bp`)**, y además se sostiene a `lat = 60 s` (`BASKET L60 H1800`: `WR = 62,5 %`, `EV_90 = +18,8 %`, `t_cl = +4,87`, `raw = +1,36 bp`).
*(Recordar: `YEN_PAGO` en futuros `6J` ya gastó `REP/HOLDOUT` y quedó en `NO_REPETIR`; para futuros no releer. En spot/binarias, `M1_GOTOBI` queda documentada como pista de alta frecuencia — **`~5,8 ops/mes` por par** — sin abrir `REP`/`HOLDOUT` hasta decisión de Nico.)*

---

## 3. **`M3_NY10_OPTION_CUT_TICKS`** *(DESCARTADA — `NO_REPETIR`)*

- **`FADE L5 H300 BASKET`:** `n = 1 315`, `WR = 51,1 %`, `EV_90 = -2,8 %` (`t_cl = -0,81`, `raw = -1,08 bp`).
- **`CONT L5 H300 BASKET`:** `n = 1 315`, `WR = 48,8 %`, `EV_90 = -7,2 %` (`t_cl = -2,42`, `raw = -0,19 bp`).
- *(Nota técnica: el placebo `11:00 NY` dio `FADE L60 H300 +3,62` precisamente porque `11:00 NY` coincide con **`16:00 UK` (`WMR` fix)**, re-confirmando `M2_WMR_FADE` de manera independiente.)*

---

## 4. Verificación de `Encaje` y próximo paso (CERO `REP`/`HOLDOUT` abiertos)

- **`M2_WMR_DAILY_PREFIX_REVERSAL_TICKS`:** **`17,5 ops/mes`** en canasta (`4,8–5,4/mes` por par) → **`ops_rep` estimado `> 350`** (**CUMPLE `encaje >= 4/mes` y `>= 100 ops_rep` con holgura**). **Es el único candidato limpio de binarias de alta frecuencia cuyos `REP`/`HOLDOUT` aún NO se han tocado.**
- **Antes de abrir `REP` de `M2_WMR_DAILY_PREFIX`:** (1) verificar en cuenta real de Quotex/IQ/PO que `16:01 → 16:06 UK` paga `>= 80 %` en los 5 pares (`USDJPY`, `EURUSD`, `EURGBP`, `GBPJPY`, `GBPUSD`), y (2) pedir autorización explícita a Nico con `PREREGISTRO_REP.md` pasando `encaje` + `potencia` + `puerta`.
