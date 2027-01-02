# Divisas de fin de mes según qué bolsa subió más

Estado: EXPLORACION (sólo DESC). Resultado: no hay ventaja neta.
Variantes: 9, escritas y subidas antes de tener los datos (3 formas por 3 ventanas). Se corrieron dos veces: la primera con 20 meses, porque el archivo de USDJPY empieza en 2023; la segunda, que es la que vale, con el yen completado desde 2016. Las reglas no cambiaron.

Idea: los fondos cubren la divisa a fin de mes, así que venderían la moneda del país cuya bolsa subió más. Cinco divisas (EUR, GBP, JPY, CHF, AUD), 49 a 50 fines de mes, en puntos básicos por mes.

| Forma | Ventana NY | Bruto | Neto | t | p contra repartir las bolsas al azar |
|---|---|---|---|---|---|
| Dos contra dos | 08:00-11:00 | 1,9 | 0,4 | 0,3 | 0,10 |
| Dos contra dos | 18:05-11:00 | 0,7 | −1,1 | −0,4 | 0,39 |
| Dos contra dos | vuelta 11:00-15:55 | 2,1 | 0,6 | 0,5 | 0,02 |
| Proporcional | 08:00-11:00 | 1,5 | 0,1 | 0,0 | 0,17 |
| Proporcional | 18:05-11:00 | 0,2 | −1,6 | −0,5 | 0,46 |
| Proporcional | vuelta 11:00-15:55 | 1,4 | −0,1 | −0,1 | 0,11 |
| Contra el dólar | 08:00-11:00 | 1,6 | 0,2 | 0,1 | 0,16 |
| Contra el dólar | 18:05-11:00 | 2,0 | 0,2 | 0,1 | 0,49 |
| Contra el dólar | vuelta 11:00-15:55 | 4,1 | 2,7 | 1,5 | 0,12 |

- El bruto es positivo en las nueve, como dice el mecanismo, pero mide 0,2 a 4 pb y el costo es de 1,4 a 1,8.
- Sin los cinco mejores meses, las nueve dan cero o negativo.
- Aparte sigue `F-FIX-FIN-DE-MES-FX-IDA-Y-VUELTA` (dólar según el S&P), que es otra señal: esto no la confirma ni la descarta.

Dato: el yen de 2016 a 2022 sale de `data/m1dk`; coincide exacto con el otro archivo en 758.136 minutos comunes. No trae precio de venta y se usa el spread mediano de cada hora desde 2023.
