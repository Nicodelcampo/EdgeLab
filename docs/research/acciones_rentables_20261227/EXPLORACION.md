# Acciones: qué reglas ganan y dónde conviene operarlas

Estado: PISTA. Sólo DESC (2004-09 a 2026-03). No abre REP ni HOLDOUT de nada.

**Actualización del mismo día:** «salto o vela» se leyó en REP y HOLDOUT y no alcanzó (+0,049 % por día contra +0,270 en DESC; desde 2020 la cuenta de 100.000 pierde 403 USD por año). Las cifras de abajo son de DESC y no valen para decidir. Ver `../salto_vela_rep_holdout_20261227/RESULTADO.md`.
Frecuencia: «salto o vela» 41 operaciones por mes en 11 días; vender el salto sin noticia, 25 por mes en 13 días.
Lectura en dos preguntas: 1) ¿gana neto? «Salto o vela» sí, y sigue ganando con las reglas de una cuenta de acciones; la venta sin noticia gana poco y puede ser azar. 2) ¿De dónde sale? Del balance recién presentado. Sin balance, las mismas entradas pierden.

## 1. Qué dice la evidencia de afuera
| Idea | Qué hay | Para nosotros |
|---|---|---|
| Seguir por semanas a la que reportó bien | Muerta en acciones medianas y grandes desde 2006 (Martineau; Subrahmanyam 2025: t 1,43 sin las más chicas) | No |
| Cerca de 200 rarezas mensuales publicadas | Después de 2005 dejan la mitad o menos (mediana de 48 a 19 pb por mes) | No: poco y sin plan intradía |
| Reversión de una semana | La clásica se apagó; queda algo comparando contra su sector | Necesita un panel de todas las acciones, que no tenemos |
| ETF apalancados de una sola acción | Rebalanceo obligado al cierre; creció mucho en 2025-2026 | Buen motivo, pero nuestros datos llegan a 2026-03 y casi no lo contienen |
| Vencimiento del bloqueo tras salir a bolsa | Baja alrededor de la fecha, conocida y repartida en días | Pocos casos; no medido |
| Ofertas de acciones | Presión hasta que se coloca | **Medido acá:** 0,9 % de las filas, sin señal |

## 2. Reglas nuevas medidas: 226 miradas (48 con las empresas sin datos de la SEC, 148 cortes y 30 vecinos)
Se cruzó cada acción con lo que su empresa presentó a la SEC, con hora (839.678 presentaciones; la hora coincide en 99,7 % con la lista de balances que ya usábamos).

- **40 variantes principales** (5 tipos de noticia por 8 reglas): ninguna queda a favor salvo seguir la primera vela con balance, que ya teníamos (+11,5 pb, t 2,4). Ofertas, fusiones y otras 8-K: nada estable.
- **Lo mejor de 148 cortes con motivo previo: vender el salto de más de 1 ATR hacia arriba sin nada presentado.** +18 pb netos por día (t 2,5), un minuto tarde +14.
  - A favor: crece con el tamaño del salto (0 pb desde 0,5 ATR; +18 desde 1; +42 desde 2; +71 desde 3); con balance la misma venta pierde 13, que es lo que predice el motivo; gana en los meses de elegir (+13) y en los otros (+22).
  - En contra: es la mejor de muchas; en empresas sin datos de la SEC da sólo +5; sin los 10 mejores días queda +5; a las 09:45 ya no está (+4). Casi todo sale de acciones de menos de 20 dólares (+169 contra +3), donde el préstamo y la diferencia de precio reales son peores que nuestra estimación. Una venta llegó a perder 20 %.
  - No opera. Es pista.
- El espejo, comprar la caída grande sin noticia, pierde (−14).

## 3. Dónde operar «salto o vela»
Regla sin tocar. Cada cuenta con su comisión, cierre 15:50, 200.000 acciones operadas antes de entrar, tope de 5 % del minuto previo, pausa diaria de 2 % y riesgo de 0,6 % por operación. Esos filtros dejan pasar 61 % de las operaciones. «Mitad» supone que afuera queda la mitad de la ventaja, que es lo que mostraron 14 reglas nuestras.

