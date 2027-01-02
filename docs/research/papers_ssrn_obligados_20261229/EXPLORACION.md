# Papers de SSRN con alguien obligado: seis ideas, ninguna paga (2026-12-29)

Estado: CERRADA. Sólo DESC. Plan escrito y subido antes de medir (`IDEAS.md`, commit 271eabc36).
Variantes miradas: 6 ideas, una versión de cada una, más 9 réplicas informativas.
Frecuencia: de 1,9 a 9,5 operaciones por mes desde 2020.
Lectura en dos preguntas: Pregunta 1 (¿gana neto?): no, salvo ORB_NQ, que ya ganaba. Pregunta 2 (¿de dónde sale?): la causa de los papers no separa en ninguna (p de 0,48 a 0,92).

| Idea | Operaciones | Bruto (rangos) | Costo | Neto | t neto | Control bruto | p de la causa |
|---|---|---|---|---|---|---|---|
| 1 Fed compra, Russell | 295 | −0,013 | 0,015 | −0,029 | −1,3 | −0,033 | 0,48 |
| 2 Fed compra con Russell en caída | 94 | +0,034 | 0,015 | +0,019 | 0,4 | −0,024 | sin muestra (25 de control) |
| 3 ORB_NQ comprando en día de compra | 280 | +0,042 | 0,005 | +0,037 | 2,1 | +0,049 | 0,52 (K78) |
| 4 Ruptura tras noticia de 08:30, Russell | 375 | −0,034 | 0,017 | −0,051 | −2,0 | −0,015 | 0,73 |
| 5 Ruptura tras noticia de 10:00, Russell | 149 | −0,018 | 0,018 | −0,036 | −1,0 | +0,013 | 0,82 |
| 6 Retroceso a la media de 50, oro | 1.220 | −0,007 | 0,036 | −0,043 | −5,5 | +0,001 | 0,92 |

- **La Fed no mueve los índices ese día.** En S&P, Nasdaq y Dow, con unas 690 operaciones cada uno, el bruto es +0,01 (t 0,6 a 0,7) y los días sin compra dan más. En Russell, el tope del 95 % es +0,03 rangos, muy por debajo de los 22 USD por micro que pide la cuenta.
- **ORB_NQ gana igual con o sin compra.** La idea 3 pasa la vara de ganancia sólo porque ORB_NQ ya ganaba.
- **Seguir la ruptura después de una noticia pierde** en Russell, Nasdaq y Dow, en los dos horarios. El paper 0064 usa otro filtro (un filtro de Kalman y un modelo de lenguaje), que no copié.
- **El oro con medias** no tiene bruto. El paper 0022 no usó precios reales: simuló los resultados.

**Controles.** Alterar todos los precios desde la entrada no cambió ninguna de 60 entradas probadas. La idea 2 tiene muy pocas operaciones: no se descarta que exista, pero no alcanza para una cuenta.

**Diferencia con el plan.** En la 6, el control puede caer el mismo día que la señal; sacarlo hubiera usado información de después.

**Qué dejó.** Compras de la Fed desde 2009 con hora y monto (`edgelab.sdk.fed`, 1.382 días) y un registro de papers ya medidos (`config/papers_medidos.json`) que aparece al buscar en el corpus.

**Qué sigue.** El corpus casi no trae reglas intradía con alguien obligado: es sobre libro de órdenes, pares y aprendizaje automático. No volver a recorrerlo entero; usarlo por consulta puntual.
