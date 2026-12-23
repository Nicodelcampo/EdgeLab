# Muchas reglas débiles juntas: no se pagan solas, pero filtran a los módulos

Estado: EXPLORACION (sólo DESC; nada nominado). Continúa `docs/research/forja_20261223/EXPLORACION.md`.

## Qué se miró
1. **Una regla, 16 mercados a la vez.** 1.809 reglas de la forja con cero o una condición, y 1.809 falsas (señal y factores de otra sesión). Se elige por ganancia bruta conjunta en el taller y se mira en el examen.
2. **Voto.** Las reglas con t ≥ 3 en el taller (465 reales, 144 falsas) arman una posición neta por mercado y vela. Se opera cuando el voto pasa un umbral: 3 cortes de t × 4 umbrales.
3. **Lente.** El voto de NQ, conocido al cierre de la vela anterior, como filtro de entrada de los 13 módulos con operaciones en Nueva York: 3 cortes × 2 umbrales, reales y falsos.

## Qué dio
| Reglas elegidas en taller | Reales | Examen (t media) | Positivas | Falsas | Examen (t media) | Positivas |
|---|---:|---:|---:|---:|---:|---:|
| t ≥ 2,5 | 874 | +1,40 | 83 % | 473 | −0,13 | 47 % |
| t ≥ 3,5 | 212 | +2,09 | 93 % | 27 | −0,34 | – |
| t ≥ 4 | 79 | +2,75 | 99 % | – | – | – |

- **Hay estructura común entre mercados**, y se repite en meses que no eligieron. Lo más frecuente: después de un día tranquilo, seguir la ruptura; después de uno amplio, ir en contra.
- **No alcanza para operar.** Voto real en el examen: bruto +0,015 ATR por operación (t 2,3 a 3,2), costo 0,041, neto −0,026. El voto falso: bruto −0,005. Subir el umbral no concentra la ventaja.
- **Como filtro de lo que ya opera, sí aporta** (corte 3, umbral 0,5; neto en desvíos del módulo, examen):

| | Operaciones | Neto | t por día |
|---|---:|---:|---:|
| A favor del voto | 1.907 | +0,087 | 2,5 |
| En contra | 580 | −0,097 | −3,9 |
| A favor menos en contra | | | 3,3 |
| Lo mismo con el voto falso | 1.776 / 1.406 | −0,018 / +0,028 | −0,9 |

- En contra pierden 8 de los 9 módulos que tienen alguna, y 8 de 9 años. La mayoría (436 de 580) son de W; sin W son 144, con −0,148.
- Los 13 módulos juntos, por día: todos, t 0,56; sin las en contra, 1,06; sólo a favor, 2,54.
- **No es sólo ir con el día.** Con el signo del día, VWAP, media, noche, ayer, clase y banda de ruido en la misma regresión, el voto queda en t 2,05. La noche también suma (2,10).

## Cuidado
- El examen ya se miró en otras tandas: es guía, no prueba. Los módulos se armaron afuera, con años que se pisan con éstos.
- «Sólo a favor» fue flojo en 2019 y 2024.
- El umbral no se eligió con el examen, pero se vieron las seis combinaciones: diferencia entre t 1,9 y 3,3, todas del mismo signo.

## Forja en Kaggle
- Las cinco primeras corridas no sirvieron: al depósito le faltan 6J y NKD, y el programa los esperaba. Ahora pregunta qué hay antes de lanzar y corta enseguida si algo falta.
- Tres corridas nuevas, una por cuenta: 35 de 35 grupos en 4 a 5 minutos.
- Total: 43.486 bases reales y 44.303 falsas. Terminadas: 40 contra 34. Canasta real en el examen: neto −0,018, t −1,8. **Buscar mercado por mercado no encuentra nada**; juntar mercados, sí.

## Sigue
1. Pasar la forja a modo conjunto: puntuar cada regla en todos los mercados a la vez y sumar las buenas al voto.
2. Con más reglas, repetir el filtro en V, ORB, PÁNICO, T, R y Z.
3. Si se sostiene, congelar voto y umbral antes de pedir REP.
