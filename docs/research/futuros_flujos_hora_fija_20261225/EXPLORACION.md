# Flujos obligados a hora fija en futuros y divisas

Estado: EXPLORACION, sólo días DESC, REP y HOLDOUT sin leer. Nada está confirmado. 2026-12-25.
Miradas: 610 filas de tabla (reglas, vecinas, cortes y controles; se superponen) más 29 días del mes. Unidad: ATR = rango medio 18:00-16:40 NY de 20 sesiones. Agrupado por día.

## Respuesta
1. **Aparece una pista nueva: comprar yenes en el fix de Tokio (09:55) los días 25 y último hábil del mes, y salir 02:00 de Nueva York.** Bruto +0,110 ATR (t 5,4), neto con costo de 6J +0,081 (t 4,0), 22 de 26 años, 1,6 veces por mes.
2. **La pista de fin de mes en divisas existió de verdad, pero está gastada.** En pares y años que no la eligieron da bruto +0,155 (t 3,3); desde 2014, +0,057 y neto cero.
3. **Ninguna de las dos mueve las cuentas.** Son poca frecuencia y poca plata por operación. No hay motor nuevo para la cuenta de fondeo.
4. Todo lo demás de la lista se cierra.

## La pista del yen
Quién está obligado: los importadores japoneses pagan en dólares los días terminados en 5 y 0, sobre todo el 25 y a fin de mes. Los bancos compran esos dólares hasta el fix de las 09:55. Cuando termina la compra, el dólar cae.
Regla: día 25 (o el viernes anterior si cae en fin de semana) y último hábil; 09:55 de Tokio (19:55 o 20:55 NY); comprar 6J, sin stop; salir 02:00 NY.

| Corte | Ops | Bruto | t | Neto | t | Años + |
|---|---|---|---|---|---|---|
| Todo 2000-2025 | 295 | +0,110 | 5,4 | +0,081 | 4,0 | 22/26 |
| Impares hasta 2019 (eligen los dos días) | 118 | +0,112 | 5,0 | +0,084 | 3,7 | 9/10 |
| Pares hasta 2020 | 118 | +0,106 | 2,7 | +0,080 | 2,0 | 9/11 |
| 2021-2025 | 59 | +0,114 | 2,5 | +0,077 | 1,7 | 4/5 |
| 1 minuto tarde | 295 | +0,103 | 5,3 | +0,074 | 3,8 | 21/26 |
| 10 minutos tarde | 295 | +0,093 | 5,2 | +0,064 | 3,6 | 20/26 |
| Costo adverso / costo doble | 295 | +0,110 | | +0,066 / +0,052 | 3,3 / 2,6 | 21 y 19 |
| Sin los 10 mejores días | 285 | | | +0,045 | | |
| Placebo: días sin pago, misma hora | 2.708 | +0,017 | 3,0 | −0,012 | −2,2 | 10/26 |

A favor
- Dos días al azar por mes, 5.000 veces: promedio +0,027, máximo +0,080, contra +0,107. p 0,0002.
- Entre 29 días del mes, los mejores en impares son último, 27 y 25. En el resto de los años, 25 queda 1.º, último 3.º y 27 5.º.
- La hora coincide: entrar de 08:00 a 10:00 de Tokio da lo mismo; a las 11:30 ya no queda nada. La misma ventana desde las 22:05 NY, que ya no toca el fix, da cero o negativo.
- Es más fuerte en el yen que en las demás: euro y franco +0,02 a +0,04; dólar australiano +0,07; ES nada.
- Otra fuente (Dukascopy con compra y venta reales, 2023 a julio de 2026): bruto +0,088; un minuto tarde, neto +0,040 con costo de contado. Sólo 45 casos, t 0,6.

En contra
- **Los datos de prueba no están del todo limpios.** La regla nominada primero (rango grande, cualquier día) cayó a +0,013 en los pares. La segunda (todos los días de pago) dio neto +0,004 en 2021-2025 y un minuto tarde pierde. «25 y último» es el tercer intento; antes de separarla por años ya la había visto con todo junto.
- En los pares y en 2021-2025, sin los 10 mejores días queda cerca de cero (+0,002 y −0,019). Los años sueltos tienen 12 casos.
- Extender a todos los días del 25 al último baja a +0,030 fuera de los impares. No se gana frecuencia.
- El spread de 6J a las 20:55 NY no está medido: se usó el canónico. El micro (MJY) tampoco.
- En dólares por contrato de 6J: +92 por operación desde 2000, pero **+37 desde 2019**, con desvío 209 y peor recorrido −697.
- Trabajos publicados: Krohn, Mueller y Whelan ven la caída del dólar tras Tokio; Ito y Yamada (sólo reseñas) no encuentran una vuelta segura.

