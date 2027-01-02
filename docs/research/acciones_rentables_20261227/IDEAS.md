# Acciones: qué reglas y dónde operarlas (escrito antes de medir, 2026-12-27)

Sólo DESC. Datos: las acciones con más volumen relativo de apertura de cada día (minuto a minuto) y todo lo que presentó cada empresa a la SEC, con hora.

## A. Noticias con alguien obligado
Se separan las 40 acciones de más volumen relativo según lo presentado entre las 09:30 de la rueda previa y las 09:30 de hoy, en este orden: balance (8-K 2.02), oferta de acciones (424B), compra o fusión (8-K 1.01, 2.01, SC TO, 425), otra 8-K, nada.
- **Oferta:** los compradores de la oferta venden o se cubren ese día y el colocador sostiene el precio. Puede ir en los dos sentidos.
- **Fusión:** el precio queda atado al de la oferta. Debería dar cero: es el control.
- **Sin noticia:** quien movió el precio necesitaba operar ya. Debería volver.
Reglas, las mismas para todos: seguir o ir contra el salto a las 09:35, 10:00 y 11:30; seguir la primera vela. Salida al cierre, stop de 1 ATR. Son 5 grupos por 8 reglas: 40 variantes. Se elige en los 57 meses de siempre y se miran los otros 106.

## B. La regla que ya tenemos, en cuentas de verdad
«Salto o vela» tal como está en `balances_intradia_20261227`, sin tocarla: con las comisiones, el cierre de 15:50, el tope de volumen y los límites de cada cuenta. No es una prueba de la ventaja.
