# ¿Por qué los picos por delante mejoran ORO_MADRUGADA? (escrito antes de medir)

Pedido de Nico, 2026-12-27: no probar el filtro al azar en otras reglas; primero entender por qué sirve en el oro. Sólo DESC.

**El hecho:** la regla sigue lo que hizo Asia. Con picos a menos de 0,25 ATR por delante gana +0,132; sin ellos, −0,020.

| Explicación | Qué debería verse si es cierta |
|---|---|
| 1. **Imán:** los stops juntados en el pico atraen y aceleran | el precio llega al pico más que a un nivel cualquiera a la misma distancia, y sigue de largo al cruzarlo |
| 2. **Lugar en el rango:** sin picos por delante, el oro ya está en un extremo de 5 días y no le queda recorrido | la posición en el rango de 5 días separa igual o mejor, y los picos no agregan nada dentro de cada tercio |
| 3. **Vuelta, no continuación:** hay picos por delante cuando Asia corrige un movimiento previo contrario | separa el signo del movimiento de los 1, 3 y 5 días previos |
| 4. **Zona operada:** el precio se mueve sin freno donde ya se negoció | separan las velas que pasaron por la zona y el volumen, más que los giros |
| 5. **Calma:** hay picos cerca cuando los días previos fueron angostos | desaparece al fijar el rango de ayer y el de 5 días |
| 6. **Artefacto:** más stops, más costo o un lado del mercado | las diferencias están en los stops, en compras o ventas, o en pocos días |

**Pruebas.** a) Cada explicación contra los picos: solas, juntas y una dentro de la otra. b) A qué hora se hace la diferencia. c) Cruce de picos contra niveles falsos a la misma distancia, en oro y en los 14 futuros restantes, en cualquier regla: si hay imán se ve ahí, con miles de casos.

**Después:** la explicación que quede dice en qué reglas del repo debería servir y con qué signo. Eso se escribe antes de medirlas, y se mide sólo ahí.

## Segunda parte: la predicción (escrita después de ver la primera y antes de medir ésta)

**Lo que quedó de la primera:** no es imán (al pico se llega menos que a un nivel falso) ni estiramiento (fuera del rango de 5 días no pierde). Pierde en medio de un rango ancho y sin giros cerca. Ganan juntas tres cosas: giros cerca, extremo cerca y rango de ayer chico. La diferencia aparece entre las 08:20 y las 11:00. **Explicación candidata: mercado comprimido.** Un movimiento que empieza dentro de una zona apretada, con rechazos previos, tiene a quién sacar de posición; uno dentro de un tramo que ya se recorrió rápido, no.

**Dónde debería servir:** en reglas que **siguen** un movimiento y lo sostienen horas. No en las que van en contra ni en las compras por prima.

**Qué se mide:** seguir lo que se movió el mercado desde las 18:00 (más de 0,3 rangos) hasta el cierre de la tarde, entrando a la hora de Shanghái, 03:00, 05:00, 08:20, 09:30 y 11:00, en 15 futuros. Tres rasgos: picos por delante, extremo de 5 días cerca, ayer angosto; y los tres sumados. **Se cumple** si la diferencia es positiva y con t de 2 o más en los 12 mercados que no son metales, todos juntos. El corte es la mediana de cada mercado y hora.

**Ya visto, y en contra de la predicción:** en ORB_NQ y RUPTURA_PREVIA los picos no separan, y en SIGUE_FED van al revés (`rangos_volumen_20261227`).

**Además, en el oro:** si la ganancia viene del cruce, entrar recién al cruzar el pico debería rendir igual o más por operación que entrar a las 15:05 de Shanghái.
