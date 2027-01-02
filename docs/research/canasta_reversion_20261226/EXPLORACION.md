# Canasta de reversiones de índices con miedo: ¿votar mejora?

Estado: EXPLORACION, sólo DESC. Nada confirmado.

**Respuesta: no. Votar no le gana a REVERSION_DE_DIA sola; la canasta es esa señal más operaciones que no pagan.** Donde REVERSION_DE_DIA está apagada, el resto de la canasta da +0,012 ATR (t 0,3; desde 2020, −0,038). Conviene quedarse con ella sola y contarla como una apuesta.

**Cómo:** ES, NQ, YM y RTY, 09:31 a 15:55, sin stop, VIX de la víspera arriba de 22, costo de micro, 2.330 sesiones DESC (2006 a julio de 2026). Neto en ATR por unidad operada; t y Sharpe por día, con todas las sesiones adentro. Caída en desvíos diarios de cada regla, para compararlas a igual riesgo. Dólares: un micro por voto.

| Regla (con VIX>22) | Ops/mes | Días | Bruto | Neto | t | Sharpe | Antes / desde 2020 (Sharpe) | Peor caída | Caída en USD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **REVERSION_DE_DIA** | 1,4 | 62 | +0,329 | **+0,302** | 2,7 | **0,84** | 0,66 / 1,14 | 15 | 1.557 |
| DEVUELVE | 3,6 | 150 | +0,144 | +0,117 | 1,8 | 0,59 | 0,72 / 0,50 | 34 | 7.981 |
| CAIDA_FUERTE | 4,2 | 132 | +0,104 | +0,083 | 1,4 | 0,47 | 0,36 / 0,64 | 22 | 5.431 |
| Canasta, una posición | 6,3 | 223 | +0,103 | +0,079 | 1,7 | 0,56 | 0,72 / 0,44 | 38 | 10.088 |
| Canasta, tamaño por votos | 6,3 | 223 | +0,162 | +0,138 | 2,2 | 0,72 | 0,71 / 0,83 | 24 | 11.723 |
| Canasta, 2 votos o más | 1,6 | 66 | +0,295 | +0,269 | 2,5 | 0,80 | 0,65 / 1,06 | 15 | 2.381 |
| Control: comprar siempre | 19,3 | 620 | +0,018 | −0,007 | −0,3 | −0,10 | −0,08 / −0,15 | 39 | 13.196 |

## Solapamiento
- **REVERSION_DE_DIA está entera adentro de DEVUELVE** (100 %, por definición: es sobreventa más la caída del cierre). El 71 % también es CAIDA_FUERTE. No son tres votos independientes.
- Al revés: 40 % de DEVUELVE y 24 % de CAIDA son REVERSION. DEVUELVE y CAIDA coinciden en cerca de un tercio. Se contradicen en 23 operaciones, que se anulan.
- Correlación diaria: REVERSION-DEVUELVE 0,74; REVERSION-CAIDA 0,65; DEVUELVE-CAIDA 0,43.

| Qué coincide | Ops | Neto | t por día |
|---|---:|---:|---:|
| Sólo CAIDA | 314 | +0,028 | 0,6 |
| Sólo DEVUELVE, compra | 73 | +0,001 | 0,7 |
| Sólo DEVUELVE, venta | 135 | −0,002 | 0,2 |
| DEVUELVE y CAIDA, sin REVERSION | 13 | −0,137 | −0,3 |
| REVERSION (trae DEVUELVE) | 47 | +0,305 | 2,1 |
| Las tres | 113 | +0,300 | 2,7 |

Con REVERSION prendida, que se sume CAIDA no cambia nada. «Más votos, más ganancia» (+0,016, +0,209, +0,300) es sólo que con más votos está REVERSION.

## ¿Mejora la ganancia por riesgo?
Diferencia de Sharpe, 90 % sorteando meses:
- Tamaño por votos: contra REVERSION −0,12 (−0,39 a +0,10); contra DEVUELVE +0,13 (−0,11 a +0,39); contra CAIDA +0,25 (+0,02 a +0,50).
- Una posición: contra REVERSION −0,27 (−0,71 a +0,14); contra DEVUELVE −0,03; contra CAIDA +0,10. No le gana a ninguna.
- Dos votos o más: contra REVERSION −0,04 (−0,14 a +0,03). Es casi lo mismo.

