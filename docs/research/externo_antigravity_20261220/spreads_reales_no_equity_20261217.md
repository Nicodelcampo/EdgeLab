Estado: HISTORICO (copia de un informe de antigravity; números sin volver a correr; original en MANIFIESTO.json)

# Medición independiente de spreads reales Level-1 (`ZN, ZB, SI, HG, CL, NG`)

> [!NOTE]
> Lectura exclusiva sobre [spread_no_equity](spread_no_equity) (`14` archivos `.Last.utc.txt` por contrato, `2026-07-27 .. 2026-08-18`, todos `< 2026-10-01`) y comparación en modo lectura contra [costos_canonicos.json](costos_canonicos.json). Cero escrituras en `E:\EdgeLab-rev1206`.

Script: [medir_spreads_no_equity_20261217.py](medir_spreads_no_equity_20261217.py)  
JSON completo: [spreads_no_equity_20261217.json](spreads_no_equity_20261217.json)

## Resumen medido vs. `costos_canonicos.json`

| Activo | Contrato | Ticks válidos (14 ses.) | RTH `08:30–15:00 CT` media (ticks) | RTH med / p90 (ticks) | ETH media (ticks) | `costos_canonicos.json` actual | Fricción RT base total (ticks / \$ / bps) |
|---|---|---:|---:|---:|---:|---:|---:|
| **ZN** | `ZN 09-26` | `3.382.804` (`88` inv.) | **`1.003`** | `1.0 / 1.0` | `1.006` | `1.00` (`medido`) | `3.171 t` / `\$49.54` / `4.56 bps` |
| **ZB** | `ZB 09-26` | `1.113.744` (`8` inv.) | **`1.002`** | `1.0 / 1.0` | `1.003` | `1.00` (`medido`) | `3.090 t` / `\$96.57` / `8.85 bps` |
| **SI** | `SI 09-26` | `305.751` (`4` inv.) | **`2.370`** | `2.0 / 4.0` | `3.001` | `2.37` (`medido`) | `4.554 t` / `\$113.85` / `3.57 bps` |
| **HG** | `HG 09-26` | `305.387` (`19` inv.) | **`1.965`** | `1.0 / 3.0` | `2.035` | `1.97` (`medido`) | `4.333 t` / `\$54.16` / `3.29 bps` |
| **CL** | `CL 09-26` | `1.562.237` (`34` inv.) | **`1.460`** | `1.0 / 2.0` | `1.644` | `1.46` (`medido`) | `3.862 t` / `\$38.62` / `4.74 bps` |
| **NG** | `NG 09-26` | `701.076` (`11` inv.) | **`1.067`** | `1.0 / 1.0` | `1.143` | `1.07` (`medido`) | `3.467 t` / `\$34.67` / **`12.60 bps`** |

## Observaciones clave de microestructura y auditoría

1. **Paridad exacta con Claude:** Claude ya tomó los archivos de `E:\DatosNT8\spread_no_equity` y actualizó [costos_canonicos.json](costos_canonicos.json) para los **6 futuros** (`spread_estimado` ya desapareció en todos ellos), coincidiendo con nuestra medición independiente al milésimo de tick (`ZN 1.003`, `ZB 1.002`, `SI 2.370`, `HG 1.965`, `CL 1.460`, `NG 1.067`), con **0** outliers `> 200` ticks en los `7.37 millones` de ticks leídos.
2. **Diferencia crítica vs estimados anteriores:**
   - En **CL**, el spread estimado antes era `1.0` tick y el real medido en RTH es **`1.46` ticks** (`+46%`).
   - En **SI**, sube de estimado a **`2.37` ticks en RTH** y **`3.00` ticks en ETH** (p90 de `5.0` ticks fuera de RTH).
3. **Costo en bps para estrategias intradía/swing:**
   - **ZN (`4.56 bps` RT)**, **HG (`3.29 bps` RT)**, **SI (`3.57 bps` RT)** y **CL (`4.74 bps` RT)** tienen fricciones RT bajas en puntos básicos.
   - **NG (`12.60 bps` RT)** y **ZB (`8.85 bps` RT)** son relativamente más caros en bps (en `NG` por precio unitario bajo frente al tick de `0.001`; en `ZB` por tick grande de `1/32`).
