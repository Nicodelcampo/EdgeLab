# E0 Frente 2C: `HL vs Binance` funding arb en `58` altcoins + módulo oportunista de picos

Estado: VIGENTE
Frecuencia: `10–35` ops/mes (`58` altcoins no-mayores, `45 622` bloques `8 h` en `11` meses `DESC` A5 `2025–2026-09`).
Lectura en dos preguntas:
- **Pregunta 1 (¿las `58` altcoins tienen más edge que las `23` mayores en `2025–2026`?):** **Sí, pero concentrado en `T3` (`$290K–$590K/d`) y en `H = 7 d` / picos extremos.** `ALL_THR3_7D` (`387` ops) rinde **`M12 = +19,88 bp` (`t = +3,24`, `ex3 = +16,85`, `25/26 = +11,74/+33,32`)** y **`T24 = +7,88 bp`**. En cambio `T1/T2` (`72 h`) ya están comprimidas (`M12 -1,37..+7,06 bp`).
- **Pregunta 2 (¿funciona el módulo oportunista de picos encima de *T-bills* `4,5 %`?):** **Sí cuando se usa salida dinámica `DECAY2` (`< 2 bp`, cap `7 d`) en vez de tiempo fijo.** En altcoins, salir a `24 h` fijas se come una cola brutal de base (`px = -8,1..-17,2 bp`, `p5 = -37..-139 bp`), mientras que **`S1_THR12_DECAY2_C7D`** convierte la pata de precio en **`+8,83 bp`**, dejando **`M12 = +26,42 bp` (`t = +2,54`, `ex3 = +13,10`, `T24 = +14,42`, `25/26 = +3,97/+63,83`)** y **`extraAPR_m12 (5-slot 1×/3×) = +7,44 % / +2,48 %`** encima de *T-bills*.

---

## 1. Universo y partición (strictly `DESC` A5, **cero `REP`, cero `HOLDOUT`, cero `POST_20260930`**)
- `58/60` altcoins líquidas no-mayores en la intersección `Hyperliquid ∩ Binance USDT-M` (`USELESS` y `PONS` saltadas por falta de historial en HL).
- `11` meses `DESC` A5 del régimen moderno comprimido: `2025: [2,3,4,6,7,8,11]`, `2026: [2,3,5,7]`.
- Distribución `|hl_8h - bn_8h|` (`45 622` bloques): mediana `0,618 bp`, `p90 = 2,703 bp`, `p95 = 4,014 bp`, `>= 3 bp = 8,42 %`, `>= 5 bp = 3,27 %`, `>= 8 bp = 1,39 %`.
- Costos: `M7 = 7 bp RT` (*maker* mayores), `M12 = 12 bp RT` (*maker* altcoins realista), `T24 = 24 bp RT` (*taker* estrés).

## 2. Grilla estática en `58` altcoins (`E0_ALTCOINS_RESULTADOS.json`)

| Celda | `ops` (`/m`) | `WR12` | `fund` bp | `px` bp (`p5`) | `M7` bp (`t`) | **`M12` bp** (`t`, `ex3`) | `T24` bp | **`ROE12 2×/3×`** | `25 / 26` (`M12`) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `ALL_THR3_72H` | `648` (`58,9`) | `57,6 %` | `+16,78` | `+0,41` (`-20,90`) | `+10,19` (`+0,60`) | `+5,19` (`+0,10`, `-3,86`) | `-6,81` | `+3,2 % / +2,1 %` | `+2,08 / +10,59` |
| **`ALL_THR3_7D`** | `387` (`35,2`) | `70,8 %` | `+34,94` | `-3,06` (`-21,82`) | `+24,88` (`+3,95`) | **`+19,88`** (`+3,24`, `+16,85`) | **`+7,88`** | **`+5,2 % / +3,5 %`** | `+11,74 / +33,32` |
| `ALL_THR5_72H` | `263` (`23,9`) | `63,5 %` | `+27,54` | `-3,17` (`-36,14`) | `+17,37` (`+1,01`) | `+12,37` (`+0,75`, `-5,72`) | `+0,37` | `+7,5 % / +5,0 %` | `+3,96 / +26,32` |
| `ALL_THR5_7D` | `161` (`14,6`) | `69,6 %` | `+47,64` | `-15,76` (`-34,86`) | `+24,88` (`+1,64`) | `+19,88` (`+1,35`, `+8,13`) | `+7,88` | `+5,2 % / +3,5 %` | `-0,23 / +50,37` |
| **`ALL_THR8_72H`** | `106` (`9,6`) | `67,0 %` | `+31,18` | `+17,31` (`-41,01`) | `+41,49` (`+2,39`) | **`+36,49`** (`+2,15`, `+15,73`) | **`+24,49`** | **`+22,2 % / +14,8 %`** | `+33,94 / +40,54` |
| `ALL_THR8_7D` | `65` (`5,9`) | `70,8 %` | `+60,79` | `-36,88` (`-33,37`) | `+16,91` (`+0,13`) | `+11,91` (`+0,04`, `-31,96`) | `-0,09` | `+3,1 % / +2,1 %` | `-35,83 / +83,52` |

