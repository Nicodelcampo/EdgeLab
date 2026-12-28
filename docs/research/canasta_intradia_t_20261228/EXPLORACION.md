# Cómo se eligió la canasta intradía de NQ, y T original contra T con causas (2026-12-28)

Estado: EXPLORACION (sólo DESC desde 2020; ideas escritas antes en `IDEAS.md`). La lectura de REP y HOLDOUT está en `RESULTADO.md`.

Frecuencia: T+R+Z opera unos 19 días por mes; T sola casi lo mismo, R y Z menos de 3 días cada una.
Lectura en dos preguntas: Pregunta 1, T+R+Z deja +1.840 USD por mes con un micro cada una. Pregunta 2, sale de juntar reglas que casi no se parecen: la correlación entre T y R es 0,34 y la de Z con las demás, negativa.

**Cuánto se miró:** 383 combinaciones de ocho reglas, 14 formas de dar tamaño a T y tres cuentas.

| Lucid Flex 50K, 12 meses, mitad de la ventaja | USD por mes sin quita | Sharpe | Deja | Pierde |
|---|---|---|---|---|
| **T+R+Z (elegida)** | 1.840 | 2,96 | +1.517 | 36 % |
| T+R+Z, T con causas | 2.355 | 3,04 | +1.687 | 44 % |
| T sola | 950 | 2,06 | +886 | 34 % |
| T sola, con causas | 1.465 | 2,33 | +1.234 | 41 % |
| T con ORB_NQ | 1.562 | 2,23 | +1.115 | 46 % |
| Las ocho juntas | 5.085 | 2,52 | −207 | 94 % |

- **Las ocho juntas ganan casi el triple y funden la cuenta:** caen hasta 10.248 USD y la cuenta admite 2.000. Son para capital propio o para repartir en varias cuentas.
- **La elección no es fina:** eligiendo con años pares sale T+Z+V, con impares T+R con causas, y en la otra mitad quedan en los puestos 65 y 20 de 383. T está siempre.
- **T con causas necesita colchón** (`TAMANOS.csv`). En la canasta, mitad de la ventaja: en 50K suma 170 USD y pierde 8 puntos más seguido; en 150K suma 486 y pierde 8 puntos menos seguido.
- El peor momento del día se midió minuto a minuto con las posiciones juntas. U1-CRUZADO quedó afuera por historia corta.

**Qué sigue:** la lectura única de `PREREGISTRO.md`.
