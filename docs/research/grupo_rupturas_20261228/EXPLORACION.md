# ORB_NQ, T, Som, Franklin, RQ5 y ES5N como grupo (2026-12-28)

Estado: EXPLORACION, sólo DESC. Nada confirmado. Plan subido antes de medir: `IDEAS.md`.

Frecuencia: ORB_NQ acompañada 6,8 días por mes (sin filtrar, 9,9); T acompañada 12,8 (17,7); RQ5 en NQ 13,3; ES5N 4,4.
Lectura en dos preguntas: Pregunta 1, T y ORB_NQ ganan neto cuando otra regla del grupo ya está abierta para el mismo lado, y casi nada cuando entran solas, antes y después de 2018. Pregunta 2, no es la hora, ni el envión previo, ni el salto de apertura; en reglas que no participaron el efecto es mucho más débil.

**Cuánto se miró:** parte A, 3 reglas con causas y 129 variantes cada una; B, 3 umbrales de votos; C, 3 condiciones en 8 tablas. Después de ver que «acompañada» pasaba, 24 revisiones (`ACOMPANADA.csv`) y 16 cuentas (`CUENTA.csv`). El HOLDOUT de estas reglas ya se vio en total, pero no con esta separación.

## Lo que sirve: entrar acompañada
Neto por operación, en rangos medios de 20 días.

| T y ORB_NQ juntas | Acompañada | Sola | Diferencia | t | p por azar |
|---|---:|---:|---:|---:|---:|
| Desde 2018 | +0,062 (1.230) | +0,009 (577) | +0,056 | 3,3 | < 0,002 |
| Antes de 2018 | +0,033 (1.109) | −0,020 (632) | +0,056 | 3,3 | < 0,002 |

- **ORB_NQ:** +0,084 contra +0,012 desde 2018; +0,048 contra −0,010 antes. **T:** +0,049 contra +0,007, y +0,015 contra −0,038.
- **La condición estaba escrita antes** y pasó primero con las ocho tablas juntas (t 2,6 y 2,8, p 0,001 o menos).
- **Aguanta** igualando la media hora de entrada, los últimos 45 minutos, lo andado desde 9:30 y el salto de apertura (t 2,4 a 3,3 en las dos épocas).
- **El que más aporta es Som** (t 3,0 y 3,1). Sin contar a Som el efecto queda desde 2018 (t 3,3) y no antes (t 0,6).
- **En otras diez reglas que siguen el movimiento es débil:** +0,014 (t 1,8, p 0,02) desde 2018 y +0,006 (t 0,7) antes. En las que van en contra, nada, como corresponde.
- Por año no es parejo: en T, 2021 y 2023 dan cero y 2022 da al revés (−0,107).

### En la cuenta mejora la calidad, no siempre la plata
Un micro cada una, DESC desde 2018. Lucid Flex 50K, 12 meses, si queda la mitad de la ventaja. No es un pronóstico.

| | USD por mes | Sharpe | Peor caída | Deja | Pierde |
|---|---:|---:|---:|---:|---:|
| ORB_NQ | 639 | 1,72 | 4.162 | 489 | 46 % |
| ORB_NQ acompañada | 648 | 2,01 | 2.543 | 527 | 55 % |
| T | 759 | 1,70 | 3.555 | 805 | 38 % |
| T acompañada | 693 | 1,79 | 3.336 | 609 | 37 % |
| T+R+Z | 1.413 | 2,43 | 4.453 | 1.455 | 36 % |
| T acompañada + R+Z | 1.347 | 2,51 | 3.441 | 1.291 | 31 % |
| T y ORB_NQ acompañadas + R+Z | 1.995 | 2,71 | 4.500 | 1.624 | 45 % |

- ORB_NQ gana lo mismo con 31 % menos de días y mucha menos caída. Pero la cuenta prop premia operar seguido, así que ahí no mejora.
- Doblar el tamaño cuando va acompañada sube la plata y también las cuentas perdidas (50 a 58 %).

## Lo que no sirve
- **Una sola posición por votos:** con 2 votos o más, Sharpe 1,61, menos que ORB_NQ sola (1,72) y que las cinco sumadas (1,85); antes de 2018, 0,11. No pasa. El avance por hora crece con 4 y 5 votos, pero con 3 es cero.
- **«Ya falló hoy»:** al revés de lo supuesto y sin fuerza (t 1,1).
- **Salir cuando otra regla entra en contra:** resta 0,008 (t −0,5).
- **Las cinco sumadas** hacen 3.200 USD por mes, pero funden la cuenta el 97 % de las veces.

## RQ5 y ES5N
| | Desde 2018 | t | Antes | t | Veredicto |
|---|---:|---:|---:|---:|---|
| RQ5 en NQ | +0,033 | 2,3 | +0,012 | 0,9 | gana, pero con caídas de 13.568 USD; sola en la cuenta pierde 56 % |
| RQ5 en ES | +0,008 | 0,6 | −0,006 | −0,5 | no |
| ES5N en ES | +0,057 | 2,1 | +0,050 | 2,1 | pareja en las dos épocas; pocas operaciones |

- Las 7 causas no las mejoran (p 0,17 a 0,63) y ninguna salida ni entrada suma en el año afuera.
- **ES5N** no sirve en la cuenta: sola pierde 95 % de las veces porque deja 144 USD por mes, y sumada a T+R+Z sube la pérdida de 36 % a 45 %. Queda para capital propio.
- Control: ES5N da igual que el código original en las 106 operaciones comparadas; RQ5 usa la misma función que dio sus números.

**Qué sigue:** la única novedad para confirmar es «T y ORB_NQ, sólo acompañadas», con la regla fija de arriba. A lápiz, una lectura de REP y HOLDOUT tendría más de 95 % de chances de verla si el efecto se mantiene y cerca de 60 % si queda la mitad. Lo decide Nico.

**Después (2026-12-28):** se leyó una vez en REP y HOLDOUT y no concluye: la diferencia queda en +0,020 (p 0,059) y las solas también ganan. T y ORB_NQ se operan siempre ([RESULTADO](../acompanadas_rep_holdout_20261228/RESULTADO.md)).
