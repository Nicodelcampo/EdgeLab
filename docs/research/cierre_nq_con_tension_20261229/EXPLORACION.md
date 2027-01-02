# La regla del cierre del Nasdaq suma al lado de T y ORB_NQ (2026-12-29)

Estado: LEÍDA después en REP y HOLDOUT: no concluye, conserva 36 % ([resultado](../cierre_nq_rep_holdout_20261229/RESULTADO.md)). Lo de abajo es sólo DESC.
Frecuencia: 8,2 operaciones por mes desde 2020.
Variantes miradas acá: 1 regla, 11 vecinas y 3 mercados más. Codex miró muchas otras antes y con esa cuenta la suya no pasaba la corrección (q 1).
Plan escrito antes: [IDEAS.md](IDEAS.md). Tablas: `TABLA`, `CRITERIOS`, `CANASTA`, `VECINOS` y `REVISION` (.csv).

**Lectura en dos preguntas:**
- **¿Gana neto?** En DESC sí: +23,36 USD por micro y operación desde 2020 (375 operaciones, t 3,1; costo 3,96). De 2012 a 2019, cero.
- **¿De dónde sale?** De la tensión. En los días sin VIX alto la misma regla pierde 3,00 USD. Diferencia +26,36 (p 0,010 repartiendo la etiqueta dentro del mismo año y tamaño de movimiento). Comparando días de igual año y tamaño, la diferencia baja a unos 15 USD: parte viene de que esos días se mueven más.

| Criterio escrito antes | Resultado | Pasa |
|---|---|---|
| Gana en los dos períodos | 2020-2022 +21,96; 2023-2026 +26,37 | sí |
| La tensión separa | p 0,010 | sí |
| Aporta, descontando lo que hicieron T y ORB_NQ ese día | +17,90, t 2,4 | sí |
| Gana cuando las dos están cerradas a las 15:02 | +23,88, 197 operaciones, t 2,0 | sí |

**Al lado de T y ORB_NQ** (un micro cada una, DESC desde 2020): de 863 a 1.063 USD por mes, Sharpe de 2,28 a 2,55 (p 0,03) y peor caída de 2.660 a 2.945 USD. Correlación diaria 0,09 con T y 0,16 con ORB_NQ. En 164 días duplica una posición ya abierta para el mismo lado: hay que contarla en el riesgo.

**Lo que la sostiene:** las 12 combinaciones de VIX (18 a 25) y hora (14:32 a 15:32) ganan; ES, YM y RTY ganan con tensión y pierden sin ella; aguanta sacar cualquier año, costo adverso (+22,36), quitar el stop (+21,69) y entrar un minuto después (+23,15).
**Lo que la debilita:** no existe antes de 2020; 2023-2026 solo tiene t 1,6 y 2025 pone más de la mitad; entrar 10 minutos tarde deja la mitad (+11,54); las ventas ganan casi el triple que las compras (35,58 contra 13,12); los 82 días que Codex no había contado dan +20,48 pero solos no alcanzan (t 1,3).

**Para una cuenta:** `exige` da EN VANO si va sola y POSIBLE al lado de ORB_NQ (pide 17,5 USD de bruto, tiene 27,3).
**Potencia de una lectura:** REP y HOLDOUT juntos, unas 285 operaciones. Se vería en 85 % de los casos si conserva todo, 38 % si conserva la mitad. Con REP solo, 52 % y 21 %: leerlos por separado no sirve.
**Sigue:** si Nico lo autoriza, una sola lectura de REP y HOLDOUT juntos, con la regla congelada. No combinar ni ajustar nada más antes.
