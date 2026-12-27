# Balances de empresas, más allá de la ruptura (escrito antes de medir)

Pedido de Nico, 2026-12-27: usar los reportes con otras lógicas, aprovechando lo que ya hay. Sólo DESC.

**Universo:** acciones con balance presentado después de las 09:30 de la rueda previa y antes de las 09:30 de hoy, entre las 40 con más volumen relativo de apertura. Plana al cierre. Costo por acción ya estimado (6 pb de media). Sin cortos cuando la regla SSR los prohíbe.
**Por qué debería haber algo:** los fondos ajustan su posición durante horas, y el que ya la tenía antes del balance sale en la apertura.

## Qué se opera
1. **Seguir o ir contra el salto** de apertura, entrando 09:35, 10:00, 10:30, 11:30 o 13:30.
2. **Seguir o ir contra lo hecho desde la apertura**, a las mismas horas.
3. **Salto confirmado o fallado:** a las 10:00, 10:30 u 11:30 el precio está a favor del salto respecto de la apertura, o en contra. Se opera hacia donde está.
4. **Retroceso al VWAP** a favor del salto: después de alejarse 0,25 ATR, toca el VWAP. Y el espejo.
5. **Estirón contra el VWAP:** a más de 0,5 o 1 ATR del VWAP entre 10:00 y 14:00, en contra. Y el espejo.
6. **Última hora y última media hora**, a favor o en contra de lo hecho en el día.
7. Cada una sola y **contra el S&P** (para sacar el mercado).

Salidas: cierre o 12:00. Stop: 1 ATR o ninguno.

## Filtros (sólo sobre lo que gane solo)
Tamaño del salto en ATR; volumen relativo de apertura; volumen previo a la apertura; subió o bajó los 20 días previos (en contra o a favor del salto); presentó anoche o esta mañana; compra o venta; tamaño de la empresa; S&P del día a favor.

## Elección
Se elige en los 57 meses de «elegir» y se congelan hasta cinco reglas, que tengan neto positivo, vecinas a favor y le ganen a la misma regla en acciones sin balance. Se leen una vez en los otros 106 meses. **Pasa** la que tenga neto positivo y t de 2 o más.
