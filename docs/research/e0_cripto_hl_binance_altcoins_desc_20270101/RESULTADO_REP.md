# Resultado REP: `e0_cripto_hl_binance_altcoins_desc_20270101` (`58` altcoins + módulo de picos `DECAY2`)

Estado: VIGENTE
Frecuencia: `ALL_THR3_7D` `49,2` ops/mes (`53` altcoins); `S1_THR12_DECAY2_C7D` `9,5` ops/mes (`14` altcoins, `h_avg = 29,9 h`).
Lectura en dos preguntas:
- **Pregunta 1 (¿confirman `REP` A5 las `2` celdas congeladas en las `58` altcoins?):** **Sí, `CONFIRMA_REP = True` (`2/2`, `4/4` criterios en ambas), incluso bajo estrés `T24 = 24 bp RT`.** Paridad `DESC` exacta (`diff = 0,000`). En `REP` A5 (`2025-[1,5]`, `2026-[6,8]`, **cero `HOLDOUT` y cero `POST_20260930`**), **`ALL_THR3_7D`** rindió **`M12 = +33,19 bp` (`t = +2,826`, `ex3 = +17,19`, `T24 = +21,19`, `25/26 = +33,51/+32,89`)** y **`S1_THR12_DECAY2_C7D`** rindió **`M12 = +49,75 bp` (`t = +2,055`, `ex3 = +8,08`, `px = +14,45`, `T24 = +37,75`, `25/26 = +14,05/+81,87`)**.
- **Pregunta 2 (¿alcanza para dinero real o para abrir `HOLDOUT`?):** **Alcanza para pedir OK explícito de Nico y abrir `HOLDOUT` A5 + `POST_20260930` (`2026-10..2027-01`).** Antes de dinero real faltan: (1) esa lectura única de `HOLDOUT` + `POST_20260930`, y (2) auditoría de *slippage* real / *maker fill rate* / ADL en altcoins `T3` (`$290K–$590K/d`).

---

## 1. Compuerta de paridad `DESC` A5 (`PASS`, exacto `diff = 0,000`)

| Celda `DESC` (`11` meses) | `n_ops` (obj) | `M12` bp (obj) |
|---|---:|---:|
| `ALL_THR3_7D_DESC` | `387` (`387`) | **`+19,88`** (`+19,88`) |
| `S1_THR12_DECAY2_C7D_DESC` | `128` (`128`) | **`+26,42`** (`+26,42`) |

## 2. Lectura única congelada `REP` A5 (`4` meses: `2025-01, 2025-05, 2026-06, 2026-08`; `58/58` válidas)

| Celda `REP` | `ops` (`/m`) | `coins` | `h_avg` | `WR12` | `fund` bp | **`px` bp** (`p5`) | `M7` bp (`t`) | **`M12` bp** (`t`, `ex3`) | **`T24` bp** | `2025` (`n`) / `2026` (`n`) | **`CONFIRMA_REP`** |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **`ALL_THR3_7D_REP`** | `197` (`49,2`) | `53` | `168,0 h` | `82,2 %` | `+36,62` | **`+8,57`** (`-19,78`) | `+38,19` (`+3,229`) | **`+33,19`** (`+2,826`, `+17,19`) | **`+21,19`** | `+33,51` (`96`) / `+32,89` (`101`) | **`True` (4/4)** |
| **`S1_THR12_DECAY2_C7D_REP`** | `38` (`9,5`) | `14` | `29,9 h` | `55,3 %` | `+47,30` | **`+14,45`** (`-26,76`) | `+54,75` (`+2,309`) | **`+49,75`** (`+2,055`, `+8,08`) | **`+37,75`** | `+14,05` (`18`) / `+81,87` (`20`) | **`True` (4/4)** |

## 3. Advertencias honestas antes de `HOLDOUT` / dinero real
1. **La pata de precio (`px_leg`) jugó a favor en `REP`** (`+8,57` y `+14,45 bp`), consistente con la hipótesis de convergencia en `DECAY2`, pero el `p5` sigue siendo `-19,78` / `-26,76 bp`.
2. **En `S1_THR12_DECAY2_C7D` el `n` es chico (`38` ops en `4` meses)** y `2026` pesa mucho (`+81,87 bp`, `n=20`); conviene validarlo sí o sí en `HOLDOUT` A5 + `POST_20260930` antes de asignar capital.
3. **Ejecución real en altcoins:** en monedas de `$290K–$590K/d` el *spread* real y la profundidad en picos de *funding* pueden superar `M12 = 12 bp` si se cruza *taker*; el hecho de que ambas celdas sigan fuertemente positivas a **`T24 = 24 bp`** (`+21,19` y `+37,75 bp`) da buen colchón.

Artefactos: [PREREGISTRO_REP.md](PREREGISTRO_REP.md), [altcoins_rep.py](altcoins_rep.py), [RESULTADO_REP.json](RESULTADO_REP.json).