### Trade The Pool, 100.000 de poder de compra, 545 USD
| Supuesto | Neto por año con lo medido | Con la mitad | Sin ventaja | Cobra en 12 meses (medido / mitad / nada) |
|---|---|---|---|---|
| Base | +2.570 | +457 | −868 | 60 % / 36 % / 16 % |
| Entrando un minuto tarde | +1.716 | +124 | −906 | 52 % / 30 % / 15 % |
| 5 pb peor | +1.707 | −100 | −1.188 | 51 % / 28 % / 12 % |
| 10 pb peor | +986 | −557 | −1.495 | 42 % / 21 % / 9 % |
| Sólo desde 2020 | +5.111 | +1.570 | −664 | 75 % / 50 % / 26 % |

El neto ya descuenta las cuentas que se queman y se vuelven a comprar. La de 25.000 (120 USD) da menos por el mínimo de comisión. The Trading Pit, con piso móvil, pierde con la mitad de la ventaja en todos los tamaños.

### Capital propio (hasta 25 % por acción, sin apalancar)
| Capital | Broker | Por mes con lo medido | Con la mitad | Peor caída (medido / mitad) |
|---|---|---|---|---|
| 5.000 | Interactive Brokers | 51 USD | 5 USD | 20 % / 34 % |
| 5.000 | Alpaca | 79 | 33 | 15 % / 22 % |
| 10.000 | Interactive Brokers | 134 | 39 | 18 % / 25 % |
| 10.000 | Alpaca | 163 | 68 | 15 % / 22 % |
| 25.000 | Interactive Brokers | 382 | 140 | 17 % / 24 % |
| 25.000 | Alpaca | 420 | 178 | 16 % / 23 % |

Desde junio de 2026 no hace falta tener 25.000 para operar en el día (FINRA 26-10; cada broker la adopta hasta octubre de 2027). Para vender en corto hacen falta 2.000. Con menos de 10.000 el mínimo por orden de Interactive Brokers se come la ventaja. Alpaca no cobra comisión y tiene conexión directa, pero vende el flujo de órdenes: la ejecución real a las 09:35 puede ser peor y no está medida.

## 4. Riesgos de Trade The Pool
- Todo es simulado, también después de aprobar.
- La automatización está en prueba y la pueden retirar; piden no pasar de 2 pedidos por minuto.
- Hay entrevista antes de cobrar. En diciembre de 2026 cerraron una cuenta sin pagar porque, según la firma, no la operaba el titular. Si la opera un programa, conviene tener la autorización por escrito.
- Se puede operar una empresa que reportó anoche desde las 09:30; no se puede llegar con posición a su balance.

## 5. Límites
- Los 151 meses eligieron la regla: esto mide si entra en la cuenta, no prueba la ventaja.
- Diferencia de precio estimada con velas de un minuto, no medida.
- La lista de balances sólo tiene empresas que siguen cotizando, lo que favorece las compras.
- La consistencia se aplicó por día y la firma la pide por posición (acá es más dura). No se modela que el piso sube al saldo inicial.
- No verificado: que Alpaca acepte residentes de Argentina (dice más de 195 países, la lista está en el alta). Interactive Brokers sí la nombra. El resto de la comparación de firmas es de sus propias páginas o de terceros, leídas en diciembre de 2026.

## Qué sigue
1. Leer «salto o vela» una sola vez, sin tocarla, en REP y HOLDOUT juntos. Suponiendo que queda la mitad de la ventaja, la potencia es 45 % sólo con REP (44 meses) y 72 % con los dos (112 meses): con REP solo, un resultado malo no diría nada. Parte de los días de REP ya se vio con la ruptura. Requiere el sí de Nico.
2. Si pasa: una sola cuenta de 100.000 y medir la ejecución real de las primeras semanas.
3. Con acciones de una sola empresa en ETF apalancados: la fuente de minutos termina en 2026-03. Después de eso sólo mayo y julio de 2026 son DESC: muy poco para medir.

## Fuentes
tradethepool.com/program-terms · finra.org (aviso 26-10) · interactivebrokers.com (comisiones y países) · alpaca.markets (ayuda) · anderson-review.ucla.edu (balances) · SEC DERA y arXiv 2611.01392 (ETF apalancados) · data.sec.gov (presentaciones).
Rehacer: `presentado.py`, `noticias.py`, `sin_noticia.py`, `cuentas.py`, `castigo.py` con la carpeta de datos de `acciones_rupturas_picos_20261226/bajar.py`.
