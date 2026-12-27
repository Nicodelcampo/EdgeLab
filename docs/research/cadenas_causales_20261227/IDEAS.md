# Qué información hace falta, y cadenas de tres causas para operar todos los días

Escrito el 2026-12-27 antes de medir cualquier retorno. Sólo DESC. Pedido de Nico: primero los requerimientos de información, después la investigación, después las corridas, para todos los días; y buscar causas más complejas que una relación de a dos.

## 1. Requerimientos de información
Salen de los 837 factores del repo. «Usado» quiere decir que ya se midió contra índices intradía.

| Qué hace falta saber | Por qué importa | Estado | Fuente |
|---|---|---|---|
| Cuánto tienen que comprar o vender hoy los ETF apalancados | flujo obligado, todos los días, tamaño calculable | usado sólo como razón fija por mercado; nunca día por día | ProShares, gratis desde 2006 |
| Qué hizo ayer el público con esos fondos (creaciones y rescates) | dice quién quedó comprado y a qué precio | **nunca usado** | ProShares |
| Si entró o salió plata de los ETF comunes | distingue movimiento con plata detrás de movimiento vacío | **nunca usado** | State Street: SPY, DIA, MDY, XLK |
| Cuánta protección compró el público | cobertura que después se desarma | **nunca usado** | ProShares: UVXY, VIXY, SVXY |
| Cuánto cobra la protección (futuro del VIX contra VIX) | precio del seguro, no nivel de miedo | **nunca usado** (sí VIX, VIX9D, VIX3M) | CBOE por contrato, 2013 |
| Ventas en corto por fondo y por gigante | quién está del otro lado | sólo el promedio del mercado (DIX), sin efecto | FINRA, desde agosto de 2018 |
| Órdenes de la subasta de apertura y cierre | presión en el minuto clave | falta: es pago | Nasdaq, NYSE |
| VIX minuto a minuto | ver si el miedo confirma el precio | falta: Dukascopy no responde desde acá | pedir a la PC local |
| Libro y ticks antes de 2025 | flujo real en más de un régimen | falta: hay 116 sesiones, sin poder | pago |
| Precio, volumen, VIX, gamma, COT, macro, amplitud, cruces entre mercados | — | muy usados; solos no alcanzan | — |

## 2. Lo que dijo la investigación
- Los ETF apalancados empujan la última media hora a favor del día, y ese empuje **se revierte en los dos o tres días siguientes** (Baltussen, Da, Lammers y Martens, 2021; 1974-2020).
- El público compra esos fondos **después de las caídas**, dos veces más fuerte de lo que vende tras las subas, y la reacción dura días (Luo, Han y Zhang, 2026; sin arbitrar).
- El exceso de compra de fondos apalancados anticipa retornos peores, pero a un mes (Davies, índice de especulación).
- Muchas ventas en corto agregadas anticipan retornos peores a 5-20 días (Lynch y otros). En ETF, parecido.
- La suba nocturna de 2 a 3 de la mañana **desapareció desde 2021** (Reserva Federal de Nueva York, julio de 2026). No se busca ahí.
- A un minuto el Nasdaq apenas anticipa a su ETF y no paga costos (Jiang, 2026).

## 3. La vara
`exige`: una regla que opera 20 días por mes de 09:30 a 15:55 con un MNQ y sin stop necesita Sharpe mayor que 4 en DESC. **No existe.** Entonces: stop de 0,4 rangos, contratos chicos, y juntar cadenas que operen días distintos.

## 4. Las cadenas, una sola versión cada una
Ventana 09:31 a 15:55 salvo que diga otra cosa. Los datos diarios son de la víspera. «Alto» y «bajo»: tercios del último año.

| # | Quién presiona | Quién absorbe | Qué estado lo deja seguir | Qué se hace |
|---|---|---|---|---|
| 1 | ayer los apalancados tuvieron que operar mucho | el cierre de ayer fue para ese lado | los ETF comunes no acompañaron | ir en contra: movimiento vacío |
| 2 | igual | igual | los ETF comunes sí acompañaron | seguir: hay plata detrás |
| 3 | el público compró apalancado (alto) | ayer cayó | hoy abre más abajo: quedaron perdiendo | vender |
| 4 | el público vendió apalancado (bajo) | ayer subió | hoy abre más arriba: se quedaron afuera | comprar |
| 5 | el público compró protección (alto) | la protección está cara (alto) | hoy abre arriba: la cobertura sobra | comprar |
| 6 | nadie compró protección (bajo) | la protección está barata (bajo) | hoy abre abajo: no hay colchón | vender |
| 7 | muchas ventas en corto del ETF (alto) | ayer subió | hoy abre arriba | comprar: cortos encerrados |
| 8 | los apalancados tienen que operar mucho hoy (movimiento hasta las 15:00) | la protección está cara | el movimiento de hoy sigue al de ayer | seguir de 15:00 a 15:55 |
| 9 | ayer los apalancados tuvieron que operar mucho | hoy abre para el mismo lado | la protección está cara | ir en contra |
| 10 | entró plata a ETF comunes cinco días (alto) | el público apalancado vendió (bajo) | la protección se abarata | comprar |

**Prueba del tercer eslabón:** cada cadena se compara con sus tres versiones de dos factores. Si no le gana a las tres, el tercero sobra.

**Búsqueda sistemática:** todos los tríos de los factores en tercio alto o bajo, con el mismo blanco. Se eligen en años pares y se miden en impares, y al revés. El azar se arma corriendo los retornos en el tiempo, y se compara contra el mejor de toda la búsqueda.

**Todos los días:** la suma de las cadenas, y un puntaje con todos los factores a partes iguales con el signo que dice la teoría.

**Pasa** lo que en DESC desde 2018 gana neto con t de 2 o más, tiene el mismo signo en pares e impares, le gana a sus versiones de a dos y a las fechas corridas, y mejora la cuenta al lado de ORB_NQ. Costo de hoy.

## 5. Después de la primera corrida, y antes de bajar los datos de 2009 a 2018
Las diez cadenas no pasaron. La búsqueda de tríos señaló una que no estaba en la lista: **miedo caro ayer, gigantes con mucha venta en corto, y comprar hoy**. Razón posible: en las operaciones fuera de bolsa el intermediario vende en corto para darle acciones al que compra; mucha venta en corto en un día de miedo quiere decir que alguien grande está comprando la caída.

Se eligió con días desde febrero de 2019. Prueba congelada en los días DESC **anteriores**, de 2010 a enero de 2019, que no entraron en la búsqueda:
- **Regla (MG):** víspera con futuro del VIX a 30 días contra VIX en el tercio más bajo de 250 sesiones, y promedio de venta en corto de las gigantes en el tercio más alto. Compra 09:31, sale 15:55, stop 0,4 rangos. NQ, ES e YM.
- **Pasa si** (a) gana neto a costo de hoy y (b) le gana al miedo con gigantes en el tercio bajo, con p menor que 0,05 corriendo las fechas. Las dos cosas.
- **Fuente vieja:** archivo de la plataforma Nasdaq de FINRA (la mayor), porque el consolidado empieza en 2018. Se controla cuánto se parecen donde existen los dos. Mismas empresas, con el símbolo de cada época.
- **Segunda prueba, también congelada:** dentro de las reglas de miedo que ya existen, los días con gigantes en el tercio alto rinden más que los del tercio bajo, en los mismos años.
