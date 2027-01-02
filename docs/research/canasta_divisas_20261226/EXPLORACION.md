# Canasta de divisas: yen de pago y Asia atrapada

Estado: EXPLORACION, sólo DESC. Nada nominado.
Frecuencia: 3,1 operaciones por mes las dos juntas; 1,5 el yen y 1,6 Asia.
Lectura en dos preguntas: ¿gana neto? Sí, +0,133 R por operación (t 3,1). ¿De dónde sale? Del yen, que ya se conocía: Asia no mejora el resultado.

**En una línea:** juntarlas duplica las operaciones y sube la ganancia por mes, pero agrega más riesgo que ventaja. **La canasta no sirve; el yen solo es mejor.**

1 R = el stop, 0,5 ATR. Patas congeladas, plan escrito antes en `IDEAS.md`.

| | Ops por mes | Neto R (t) | R por mes | Sharpe | Desde 2020 | Peor caída (R) | Años positivos |
|---|---|---|---|---|---|---|---|
| **Yen solo** | 1,5 | 0,184 (3,8) | 0,28 | **1,08** | 0,92 | **2,5** | 17/20 |
| Asia sola | 1,6 | 0,083 (1,2) | 0,13 | 0,34 | 0,43 | 8,5 | 11/21 |
| **Canasta principal** | 3,1 | 0,133 (3,1) | 0,41 | 0,89 | 0,83 | 5,4 | 16/21 |
| Canasta, una de Asia por día | 3,0 | 0,131 (3,1) | 0,39 | 0,89 | 0,87 | 4,5 | 17/21 |
| Canasta, sólo 6E, 6B y 6J | 2,8 | 0,144 (3,3) | 0,40 | 0,95 | 0,91 | 4,8 | 16/21 |
| Canasta, tres futuros y una por día | 2,7 | 0,149 (3,4) | 0,41 | 0,98 | 0,95 | 4,7 | 17/21 |

- **No cumple el criterio.** Contra el yen solo el Sharpe baja 0,21 (entre −0,61 y +0,18) y mejora en 19 % de los remuestreos; en la mejor de las cuatro versiones, 31 %. Desde 2020 es una moneda al aire: 48 a 58 %.
- Son independientes (correlación mensual 0,15, 14 fechas en común), así que el problema no es que se parezcan: Asia es demasiado floja. Aun eligiendo el peso con todos los datos a la vista, le tocaría 0,2 a 0,3 de lo que arriesga el yen.
- Con ninguna de las 25 estrategias guardadas la canasta pasa de 0,13 de correlación.
- El Sharpe del yen viene inflado, porque la regla se eligió en estos mismos datos; en REP dio 0,131 R sin concluir. Asia también se eligió acá.

## Queda
- Asia atrapada en divisas: cerrada. No tiene potencia sola ni suma acompañada.
- Yen de pago: sigue como estaba, pata chica con peso cero.

Variantes: 4 canastas. Operaciones en `OPERACIONES.csv`. Rehacer: `canasta.py MATRICES NUEVAS`.
