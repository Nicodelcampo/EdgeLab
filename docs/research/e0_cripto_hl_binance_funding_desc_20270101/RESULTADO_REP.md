# Resultado REP: `e0_cripto_hl_binance_funding_desc_20270101` (`HL vs Binance` delta-neutral funding arb)

Estado: VIGENTE
Frecuencia: media (`15–30` operaciones/mes en canasta de `23` perpetuos líquidos; `H ∈ {72 h, 7 d}` sin solape por moneda).
Lectura en dos preguntas:
- **Pregunta 1 (¿confirma `REP` A5 lo visto en `DESC` A5?):** **Sí, `CONFIRMA_REP` (`5/5` criterios en las `2` celdas primarias `HL vs Binance` y en las `2` secundarias `HL vs Bybit`).** Paridad exacta en `DESC` (`diff = 0,000`). En `REP` A5 (`< 2026-09-30T22:00:00Z`, `0` `HOLDOUT`), `HL_BN_THR3_H72H` rindió **`+26,61 bp` netos `M7` (`t_day = +7,22`, `ROE 2×/3× = +16,2 % / +10,8 %`)** y `HL_BN_THR3_H7D` rindió **`+51,33 bp` netos `M7` (`t_day = +6,13`, `ROE 2×/3× = +13,4 % / +8,9 %`)**; la pata real `mark_HL - mark_BN` volvió a **sumar** (`+1,20` y `+2,85 bp`).
- **Pregunta 2 (¿alcanza para dinero real o para abrir `HOLDOUT`?):** **Alcanza para pedir OK explícito de Nico y abrir la lectura única de `HOLDOUT` A5.** Antes de dinero real faltan dos pasos: (1) esa lectura única de `HOLDOUT` A5, y (2) auditoría operativa en vivo (*maker fill rate*, ADL, riesgo de desbalanceo de margen entre *venues* en mechas violentas y la compresión `2024 → 2025–26`).

---

## 1. Compuerta de paridad `DESC` A5 (`PASS`, exacto `diff = 0,000`)

| Celda `DESC` | `n_ops` (obj) | `M7` bp (obj) | `t_day` | `price_leg` bp | `ROE 2×/3×` | `holdout_touched` |
|---|---:|---:|---:|---:|---:|---:|
| `HL_BN_THR3_H72H_DESC` | `528` (`528`) | **`+18,60`** (`+18,60`) | `+10,753` | `+1,90` | `+11,32 % / +7,54 %` | `0` |
| `HL_BN_THR3_H7D_DESC` | `326` (`326`) | **`+36,90`** (`+36,90`) | `+9,819` | `+2,77` | `+9,62 % / +6,41 %` | `0` |

## 2. Lectura única congelada `REP` A5 (`2024-01-01 .. 2026-09-30T22:00:00Z`, entrada **y** salida en `REP`)

### Primarios (`K = 2`, `HL vs Binance` con pata real `mark_HL - mark_BN`)

| Celda `REP` | `ops` (`d`) | `WR` | `fund` bp | `px_leg` bp (`p5` / `min`) | **`M7` bp** | **`t_day`** | `ex3` bp | **`T19` bp** (`t_day`) | **`ROE 2×/3×`** | `2024` (`n`) / `25–26` (`n`) | **`CONFIRMA_REP`** |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **`HL_BN_THR3_H72H_REP`** | `214` (`59`) | `85,5 %` | `+32,41` | `+1,20` (`-18,85` / `-276,84`) | **`+26,61`** | **`+7,217`** | `+16,14` | `+14,61` (`+2,624`) | **`+16,19 % / +10,79 %`** | `+32,40` (`151`) / **`+12,74`** (`63`) | **`True` (5/5)** |
| **`HL_BN_THR3_H7D_REP`** | `125` (`45`) | `96,0 %` | `+55,48` | `+2,85` (`-18,73` / `-212,81`) | **`+51,33`** | **`+6,126`** | `+32,84` | `+39,33` (`+4,256`) | **`+13,38 % / +8,92 %`** | `+74,39` (`70`) / **`+21,99`** (`55`) | **`True` (5/5)** |

### Secundario informativo (`HL vs Bybit`, *funding-only*)

| Celda `REP` | `ops` (`d`) | `WR` | `fund` bp | **`M7` bp** | **`t_day`** | `ex3` bp | `T19` bp (`t_day`) | `ROE 2×/3×` | `2024` (`n`) / `25–26` (`n`) | `CONFIRMA_REP` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `HL_BB_THR3_H72H_REP` | `196` (`62`) | `82,7 %` | `+28,23` | **`+21,23`** | **`+6,737`** | `+11,92` | `+9,23` (`+0,903`) | `+12,91 % / +8,61 %` | `+29,22` (`129`) / `+5,84` (`67`) | `True` (5/5) |
| `HL_BB_THR3_H7D_REP` | `118` (`44`) | `86,4 %` | `+46,94` | **`+39,94`** | **`+5,295`** | `+21,53` | `+27,94` (`+2,896`) | `+10,41 % / +6,94 %` | `+66,67` (`61`) / `+11,33` (`57`) | `True` (5/5) |

*Notas de integridad:* `max_ymd_out = 20260830` (`H72H`) y `20260829` (`H7D`), `holdout_touched = 0`. Artefactos: [PREREGISTRO_REP.md](PREREGISTRO_REP.md), [hl_bn_rep.py](hl_bn_rep.py), [RESULTADO_REP.json](RESULTADO_REP.json).

## 3. Advertencias honestas antes de `HOLDOUT` / dinero real
1. **Compresión de régimen `2024 → 2025–26`:** el spread cae ~`60–70 %` en `2025–26` respecto al pico de `2024`, aunque sigue siendo fuertemente positivo y rentable (`+12,74 bp / 72 h` y `+21,99 bp / 7 d` netos `M7` en `HL vs Binance`; `+5,84` y `+11,33 bp` en `HL vs Bybit`).
2. **Cola izquierda de la pata de precio:** `p5` contenido (`-18,85 / -18,73 bp`), pero el mínimo puntual tocó `-276,84 bp` (`72 h`) y `-212,81 bp` (`7 d`). Con margen `2×–3×`, eso subraya la necesidad de colchón de margen (`3×`) y límites de tamaño por moneda.
3. **Ejecución real no modelada por barras `8 h`:** antes de capital real hay que auditar *maker fill rate*, *auto-deleveraging* (ADL), *slippage* en picos de *funding* y costo/demora de rebalanceo de colateral entre *venues*.