## Fin de mes en divisas: probada congelada
Último hábil, 18:05 a 11:00 NY, vender dólares si las acciones subieron más de 1 rango. Costo de los pares al contado supuesto (0,034 ATR; SEK y NOK 0,06).

| Dónde | Días | Bruto | t | Neto | t |
|---|---|---|---|---|---|
| Donde nació (6E y 6B) | 77 | +0,246 | 4,6 | +0,215 | 4,0 |
| **Prueba: pares y años sin usar** | 95 | +0,155 | 3,3 | +0,108 | 2,3 |
| 1 / 5 minutos tarde | 95 | +0,145 / +0,127 | 3,3 / 2,9 | +0,098 / +0,080 | 2,2 / 1,8 |
| Placebo: días del medio del mes | 1.290 | 0,000 | 0,0 | −0,047 | −3,3 |
| Prueba, 2000-07 / 2008-13 / 2014 en adelante | 26 / 24 / 45 | +0,190 / +0,300 / +0,057 | 1,8 / 4,0 / 0,9 | +0,156 / +0,258 / 0,000 | |
| Vuelta 11:00 a 15:55, sin usar | 92 | +0,043 | 1,5 | −0,005 | −0,2 |

- 7 de 8 pares positivos en bruto; sólo el último día (el −2, −3, −4 y −6 dan cero o negativo). Trimestre y no trimestre rinden parecido.
- Desde 2018, 6E y 6B dejan neto +0,108 (t 1,8) y su vuelta +0,123 (t 2,1), pero nacieron ahí. La última hora antes del fix ya no paga desde 2014: el movimiento se adelantó. Un operador del mercado (Donnelly, 2022) cuenta lo mismo: aciertos de 62 % a menos de 45 % desde 2018.

## Cerradas en una línea
| Familia | Elección (impares) neto | Prueba neto | Lectura |
|---|---|---|---|
| W del dólar en 6E, 6B y GC con costo bajo | +0,030, t 3,0 | −0,002, t −0,2 | bruto real en euro y franco hasta 2019; no paga |
| Duración de fin de mes en ZN y ZB, 08:30 a la foto | +0,042, t 0,5 | −0,094 | la hora previa da bruto +0,079 y +0,022 contra 0,082 de costo |
| Índices en corto si caen más de 1,5 rangos, última hora | +0,051, t 0,9 | −0,030 | no |
| Índices, último hábil contra el mes | +0,115, t 1,2 | +0,065, t 0,7 | sin 10 días pierde; en ETF viejos e índices de afuera, −0,01 a −0,05 |
| ES de 5 días más de 3 rangos: vender dólar | +0,052, t 1,2 | +0,017 | el placebo le gana |
| Subastas del oro y la plata, Shanghái | bruto 0,01 a 0,03 | sin abrir | costo 0,037 a 0,047 |
| Días 5 a 9 de materias primas, viernes contra la semana, 16:00 a 16:50, bolsa europea | negativas | sin abrir | no |

## Cuentas (Lucid Flex 50K, capa de `canon_props_intradia_20261225`, neto a 12 meses a mitad de ventaja, 1 cuenta)
T+R+Z 988 (P perder 0,42). Con 1 contrato de 6J: 996 (0,42). Con 2: 966 (0,46). Con fin de mes en divisas: 983 (0,40). Con el gas tras la liquidación, 2 micros: 962 (0,46). **Ninguna suma.** Las diferencias son ruido de simulación. Correlación diaria con ORB: yen 0,08, divisas −0,01, gas −0,01. El gas desde 2019 baja a t 1,0.

## Error encontrado en los datos
HistData dice «EST fija», pero la etiqueta es **hora local de Nueva York todo el año**: en verano, contra 6E, la correlación es 0,97 corrida una hora y 0,00 sin correr (`control_reloj.py`). La primera pasada de fin de mes salió con el reloj mal (neto +0,054); se corrigió el dato, no la regla, y se repitió. `trz_extranjeros_20261127` ya lo había visto en otro símbolo.

## Qué sigue
1. Yen: medir el spread de 6J (y MJY) de 20:55 a 21:05 y a las 02:00 NY. Si aguanta, es candidata a confirmar: REP tiene unas 87 operaciones, con t esperado 2,2 a ventaja completa y 1,1 a la mitad. No bajar datos de REP antes del pre-registro.
2. Fin de mes en divisas: papel, sin REP.
3. Buscar flujos más frecuentes: estas dos ventajas son reales y no alcanzan para una cuenta.

Reproducir: `bajar_histdata.py`, `spx.py`, `control_reloj.py`, `tanda2.py`, `tanda2b.py`, `tanda3.py`, `tanda4.py`, `tanda5.py`, `afuera_finmes_indices.py`, `remate12.py`, `yen.py` a `yen6.py`, `cuentas.py`. Serie principal: `SERIE_YEN_25_Y_ULTIMO.csv` (USD por 6J).
