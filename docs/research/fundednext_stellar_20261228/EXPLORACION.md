# FundedNext Stellar 2-Step: reglas, costos y si T+R+Z entra (2026-12-28)

Estado: EXPLORACION (reglas leídas hoy en las páginas oficiales; medición sólo con DESC desde 2020). REP, HOLDOUT y último holdout sin leer.

Frecuencia: T+R+Z hace unas 22 operaciones por mes DESC, todas cerradas en el día.
Lectura en dos preguntas: Pregunta 1, con la mitad de la ventaja y el costo del CFD la cuenta deja caja positiva si la posición es chica. Pregunta 2, parte sale de la forma de las reglas: sin ventaja también da algo (+164 a +503 USD por año en la cuenta de 25K), siempre que la firma pague.

**Cuánto se miró:** 39 combinaciones de tamaño, cuenta, costo y forma de cobro, con dos semillas. No hubo criterio escrito antes: el tamaño es una pista, no una regla confirmada.

## Reglas
| Tema | Qué dice |
|---|---|
| Precio | 6K 59,99 · 15K 119,99 · 25K 199,99 · 50K 299,99 · 100K 549,99 · 200K 1.099,99 USD (la ayuda dice 999,99). Se devuelve con el primer retiro |
| Objetivos | 8 % y después 5 %, sin límite de tiempo, 5 días operados por fase |
| Pérdida total | 10 % fija sobre el saldo inicial, contando lo abierto: no sube con las ganancias |
| Pérdida diaria | 5 % del saldo inicial más lo ganado ese día; incluye lo abierto, swap y comisión. Se reinicia a las 00:00 del servidor (GMT+2, GMT+3 en verano), normalmente las 17:00 de Nueva York |
| Fondeada | Riesgo abierto máximo 3 % sumando todo. Primera falta: aviso y se descuenta lo ganado. Segunda: 1 % para siempre |
| Noticias | Libres en la prueba. En la fondeada, lo ganado en operaciones de 5 minutos antes a 5 después de un dato fuerte cuenta 40 %; lo perdido, 100 % |
| Noche y fin de semana | Permitidos, con swap (triple el viernes en índices). Hay opción sin swap con recargo |
| Cobro normal | 80 %; primero a los 21 días, después cada 14 |
| Cobro a pedido | 90 %, con 2 % de ganancia y ningún día mayor al 40 % del total. Se elige al comprar y no se cambia |
| Retiro | USDT, USDC, transferencia, tarjeta y otros; mínimo 20 USD y hasta 3,5 % de comisión (el mínimo y la comisión son de terceros) |
| Robots | Con recargo y sólo en MT4/MT5 de menos de 50K. Desde 50K todo a mano, incluso las herramientas que mueven el stop |
| Inactividad | Se cierra a los 30 días corridos sin operar |
| Países | Argentina no figura entre los excluidos |

**Prohibido además:** trades de menos de 30 segundos si juntan 30 % de la ganancia, grillas, arbitraje, cubrirse entre cuentas o con otra firma, arriesgar casi todo el límite diario en una operación y vivir de la ventana de 00:00 a 02:00 del servidor (17:00 a 19:00 de Nueva York).

## Copiar operaciones
- **Entre pruebas propias: sí**, hasta 300.000 USD sumados, con una cuenta principal, copiador local o en VPS. No los servicios en la nube.
- **Si hay una fondeada de cualquiera de los dos lados: no**, aunque sean todas propias y aunque se haga a mano. Primera vez, aviso y sin cobro de ese ciclo; segunda, cierre sin pago ni devolución.
- **Con otras personas: nunca**, cierre inmediato.
- Buscan mismo precio, tamaño, símbolo y hora. Las fondeadas se pueden **unir** (mismo modelo, sin operaciones abiertas, hasta 300.000).
- **Con otra firma:** prohíben cubrirse. Que se pueda hacer lo mismo a la vez en FundedNext y en Lucid no está escrito: hay que preguntarlo por escrito.

