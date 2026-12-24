# FTMO de dos fases y más operaciones para «noche arriba, día abajo»

Estado: EXPLORACION (sólo DESC; REP y HOLDOUT sin abrir; unas 16.900 celdas miradas, casi todas del barrido por hora; nada confirmado)

> **Corregida en parte** por `docs/research/ftmo_us100_trz_20261223/EXPLORACION.md`: con stop y riesgo fijo el 3 % diario no frena a T+R+Z, y comprar Europa no agrega nada a comprar EE. UU.

## 1. Reglas de FTMO dos fases (sitio oficial, leído el 2026-12-23)

| Regla | Valor |
|---|---|
| Objetivo | 10 % en la primera fase, 5 % en la segunda; ninguno en la cuenta fondeada |
| Pérdida máxima | 10 % **fija** desde el saldo inicial: no sube con la ganancia |
| Pérdida diaria | 5 % desde el saldo de las 00:00 CE(S)T (18:00 NY casi todo el año), contando lo abierto |
| Días mínimos | 4 por fase; sin tope de tiempo; sin regla de mejor día |
| Cobro | desde el día 14 de la primera operación, con todo cerrado; 80 % (90 % con escalado) |
| Precio 100K | 540 EUR (promoción de 439), se devuelve con el primer cobro |
| Capital total | 400.000 USD por persona o estrategia |
| Swing | se elige al comprar y no se puede pasar de Standard a Swing; sin límites por noticias, noche ni fin de semana; apalancamiento de índices 1:15 (US2000 1:9) contra 1:50 |

- **Atención:** las cuentas Swing compradas desde el 17/12/2026 en «países seleccionados» tienen **3 % diario y 6 % en la segunda fase**. La lista no es pública: se ve en el formulario de compra.
- Prohibido abrir en las dos horas previas a un cierre de dos horas o más: no comprar al cierre del viernes; sí a la reapertura (18:05).
- Prohibido subir mucho el tamaño respecto de las operaciones habituales.
- Se corrigieron los planes en `config/propfirms/cuentas_saldo_fijo.json`: nuevo `FTMO_SWING_PAISES`; `FTMO_UN_PASO` reparte 90 % y no devuelve el precio.

## 2. Qué canasta conviene (100K, DESC 2018+, spread de CFD y swap de hoy: unos 2 a 2,5 pb por noche)

Con la **mitad** de la ventaja medida. Volatilidad y corte propio elegidos dentro de la grilla: leve optimismo.

| Canasta | Plan 5 %, 10+5: cobra en 12 meses | Meses al primer cobro (los que cobran) | Neto 12 meses, USD | Plan 3 %, 10+6: cobra en 12 meses |
|---|---:|---:|---:|---:|
| **T+R+Z** (intradía, NQ) | 0,64 | 7,8 | 4.700 | 0,51 |
| T+R+Z + ORB, igual riesgo | 0,67 | 7,6 | 5.300 | 0,39 |
| Todo junto, igual riesgo | 0,55 | 8,9 | 2.400 | 0,17 |
| Sólo swing EE. UU. (IBS con miedo + noche/día) | 0,30 | 11,5 | −200 | 0,25 |
| IBS < 0,2 | 0,31 | 11,7 | −1.200 | – |

- T+R+Z sin ninguna ventaja cobra igual en 0,38: parte de la chance es sólo riesgo. Con la ventaja completa, 0,86.
- La columna de 5 % es sin corte propio, a 20–25 % de volatilidad; la de 3 % usa corte propio de 2,5 %. Cortar el día en −4 % deja a T+R+Z en 0,68 y 7.700.
- Las patas swing con peso 0,15 a 0,3 no cambian nada apreciable (0,62 a 0,64 contra 0,64); con peso igual restan. Todas las señales de índice caen los mismos días y chocan con el límite diario.
- Swing sirve igual para T+R+Z porque saca la restricción de noticias de la cuenta fondeada, si el 3 % no aplica. Si aplica, comparar con Standard.

Límites: T, R y Z ya tienen REP visto y las eligió su vendedor (2019 fue negativo, Sharpe −1,6). Mínimo del día sumado entre patas (prudente). El ORB va descontado a lo que quedó en REP. Los niveles sin ventaja no son iguales entre cortes.

## 3. Más operaciones para «noche arriba, día abajo»

| Prueba | Resultado |
|---|---|
| Misma forma a cualquier hora (46 horas, 4 largos, 3 previos, 3 tenencias, 2 lados, 5 grupos de mercados: 16.560 celdas) | ninguna con Sharpe neto > 0,8; promedio igual al de la condición corrida de fecha |
| Umbrales más flojos (0,2/0,2 a 0/0,3) | los días que agregan rinden cero (−0,04 a +0,04) |
| Sólo Asia arriba, sólo Europa arriba, mañana arriba y tarde abajo, 5/10/20 días | nada; mañana/tarde es negativa |
| ETF de sectores, mundo, bonos | no se repite; sectores +0,05 a +0,10 pero sólo en una mitad |
| **Señal en la canasta de EE. UU., se compra DAX, CAC y FTSE** (0,3/0,3, 2 sesiones) | **+0,30 ATR contra −0,06 sin noche arriba; mitades t 2,0 y 1,6; Sharpe 0,78** |
| Día abajo ayer, noche arriba hoy, día plano (compra a las 18:05) | +0,13; 1 día nuevo por mes; Sharpe en días nuevos 0,44 (2018+ 1,50); una de 23 variantes |
| Crudo y gas, señal propia, 3 sesiones | +0,18 contra −0,07; t 1,6 y 1,0 |

- La ventaja está en tener 2 o 3 sesiones, no en la primera (0,12; 0,24; 0,34 ATR con 1, 2 y 3).
- Es un efecto del cierre de EE. UU., no una regla general de precio. Eso baja la chance de multiplicar operaciones, y también algo la confianza: no hay réplica en otras horas.
- Europa no agrega días: repite los de EE. UU. Sólo con DAX, neto de CFD y swap desde 2018, Sharpe 0,41.

## Sigue

1. Nico: mirar en el formulario de compra (sin comprar) si a su país le muestra 5 % o 3 % diario en Swing.
2. Llevar T+R+Z a US100 en papel con spread de FTMO antes de cualquier compra.
3. Noche/día queda como pata para capital propio; en papel, sumar Europa y «día plano después».

Reproducir: scripts de esta carpeta, sobre el panel de `swing_y_canastas_20261223` y en `E:/EdgeLab-turnos/swing_20261223`.
