# Flujos obligados con fecha u hora fija, acción por acción: 26 ideas

Estado: CERRADA. Sólo DESC (acciones 2003-10 a 2026-03, 158 meses; futuros, lo que hay en DESC). No abre REP ni HOLDOUT.
Frecuencia: de 2 a 800 operaciones por mes según la regla; ninguna sirve.
Lectura en dos preguntas: 1) ¿gana neto? No, ninguna de las 26 cumple lo fijado. 2) ¿De dónde sale lo que hay? De órdenes grandes al abrir y al cerrar: el efecto existe, y es del tamaño del costo.

**Miradas:** 26 ideas en 29 reglas (tres tienen dos partes), escritas y subidas antes de medir, más 19 cortes hechos después de ver la tabla (`INDAGAR.csv`), que valen sólo como pista. Todo contra SPY y contra su control. Cuatro millones de operaciones simuladas.

## Resultado (puntos básicos por operación; futuros en centésimos de rango)
| Regla | Bruto | t | Costo | Neto | Desde 2018 |
|---|---|---|---|---|---|
| 16 Primera y última media hora: repetir lo que esa acción hizo a esa hora | +3,8 | **10,1** | 5,8 | −2,1 | −1,6 |
| 20 Contra el movimiento de los últimos diez minutos, hasta la mañana siguiente | +5,8 | **7,0** | 5,8 | 0,0 | +1,2 |
| 15 Lo mismo que 16 en las 13 medias horas | +0,7 | 6,6 | 5,9 | −5,2 | −4,4 |
| 21 La 20 sólo en días de rebalanceo | +14,2 | 3,4 | 5,9 | +8,4 (t 2,0) | +6,5 |
| 5 Vender antes de que termine el bloqueo de una salida a bolsa | +22,5 | 2,6 | 14,6 | +7,9 (t 0,9) | −10,5 |
| 26a Índices los días de compra de la Fed | +6,5 | 2,5 | 4,6 | +1,9 | +3,0 |
| 23 Quincena en índices | +7,0 | 2,4 | 4,0 | +3,1 (t 1,0) | +0,8 |
| 13 Fondo apalancado de una sola acción, 15:30 al cierre | +3,7 | 2,0 | 3,9 | −0,1 | −0,1 |

El azar, eligiendo la mejor de 29, llega a t 2,9 en el bruto. Las 21 restantes no cubren el costo (`TABLA.csv`): dividendos, fin del bloqueo, bancos colocadores, entrada y salida del S&P 500, venta por impuestos, vidriera, imán de opciones del viernes, corte de las diez en divisas, ventana Platts.

## Qué se aprendió
1. **Las reglas 15, 16 y 20 confirman algo real y conocido** (órdenes partidas en días, presión del cierre). Su control vecino da cero. Bajar el costo no lo resuelve: en las acciones más baratas de operar (menos de 3 pb) la 16 queda en −0,2 y la 20 en +5,0 (t 2,7), pero la 20 duerme una noche, así que no entra en prop intradía, y ese corte se eligió después de mirar.
2. **La fecha conocida ya está en el precio.** Dividendos y S&P 500 tienen fecha pública y no dejan nada en el día. La entrada al S&P 500 va incluso al revés (−16 antes de costo, 131 días).
3. **Dos salieron al revés de lo escrito.** Se anotan como pista porque el signo se vio después:
   - **Último día del mes, vender las 20 que más subieron en el trimestre y comprar las 20 que más cayeron:** +19,0 bruto, +13,0 neto (t 2,5), 157 días, +23 desde 2020. Motivo posible: fondos que vuelven a su peso. En contra: un día por mes, 14 de 24 años a favor, y sin los 10 mejores días queda +0,9.
   - **Vender el día siguiente a una caída de 10 %:** +28,6 bruto y +9,4 neto (t 1,7) desde 2011. El préstamo de esas acciones no está en el costo y es caro. No sirve así.

## Errores encontrados y corregidos antes de concluir
- Los símbolos de fondos apalancados de hoy eran de otras empresas antes de 2022: la regla 13 sólo mide desde agosto de 2022.
- La regla 21 perdía los fines de mes, porque la salida cae en el mes siguiente. Corregido: pasó de 65 a 149 días y de +12,0 a +8,4 neto.
- La corrida entera falló una vez y la tabla leyó una prueba vieja. Ahora la medición borra el archivo anterior al empezar y exige los 158 meses.
- `control.py` altera los precios desde la hora de entrada: cero diferencias en 24 pruebas de cuatro meses.

## Límites
- Los dividendos vienen ajustados por divisiones posteriores en una parte de los casos: la separación entre pago alto y bajo (3) es aproximada.
- La lista del S&P 500 sale de Wikipedia. La 22 estima dólares cortados con rendimiento por dólares operados.
- Los símbolos que hoy son fondos se excluyen en toda la historia; afecta igual a regla y control.

## Qué sigue
No se rescatan ni se combinan. La familia «fecha u hora fija que todos conocen» queda agotada también en acciones: el efecto se ve y vale lo que cuesta operarlo. Lo que falta es otra clase de motivo: un hecho del día que sorprende y obliga a operar durante horas, que es de donde salen T y ORB_NQ.