## Control: las mismas rachas de VIX en otras fechas
| Regla | Neto real | Neto corrido | p | Sharpe real | Sharpe corrido | p |
|---|---:|---:|---:|---:|---:|---:|
| REVERSION_DE_DIA | +0,302 | +0,187 | 0,15 | 0,84 | 0,47 | 0,05 |
| DEVUELVE | +0,117 | +0,055 | 0,16 | 0,59 | 0,25 | 0,09 |
| CAIDA_FUERTE | +0,083 | +0,051 | 0,30 | 0,47 | 0,19 | 0,14 |
| Una posición | +0,079 | +0,036 | 0,19 | 0,56 | 0,21 | 0,08 |
| Tamaño por votos | +0,138 | +0,077 | 0,17 | 0,72 | 0,35 | 0,03 |

**El filtro VIX>22 no queda demostrado:** sube el neto por operación, pero rachas iguales en otras fechas lo igualan 15 a 30 veces de cada 100. Sin filtro, REVERSION da +0,188 (t 2,8), Sharpe 0,91 y 3,1 operaciones por mes: el Sharpe no empeora por sacarlo. El p 0,01 publicado para DEVUELVE en `miedo_y_meseta_20261225` se midió distinto (corría las rachas entre los días con señal, promedio por día); acá se corren sobre el calendario y se pesa por operación.

## Junto a la ruptura del Nasdaq con contexto (media de 56 variantes, desde 2020, 969 sesiones)
Sharpe de la ruptura sola: 1,49. En su mejor época, elegida mirando.

| Se le suma | Correlación diaria | Sharpe propio | Juntas a 0,25 / 0,5 / 1 de su riesgo | A 0,5 con media ventaja |
|---|---:|---:|---:|---:|
| REVERSION_DE_DIA | +0,02 | 0,98 | 1,68 / **1,76** / 1,73 | 1,54 |
| Tamaño por votos | +0,01 | 0,71 | 1,61 / 1,64 / 1,54 | 1,48 |
| DEVUELVE | +0,02 | 0,43 | 1,54 / 1,51 / 1,34 | 1,42 |
| Una posición | +0,01 | 0,38 | 1,53 / 1,49 / 1,31 | 1,41 |

La mejora con REVERSION (+0,27; 0,05 a 0,54) pierde firmeza sin 2025: 1,16 a 1,36 (−0,15 a +0,53). Antes de 2020 la ruptura pierde (Sharpe −0,48) y nada la rescata.

## En contra
- **Muy pocos casos:** REVERSION con miedo tuvo 21 días desde 2020, y el 9 de abril de 2025 solo hace el 44 % de esa ganancia. En 2023 y en 2026 no hubo ninguno.
- Sin los 10 mejores días de toda la muestra, a REVERSION le queda el 17 % de la ganancia, a DEVUELVE el 2 %, a la canasta de una posición nada (−2 %) y a CAIDA, pérdida.
- La canasta de una posición perdió en 2018, 2021, 2022, 2023, 2024 y 2026. 2022 le costó más o menos lo que ganó en 2020.
- Las tres señales y el corte de 22 ya se habían elegido con estos mismos días.
- Las caídas en dólares usan el ATR de cada época: con el Nasdaq de hoy serían mayores.

**Variantes miradas:** 8 reglas con filtro y 6 sin filtro, 2 controles de comprar siempre, 6 combinaciones exactas y 4 series por 3 pesos junto a la ruptura. La lectura «el resto de la canasta no paga» se hizo después de ver la tabla.

## Sigue
No armar la canasta ni nominarla. REVERSION_DE_DIA sola, como agregado chico de la ruptura y en papel; que sea con o sin VIX>22 no está decidido.

Línea de factor propuesta: `F-CANASTA-REVERSION-MIEDO` · NO_REPETIR · «Votar entre REVERSION_DE_DIA, DEVUELVE y CAIDA_FUERTE con VIX>22 no le gana a REVERSION_DE_DIA sola (Sharpe 0,72 contra 0,84); fuera de ella el resto da +0,012, t 0,3, DESC».

Reproducir: `PYTHONPATH=. python docs/research/canasta_reversion_20261226/canasta.py <nq.pkl>` (el pkl sale de `miedo_y_meseta_20261225/nq.py`).
