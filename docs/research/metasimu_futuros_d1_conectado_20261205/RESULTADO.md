# METASIMU_FUTUROS_D1_CONECTADO: resultado (2026-12-05)

Estado: RESULTADO — EF3 (`DESC+REP` de A5, orígenes `2010–2025`, `144` meses; HOLDOUT A5 y TERMINAL sin leer). Pre-registro [PREREGISTRO.md](PREREGISTRO.md) (`1` prueba, `TRIAL_REGISTRY_GLOBAL.jsonl` al día). Herramienta: `tools/metasimu_futuros_d1_conectado.py` (`edgelab/metasimu/bloques_transferidos.py`).

## Veredicto: NO_CONCLUYENTE (sube de 0,15 → 0,39 Sharpe, t = 1,34)

| Variante | Sharpe | t | p (1 cola) | Timing Sharpe (t) | Activos / clases por origen |
|---|---:|---:|---:|---:|---|
| **V3-T (prueba)** | **0,388** | **1,34** | 0,0894 | 0,314 (1,09) | 7,8 / 4,7 |
| V2_ref (descriptivo) | 0,260 | 0,90 | 0,1836 | 0,253 (0,88) | 5,9 / 4,1 |
| *Anterior con H1 (`METASIMU_FUTUROS`)* | *0,150* | *0,51* | — | *— (0,74)* | *7,9 / 4,3* |

- **Qué mejoró al eliminar H1 e incorporar los módulos transferidos:** `V3-T` más que duplica su Sharpe neto (`0,15 → 0,388`), sube su `timing` (`t 0,74 → 1,09`), y eleva la diversidad (`4,7` clases distintas por origen de `5` posibles en CME).
- **Por qué no pasa la compuerta pre-registrada:** `t = 1,34 < 1,645` (potencia `0,8` exigía `MDE ≈ 0,72` con `144` meses `DESC+REP`). No habilita apertura de HOLDOUT ni paso a forward por sí solo.

## Diagnóstico por familia de reglas en `DESC+REP` (536 estrategias D1)

| Familia | Estrategias | Sharpe neto mediano | Máximo Sharpe |
|---|---:|---:|---:|
| `XSEC_ALGOCLOUD` | 4 | **+0,007** | +0,064 |
| `D1_BASE` | 448 | −0,035 | **+1,091** |
| `MB_TOM_VENTANA` | 28 | −0,103 | +0,256 |
| `SQX_STOP_D1` | 56 | −0,115 | +0,543 |

- En `cartera_V3T_2026`, la cartera elegida está dominada por `D1_BASE`: `IBS_L` (`NQ, ES, YM`), `RSI2_L` (`NQ`), `TSMOM126_LS` (`GC, SI`), `EMA20_100_LS` (`6E`), `TOM_L` (`ZN`), `NR_BO_LS` (`YM, ZN`). Ninguna `SQX_STOP_D1` ni `XSEC_ALGOCLOUD` desplazó a esas `10` piezas en 2026 (su mejor Sharpe individual D1 fue `0,543` y `0,064`, frente a `1,091` en `D1_BASE`), pero quitar el ruido H1 permitió al selector trabajar con casi cero contaminación de costos.

Diagnóstico de grilla: sin grilla; `536` reglas D1 (`0` H1). `9` de `16` orígenes anuales positivos (`2010–2025`: mejor `2011` `+0,0464`, `2019` `+0,0367`, `2020` `+0,0363`, `2025` `+0,0176`; peor `2016` `−0,0234`).

## Siguiente
- Queda confirmado que **H1 genérico en futuros sí restaba** (`0,15 → 0,388` al sacarlo), pero el selector por `t` en futuros D1 sigue limitado por la falta de primas netas con Sharpe `> 0,7` fuera de reversión en índices y tendencia lenta en metales/FX.
- No mandar `V3-T` futuros a forward. Seguir probando primero las piezas con señal neta alta o mercados no gastados.