**Por liquidez (`72 h`, `M12`):** `T1 (1–20)` `+3,86/+7,06 bp`, `T2 (21–40)` `-1,37/+2,90 bp`, **`T3 (41–60)` `+10,14/+25,76 bp`** (`ROE12 2×/3×` `+15,7 %/+10,4 %` en `T3_THR5_72H`, pero con mayor riesgo de *slippage* real).

## 3. Módulo oportunista de picos de *funding* (`caja ociosa en T-bills 4,5 %`)

### A. En `23` mayores (`2024–2026-09`, `546` días `DESC`, `M7 = 7 bp`, `E0_SPIKES_23MAJORS_DESC.json`)
- **Curva de decaimiento `0..72 h`:** `>= 5 bp` (`n=399`) **`+26,90 bp`** (`+4,54` en `+8 h`); `>= 8 bp` (`n=133`) **`+33,98 bp`** (`+6,53` en `+8 h`); `>= 12 bp` (`n=37`) **`+37,00 bp`** (`+10,84` en `+8 h`).
- **Mejor regla:** `S1_THR5_72H` (`398` ops, `22,2/m`, `WR 85,7 %`, `M7 = +22,19 bp`, `t = +9,30`, `T19 = +10,19`, `24/25 = +25,53 / +10,05 bp`, **`extraAPR 5-slot 1×/3× = +11,81 % / +3,94 %`**).
- **Riesgo de cola creciente:** `px_p5` pasa de `-14,6 bp` (`5 bp`) a `-19,3 bp` (`8 bp`) y `-35,1 bp` (`12 bp`).

### B. En `58` altcoins (`2025–2026-09`, `332` días `DESC`, `M12 = 12 bp`, `E0_SPIKES_58ALTCOINS_DESC.json`)

| Regla | `ops` (`/m`) | `h_avg` | `WR12` | `fund` bp | `px` bp (`p5`) | **`M12` bp** (`t`, `ex3`) | `T24` bp | **`extraAPR_m12 (1×/3×)`** | `25 / 26` (`M12`) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `S1_THR12_24H` *(fijo)* | `179` (`16,3`) | `24,0 h` | `59,8 %` | `+19,34` | `-17,18` (`-66,39`) | `-9,84` (`-1,13`) | `-21,84` | `-3,87 % / -1,29 %` | `-34,55 / +23,64` |
| `S1_THR20_24H` *(fijo)* | `99` (`9,0`) | `24,0 h` | `61,6 %` | `+21,54` | `-12,21` (`-138,91`) | `-2,67` (`-0,63`) | `-14,67` | `-0,58 % / -0,19 %` | `-23,20 / +21,98` |
| `S1_THR8_DECAY2_C7D` | `271` (`24,6`) | `24,7 h` | `47,2 %` | `+18,65` | `+4,47` (`-33,95`) | `+11,13` (`+1,62`, `+2,39`) | `-0,87` | `+6,63 % / +2,21 %` | `-0,34 / +31,69` |
| **`S1_THR12_DECAY2_C7D`** | `128` (`11,6`) | `27,8 h` | `50,0 %` | `+29,59` | **`+8,83`** (`-30,13`) | **`+26,42`** (`+2,54`, `+13,10`) | **`+14,42`** | **`+7,44 % / +2,48 %`** | **`+3,97 / +63,83`** |
| **`D24_THR8_DECAY2_C7D`** | `124` (`11,3`) | `29,1 h` | `51,6 %` | `+28,72` | `+2,50` (`-52,44`) | **`+19,22`** (`+2,22`, `+10,32`) | **`+7,22`** | `+5,24 % / +1,75 %` | `-3,42 / +50,55` |

## 4. Próximo paso recomendado (`REP` virgen en `58` altcoins)
La única hipótesis que merece **`PREREGISTRO_REP.md`** (previo OK explícito de Nico) es congelar **`K = 2`**:
1. **`ALL_THR3_7D`** (carry selectivo `7 d`, `M12 +19,88 bp`, `t +3,24`, `25/26 +11,74/+33,32`), y
2. **`S1_THR12_DECAY2_C7D`** (módulo oportunista de picos con salida por convergencia `< 2 bp`, `M12 +26,42 bp`, `t +2,54`, `T24 +14,42`, `25/26 +3,97/+63,83`).

Artefactos: [e0_hl_bn_altcoins_desc.py](e0_hl_bn_altcoins_desc.py), [E0_ALTCOINS_RESULTADOS.json](E0_ALTCOINS_RESULTADOS.json), [e0_funding_spikes_desc.py](e0_funding_spikes_desc.py), [E0_SPIKES_23MAJORS_DESC.json](E0_SPIKES_23MAJORS_DESC.json), [e0_altcoins_spikes_desc.py](e0_altcoins_spikes_desc.py), [E0_SPIKES_58ALTCOINS_DESC.json](E0_SPIKES_58ALTCOINS_DESC.json).
