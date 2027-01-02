# Quedarse con el riesgo que otro quiere sacarse

Estado: EXPLORACION

Escrito antes de medir. Sólo DESC. Lo que más conservó afuera (65 %) fue cobrar por cargar un riesgo ajeno. Dos frentes.

## A. Futuros intradía: ocho reglas, sólo compras
Alguien descarga con miedo en un horario sin compradores; se le compra y se sale cuando vuelve la liquidez. Control: las mismas horas los demás días de miedo. Si el motivo es cierto, le gana al control y está a favor en todos sus mercados. Cuidado: comprar tras una caída ya se leyó varias veces; `explorar` dice si es la misma apuesta.

- `NOCHE_SIN_DUENO` (03:01–11:30, ES NQ YM): Con miedo, el que se cubre de noche le vende a un libro vacío. Quien le compra en Asia corre con el hueco hasta que abre Europa y pide descuento; lo cobra cuando vuelve la liquidez.
- `EUROPA_DESCARGA` (09:32–15:55, ES NQ YM RTY): Los fondos europeos bajan riesgo de EE. UU. en su mañana sin esperar al contado. El que toma esa venta la carga hasta que abre Nueva York.
- `MEDIODIA_RUSSELL` (11:31–15:55, RTY YM): En las chicas nadie quiere sostener inventario con miedo: el que compra la descarga de la mañana cobra más que en el S&P.
- `ANTES_DEL_CIERRE` (15:01–15:55, NQ ES RTY): Quien no puede dormir con la posición la suelta antes de las 15:00; el que la toma cobra por quedarse la última hora.
- `DOMINGO_CON_MIEDO` (18:20–09:25, ES NQ YM RTY): El domingo a las 18:00 vende el que pasó dos días sin poder salir. El libro está vacío: quien le compra corre con todo lo que falte saber.
- `VIGILIA_IPC` (18:05–08:25, ES NQ YM RTY): Antes de la inflación, con el miedo en suba, los fondos se cubren y pagan por no estar. Quien compra la noche cobra esa espera y sale antes del dato.
- `ORO_DESCARGA` (11:01–15:55, GC): En la mañana los fondos descargan oro antes de que Londres se retire. Con el oro agitado, el que recibe esa venta queda sin a quién pasársela y pide descuento.
- `COBRE_HASTA_SHANGHAI` (18:05–09:25, HG): Quien compra la descarga de cobre de Nueva York la sostiene hasta que abre Shanghái, el comprador final. Con el cobre agitado esa espera se paga.

## B. Vender opciones de una sesión, con el riesgo topado (capital propio)
Quien compra una opción que vence mañana paga por no perder más de una suma. El que la vende cobra por cargar con la noche. SPY, QQQ e IWM, foto de las 16:00: se vende a precio de compra, se compra la protección a precio de venta, 0,65 USD por contrato, y se cobra o paga por el cierre del vencimiento.

- Formas: `PUT` (vende delta 25, compra 10), `CALL`, `CONDOR` (las dos), `CENTRO` (vende en el dinero, compra 10). Plazos: 1 y 5 sesiones.
- Cuándo: todas; con dato grande antes de vencer (inflación, empleo, Fed) y sin dato; fin de semana y entre semana; opción cara o barata contra lo que el mercado se movió.
- **Principal:** `CONDOR` a una sesión, los tres juntos. No apuesta a que la bolsa suba.
- Si el motivo es cierto: paga más con dato, con fin de semana y con la opción cara; y sigue pagando al restarle lo que ganó por estar comprado en bolsa (`sin_bolsa`). El mensual ya se midió y era sólo bolsa.
- Vara: neto a favor, `sin_bolsa` a favor, t mayor que 3 por las 56 celdas de los tres juntos, y también desde 2022.
