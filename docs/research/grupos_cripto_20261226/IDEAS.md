# Grupos en cripto: ideas y criterio (escrito antes de medir)

Sólo DESC. No repite lo de menos de 24 horas (`criptos_en_juego_intradia_20261225`, 939 variantes: no paga). Acá una misma regla se aplica a toda la lista del momento (unas 36 monedas por día, incluidas las dadas de baja) y se mantiene 1, 3 o 7 días. Eso sirve para cuentas cripto que dejan la posición abierta, no para props de futuros.

**Quién está obligado:** apalancados que liquidan o cierran en rupturas y golpes; quien paga funding extremo; quien compra o vende a mercado contra una orden pasiva grande.

**11 eventos**, mirados al cierre de cada vela de 4 horas, separados en alza y baja: ruptura de 20 días, ruptura de 5 días, golpe de 4 horas (3 desvíos), golpe de 24 horas (2,5 desvíos), volumen 4 veces lo normal, flujo comprador o vendedor extremo, flujo contra el precio, compresión y ruptura, golpe de BTC seguido en la moneda, funding extremo, operaciones de tamaño raro.
**3 salidas:** 1, 3 y 7 días. **2 formas:** sola o cubierta con BTC. **2 lados:** a favor o en contra. Son 132 celdas y 264 lecturas.

Entrada en la apertura de la vela siguiente. Una sola posición por moneda y celda. Tamaño inverso a la volatilidad. Costo ida y vuelta: 20 pb (12 en BTC y ETH), más 12 por la cobertura, más funding real.

**Elección:** se eligen celdas con bruto mayor a 1,5 veces el costo y t por mes mayor a 1,5 en la mitad de las monedas y la mitad de los años; se miden en las otras monedas y los otros años. Se rota cuatro veces y se juntan los cuatro resultados.
**Pasa** si la canasta elegida, donde no se eligió, da neto con t por mes de 2 o más, opera 6 días por mes o más y le gana a la misma elección con los retornos corridos en el tiempo (p de 0,05 o menos).
