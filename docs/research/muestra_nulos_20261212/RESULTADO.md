# MUESTRA_NULOS: el forward de 12 meses no pasa; con 4.000 mundos nulos nuevos, F12, P12 y F24 suben un poco los falsos (resultado, 2026-12-12)

Estado: RESULTADO — EF2 pre-registrado en [PREREGISTRO.md](PREREGISTRO.md) (`3` pruebas, familia `MUESTRA_CONFIRMACION`, registro
global `MUESTRA_NULOS_20261212`, commit `041cd47f` antes de correr, registro `401d24ca`). Código fijo en `401d24ca`. Corrida: 4 familias
× 2 nulos × 1.000 mundos nuevos (semillas [20261212, 0, r], r de 0 a 999), 900 s de reloj en 4 núcleos de la nube de Duet. Sólo filas DESC.

## Lo que importa
P(algún falso) por mundo, 4 familias juntas, pareado por mundo contra la base de cada alternativa, IC 95 % por bootstrap de mundos
(4.000 réplicas), 4.000 mundos por nulo:

| Alternativa | Base | Neto cero: alt / base | Neto cero: dif [IC] | Realista: alt / base | Realista: dif [IC] | Cumple el criterio 3 |
|---|---|---|---|---|---|---|
| F12 (+12 meses de forward, una mirada) | E0_sinfwd | 0,0828 / 0,0768 | +0,0060 [−0,0030, +0,0148] | 0,0238 / 0,0228 | +0,0010 [−0,0040, +0,0060] | no |
| P12 (1/2 de los meses a la réplica) | E0 | 0,0903 / 0,0798 | **+0,0105** [+0,0003, +0,0205] | 0,0233 / 0,0208 | +0,0025 [−0,0030, +0,0080] | no |
| F24 (+24 meses de forward, una mirada) | E0_sinfwd | 0,0840 / 0,0768 | +0,0073 [−0,0023, +0,0173] | 0,0255 / 0,0228 | +0,0028 [−0,0028, +0,0085] | no |

Decisión pre-registrada: **F12 no se adopta; E0 sigue.** El criterio 3 pedía, en los dos nulos, diferencia ≤ 0 y cota superior ≤ +0,01.
F12 sube los falsos en los dos nulos (+0,006 y +0,001) y su cota en neto cero es +0,0148. P12 los sube con un IC que no toca el cero
en neto cero. F24 queda entre las dos. Ninguna se informa como candidata.

El −0,004 de F12 en neto cero que se vio en MUESTRA_CONFIRMACION (200 mundos por familia) era ruido: con 5 veces más mundos, y semillas
nuevas, el signo se da vuelta. Los tres cambios van en la misma dirección: más meses en la réplica, sean del forward o de la exploración,
dejan pasar algo más de falsos, no menos.

## De dónde salen los falsos de más
- No hay una familia que los concentre. En neto cero F12 contra E0_sinfwd: externas 0,074 / 0,069, orb_v2 0,095 / 0,094, orb_v3 0,086 /
  0,070, reversión 0,076 / 0,074. En realista: 0,015 / 0,007, 0,028 / 0,024, 0,032 / 0,035, 0,020 / 0,025. Todas las familias en `resumen.csv`.
- Los mundos con algún falso no son los mismos entre la alternativa y su base. En neto cero, F12 tiene falsos en 175 mundos donde la base
  no y la base en 151 donde F12 no; en 156 los tienen las dos. P12: 235 contra 193 (126 ambos). F24: 218 contra 189 (118 ambos). Lo más
  probable (no medido) es que agregar días a la réplica cambie qué celdas pasan el corte por azar, con un saldo levemente desfavorable.
- La tasa de falsos de E0 en neto cero con estas semillas es 0,080, más alta que el 0,061 de la medición anterior con 800 mundos. Por eso
  el IC quedó en ±0,009 y no en los ±0,007 previstos; aun con la precisión prevista, una diferencia observada de +0,006 deja la cota sobre +0,01.

Frecuencia: no aplica — no es una estrategia que opere. Cada mundo evalúa las 10 celdas que la exploración elige del banco; los conteos
de falsos por mundo están en `filas.csv.gz`.

Lectura en dos preguntas: no aplica a operaciones; aplicada a la confirmación → pregunta 1 (¿F12, P12 o F24 dejan los falsos igual o
menos?) no: los tres los suben un poco, P12 de forma clara en neto cero; pregunta 2 (¿de dónde?) de ninguna familia en particular y de
mundos distintos a los de la base, no de un mecanismo localizado.

Diagnóstico de grilla: no aplica — la grilla es la del banco, igual para todas las alternativas; no se eligió ninguna perilla después de
ver resultados.

Episodios: no aplica — no hay serie de operaciones de una estrategia; cada mundo es una réplica nula con el signo de cada día sorteado.

## Recomendación
- La confirmación sigue siendo E0 con la partición 7:2 de A5. No se propone ningún cambio en el PR 220.
- No volver a proponer "más meses a la réplica" (forward de una mirada de 12 o 24 meses, partición 1/2) como fuente de muestra con el
  mismo corte de BH y los mismos filtros: la detección sube, pero los falsos también.
- Si se quiere más detección sin más falsos, la palanca a medir es el corte (q de BH o los filtros de bloques) junto con la muestra, no
  la muestra sola. No se mide acá.
- Los mercados nuevos del PR 214 siguen sirviendo sólo para ideas con una razón previa de transferencia, declarada antes de mirar.

Aporte al referente: evita adoptar un cambio al evaluador que en 800 mundos parecía gratis (F12 bajaba los falsos) y que con 4.000
mundos nuevos sube los falsos. El motor sigue confirmando con E0, cuyo error ya está medido.
