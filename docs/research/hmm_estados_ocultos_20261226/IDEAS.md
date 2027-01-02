# Modelo oculto de Markov: qué se prueba (escrito antes de medir)

El repo ya lo usó dos veces y nunca para lo que sirve: predecir. Una vez como freno diario de una regla sin ventaja (`corpus/ssrn/cerebro/LEDGER_EXPERIMENTOS.md`, EXP-007: murió) y otra
como clima de volatilidad en flujo de órdenes con 13 a 60 sesiones (`edgelab/context/hmm3.py`: ES y NQ inestables). Acá: 14 futuros desde 2006, estados aprendidos sólo con el pasado.

Reglas comunes: sólo DESC; los parámetros y lo que vale cada estado se aprenden con sesiones DESC anteriores al corte (2010, 2013, 2016, 2019, 2022, 2025) y se usan hasta el corte siguiente;
la probabilidad del estado es la filtrada (nunca la suavizada, que mira el futuro). Varias semillas, se elige por verosimilitud de entrenamiento.

| Prueba | Qué | Variantes | Contra qué se compara |
|---|---|---|---|
| A. Volatilidad | ¿anticipa el rango de mañana? | 2, 3 y 4 estados | regresión con rangos de 1, 5 y 20 días |
| B. Dirección diaria | estado al cierre → noche, día 09:31–15:55 y sesión entera; opera si lo esperado supera el costo | 3 cantidades × 3 tramos × (propio, por clase) = 18 | siempre comprado; estados corridos en el calendario; las mismas dos medidas en casilleros, sin modelo |
| C. Dirección intradía (la idea de Baum) | velas de 15 min desde las 03:00; estado al cierre de cada vela → próximos 15, 60 min y hasta las 15:55; opera el 20 % más fuerte | 3 y 5 estados × 3 horizontes = 6 | estados de otra sesión a la misma hora; casilleros sin modelo |
| D. Freno de lo que ya funciona | 472 estrategias guardadas × estado del S&P | 2, 3 y 4 estados | tercios de volatilidad simples; estados corridos |

Pasa: neto positivo, le gana a su placebo y a la versión sin modelo. Si el bruto no cubre el costo, se corta.

## Segunda tanda (escrita después de ver A a D)
Solo con el precio del S&P, el freno de 3 estados (0,338) supera a la volatilidad simple (0,231) pero no al VIX suelto (0,51). Última forma razonable: **E. un estado oculto de todo el miedo junto** (VIX, VIX de 9 días contra 30,
crédito, tendencia, Alemania, rango y cambio de los índices), 2 a 5 estados × dos juegos de medidas = 8 variantes, contra una regresión con las mismas medidas y contra el VIX solo. Se juzga sobre las estrategias de índices guardadas,
con todo aprendido antes del corte (2013, 2016, 2019, 2022, 2025). Pasa si supera a la regresión y al VIX, y a sus propios estados corridos en el calendario.

## Tercera tanda, F: con flujo de órdenes (escrita antes de medir)
La literatura que mejor habla del modelo lo usa con compras y ventas agresivas, no con precio. Ocho futuros con flujo por minuto desde agosto de 2025, 08:00 a 15:55; medidas: retorno, desbalance y volumen contra lo habitual de esa hora.
3 y 5 estados × próximos 5, 15 y 60 minutos = 6 variantes; aprende con el primer 60 % de las sesiones DESC y se mide en el resto. Opera el 10 % más fuerte. Mismo criterio de paso.
