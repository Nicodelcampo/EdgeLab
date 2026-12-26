# Flujos obligados a hora fija en futuros y divisas

Estado: EXPLORACION, sólo días DESC, REP y HOLDOUT sin leer. Nada está confirmado. 2026-12-25.
Miradas: 610 filas de tabla (reglas, vecinas, cortes y controles; se superponen) más 29 días del mes. Unidad: ATR = rango medio 18:00-16:40 NY de 20 sesiones. Agrupado por día.

## Respuesta
1. **Aparece una pista nueva: comprar yenes en el fix de Tokio (09:55) los días 25 y último hábil del mes, y salir 02:00 de Nueva York.** Bruto +0,110 ATR (t 5,4), neto con costo de 6J +0,081 (t 4,0), 22 de 26 años, 1,6 veces por mes.
2. **La pista de fin de mes en divisas existió de verdad, pero está gastada.** En pares y años que no la eligieron da bruto +0,155 (t 3,3); desde 2014, +0,057 y neto cero.
3. **Ninguna de las dos mueve las cuentas.** Son poca frecuencia y poca plata por operación. No hay motor nuevo para la cuenta de fondeo.
4. Todo lo demás de la lista se cierra.
5. **Segunda ronda (al final): otra pista, 8,7 operaciones por mes.** Los metales devuelven el golpe de la reapertura de 18:05 a 20:00 NY. Pasó su reserva; en una cuenta de 50K todavía no suma.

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

## Segunda ronda: algo más frecuente
Lista y nominadas escritas antes en `LECTURA.md`. Impares eligen (196 variantes), pares prueban una vez. Después, unas 60 filas de remate.

**Queda una pista nueva: los metales devuelven el golpe de la reapertura, antes de que abra Asia.** Entre 18:05 y 20:00 NY casi nadie opera; un movimiento de 0,2 ATR ahí suele ser ruido.
Regla: precio de 18:05 como referencia; orden límite de compra 0,2 ATR abajo y de venta 0,2 ATR arriba; vale la primera que el precio atraviesa, hasta las 20:00; salida a mercado 02:00 NY, sin stop.

| Corte | Ops | Bruto | Neto | t neto |
|---|---|---|---|---|
| Lista original (6E, 6B, GC, SI, HG), impares, eligen | 820 | +0,058 | +0,036 | 2,6 |
| **Lista original, pares, reserva** | 943 | +0,054 | **+0,033** | 2,2 |
| Reserva, un minuto después y a mercado, costo completo | 941 | +0,061 | +0,026 | 1,7 |
| Reserva sin los 10 mejores días / sin plata | | | +0,012 / +0,014 | |
| Placebo: misma orden a las 09:30 (pares) | 4.671 | −0,007 | −0,029 | −4,3 |
| **Sólo GC, SI y HG, todos los años** (recorte posterior) | 1.090 | +0,074 | +0,049 | 3,7 |
| Metales sin 2026 / sin plata | 1.029 / 691 | | +0,041 / +0,034 | 3,1 / 2,2 |

- **A favor:** 16 de 19 años; compras y ventas ganan; 8,7 operaciones por mes en 5,8 noches. La misma orden a otras diez horas pierde siempre. El oro y la plata al contado, con otra fuente, dan lo mismo en las mismas fechas (0,057 contra 0,053; correlación 0,93). Con referencia en cualquier minuto de 18:01 a 18:14 sigue neta. A 0,3 ATR rinde más (+0,107), 4 por mes.
- **En contra:** el recorte a metales se hizo con la reserva ya vista; las divisas fallan (6E y 6B −0,04 en pares; cinco pares al contado −0,027). GC gana sólo en pares y HG sólo en impares; SI en los dos. Lo que se llena después de las 20:00 pierde (−0,04): cuando abre Asia, el movimiento es información. Con la orden viva hasta 20:30 el neto baja a +0,015; con referencia a las 18:30, a +0,024 (t 1,4). El spread nocturno de SIL y MHG no está medido; el de MGC a las 18:05 es 2,3 veces el diurno (la orden límite evita pagarlo al entrar).
- **Cuentas (Lucid Flex 50K, neto a 12 meses, ventaja medida / a la mitad):** T+R+Z sola 3.207 / 988. Con MGC y MHG 2.935 / 520; con stop de 0,4 ATR 3.322 / 866. Con SIL 1.612 / −230: un micro de plata mueve 800 USD de desvío por noche. **Hoy no suma**, aunque la correlación con la canasta es cero. Sirve para una cuenta más grande.

| Familia | Mejor o nominada | Impares, neto | Pares, neto | Veredicto |
|---|---|---|---|---|
| D. En juego a las 10:00 | volumen > 1,25, movimiento > 0,5 ATR, costo < 0,04; seguir a 15:55 | +0,040 (t 1,3) | +0,022 (t 0,7), placebo +0,002 | no pasa: 5 de 11 años, −0,030 sin 10 días, 0 desde 2017 |
| A. Noche tras cierre muy vendedor | volumen con signo en el 20 % más bajo; 18:30 a 09:25 | +0,039 (t 2,4) | +0,001 (t 0,0) | cerrada; coincide con el Banco de la Reserva de Nueva York |
| C. Índices en su sesión | primera hora de acuerdo con el salto | ~~+0,026~~ −0,009 (t −0,6) | ~~+0,015~~ −0,006; FTSE y ASX 0,000 | cerrada. **Corregido el 26/12:** el DAX se leía con el reloj corrido (el archivo está en UTC); bien leído da −0,016 en pares, no +0,105 |
| F. Oro y plata, noche contra día | comprar GC 18:05 a 02:00 | −0,013 | no se abrió | cerrada: bruto 0,026 contra costo 0,038 |
| G. Misma media hora | 60 sesiones, 3 contra 3 | −0,044 | no se abrió | cerrada: bruto 0,0007 |
| E. Límite al mediodía | 0,3 ATR, sale 14:00 | −0,005 | no se abrió | cerrada |

**Lo útil de D:** el volumen relativo sí separa. A las 10:00 el bruto es +0,067 y +0,048 en los activos contra +0,021 y +0,026 en los normales; después de las 11:00 se apaga. No alcanza para pagar el costo en todos los años. Tokio diario (B) no se midió: ya estaba mirado.
**Qué sigue:** medir con ticks el spread de MGC, SIL y MHG de 18:05 a 20:00 y a las 02:00. Si aguanta, pre-registrar metales tal cual (0,2 ATR, 18:05 a 20:00, salida 02:00). Platino y paladio serían la mejor prueba de afuera: la descarga de Dukascopy devolvió «demasiados pedidos» y no se insistió.
Reproducir: `R2_prepara.py`, `R2_d.py`, `R2_a_f_g.py`, `R2_c_e.py`, `R2_e2.py`, `R2_vuelta2.py`, `R2_reserva.py`, `R2_remate_e.py`, `R2_remate_e2.py`, `R2_cuentas.py` (`R2_achica.py` sólo ahorra disco). Serie: `R2_SERIE_METALES_NOCHE.csv` (un MGC, un SIL y un MHG, USD).
