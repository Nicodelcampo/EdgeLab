# Todo lo que falló en NQ, llevado a los otros 15 futuros (2026-12-28)

Pedido de Nico: probar en otros mercados todas las estrategias que fallaron en NQ, con un traslado estándar y bien adaptado. Carril EXPLORAR, sólo DESC. Escrito y subido antes de medir ningún resultado.

**Qué se traslada**
1. Las 450 fichas distintas que el repo midió en NQ (`ORIGEN.json`), más 34 disparadores mecánicos (8 de un lado, comprando y vendiendo, de día y de noche, con stop de 0,3 rangos; y 2 de dos lados).
2. Los módulos que corren sobre velas (15 de FundedSync, Som y Franklin). Sólo resultados sumados: las operaciones no se publican.

Lo que usa ticks, opciones por strike o zonas de NQ no se traslada: esos datos no existen para los demás.

**Falló en NQ:** en DESC no llega a neto positivo con t de 2 y p de placebo menor que 0,05.

**Cómo se adapta** (`edgelab/sdk/traslado.py`, igual para todas y decidido antes): reloj propio del mercado cuando la razón es su sesión, y Nueva York cuando es la Fed, el VIX o el calendario; tamaños en rangos medios del destino; umbrales fijos corridos para avisar tan seguido como en NQ, sólo con el pasado; lado contrario en refugios (bonos, yen) para lo que compra riesgo; volatilidad implícita propia o no se traslada; contrato chico con su costo.
En los módulos, los topes en puntos: el precio del destino se multiplica por un factor fijo, la mediana del cociente entre el rango medio de NQ y el suyo. (Corregido el 2026-12-29 antes de medir: un factor distinto por sesión metía saltos falsos entre días.)

**Motivo:** la misma conducta (fondos lentos, cierre forzado, miedo) puede existir donde hay menos competencia que en NQ. **En contra:** lo medido dice que lo genérico elegido por mercado conserva 5 %, y los módulos en CFD de otros países ya perdieron. Lo esperado es poco.

**Vara**
- *Todas juntas:* cuántas de las celdas (regla × mercado) ganan neto, contra el mismo recuento con los calendarios corridos.
- *Una regla en todos los mercados a la vez:* neto positivo y t de 3 agrupado por día.
- *Una celda:* t neto mayor que el máximo que logra el azar en el 95 % de los sorteos, contando todas las celdas miradas. Más abajo queda «pista»: t de 3, mismo signo en las tres épocas, p de placebo menor que 0,01 y bruto de 1,5 costos o más.
- *Cuánto se conserva:* elegir en años impares, medir en pares, y al revés.
- *Aclaración del 2026-12-29, antes de medir:* en las reglas que operan todos los días correr el calendario no cambia nada. El azar de «una celda» y de «todas juntas» se arma dando vuelta meses enteros, los mismos para todas las celdas; el calendario corrido queda como p de placebo de las que eligen días.
- Lo que pase va a la cuenta (Lucid Flex 50K) solo y al lado de ORB_NQ.

ES, YM y RTY ya se habían medido junto con NQ en casi todas las fichas: se rehacen con el traslado para comparar, no como hallazgo nuevo.
