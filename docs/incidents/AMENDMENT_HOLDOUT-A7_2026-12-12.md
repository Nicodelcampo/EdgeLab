# Enmienda HOLDOUT-A7: meses HOLDOUT 2006–2015 liberados como calentamiento de filtros largos (2026-12-12)

Estado: VIGENTE. Decisión de Nico en el chat del 2026-12-12: «para las que leen el holdout, permití que lean cierto porcentaje del
holdout que les permita medirlas a la vez que se deja algo de holdout utilizable». North Star sha256
`16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.

## Qué cambia
- Los meses HOLDOUT de A5 de 2006 a 2015 (30 de 63, 48 %) pasan a CALENTAMIENTO: sus precios pueden entrar en la ventana de un filtro
  largo (SMA200, momentum 12 m, drawdown 252) calculado para operaciones DESC. Nunca se miden operaciones en esos meses.
- 2016-01 .. 2026-09 sigue sellado, sin cambios; TERMINAL (desde 2026-10-01) sin cambios.
- Código: `edgelab/research/holdout_calentamiento.py` (test `tests/research/test_holdout_calentamiento.py`).

## Por qué años enteros
A5 tiene 3 meses HOLDOUT por año intercalados: una ventana de 252 sesiones cruza los del año y del anterior. Liberar una fracción de
cada año no define ningún valor; liberar años enteros sí, en esos años. Se liberan los más viejos porque lo reciente es lo que más vale
(ATJ-24, edges actuales).

## Costo
- Esos meses quedan GASTADOS como holdout en los mercados donde se lean (la ventana deja ver su retorno acumulado). Se registra en
  `HOLDOUT_VENTANAS.jsonl` (tipo `calentamiento`) cuando una corrida los lea, por mercado.
- IBS-NQ tenía su HOLDOUT limpio en 2006–2015 (potencia 0,19; ya se había decidido no abrirlo, `CONFIANZA_SIN_MAS_DATOS.md`).
- Los filtros largos sólo se miden en DESC 2007–2015.

## Cómo podría refutarse
Si una familia que necesitaba esos meses como confirmación queda sin holdout con potencia, la liberación costó más que lo que agrega.
