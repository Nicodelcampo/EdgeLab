# Cartera débil provisional, segunda versión: tope calibrado, familia IBS, confirmación del PR 225 y REP del lote 7 (2026-12-12)

Estado: RESULTADO (lectura de lo ya medido; no agrega pruebas, no lee bloques nuevos ni toca HOLDOUT/EMBARGO/TERMINAL).
North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Frecuencia: la cartera final (IBS como familia, con el tope directo) opera ≈ 8,8 ops/mes de muestra (75 meses, 1.610 sesiones) con +0,093 R/mes esperado con la media posterior; esta lectura no mide t mensual ni % de meses positivos (`cartera_provisional_r2_desc_rep.json`, `despues.riesgo`).
Herramienta: `tools/cartera_provisional_r2_20261212.py` (`leer` sólo DESC, `leer_rep` DESC+REP). Corridas en Kaggle:
`nicolasbuttaro/edgelab-cartera-provisional-r2-20261212` versión 3 (commit `0b2899ce`, DESC) y
`nicolasbuttaro/edgelab-cartera-provisional-rep-20261212` versión 1 (commit `969efa01`, DESC+REP). Entradas: lote 6 `4376b54c…`,
`917552e8…`; lote 7 `550de606…`, `48e074ed…`. Salidas: `cartera_provisional_r2_desc.json` sha256 `9a693832…` y
`cartera_provisional_r2_desc_rep.json` sha256 `88ec9dbc…` (coinciden con el volcado del log).

## Qué se hizo

Nico (2026-12-12): «Si sumalo e Iterá aplicando lo nuevo sobre lo anterior». Se rearmó la cartera provisional con:

1. La regla final de este PR (BAYES con π aprendido, tope de riesgo con holgura 1,44: R6 y R7).
2. IBS en ES, YM, RTY y EMD como UNA idea dependiente (misma regla en cuatro contratos de índices; el lote 7 la cuenta como pata de
   Carril 2). Entra a la tanda como una sola medida (unión de sus operaciones, error agrupado por día), con un solo P(real) y el mismo
   peso en cada contrato; Σ pesos ≤ 1 se cuenta por contrato.
3. Primero sólo DESC (lote 6), con la reversión de metales en papel. Después, lo nuevo sobre lo anterior: DESC+REP (lote 7, REP leído
   una vez en el PR 211) con sus refutaciones: las 21 celdas con placebo de momento (reversiones y continuaciones en GC, SI y CL)
   quedaron refutadas en el pre-registro (neto − placebo −0,038 R/op en DESC+REP), así que salen con peso 0 y sin papel. Siguen dentro
   de la tanda para aprender π, porque se midieron igual que las demás.
4. Riesgo con la media posterior (no la de muestra), con la frecuencia medida de cada celda (operaciones por mes de muestra) y por
   bootstrap de bloques de 21 sesiones del P&L diario: «común» remuestrea los mismos días para todas las celdas (el factor común de los
   índices queda adentro); «independiente» remuestrea cada celda por su lado.
5. Confirmación del PR 225: una mirada a los 24 meses de forward, BH q 0,08. Chance aproximada por prueba z unilateral sobre la
   posterior (entre α = q y α = q/m). No incluye la réplica A5 aparte: es una cota optimista.

## Las carteras, con la misma creencia (DESC+REP) y la misma matriz diaria

| cartera | celdas con peso | Σ pesos | R/mes esperado | chance de pérdida 24 m (común) | caída p95 a 742 ses. (común / indep.) | P(caída > 8R) |
|---|---|---|---|---|---|---|
| Lote 6 DESC, prior por tipo (ES 0,25, EMD 0,163, RTY 0,103) | 3 | 0,52 | +0,077 (prometía +0,060) | 23,6 % | 6,2 / 3,8 R | 1,0 % |
| Lote 7 DESC+REP, prior por tipo (ES 0,25, RTY 0,094, temporada RTY 0,008) | 3 | 0,35 | +0,055 (prometía +0,046) | 22,5 % | 4,0 / 3,3 R | 0 % |
| Regla final, IBS como cuatro celdas sueltas (k 32, π 0,50) | 7 | 0,69 | +0,083 | 21,3 % | 5,9 / — R | 1,1 % |
| Regla final, IBS como familia (k 29, π 0,38) | 7 contratos | 1,00 por contrato | +0,126 | 23,9 % | **10,8** / 5,0 R | **15,2 %** |
| **La misma, con el tope directo (× 0,738)** | 7 contratos | 0,74 por contrato | **+0,093** | 23,9 % | **8,0** / 3,7 R | **5,0 %** |

