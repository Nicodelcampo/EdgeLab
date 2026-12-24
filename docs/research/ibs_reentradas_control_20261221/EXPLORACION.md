# IBS10: reentradas sin disparador vs disparador `giro` (DESC)

Estado: EXPLORACION (sólo DESC, 15 variantes, sin abrir REP ni HOLDOUT).

Cierra el pendiente de `docs/research/sniper_reversion_20261221/EXPLORACION.md`: **¿el rescate del stop corto por `giro` (3 disparos) viene del patrón `giro` o simplemente de volver a entrar tras el stop?**

## Resultado (comparable en `ATR/mes`, 4 índices, `18:05–16:35`)

| Ficha | Ops | Disparos/ses | Neto R/op | ATR/mes | 2022+ ATR/mes | Sharpe (ATR) | Peor mes (ATR) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `FIJA_SIN_STOP` | 729 | 1,00 | +0,138 | **+0,1751** | +0,0495 | +0,82 | −2,74 |
| `FIJA_05` | 729 | 1,00 | +0,002 | +0,0015 | −0,0761 | +0,01 | −2,48 |
| `REENT_0m_05` (ciega) | 729 | 1,83 | +0,138 | +0,0872 | −0,0337 | +0,38 | −3,95 |
| `REENT_30m_05` (ciega) | 729 | 1,79 | +0,152 | +0,0962 | −0,0270 | +0,43 | −3,17 |
| `REENT_120m_05` (ciega) | 729 | 1,71 | +0,073 | +0,0460 | −0,0346 | +0,21 | −2,07 |
| `GIRO_3_05` | 639 | 1,61 | **+0,252** | +0,1398 | **+0,1501** | +0,79 | −2,14 |
| `FIJA_10` | 729 | 1,00 | +0,047 | +0,0599 | −0,0106 | +0,28 | −4,01 |
| `REENT_0m_10` (ciega) | 729 | 1,30 | +0,130 | +0,1650 | +0,0565 | +0,77 | −2,87 |
| `REENT_30m_10` (ciega) | 729 | 1,29 | +0,115 | +0,1454 | +0,0569 | +0,66 | −3,42 |
| `REENT_120m_10` (ciega) | 729 | 1,24 | +0,093 | +0,1183 | +0,0205 | +0,54 | −2,83 |
| `GIRO_3_10` | 639 | 1,21 | +0,150 | +0,1665 | **+0,1574** | **+0,97** | **−1,75** |

## Contraste pareado mensual (`ATR/mes`)

- **Con `stop 1,0 ATR`:**
  - `REENT_0m_10 − FIJA_10`: **+0,1051 ATR/mes (`t = +3,00`, `p = 0,003`)**.
  - `GIRO_3_10 − REENT_0m_10`: **+0,0014 ATR/mes (`t = +0,04`, `p = 0,485`)**. **Reentrar a ciegas explica todo el rescate en `ATR/mes`.**
  - Lo único que distingue a `GIRO_3_10` es menor peor mes (`−1,75` vs `−2,87 ATR`) y mejor `2022+` (`+0,157` vs `+0,057`), al saltar 90 de 729 días.
- **Con `stop 0,5 ATR`:**
  - `REENT_30m_05 − FIJA_05`: **+0,0947 ATR/mes (`t = +2,32`, `p = 0,011`)**; `REENT_0m_05 − FIJA_05`: **+0,0857 (`t = +2,01`, `p = 0,024`)**.
  - `GIRO_3_05 − REENT_0m_05`: `+0,0526 ATR/mes` (`t = +1,07`, `p = 0,142`, no significativo; sólo supera a `REENT_120m_05`, `p = 0,028`).
- **Contra operar sin stop (`FIJA_SIN_STOP`, `+0,1751 ATR/mes`):** ninguna variante supera (`GIRO_3_10`: `−0,0087`, `p = 0,581`; `GIRO_3_05`: `−0,0354`, `p = 0,800`).

## Conclusión

El mecanismo principal del rescate del stop corto en `IBS10` **no es el patrón `giro` sino simplemente volver a entrar tras el stop** (reconstruir la exposición de la sesión entera). Con `stop 1,0`, la reentrada inmediata ciega iguala exactamente a `giro` en `ATR/mes` (`+0,165` vs `+0,167`). Cualquier evaluación de `giro` hacia adelante debe medirse como filtro de cola (`peor mes`), no como fuente de retorno medio adicional.

Detalle completo en [TABLA.md](TABLA.md), [MEDIDAS.json](MEDIDAS.json) y [DIAGNOSTICO.json](DIAGNOSTICO.json).

Aporte al referente: aísla el mecanismo real detrás de `F-ENTRADA-FINA-RESCATA-STOP-IBS` mediante el control de reentrada ciega, evitando atribuir al disparador un efecto que viene de la reentrada.
