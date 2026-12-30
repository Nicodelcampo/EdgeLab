Estado: GENERADO (python -m edgelab competir primera_competencia_20261230)

12 ideas, 29 versiones, 2 pasan. Sólo DESC; no se calculó ninguna ganancia: se eligió por días, costo y movimiento.

| Idea | Resultado | Mejor versión | Días/mes | Se mueve (USD) | Costo/movimiento | Bruto pedido (USD) |
|---|---|---|---:|---:|---:|---:|
| INDICES_0830 | no: en vano: pide 294 USD brutos por día | sólo NQ | 12.9 | 725 | 0.005 | 294 |
| VENCE_VIX | **pasa** | sale 15:55 y no 11:30; sólo NQ | 1.0 | 568 | 0.007 | 107 |
| EUROPA_0300 | **pasa** | sale 09:25 y no 08:15; sólo NQ | 10.2 | 351 | 0.011 | 52 |
| DOW_0931 | no: perdió: el costo le pesa más que a las que entraron | quedó como vino | 18.9 | 218 | 0.017 | 28 |
| RUSSELL_1000 | no: perdió: el costo le pesa más que a las que entraron | quedó como vino | 18.9 | 158 | 0.018 | 21 |
| ORO_COT | no: en vano: pide 65 USD brutos por día | sale 15:55 y no 13:00; sólo GC | 18.4 | 313 | 0.022 | 65 |
| METALES_0820 | no: en vano: pide 57 USD brutos por día | sale 15:55 y no 13:00; sólo GC | 18.5 | 296 | 0.023 | 57 |
| COBRE_2100 | no: en vano: pide 52 USD brutos por día | sale 15:55 y no 08:15 | 17.1 | 282 | 0.028 | 52 |
| PETROLEO_0900 | no: en vano: pide 29 USD brutos por día | sale 15:55 y no 14:28 | 16.8 | 151 | 0.035 | 29 |
| METALES_1330 | no: en vano: pide 39 USD brutos por día | sólo HG | 10.4 | 168 | 0.046 | 39 |
| PETROLEO_1430 | no: en vano: pide 22 USD brutos por día | quedó como vino | 7.9 | 45 | 0.120 | 22 |
| RUSSELL_TARDE | no: mal armada: RUSSELL_TARDE: la señal DIA_EXTREMO recién se conoce en el minuto 931 | quedó como vino | — | — | — | — |

- `INDICES_0830`: Los programas leen el dato de las 08:30 en milisegundos con libro fino; las mesas que deciden con el dato completo llegan después de la apertura.
- `VENCE_VIX`: La mañana en que vencen los futuros del VIX los creadores deshacen la cobertura en opciones del S&P cargada para la subasta de las 09:30: dejan de vender futuros.
- `EUROPA_0300`: Los fondos europeos ejecutan en la apertura de su bolsa los pedidos juntados desde la víspera, con el libro de los futuros de EE. UU. todavía fino: el golpe es pago por apuro y debería devolverse cuando entra liquidez.
- `DOW_0931`: El Dow pesa por precio: un pedido grande en dos o tres acciones caras a la apertura lo mueve sin que cambie el resto y el arbitraje contra el S&P lo devuelve.
- `RUSSELL_1000`: El Russell es el índice con menos libro: los pedidos de fondos tras los datos de las 10:00 lo mueven de más y los creadores lo devuelven.
- `ORO_COT`: Los especuladores pagan para que alguien les tome la posición de la semana: ir en contra cobra ese pago en el horario con más libro.
- `METALES_0820`: A las 08:20 abre el horario fuerte del COMEX: productores y fabricantes cubren de golpe lo de la noche y quien da la contrapartida cobra la vuelta.
- `COBRE_2100`: A las 21:00 abre Shanghái: los fabricantes chinos cubren al abrir y el COMEX, sin locales, absorbe el golpe.
- `PETROLEO_0900`: A las 09:00 abre el horario fuerte del crudo: refinerías y productores cubren al abrir sin mirar precio.
- `METALES_1330`: A las 13:30 fija precio el oro (13:25 la plata, 13:00 el cobre): los fondos que siguen índice quedan en regla y la liquidez cae; un golpe posterior sale de rezagados.
- `PETROLEO_1430`: A las 14:30 fija precio el crudo: quien copia el precio de ajuste ya ejecutó y el golpe que sigue es de rezagados con poco libro.
- `RUSSELL_TARDE`: Quien ajusta riesgo por volatilidad recorta en el índice menos líquido durante el día; terminado el recorte, el Russell devuelve parte contra los grandes.
