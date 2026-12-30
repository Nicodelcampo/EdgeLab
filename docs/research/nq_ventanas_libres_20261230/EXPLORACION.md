# Nasdaq en los dos horarios con lugar: ninguna de cinco reglas paga (2026-12-30)

Estado: CERRADA. Sólo DESC. Plan en `IDEAS.md`, subido antes de medir; tabla completa en `TABLA.csv`.
Frecuencia: de 2,3 a 7,2 días por mes desde 2020.
Lectura en dos preguntas: **Pregunta 1, ¿gana neto?** No, ninguna. **Pregunta 2, ¿de dónde sale?** De ningún lado: el bruto no llega al costo y ninguna causa le gana a su control.

Variantes miradas: 5, una por idea.

| Regla | Ops | Bruto | t | Costo | Neto | p contra el control |
|---|---|---|---|---|---|---|
| EUROPA_TARDE | 1.011 | +0,005 | 0,7 | 0,034 | −0,029 | 0,41 |
| PREMERCADO | 686 | −0,026 | −3,3 | 0,028 | −0,055 | 0,96 |
| CHIPS_ASIA | 290 | −0,011 | −0,8 | 0,026 | −0,037 | 0,92 |
| BONO_CIERRA | 901 | +0,006 | 0,8 | 0,037 | −0,031 | 0,61 |
| DADO_VUELTA | 335 | −0,004 | −0,3 | 0,035 | −0,039 | 0,63 |

- PREMERCADO hace lo contrario de lo esperado: tras una noche movida, el Nasdaq devuelve un poco desde las 04:00. Operarlo al revés dejaría +0,026 brutos contra 0,028 de costo: tampoco paga.
- Los umbrales de tres reglas se bajaron antes de medir, porque operaban dos días por mes.
- Que `donde` diga que hay lugar significa que una regla buena serviría ahí, no que haya una.

Sigue: no afinar ninguna. No se abre REP ni HOLDOUT.

**Corrección K78 (2026-12-30):** la p de la causa estaba mal calculada con tamaños iguales. Las corregidas están en `TABLA.csv`: EUROPA_TARDE 0,39, PREMERCADO 0,90, CHIPS_ASIA 0,57, BONO_CIERRA 0,09 y DADO_VUELTA 0,84. Ninguna pasa y ninguna paga: no cambia la conclusión.