Sólo DESC (antes de sumar REP), la misma familia daba +0,140 R/mes, pérdida a 24 meses 17,2 % y caída p95 6,8 R: REP bajó la
creencia (P(real) de la familia de 0,988 a 0,963) y sobre todo agregó caída (en muestra, de 2,7 a 5,2 R).

## Decisiones (siguiendo el North Star, sin pedirle nada a Nico)

- **El tope de la regla no alcanza para esta cartera y se usa el tope directo.** La regla final pone el tope con la fórmula
  k·σ·√742 y holgura 1,44 (calibrada en R7 con celdas que no comparten factor). Acá la fórmula da 8,3 R y deja pasar todo, pero el
  bootstrap con factor común da 10,8 R de caída p95 y 15 % de chance de pasar 8R. Como escalar los pesos escala la caída igual, se
  achica todo por 8/10,84 = 0,738: caída p95 8,0 R y 5,0 % de pasar 8R, que es el nivel del tope calibrado (5,3 %). R/mes +0,093.
- **IBS es una familia, no cuatro ideas.** Contada por separado, π llega al máximo (0,50) y la cartera reparte peso; contada como una,
  π baja a 0,38 y su P(real) común (0,963) es mayor que el de cualquier contrato suelto salvo ES. Tratarla como independiente esconde
  la mitad de la caída (5,0 contra 10,8 R).
- **La temporada de resultados en RTY queda con 0,050 por contrato, no con peso mínimo.** Con π aprendido 0,38, su P(real) sube a 0,53
  (con prior por tipo era 0,17); la regla decide el peso y no se fuerza a mano.
- **Los rolos de índices en HG y CL quedan con pesos chicos (0,018 y 0,003).** No tienen placebo de momento, así que la refutación del
  lote B no los toca; en REP CL fue negativo y la regla ya casi no le da peso.
- **Nada en papel.** La reversión de metales quedó refutada con REP; deja de seguirse.

## La cartera provisional que queda (pesos por contrato, con el tope directo)

| celda | peso | P(real) | media posterior R/op | operaciones/mes |
|---|---|---|---|---|
| IBS en ES, YM, RTY y EMD (familia) | 0,167 en cada uno | 0,963 | +0,095 | 6,0 entre los cuatro |
| TEMPORADA_RESULTADOS__RTY | 0,050 | 0,533 | +0,039 | 1,6 |
| ROLO_INDICES__HG | 0,018 | 0,429 | +0,012 | 0,4 |
| ROLO_INDICES__CL | 0,003 | 0,277 | +0,003 | 0,8 |

Rentable sin confirmación: +0,093 R por mes esperado (cerca de 2,2 R en 24 meses), con 24 % de chance de ir perdiendo a los 24 meses
y 21 % a 742 sesiones. Es la idea de Nico («La mayoría no tendrá potencia… Se puede ser rentable igual»), con números: tres de cada
cuatro caminos terminan arriba, y la caída se mantiene en el tope.

## Chance de confirmar a los 24 meses (PR 225, q 0,08)

| idea | operaciones en 24 m | P(confirma), α = q | α = q/m |
|---|---|---|---|
| Familia IBS (una prueba) | 145 | 26 % | 11 % |
| IBS__ES solo | 34 | 26 % | 7 % |
| IBS__EMD / RTY / YM solos | 34 a 39 | 15 % a 18 % | 3 % a 4 % |
| TEMPORADA_RESULTADOS__RTY | 38 | 12 % | 4 % |

La familia, probada como una sola idea, es la que tiene más chance, y aun así está lejos de una confirmación probable: la cartera
vive del freno en vivo, no de confirmar. No pude verificar la cifra de «~64→76 %» que circuló para la confirmación del PR 225: con esta
cuenta no aparece.

Lectura en dos preguntas: no aplica `decidir` — no es una prueba nueva sino el armado de la cartera con celdas ya leídas (lotes 6 y 7);
¿gana? ninguna celda ni la familia confirman (familia IBS t 2,50 en DESC+REP, P(real) 0,963 bajo la mezcla); ¿de dónde? la familia IBS
explica el 80 % del R/mes esperado, y el lote B con placebo de momento queda refutado y fuera.

## Lo que falta para que esta cartera vaya al forward

El forward semanal hoy lee sólo ETF y FX. Los contratos de esta cartera (ES, YM, RTY, EMD, HG, CL) están en el dataset de ticks que
sube el registrador de NT8. Hace falta que el forward lea ese dataset en Kaggle con el lector de operaciones por celda del PR 211, y
congelar la cartera una sola vez cuando todas sus líneas tengan lector.
