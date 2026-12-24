# Forja: programa que crea, corta y compara estrategias sin modelo de lenguaje

Estado: EXPLORACION (sólo DESC; nada nominado). Módulo `edgelab/forja`, guía en `docs/FORJA.md`.

## Iteración 1
Fábrica por etapas, doble falso, reparto de brazos y lanzamiento a Kaggle. Primera tanda local de 9 minutos: 11.934 bases reales (65 millones de variantes) y 11.949 falsas.

## Iteración 2: qué se corrigió
- **Repetidas.** De 29 «terminadas reales», 17 eran la misma estrategia: la mutación cambiaba un parámetro que no altera ninguna operación. Quedan 12 reales y 4 falsas. Ahora se comparan las operaciones, no la ficha.
- **Hijas.** Heredan la suerte de la madre e inflaban la evidencia del brazo. Ya no cuentan como evidencia.
- **Cortes.** Medidos con ventaja plantada en NQ, 6J y oro (4.110 bases completas):

| Corte (t a ¼ y a ½ de los meses) | Trabajo | Encuentra de 0,05 ATR | De 0,03 ATR | Sin ventaja |
|---|---|---|---|---|
| sin segundo corte ni mínimo (t ≥ 0) | 0,74 | 445 | 39 | 2 |
| **1,8 y 2,2 (el que se usa)** | **0,44** | **412** | **31** | **1** |
| 2,1 y 2,2 | 0,41 | 394 | 29 | 1 |
| 2,4 y 2,6 | 0,35 | 305 | 22 | 1 |

  El corte vigente queda: subirlo rinde 2 % más por cómputo y pierde ventajas chicas.
- **Descartado:** exigir que cada condición sirva por separado. No separa mejor lo real de la suerte.

## Lectura
- **Con lo corrido hasta ahora no hay ventaja.** Canasta real en el examen: 8 estrategias, 41 operaciones por mes, neto −0,015 ATR, t −1,5. Falsa: 4 estrategias, −0,025, t −2,5.
- **Piso de detección:** una ventaja de 0,05 ATR por operación aparece en 1 de cada 3 bases que la tienen; una de 0,03, en 3 de cada 100. Más volumen de cómputo no baja ese piso; lo bajan más operaciones por mes o juntar evidencia entre mercados.
- **Costo:** unas 44 bases por segundo entre los tres procesos locales, reales y falsas.

## Sigue
Correr en Kaggle con la versión corregida. Los dos primeros kernels salieron con la versión anterior; al recogerlos se quitan las repetidas.
