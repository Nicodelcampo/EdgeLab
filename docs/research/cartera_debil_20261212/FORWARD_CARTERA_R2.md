# Cartera débil v2 en el forward: ticks de NT8 y congelado (2026-12-12)

Estado: CONGELADA el 2026-12-12 en `docs/research/forward_eproceso_20261211/CARTERA_DEBIL.json` (sha256 92c7869c…, una sola vez, `forward_cartera_r2.congelar_v2`). Tests: 31 de 31 en Kaggle (commit 387ed8496).

## Qué se congeló
| Celda | Peso | P(real) | Cotas (piso, techo) | Lector |
|---|---|---|---|---|
| IBS__INDICES (ES, YM, RTY, EMD) | 0,167 por contrato | 0,963 | −8,85 / 3,97 | `forward_cartera_r2.ibs_indices` |
| TEMPORADA_RESULTADOS__RTY | 0,050 | 0,533 | −5,40 / 8,08 | `forward_ideas_baratas.temporada_rty` |

Pesos de `cartera_provisional_r2_desc_rep.json` (regla BAYES_APRENDIDO, k 29, π 0,3776) por el tope directo × 0,738
(`RESULTADO_CARTERA_PROVISIONAL_R2.md`: caída p95 a 742 sesiones de 10,84 R a 8 R). Pre-registro: `docs/research/ideas_baratas_20261212/PREREGISTRO.md`
(contado en el registro global del PR 211; hasta que ese PR entre, el forward marca las dos celdas NO_REGISTRADA y no las calcula).

## Cómo lee el forward
- `Fuentes.m1_futuro` (`tools/forward_eproceso.py`) arma velas M1 con `forward_cartera_r2.m1_de_ticks` desde `<espejo>/ticks_nt8`:
  ticks diarios del registrador de NT8 (`tools/nt8_sellado_diario.py`), un contrato por sesión, hora de NY, sin sesiones declaradas
  incompletas, sólo desde 2026-10-01.
- `tools/kaggle_forward_semanal.py` (notebook de Nico) baja ahí la última versión de `edgelab-holdout-sellado`, sólo los archivos de
  ES, YM, RTY y EMD, cuando hay cartera congelada. Ningún agente lo corre: lee el TERMINAL.
- Reglas sin cambios: las del lote 6/7 vía `forward_ideas_baratas` (copia del PR 211 con su test contra el texto del lote).
- Tests con ticks sintéticos: `tests/research/test_forward_cartera_r2.py` (corrido en Kaggle, notebook `edgelab-tests-forward-r2-20261212`).

## Decisiones declaradas
- La familia IBS es una celda, como la midió la cartera v2. Un contrato sin ticks todavía no entra; entra solo cuando aparece. Las
  cotas son por operación, así que no cambian. Hoy el registrador guarda NQ, ES, YM, GC y RTY: EMD falta.
- Una fila publicada no cambia: con una IBS abierta en cualquier contrato, la lista de la familia se corta en esa entrada. Un contrato
  que se suma tarde intercala sus operaciones por fecha (el freno se recalcula entero cada semana).
- ROLO_INDICES en HG y CL quedan fuera: sin ticks en el registrador, peso conjunto 0,021 y P(real) 0,43 y 0,28.

## EMD (2026-12-12, Nico: «Sumar EMD»)
El cambio en el registrador está en el PR 227 (`claude/nt8-sellado-emd-20261212`): EMD en `INSTRUMENTOS`, tick 0,1 y 60 min de
tolerancia a la apertura (EMD es fino de noche). Falta que Nico lo aplique en la PC con NT8 y baje la historia de EMD desde el
2026-10-01 con EdgeLab Tick History Sellado (pasos en `docs/infra/LOGGER_NT8_DIARIO.md` § «Sumar EMD»). Mientras tanto la familia
corre con ES, YM y RTY; EMD se suma solo cuando aparecen sus archivos, intercalado por fecha.
