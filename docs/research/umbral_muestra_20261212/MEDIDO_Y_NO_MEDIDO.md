# UMBRAL_MUESTRA: qué se midió y qué no (2026-12-12)

## Medido
- Para F12, P12 y F24, el q de BH (grilla de 10 valores entre 0,10 y 0,005) más alto que deja P(algún falso) en el nivel de su base
  con q 0,10 en los dos nulos, con 8.000 mundos nulos de calibración. Las tres eligieron 0,08.
- Con ese q, falsos en 12.000 mundos nulos nuevos (verificación), detección y FDR con efecto plantado de 0,05, 0,10, 0,15 y 0,25 R
  (2.800 mundos), pareado contra la base, con IC 95 % por bootstrap.
- Que `armas_umbral` con q 0,10 confirma lo mismo que `armas_nulos` (test).

## No medido
- Otras perillas del corte (bloques positivos, sesiones mínimas): no se tocaron.
- Efectos que no son constantes en el tiempo.
- Forward real: el del banco son los últimos 24 meses DESC. Lo que cuesta esperarlos se informa, no se mide.
- Si conviene también bajar q en E0 sin más meses: no es la pregunta (bajaría falsos y detección a la vez).
- Ninguna fila de REP, HOLDOUT, EMBARGO o TERMINAL: el cargador estricto no las parsea.
- Kaggle: no se usó. Corrió en la nube de Duet con el código fijo del commit 6bd34379.
