# ORB del Nasdaq con contexto: a favor en HOLDOUT y pasa el control de multiplicidad (resultado, 2026-12-26)

Estado: RESULTADO de [PREREGISTRO.md](PREREGISTRO.md) (`ORB_CONTEXTO_NQ_HOLDOUT_20261226`). Generado por `python -m edgelab cerrar` desde `LECTURA.json` y los JSON de la corrida; no editar a mano.
Herramientas: `docs/research/orb_contexto_nq_holdout_20261226/leer.py`, `docs/research/orb_contexto_nq_holdout_20261226/verificar.py`, `edgelab/sdk/regla_fija.py`.

**Veredicto: A_FAVOR: neto 0,1885 R por día operado en HOLDOUT (p menor que una milésima, Sharpe 2,78) contra 0,1598 en DESC, y LORD++ rechaza (nivel 0,0036). La lectura es informativa (A6-2): no la promueve ni la pone en una cuenta. Desde 2025 y fuera de DESC casi no gana.**

Lectura en dos preguntas: ¿gana? Sí en HOLDOUT: intervalo de 0,102 a 0,273 R, positivo todos los años y también con costo adverso (0,1821). REP, ya gastado y con el reloj corregido, da 0,0634 R (p 0,1401). Juntos, 0,1373 R. ¿De dónde? Del contexto: la misma ruptura en días con 0 o 1 contexto pierde en los tres bloques (−0,0623 R en HOLDOUT, −0,0494 en REP).

## La regla entera, costo de MNQ, neto por día operado
| Corte | Días | Operaciones | Neto R | Desde | Hasta | Total R | Sharpe | p | Sin contexto | Total sin los 3 mejores días |
|---|---|---|---|---|---|---|---|---|---|---|
| DESC | 594 | 748 | 0,1598 | 0,1 | 0,222 | 94,92 | 2,38 | 0,0 | −0,0763 | 82,48 |
| REP | 189 | 234 | 0,0634 | −0,04 | 0,172 | 11,99 | 0,84 | 0,1401 | −0,0494 | 0,57 |
| HOLDOUT | 273 | 337 | 0,1885 | 0,102 | 0,273 | 51,47 | 2,78 | 0,0 | −0,0623 | 42,6 |
| Todo | 1.056 | 1.319 | 0,15 | 0,105 | 0,194 | 158,38 | 2,16 | 0,0 | −0,0683 | 145,33 |
| Fuera de DESC | 462 | 571 | 0,1373 | 0,071 | 0,201 | 63,46 | 1,9 | 0,0003 | −0,0572 | 52,04 |
| 2018-2024 | 847 | 1.048 | 0,1643 | 0,114 | 0,216 | 139,12 | 2,39 | 0,0 | −0,0631 | 126,89 |
| 2025-2026 | 209 | 271 | 0,0922 | 0,001 | 0,19 | 19,26 | 1,29 | 0,0417 | −0,0883 | 7,8 |
| 2025-2026 fuera de DESC | 105 | 134 | 0,0213 | −0,099 | 0,147 | 2,23 | 0,34 | 0,3669 | −0,0977 | −6,6 |

## Total por año, en R
| Año | DESC | REP | HOLDOUT | Todo |
|---|---|---|---|---|
| 2018 | 24,293 | 0,692 | 10,879 | 35,865 |
| 2019 | 4,464 | 0,689 | 1,28 | 6,432 |
| 2020 | 13,553 | 0,385 | 5,369 | 19,307 |
| 2021 | 4,07 | 3,131 | 6,362 | 13,563 |
| 2022 | 5,734 | −0,214 | 6,919 | 12,439 |
| 2023 | 14,842 | 3,387 | 7,284 | 25,513 |
| 2024 | 10,942 | 7,171 | 7,889 | 26,002 |
| 2025 | 14,311 | −2,26 | 1,661 | 13,712 |
| 2026 | 2,716 | −0,994 | 3,826 | 5,548 |

## Qué se aprendió
- El efecto no se achicó en HOLDOUT, donde se esperaba perder cerca de la mitad por la selección. En REP sí bajó a menos de la mitad.
- Desde 2025 rinde 0,0922 R por día contra 0,1643 antes; fuera de DESC, 2,23 R en 105 días.
- Está menos concentrada que la ruptura previa: sin sus 10 mejores días HOLDOUT conserva 25,98 de 51,47 R. Peor caída de la regla entera: −6,77 R, con hasta 16 días seguidos sin ganar.
- Se pisa en parte con la ruptura previa: correlación diaria 0,56, mensual 0,46.
- Con el código independiente del 23-dic y el reloj corregido coinciden 272 días de 273 en HOLDOUT, 267 de ellos a menos de un centésimo de R.

## Límites
- No es una prueba independiente de la ruptura previa: el mismo día se había leído HOLDOUT para esa regla, pariente cercana, y había salido a favor.
- REP no agrega una prueba: es la misma lectura del 23-dic con el reloj corregido; su veredicto publicado no cambia.
- La regla se eligió en DESC entre unas 130 variantes.
- De 2025 y 2026 hay 10 meses fuera de DESC: no alcanzan para decir si se debilitó.
- El deslizamiento de la apertura no está medido.

## Sin medir
- Deslizamiento real en la apertura.
- Resultado en vivo o en papel de esta regla con el reloj corregido.
- Cuentas prop con el neto de fuera de DESC.

Frecuencia: 10,11 días operados por mes en HOLDOUT y 10,06 en la regla entera; hasta dos operaciones por día.
Diagnóstico de grilla: una regla fija declarada; sin elección de parámetros en esta campaña.
K68: excluye — sesión con empalme, la siguiente y las que siguen a un hueco.
