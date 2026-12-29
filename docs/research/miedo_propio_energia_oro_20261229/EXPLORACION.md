# Petróleo y oro con su propio miedo alto: el motivo se ve en petróleo, pero no paga (2026-12-29)

Estado: EXPLORACION, sólo DESC. Cerrada. Plan subido antes de medir: [IDEAS.md](IDEAS.md). Números: `TABLA.csv`, `LUGAR.csv`; código: `medir.py`.
Frecuencia: de 1 a 10 operaciones por mes según la regla.
Lectura en dos preguntas: ¿gana? No: la mejor deja +0,003 rangos netos (t 0,4). ¿De dónde sale lo que hay? En petróleo, del miedo alto, como decía el motivo; es del tamaño del costo.

**Variantes miradas:** 6 reglas de una sola versión y 2 réplicas de informe. En rangos medios de 20 sesiones.

| Regla | Ops | Bruto | t | Costo | Neto | Con el miedo al revés (bruto) | p del miedo |
|---|---|---|---|---|---|---|---|
| 1 Última hora, petróleo | 830 | +0,020 | 3,0 | 0,017 | +0,003 | −0,003 | 0,001 |
| 2 Última hora, oro | 600 | +0,001 | 0,3 | 0,022 | −0,021 | −0,004 | 0,007 |
| 3 Todo el día, petróleo | 196 | +0,015 | 0,5 | 0,017 | −0,002 | +0,072 | 0,961 |
| 4 Todo el día, oro | 113 | +0,002 | 0,1 | 0,023 | −0,021 | +0,004 | 0,355 |
| 5 Calma en contra, petróleo | 748 | +0,003 | 0,4 | 0,024 | −0,021 | −0,018 | 0,038 |
| 6 Calma en contra, oro | 1.153 | +0,004 | 1,1 | 0,046 | −0,042 | −0,002 | 0,510 |

El azar, con la mejor de seis, llega a t 2,3 de bruto. Réplicas: gas +0,010 bruto (t 1,8) y plata +0,007 (t 1,1), las dos bajo el costo.

## Qué se aprendió
- **En petróleo el empuje existe:** con OVX alto la última hora sigue al día (t 3,0) y con OVX bajo no. En gas y plata va para el mismo lado, más débil.
- **Pero vale lo que cuesta, y se achicó:** neto +0,016 antes de 2020, −0,005 en 2020-2022 y −0,013 después. Desde 2020 son 4 USD brutos por MCL; hacían falta 21 o más.
- **El p de oro (0,007) no es ventaja:** compara contra días que pierden todavía más.
- Nada de futuro: alterando los precios desde la entrada, 0 de 1.578 señales cambian (`1`, petróleo).

## Mejora del proyecto que salió de acá
**Error mío:** corrí `exige` sin decirle las horas de la regla. Suponía el día entero y dio POSIBLE; con las horas reales daba EN VANO en petróleo y en oro. Estas dos reglas no tendrían que haberse corrido.
- `exige` ahora pide las horas siempre, con una prueba que reproduce el error.
- Comando nuevo `donde`: antes de pensar una idea, dice en qué mercado, horario y frecuencia puede servir una regla al lado de ORB_NQ. Usa cuánto se mueve cada horario y el costo, no ganancias.

**Lo que muestra (8 días por mes, familia «otra»):** 9 de los 16 futuros no tienen lugar en ningún horario (euro, libra, yen, bonos, gas, plata, Nikkei y EMD). De los demás, `punteria` es cuánto hay que acertar; más bajo, más fácil:

| Mercado | Mejor ventana | Bruto que hace falta por micro | Puntería |
|---|---|---|---|
| Nasdaq | 03:00-08:15 | 26 USD | 0,09 |
| Russell | 09:32-15:55 | 18 USD | 0,10 |
| Dow | 09:00-14:28 | 22 USD | 0,11 |
| S&P 500 | 08:20-13:28 | 32 USD | 0,11 |
| Oro | 08:20-13:28 | 36 USD | 0,13 |
| Petróleo | 09:00-14:28 | 25 USD | 0,16 |
| Cobre | 18:05-09:25 | 36 USD | 0,17 |

ORB_NQ tuvo cerca de 0,17 en DESC. Es una guía de tamaño: supone que la regla no se parece a ORB_NQ, y las de índices suelen parecerse.

## Qué sigue
No abrir variantes de esto. La próxima búsqueda sale de `donde`: reglas de varias horas en Russell, Dow u oro, con motivo que no sea el de ORB_NQ. Las de una hora fuera del Nasdaq no tienen tamaño.
