# BORRADOR — Enmienda HOLDOUT-A7: réplica de la mitad de los meses no-holdout, con BH q 0,08 (2026-12-12)

Estado: **BORRADOR SIN FIRMAR. NO RIGE.** Nada del código ni de la partición cambia hasta que Nico lo firme. El código adoptado en el
PR 225 (forward de una sola mirada, `analizar_tabla.congelar(..., horizonte_forward_meses=24)`) no depende de esta enmienda.
North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.

Origen: UMBRAL_MUESTRA_20261212 (`docs/research/umbral_muestra_20261212/RESULTADO.md`), alternativa P12. Es la única de las tres
alternativas medidas que detecta más **sin esperar forward**, y por eso toca A5.

## 1. Qué cambia respecto de A5
| | A5 hoy | A7 (borrador) |
|---|---|---|
| Meses por año (2006–2026-09) | 7 DESC / 2 REP / 3 HOLDOUT | **4 o 5 DESC / 5 o 4 REP** / 3 HOLDOUT (alternando por año: mitad y mitad en cada par de años) |
| Qué meses pasan a REP | — | 2 o 3 de los 7 DESC de A5, elegidos por una permutación fija (semilla `EdgeLab-HOLDOUT-A7-v1`, sha256 publicado) |
| HOLDOUT y embargo | 3 meses por año, embargo de 1 sesión | **sin cambios** |
| Terminal (A4, desde 2026-10-01) | vigila y da tamaño | **sin cambios** |
| Confirmación en REP | una vez, BH q 0,10, ≥ 4/5 bloques, media > 0, ≥ 30 sesiones | una vez, **BH q 0,08**, mismas puertas |
| A quién rige | campañas con `"particion": "A5"` | sólo familias **nuevas** que declaren `"particion": "A7"` y no tengan linaje con ningún mes movido |

## 2. Qué gana (banco plantado del PR 210, 4 familias, efecto de 0,10 R; mundos verificados con semilla 20261214)
- Detección: **0,511 contra 0,389** de E0 (+0,121, IC [+0,101, +0,142]).
- Falsos en el nulo neto cero: 0,067 contra 0,073; en el realista 0,018 contra 0,020 (verificación −0,006 [−0,014, +0,002] y
  −0,002 [−0,007, +0,002]: no sube).
- La confirmación es el mismo día: no espera los 24 meses de F24 (que detecta 0,482, apenas menos).

## 3. Riesgos y cómo se cubren
| Riesgo | Cobertura |
|---|---|
| Meses DESC ya explorados por familias viejas pasan a REP: una familia derivada los «confirmaría» con meses que ya vio | A7 rige sólo para familias sin linaje en los meses movidos (`LINAJES.jsonl`); las demás siguen en A5. El preflight lo exige. |
| Menos meses para explorar: la búsqueda elige peor | Medido: con la mitad de los meses para explorar igual detecta más que E0, porque la réplica gana potencia. Con efectos más chicos que 0,05 R la ganancia se achica (MEDIDO_Y_NO_MEDIDO.md). |
| Dos particiones vivas a la vez confunden lectores y contadores | `edgelab/holdout.py` daría `a7_meses(anio)` como fuente única, y cada campaña declara su partición en el pre-registro. |
| El banco simula efectos constantes; un efecto que cambia por régimen podría portarse distinto | Igual que en A5: el terminal vigila con e-proceso y nada crece sin él. |
| q 0,08 calibrado en el banco, no en datos reales | Es la misma calibración que usa el forward adoptado; se revisa si un banco nuevo cambia el resultado. |

## 4. Qué se implementa si Nico firma
1. `edgelab/holdout.py`: `A7_SEMILLA`, `a7_meses(anio)` (deriva de `a5_meses`: HOLDOUT idéntico, mueve 2 o 3 DESC a REP) y su test.
2. Preflight: una campaña `"particion": "A7"` falla si su familia tiene linaje con un mes movido.
3. `analizar_tabla.confirmar`: q 0,08 cuando las congeladas declaran A7.
4. Factor y CAMBIOS_DE_MEDICION con el alcance (sólo familias nuevas).

## 5. Qué firma Nico
«Firmo HOLDOUT-A7»: partición 4-5 / 5-4 / 3 para familias nuevas sin linaje, BH q 0,08 en su réplica, HOLDOUT y terminal sin cambios.
Si no la firma, la forma de detectar más es el forward de una sola mirada (ya en el código del PR 225), que no toca la gobernanza.
