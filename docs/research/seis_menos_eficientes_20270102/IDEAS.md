# Seis ideas en mercados menos eficientes (escritas antes de medir)

Estado: IDEAS (escritas y subidas antes de medir; el resultado está en `EXPLORACION.md`)

Fecha: 2027-01-02. Carril EXPLORAR, sólo DESC; REP y HOLDOUT entran únicamente como pasado del indicador. Capital propio, salvo granos, que tienen futuros.

**Común a todas.** Se decide con el cierre de un día, se opera al cierre del siguiente y se empieza a ganar después: así el salto entre puntas no cuenta como ganancia. Ganancia diaria, sólo días DESC. El t sale de los meses. Azar: las mismas posiciones corridas en el tiempo (o lo que se indica). Se descarta si el neto no llega a t 2 o si el azar la iguala más de 5 % de las veces. Costos de ida y vuelta; no están en `edgelab/costos.py`, se usa lo anotado acá.

## 1. La misma empresa en Buenos Aires y en Nueva York
- **Quién paga:** el que necesita pesos o dólares ese día vende la acción local sin mirar Nueva York; el cepo y el costo frenan a quien corregiría.
- **Regla:** 13 acciones. Desvío = precio local sobre ADR, contra la mediana de las 13, menos su propia mediana de 20 ruedas previas. Comprar la local si está 2 % o más barata; vender cuando queda a menos de 0,5 % o a las 10 ruedas.
- **Se mide de dos maneras:** lo que se cierra el desvío (caso más favorable, con cobertura perfecta) y lo que gana la acción contra las 13 locales (lo que puede cobrar alguien sin vender en corto).
- **Costo:** 1,4 %; adverso 2,2 %. **Variantes:** entrar a 3 y a 4 %; esperar un día más.

## 2. CEDEAR contra la acción original
- **Quién paga:** el minorista que compra el CEDEAR de moda para dolarizarse sin mirar el precio de afuera.
- **Regla, costo y variantes:** los de la 1, con los CEDEAR más operados de las 20 ruedas previas (hasta 20).

## 3. Granos según la época
- **Quién paga:** el comprador que se cubre por miedo a la sequía antes de la cosecha (el precio lleva un seguro que casi siempre vence sin usarse) y el productor que vende todo junto al cosechar.
- **Regla:** maíz y soja, vendidos del 16 de junio al 30 de septiembre y comprados del 1 de octubre al 31 de diciembre. Trigo, vendido del 1 de abril al 30 de junio y comprado del 1 de julio al 30 de septiembre. Un tercio a cada uno.
- **Datos:** futuro continuo público 2000-2015 sin los días de cambio de contrato, fondos CORN, SOYB y WEAT desde 2016. **Costo:** 0,15 % por entrada y salida en futuros.
- **Variantes:** sólo la venta, sólo la compra, cada grano. **Azar:** el mismo calendario corrido a otra fecha del año.

## 4. Fondos cerrados de EE. UU.
- **Quién paga:** el minorista que en diciembre vende con pérdida para bajar impuestos; el fondo cerrado no tiene quien lo arbitre.
- **Regla:** entre unos 40 fondos, comprar el 20 % que más cayó en el año contra su grupo, del 20 de diciembre al 31 de enero, contra el promedio de su grupo. **Azar:** fondos al azar las mismas fechas.
- **Segunda, todo el año:** comprar cada semana el 20 % más barato contra su grupo en 63 ruedas. Falta el valor de la cartera: el desvío contra fondos parecidos hace de descuento.
- **Costo:** 0,2 %; adverso 0,4 %.

## 5. Pares de acciones brasileñas
- **Quién paga:** el extranjero que entra y sale del país comprando una sola de dos empresas casi iguales.
- **Regla (la clásica):** ADR de Brasil; con 252 ruedas se eligen los 20 pares más parecidos, se operan las 126 siguientes, se entra a 2 desvíos y se sale al cruzar cero o al terminar. **Costo:** 0,3 % por par.
- **Variantes:** entrar a 1,5 y 2,5; sólo pares de la misma empresa (PBR y PBR-A, BBD y BBDO).

## 6. Curva y ley de bonos argentinos, con banda muerta
- **Quién paga:** el que tiene que salir de un bono puntual. Lo diario sin banda ya se midió y el costo lo comía (`F-BONOS-ROTACION-SWING-SPREAD-B`); quedó sin medir la versión que sólo opera en el extremo.
- **Regla:** seis pares (GD35/AL35, GD38/AE38, GD41/AL41, GD35/GD38, GD38/GD41, GD35/GD41). Entrar con el cociente a 1,5 desvíos o más de su media de 20 ruedas, salir a menos de 0,5 o a las 20 ruedas. **Costo:** 0,36 %; adverso 0,8 %.
- **Variantes:** 2 desvíos; sólo ley; sólo curva; antes y después de abril de 2025.

**Cuenta de lo mirado:** unas 25 variantes. Se informa el total y la principal de cada idea manda.

**Trampas del dato vistas antes:** acciones y CEDEAR sin ajustar por división o cambio de ratio (se limpia); cierres a distinta hora en el verano argentino; sólo figuran los que cotizan hoy; en granos, cambio de contrato.