## Costos
| Instrumento | Comisión | Spread visto |
|---|---|---|
| NDX100 | 0 | 1,92 puntos (28-dic, 12:41 NY). FundingPips 1,00, FTMO 1,45, The5ers 2,28 |
| Oro | 0,0016 % del valor | 0,51 USD la onza (28-dic, 12:40 NY); 56,40 USD por lote ida y vuelta con comisión |
| US30 | 0 | 2,5 puntos (sept. 2025, viejo) |
| EUR/USD | 5 USD el lote | 0,1 pips (sept. 2025, viejo) |

- El spread sale de propspread.com y fxempire.com. **Falta el de la apertura**, que es cuando opera T+R+Z y suele ser mayor.
- La página de reglas dice que la comisión es por lado; otras fuentes la toman como ida y vuelta. En índices da igual porque es cero. El cero sale de fxempire y propspread y de la ayuda de la cuenta Instant; la página de Stellar no nombra los índices.
- **El costo no decide:** T+R+Z gana unos 74 USD por operación cada 0,20 lotes (DESC, a precio de hoy). Con 4 puntos de spread quedan 70.

## Tamaño: son CFD, se opera en lotes
No hay micros ni vencimientos. FundedNext usa **contrato 10 en índices** y 100 en oro ([símbolos](https://fundednext.com/symbols)): 1 lote de NDX100 son 10 USD por punto y 0,01 lote son 0,10 USD.

| Futuro | Equivale en CFD |
|---|---|
| 1 MNQ (2 USD el punto) | 0,20 lotes de NDX100 |
| 1 NQ (20 USD el punto) | 2 lotes de NDX100 |
| 1 MGC (10 onzas) | 0,10 lotes de XAUUSD |

| Cuenta | Lotes de NDX100 por regla (T, R y Z), con 0,25 a 0,35 | USD por punto |
|---|---:|---:|
| 6K | 0,03 a 0,04 | 0,30 a 0,40 |
| 15K | 0,07 a 0,10 | 0,70 a 1,00 |
| 25K | 0,12 a 0,17 | 1,20 a 1,70 |

- **Es una ventaja:** esos tamaños son menos de un micro, imposibles en una cuenta de futuros.
- **El precio no es el mismo.** El CFD sigue al contado y el futuro trae el costo financiero: los niveles se pasan como **distancia en puntos** desde la entrada, nunca como precio del NQ.
- **El volumen del CFD no es el del mercado:** si una regla lo usa, sale del futuro.
- **Margen:** 0,17 lotes a unos 28.000 puntos son 47.600 USD; con 1:15, unos 3.200 por regla. Las tres juntas entran en la de 25K.
- El 10 por punto sale del tamaño de contrato. **Falta confirmar en MT5** el lote mínimo y el paso (0,01 es lo habitual): Observación de mercado, Especificación.

## T+R+Z en la cuenta de 25K, a mitad de ventaja y 12 meses
La medición se hizo en micros equivalentes (1 = 2 USD el punto = 0,20 lotes). Cada celda muestra el resultado con los movimientos llevados al precio actual y, después de la barra, en los puntos que tuvo cada día.

| Micros equivalentes cada 10K | Lotes en la de 25K | Primer retiro | Caja media | Pierde | Cuentas usadas en 24 meses | Sin ventaja, caja |
|---:|---:|---:|---:|---:|---:|---:|
| 0,15 | 0,07 | 55 % / 12 % | 809 / −102 | 45 % / 88 % | 1,2 / 1,0 | −152 / −209 |
| **0,25** | **0,12** | 80 % / 46 % | 2.524 / 516 | 21 % / 54 % | 2,2 / 1,2 | 164 / −188 |
| **0,35** | **0,17** | 89 % / 67 % | 4.139 / 1.382 | 14 % / 33 % | 3,9 / 1,6 | 503 / −62 |
| 0,50 | 0,25 | 91 % / 82 % | 4.288 / 2.749 | 18 % / 20 % | 10,8 / 2,7 | −1.094 / 251 |
| 0,75 | 0,37 | 58 % / 88 % | −1.840 / 3.758 | 76 % / 19 % | 40 / 7,2 | −5.135 / 25 |
| 1,00 | 0,50 | 29 % / 84 % | −5.705 / 2.592 | 95 % / 33 % | 67 / 17 | −8.801 / −1.677 |

- **0,25 a 0,35 es la zona que aguanta en las dos formas de contar.** Desde 0,75 el peor día pasa el 5 % y la cuenta se quema en serie.
- **Conviene el cobro normal:** a pedido baja de 2.524 a 1.195, porque el 40 % por día traba el retiro. Con 0,25.
- **Noticias:** 35 % de las entradas caen entre 9:55 y 10:05. Si hubiera dato fuerte 3 de cada 10 días (supuesto), la caja baja de 2.524 a 1.893. Ese cálculo castiga también la prueba, donde la regla no rige.
- **Topes de la fondeada:** con 0,35, las tres abiertas a la vez rondan el 3 % de riesgo; pasa en 0,4 % de los días. T sola usa cerca de 0,7 %.
- La cuenta usa una reposición sin límite y supone que la firma paga siempre. No compararla renglón por renglón con Lucid, que se midió con otro simulador y 500 USD de bolsillo.

## «Al ser barata pesa menos que te la cierren»
**A medias.**
- **Verdad:** con 0,25, la misma cuenta de 25K a 0, 200 o 400 USD deja 2.665, 2.524 o 2.384. El precio casi no pesa.
- **La chica no es la más barata.** Por cada dólar de pérdida permitida, la de 6K cuesta 10 centavos, la de 15K y la de 25K 8, la de 50K 6 y la de 100K 5,5. Todo lo demás escala igual: 6K deja 597 USD por año y 25K, 2.524.
- **No se puede usar como descartable.** Prohíben comprar varias en serie para que alguna pase, y toman como señal de apuesta quemar varias en poco tiempo.
- **Tampoco se multiplica con varias:** una vez fondeada, no se puede operar lo mismo en otra. Conviene elegir el tamaño de entrada, no juntar chicas.
- **El riesgo grande es la firma:** es simulado, no está regulada y hay quejas de pagos negados al pedir el retiro (relatos individuales, sin comprobar).

## Qué sigue
Una sola cuenta de 15K o 25K, cobro normal, manual y 0,05 a 0,07 lotes por regla cada 10K (0,12 a 0,17 en la de 25K). Antes: mirar en la plataforma el lote mínimo y el spread de NDX100 entre 9:30 y 10:30, y preguntar a soporte lo de operar igual en otra firma. IBS y PÁNICO siguen fuera: ya perdían en FTMO dos pasos (`../canon_swing_20261225/EXPLORACION.md`).

## Fuentes
[Producto](https://fundednext.com/cfds/stellar-2-step) · [Reglas](https://help.fundednext.com/en/articles/17255124-stellar-2-step-challenge) · [Copiar](https://help.fundednext.com/en/articles/8019805-what-is-the-copy-trading-rule-at-fundednext) · [Prohibido](https://help.fundednext.com/en/articles/8020351-what-are-the-restricted-prohibited-trading-strategies) · [Riesgo 3 %](https://help.fundednext.com/en/articles/14702245-what-are-the-risk-limits-on-a-fundednext-account) · [Pérdida diaria](https://help.fundednext.com/en/articles/8019811-how-can-i-calculate-the-daily-loss-limit) · [Símbolos y comisiones](https://fundednext.com/general-rules/cfds/symbols-and-conditions) · [Robots](https://help.fundednext.com/en/articles/8020763-is-ea-allowed-in-fundednext) · [Inactividad](https://help.fundednext.com/en/articles/8019664-is-there-an-inactivity-period-for-my-accounts-in-fundednext-cfd) · [Países](https://help.fundednext.com/en/articles/8020080-are-any-countries-restricted-on-fundednext-cfds) · [Spread Nasdaq](https://www.propspread.com/best/cheapest-nas100) · [Spread oro](https://www.propspread.com/providers/fundednext) · [FXEmpire](https://www.fxempire.com/prop-firms/fundednext/rules)
