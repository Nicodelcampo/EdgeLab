# Metales que devuelven la reapertura: prueba en datos que no la eligieron
Estado: EXPLORACION, sólo días DESC.
Escrito antes de bajar los datos (2026-12-25). Carril EXPLORAR, sólo días DESC.
- **Regla, sin tocar** (nació en `futuros_flujos_hora_fija_20261225`, segunda ronda): referencia 18:05 NY; si entre 18:06 y 20:00 el precio atraviesa 0,2 ATR (media de 20 sesiones previas), ir en contra; salir 02:00 NY. Sin stop. Una por noche y mercado.
- **Entrada que cuenta**: a mercado en la apertura del minuto siguiente. La orden límite y 5 y 15 minutos más tarde se informan.
- **Prueba principal**: platino y paladio, 2005 a 2026, que nadie miró. **Segunda**: oro, plata y cobre en los años anteriores a la muestra de futuros (hasta 2008-02, 2008-03 y 2012-05).
- **Fuente**: OANDA por minuto, precio medio, `bunqi/OANDA_*` en Hugging Face. No trae spread: el fallo se decide en bruto y el costo se muestra aparte.
- **Pasa** si el bruto por día es positivo con t ≥ 2 en la principal y tiene el mismo signo en la segunda. **Placebo**: la misma regla con referencia 09:30 (hasta 11:25, salida 17:25 NY recortada a la sesión: 16:40) y a las 12:00.
