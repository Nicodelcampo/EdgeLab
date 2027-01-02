# ETF de volatilidad dentro del día

Escrito antes de medir. Sólo DESC, desde 2009. Datos por minuto de `mito0o852/OHLCV-1m` (los mismos de las acciones), `bajar.py`.

**Quién está obligado:** VXX, UVXY y SVXY compran y venden futuros de VIX todos los días por su propio reglamento. Con la curva hacia arriba, el que está comprado pierde siempre un poco, y el que los tiene los usa de seguro y paga por eso.
**Por qué puede servir:** se mueven 3 a 8 % por día y cuestan unos 5 pb: es de lo más barato que hay contra su recorrido. Nunca se midieron en el repo.
**El riesgo de engañarse:** vender VXX se parece a comprar el S&P. Por eso todo se compara contra el S&P con el mismo riesgo (beta de los 60 días DESC previos).

- **Principal:** vender VXX 09:31→15:55 si ayer el VIX cerró debajo del VIX3M.
- **Grilla:** vender VXX, vender UVXY, comprar SVXY × 5 ventanas (09:31→15:55, 09:31→12:00, 12:00→15:55, 14:30→15:55, 10:00→15:55) × 6 condiciones de ayer (todas; VIX debajo o encima del VIX3M; VIX bajó; VIX subió más de 5 %; VIX mayor que 25): 90 celdas.
- **Seguir el día en VXX, UVXY y SVXY** desde las 10:00, 11:30, 13:00 y 15:00: 12 celdas.
- **Desacuerdo:** lo que VXX se movió de más contra el S&P desde la apertura, a las 10:30, 12:00, 14:00 y 15:00; seguirlo en VXX y vender el S&P: 8 celdas.
- **Costo:** un centavo y medio de spread en total más 0,7 centavos de comisión y 0,5 pb. Las ventas en corto necesitan préstamo; comprar SVXY no.
- **Vara:** exceso sobre el S&P neto con t mayor que 2 en la principal; o la mejor de las 110 contra signos al azar por día. Mismo signo en años pares e impares.
