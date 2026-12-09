# MOTOR_ESTADOS_EXTREMO: resultado (2026-12-09)

Estado: RESULTADO — REFUTADA en REP (lectura informativa por potencia: 0,08 y 0,06, MDE al 80 % 0,36 R para D1).

## Resultado (largo tras IBS(t) < 0,2, salida de Carril 2, ES/NQ/YM/RTY D1, roll ajustado, costos canónicos)
| Corte | DESC (descriptivo) | REP (decide) |
|---|---|---|
| X expansión | +0,058 R (n 510) | −0,001 R (n 131) |
| N sin expansión | −0,011 R (n 692) | **+0,324 R** (n 188) |
| D1 = X − N | +0,068 (z 0,93) | **−0,325 (z −2,15)** |
| LL dos cierres extremos | +0,127 R (n 69) | −1,01 R (n 5) |
| D2 = LL − L1 | +0,115 (z 0,67) | sin muestra (n 5) |
| Evento completo IBS < 0,2 | +0,018 R (n 1.202) | +0,190 R (n 319) |

Lectura en dos preguntas: P1 NO_CONFIRMA — D1 y D2 negativas en REP (BH q 0,10 sin rechazos); D1 va en contra con z −2,15. P2: la
comparación es dentro del mismo evento (mismo lado y mismo cierre extremo), así que la exposición larga y la reversión común del IBS quedan
controladas; la expansión no agrega, resta.

## Qué dice
- La pista de la expansión (baX, aaX en DESC) era ruido de selección: en datos no usados se da vuelta.
- La reversión tras un cierre en el mínimo sigue fuerte en REP (+0,19 R, igual que el IBS de Carril 2), y es más fuerte en días **normales**
  (+0,32). No se usa: REP ya estaba visto para el IBS (Carril 2) y esta familia no elegía ese corte.
- LL casi no tiene operaciones: el segundo cierre en el mínimo suele caer con la posición del primero todavía abierta (una posición por
  instrumento en el simulador).

Diagnóstico de grilla: sin barrido; una regla y dos cortes declarados antes.
Episodios: DESC 1.202 operaciones (≈ 110 meses), REP 319 (≈ 31 meses).
Frecuencia: la regla con expansión daba ≈ 4 operaciones por mes; la regla completa ≈ 12. Ninguna se agrega: el corte X no tiene ventaja.
