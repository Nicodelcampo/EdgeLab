# La tendencia del día es de la canasta, no de la acción; en acciones sueltas nada paga (2026-12-29)

Estado: EXPLORACION, sólo DESC (158 meses, 2003-10 a 2026-03). Nada confirmado. Ideas subidas antes de medir: [IDEAS.md](IDEAS.md).
Frecuencia: todos los días, 60 acciones a la vez; las canastas, casi una vuelta por día cada una.
Lectura en dos preguntas: Pregunta 1, ninguna de las cinco reglas gana neto. Pregunta 2, en las canastas sí hay señal (bruto t 4,3, mejor que sus fechas corridas); en las acciones sueltas no.

**Variantes miradas:** 5 reglas, una versión de cada una; después 20 canastas por separado y una revisada a fondo; por último 3 versiones para bajar el costo en mineras de oro. Ninguna llega a lo pedido.
Números en milésimas de rango medio diario; las dos últimas de acciones, en puntos básicos.

| Regla | Días | Bruto | t | Costo | Neto | Desde 2018, neto |
|---|---:|---:|---:|---:|---:|---:|
| BANDA en 60 acciones | 3.276 | −1,7 | −0,9 | 20,8 | −22,4 | −8,8 |
| BANDA_PROPIA, sin el movimiento del grupo | 3.276 | −5,8 | −6,3 | 23,7 | −29,4 | −16,0 |
| NOCHE_SE_DEVUELVE (pb) | 3.276 | −0,9 | −0,7 | 4,8 | −5,7 | −5,0 |
| TIRONEO (pb) | 3.276 | −0,4 | −0,4 | 4,8 | −5,3 | −7,9 |
| BANDA en 20 canastas (corregido) | 3.276 | +13,3 | 4,3 | 30,2 | −16,9 | −18,5 |
| *Control: BANDA en QQQ desde 2018* | 1.187 | +44,7 | 4,3 | 15,9 | *+28,8 (t 2,8)* | |

## Qué se aprendió
- **Lo propio de cada acción se devuelve, no sigue** (t −6,3). Quien empuja todo el día es el que compra la canasta. Por eso T y ORB_NQ funcionan en el Nasdaq y no tiene sentido llevarlas a NVDA o TSLA sueltas.
- **El supuesto de costo era falso:** la vuelta cuesta 0,02 rangos en las acciones más operadas, lo mismo que en futuros. Tener 60 no ayuda si el bruto de cada una es cero.
- La noche que se devuelve y el tironeo entre día y noche, conocidos en miles de acciones, no están en las 60 más grandes. El tironeo se apagó en 2012 (+3,4 pb antes, −4,2 desde 2018).

## La pista: mineras de oro (GDX y GDXJ), `mineras.py`
Elegida después de ver las 20 canastas.
- **A favor:** bruto +0,029 rangos, t 4,0; la mejor de 20 al azar llega a 2,7 una de cada 20 veces. 16 de 19 años a favor. Relación con la misma regla en QQQ: 0,02. Tiene fondos apalancados encima, como pedía el motivo.
- **En contra:** el costo de hoy (0,020 por vuelta) deja +0,012 (t 1,6, Sharpe 0,5; desde 2022, 0,7). Se pedía 1,5. El oro, que es el futuro que sí se puede operar en las cuentas, da menos de la mitad (+0,012, t 1,7).
- **No se opera ni se abre afuera.**

## Tres versiones para bajar el costo: cerradas (`una_entrada.py`, `UNA_ENTRADA.csv`)
Escritas antes de medir. Se pedía Sharpe neto de 1,5, a favor antes y después de 2018, al costo de cada época.

| Versión, en mineras | Bruto | t | Costo | Neto | Sharpe | Hasta 2017 | Desde 2018 |
|---|---:|---:|---:|---:|---:|---:|---:|
| BANDA original | +29,2 | 4,0 | 25,1 | +4,1 | 0,18 | 0,30 | 0,03 |
| Una entrada hasta el cierre | +21,9 | 2,4 | 17,2 | +4,7 | 0,16 | 0,06 | 0,29 |
| En el fondo apalancado | +27,3 | 3,9 | 14,7 | +12,6 | 0,60 | 0,92 | 0,32 |
| Las dos cosas | +23,1 | 2,6 | 10,1 | +13,0 | 0,50 | 0,58 | 0,42 |

- **Entrar una sola vez baja el costo un tercio, pero el bruto cae casi lo mismo:** la salida de la BANDA aportaba.
- **El apalancado es lo que más ayuda** y tampoco alcanza. Con el costo doble queda en cero, y su diferencia de precio real puede ser mayor que el centavo supuesto. No se mejora más.
- Una entrada tampoco mejora QQQ desde 2018 (Sharpe 0,9 contra 1,3).

## Error corregido: la lista miraba el mes que se medía
`canastas.py` pedía que el fondo estuviera entre los 200 más operados también en el mes medido. Eso recién se sabe al final, y elige los meses movidos. En GDXJ, una entrada, desde 2018, el Sharpe pasaba de 1,0 a 2,1; con todos los meses es 0,5. Ahora se usa sólo el mes anterior y `tests/test_lista_causal_fondos.py` reproduce el error.
`medir.py` tiene el mismo defecto, en chico: una acción de las 60 primeras que sale de las 200 en el mes no se mide. No se volvió a correr; las cuatro reglas ya daban bruto cero o en contra.

## Controles y límites
- El control en QQQ muestra que el medidor ve la tendencia donde existe.
- La primera prueba incluía un símbolo de ensayo de la bolsa (`ZVZZ.T`) y daba retornos absurdos; `medir.py` ahora los descarta.
- Se colaron algún fondo (VXXB) y empresas repetidas (GOOG y GOOGL). No cambia nada con brutos en cero.
- Costo estimado: comisión de 0,007 por acción ida y vuelta, un centavo o 1 pb de diferencia, 1 pb de deslizamiento.
- BANDA es una regla pública; no usa código de T.

**Qué sigue:** mineras de oro queda cerrada. No buscar tendencia en acciones sueltas. Las piezas nuevas tienen que ser canastas con flujo obligado y costo menor que 0,01 rangos por vuelta.
