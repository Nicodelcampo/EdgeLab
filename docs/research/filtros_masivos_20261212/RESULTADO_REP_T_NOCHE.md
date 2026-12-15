# Réplica REP de T-NQ sin noche estrecha: no confirma; como regla operable queda refutada (resultado, 2026-12-12)

Estado: RESULTADO de `PREREGISTRO_REP_T_NOCHE.md` (una lectura). Datos: `RESULTADO_REP_T_NOCHE.json`.

| | DESC (nominación) | REP (réplica) |
|---|---|---|
| Operaciones (sin / con) | 1.983 / 451 | 569 / 141 |
| Media sin noche estrecha | +0,055 R | **−0,033 R** |
| Media con noche estrecha | −0,159 R | −0,067 R |
| Madre (T-NQ completa) | +0,015 R | −0,040 R |
| Diferencia sin − con, p placebo | +0,21 R, p 0,0002 | +0,034 R, p 0,32 |

- Por la regla de decisión: **SIN_POTENCIA** (la diferencia tiene el mismo signo pero es 6 veces más chica y no significativa).
- Por la cláusula de refutación del mismo pre-registro: **refutada como regla operable** (la media sin noche estrecha es negativa en
  REP, t mensual −0,71): el filtro no salva a T. T-NQ completa pierde en REP (−0,04 R/op neto).
- Lo que queda: el orden (T peor en noches estrechas) tiene el mismo signo en las dos muestras, chico. No justifica forward propio.
- Una corrida anterior abortó en la validación (la guarda del motor sólo aceptaba DESC) antes de calcular nada; se arregló con un
  parámetro explícito `bloque="REP"` (nunca HOLDOUT, con test) y esta es la única lectura.

Frecuencia: T-NQ en REP (~8–15 ops/mes totales, ~35–40% excluidas por noche estrecha; R/mes neto negativo sin el filtro).

Lectura en dos preguntas: ¿gana? NO: −0,033 R por operación en REP; ¿de dónde? el filtro tampoco separa (+0,034 R contra placebo, p 0,32).
