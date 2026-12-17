# Triage con encogimiento medido por familia: resultado (2026-12-12)

Estado: RESULTADO. NO_MEJORA en las dos pruebas: el factor por familia no ordena mejor que el triage de hoy qué ideas pasan la puerta de
costo. El triage queda como está (efecto publicado × 0,42 para todas, y la puerta COSTO_ALTO con el bruto medido en calibración,
`bruto_puerta` del PR 211). Campaña `TRIAGE_ENCOGIMIENTO_20261212`, familia `TRIAGE_IDEAS`, 2 pruebas contadas antes de medir.
Sólo DESC ya publicado; no se leyó REP, HOLDOUT, EMBARGO ni TERMINAL. North Star sha256
`16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`. Pre-registro: `PREREGISTRO.md`. Script: `tools/triage_encogimiento.py medir`.
Salida completa: `resultado.json`.

## Pregunta 1, ¿predice?
37 celdas, 12 familias, 12 celdas con bruto medido ≥ 2× costo medido (Y1). Bootstrap por familia, 2.000 remuestreos, semilla 20261212.

| puntaje | AUC Y1 | ΔAUC (IC 90 %) | P(ΔAUC > 0) | MAE de q | ΔMAE (IC 90 %) | decisión |
|---|---|---|---|---|---|---|
| A, triage de hoy (q esperado) | 0,750 | — | — | 6,70 | — | queda |
| B, factor de la familia sin la celda | 0,617 | −0,133 (−0,375 a +0,074) | 0,12 | 5,85 | −0,85 (−1,60 a −0,29) | NO_MEJORA |
| C, factor de la clase con la familia afuera | 0,472 | −0,278 (−0,462 a −0,020) | 0,03 | 6,71 | +0,00 (−1,00 a +1,06) | NO_MEJORA |

El triage de hoy ya ordena: AUC 0,75 para «el bruto va a pagar la puerta» sólo con el esperado del asignador. El factor por familia
empeora el orden (B) y el factor por clase lo empeora más (C, el IC no toca el cero). B mejora el nivel (MAE −0,85, IC lejos del cero)
porque achica casi todo hacia cero, que es donde cae el bruto medido en promedio, pero eso no ayuda a elegir.

Sensibilidades (no deciden): sin los lotes 4 y 5, ΔAUC B −0,14 y C −0,13; con la puerta en 1× costo, B −0,10 y C −0,31; κ 0,5 y 5
dan lo mismo (B −0,14 y −0,13, C −0,28 y −0,27). Ninguna da vuelta el signo.

## Pregunta 2, ¿de dónde? (no mata)
Factor medido / esperado por familia (Σq_med / Σq_esp; negativo = bruto medido negativo):

| familia | celdas | factor | pasan la puerta |
|---|---|---|---|
| IBS | 4 | +1,81 | 4 |
| RACHA_REV | 1 | +2,26 | 1 |
| EXTREMO10_TEND | 5 | +0,74 | 2 |
| ESTIRADO_REV | 5 | +0,70 | 1 |
| TEMPORADA_RESULTADOS | 2 | +0,24 | 1 |
| CARRY_FUTUROS | 1 | +0,17 | 0 |
| CIERRE_EXTREMO_CONT | 1 | −0,01 | 0 |
| ROLO_INDICES | 5 | −0,14 | 1 |
| GAP_CONT | 1 | −0,63 | 0 |
| ANUNCIOS_MACRO | 4 | −0,77 | 0 |
| FUERA_RANGO_CONT | 1 | −1,02 | 0 |
| SHOCK_REV | 7 | −4,21 | 2 |

- El factor global es −0,40: en nuestro dato, el bruto de las ideas publicadas cae en promedio a cero o abajo, no al 42 % del publicado.
  El 0,42 de McLean y Pontiff es optimista en NIVEL para estas ideas; el orden lo sigue dando el esperado.
- Dentro de una familia las celdas no se parecen: SHOCK_REV tiene 2 celdas que pasan la puerta y 5 con bruto muy negativo; ROLO_INDICES
  pasa en HG y pierde en GC y SI. Con 1 a 7 celdas por familia el factor es mayormente ruido de celda, y por eso no ordena.
- Por clase tampoco: la clase junta familias que van para lados opuestos (en Metals, EXTREMO10_TEND con SHOCK_REV y ROLO_INDICES).
- Potencia en nivel: la suma de β del lote 6 es 2,25 contra 1 GANA observada (32 celdas); en los lotes 4 y 5, 2,66 contra 0 (5 casos,
  β con el efecto publicado entero). En total 4,9 esperadas contra 1: la β del triage sobreestima en nivel unas 3 a 5 veces. Dentro del
  lote 6 la β ordena bien (AUC 0,89 contra GANA), pero con una sola GANA eso no dice casi nada.
- Contra Y2 (t neto ≥ 1,5, sólo IBS): A 0,85, B 1,00 (porque IBS es su propia familia), C 0,33. Descriptivo.
- Mini-Builder y SQX (PR 212) y las fuentes de muestra de confirmación (PR 220) no tienen esperado contra medido por celda; los dos
  coinciden con la lectura en nivel: con la potencia real, casi nada llega a confirmarse.

## Qué cambia en el triage
1. No se agrega un factor por familia ni por clase: no ordena mejor y por clase ordena peor.
2. El nivel sí está mal: el bruto esperado con 0,42 sobreestima lo que mide nuestro dato. La corrección que ya existe es la correcta:
   `bruto_puerta` del PR 211 usa el mínimo entre el bruto esperado y el bruto medido en meses de calibración. Lo que este resultado agrega
   es que esa medición en calibración no es opcional para ideas publicadas: sin ella, la puerta pasa ideas que en nuestro dato tienen
   bruto cero (ANUNCIOS_MACRO, CARRY_FUTUROS y 13 de las 32 celdas del lote 6, con bruto negativo).
3. La β del triage sirve para ordenar, no para prometer cuántas ideas se van a confirmar: al planear una ronda, contar con unas 3 a 5
   veces menos confirmaciones que la suma de β.

Frecuencia: no aplica; no es una estrategia, no opera. Mide un factor del triage sobre 37 celdas ya medidas.
Lectura en dos preguntas: ¿predice? no; el factor por familia baja el AUC de 0,75 a 0,62 y el de clase a 0,47 (NO_MEJORA en las dos
pruebas). ¿de dónde? el bruto medido cae en promedio a cero o abajo (factor global −0,40) y varía tanto dentro de cada familia que un
factor por familia es ruido; lo que sirve es medir el bruto de cada idea en calibración antes de gastar la prueba.
