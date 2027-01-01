# Resultado HOLDOUT: `e0_cripto_hl_binance_altcoins_desc_20270101` (`58` altcoins + módulo de picos `DECAY2`)

Estado: VIGENTE
Frecuencia: `ALL_THR3_7D` `44,7` ops/mes (`58` altcoins); `S1_THR12_DECAY2_C7D` `17,7` ops/mes (`40` altcoins, `h_avg = 32,8 h`).
Lectura en dos preguntas:
- **Pregunta 1 (¿confirman `HOLDOUT` A5 + `POST_20260930` las `2` celdas congeladas?):** **`S1_THR12_DECAY2_C7D`: SÍ, `CONFIRMA_HOLDOUT = True` (`4/4` criterios en toda la cadena `DESC → REP → HOLDOUT_A5 → POST_20260930`).** **`ALL_THR3_7D`: fuerte en `HOLDOUT_A5` (`t = +3,299`, `M12 = +22,51 bp`), pero `CONFIRMA_HOLDOUT = False` en `COMBINED_HO` (`t = +1,329`)** por alta dispersión de días en `2026-12` (`ex3 = -10,82` en `POST_20260930`).
- **Pregunta 2 (¿lista para dinero real?):** **Casi: primero auditar qué `12` monedas concentraron los picos de `2026-11/12` y medir *fill rate*/profundidad real en vivo.** En `POST_20260930`, el `p5` de la pata de precio en `DECAY2` se abrió a **`-76,80 bp`**, así que exige colchón de margen **`3×`**, tope por moneda y verificación de que no haya anomalías de precio/liquidez en *spikes* extremos.

---

## 1. Compuerta de paridad `DESC` A5 (`PASS`, exacto `diff = 0,000`)
- `ALL_THR3_7D_DESC`: `387 / +19,88 bp`
- `S1_THR12_DECAY2_C7D_DESC`: `128 / +26,42 bp`

## 2. Resultados `HOLDOUT_A5` (`6` meses: `2025-[9,10,12]`, `2026-[1,4,9]`), `POST_20260930` (`2026-[10,11,12]`) y `COMBINED_HO`

| Celda / Bloque | `ops` (`/m`) | `coins` | `h_avg` | `WR12` | `fund` bp | **`px` bp** (`p5`) | **`M12` bp** (`t`, `ex3`) | **`T24` bp** | Veredicto |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `ALL_THR3_7D_HOLDOUT_A5` | `279` (`46,5`) | `57` | `168,0 h` | `74,9 %` | `+32,32` | `+2,19` (`-16,81`) | **`+22,51`** (`+3,299`, `+14,78`) | `+10,51` | `25/26 = +28,66 / +15,35` |
| `ALL_THR3_7D_POST_0930` | `123` (`41,0`) | `44` | `168,0 h` | `65,9 %` | `+73,56` | `+26,61` (`-26,22`) | **`+88,17`** (`+1,008`, `-10,82`) | `+76,17` | `10/11/12 > 0` |
| `ALL_THR3_7D_COMBINED_HO` | `402` (`44,7`) | `58` | `168,0 h` | `72,1 %` | `+44,94` | `+9,66` (`-23,43`) | `+42,60` (`+1,329`, `+11,07`) | `+30,60` | **`False`** (varianza `2026-12`) |
| **`S1_THR12_DECAY2_C7D_HOLDOUT_A5`** | `110` (`18,3`) | `34` | `29,7 h` | `51,8 %` | `+24,64` | `+2,32` (`-29,80`) | **`+14,96`** (`+2,213`, `+11,31`) | `+2,96` | `25/26 = +23,55 / +1,05` |
| **`S1_THR12_DECAY2_C7D_POST_0930`** | `49` (`16,3`) | `12` | `39,7 h` | `67,3 %` | `+189,46` | **`+50,75`** (`-76,80`) | **`+228,22`** (`+1,991`, `+48,87`) | `+216,22` | `11/12 > +248 bp` |
| **`S1_THR12_DECAY2_C7D_COMBINED_HO`** | `159` (`17,7`) | `40` | `32,8 h` | `56,6 %` | `+75,43` | **`+17,24`** (`-45,75`) | **`+80,68`** (`+2,252`, `+27,43`) | **`+68,68`** | **`True` (4/4)** |

### Desglose mensual `POST_20260930` (`2026-10 .. 2026-12`)

| Mes | `ALL_THR3_7D` (`ops` / `WR12` / `fund` / `px` / **`M12`** / `T24`) | `S1_THR12_DECAY2_C7D` (`ops` / `WR12` / `fund` / `px` / **`M12`** / `T24`) |
|---|---|---|
| `2026-10` | `16` / `81,2 %` / `+21,21` / `+5,03` / **`+14,24`** / `+2,24` | `4` / `25,0 %` / `+0,76` / `+4,44` / **`-6,80`** / `-18,80` |
| `2026-11` | `48` / `60,4 %` / `+20,47` / `+11,66` / **`+20,13`** / `+8,13` | `12` / `75,0 %` / `+289,32` / `-29,01` / **`+248,30`** / `+236,30` |
| `2026-12` | `59` / `66,1 %` / `+130,95` / `+44,62` / **`+163,57`** / `+151,57` | `33` / `69,7 %` / `+176,03` / `+85,37` / **`+249,40`** / `+237,40` |

## 3. Advertencias honestas antes de dinero real
1. **Concentración y cola en `POST_20260930`:** los picos de `2026-11/12` en `S1_THR12_DECAY2_C7D` ocurrieron en sólo **`12` altcoins** con **`fund = +189,46 bp`** y **`px_p5 = -76,80 bp`**. El retorno normal esperado fuera de *regímenes de euforia* se parece más a `HOLDOUT_A5` (`+14,96 bp` neto `M12`, `t = +2,213`) que a `+228 bp`.
2. **Ejecución real:** auditar *orderbook depth*, ADL y demora de rebalanceo de margen en esas altcoins antes de operar capital real; usar margen **`3×`** y tope por moneda.

Artefactos: [PREREGISTRO_HOLDOUT.md](PREREGISTRO_HOLDOUT.md), [altcoins_holdout.py](altcoins_holdout.py), [RESULTADO_HOLDOUT.json](RESULTADO_HOLDOUT.json).
