# Reglas intradía de stop corto y ganancia grande

Escrito antes de medir. Sólo DESC; los demás bloques entran como pasado del indicador.

**Por qué:** la cuenta de 50K no aguanta patas que arriesgan mucho por noche. Hace falta más ganancia por dólar arriesgado. **Lo que ya se sabe:** achicar el stop de una regla no mejora el bruto y agranda el costo (F-STOP-CORTO-ES-FRICCION). Entonces el stop chico tiene que venir del mercado, y sostener horas para que el costo pese poco.

**Quién está obligado:** el que quedó del otro lado cuando el precio sale de una zona chica: tiene el stop cerca y todos salen juntos.

- **Mercados:** ES, NQ, YM, RTY, GC, SI, HG y CL, con el costo de hoy de su micro.
- **Entradas (5), a favor del movimiento, una por franja y día, en la vela siguiente:**
  1. **Calma rota:** el rango de los últimos 60 minutos es menos de la mitad de lo habitual a esa hora (20 sesiones) y el cierre sale de él.
  2. **Golpe sostenido:** en 5 minutos se mueve 4 veces lo habitual a esa hora y 15 minutos después conserva más de la mitad.
  3. **Primer retroceso:** en 2 horas se movió 0,4 ATR o más, devuelve la mitad de ese tramo y cierra de vuelta a favor sobre el máximo de los 5 minutos previos.
  4. **Nivel vuelto a tocar:** rompe el extremo de ayer, se aleja 0,1 ATR, vuelve a tocarlo y cierra del lado de la ruptura.
  5. **Calma de varias sesiones:** el rango de las 3 sesiones previas está en el 20 % más chico del año y rompe el extremo de ayer.
- **Stop:** el extremo opuesto de la zona, llevado a entre 0,08 y 0,20 ATR. **Salidas:** 16:30 y a las 3 horas.
- **Franjas:** 19:00 a 02:00, 02:00 a 08:00, 08:30 a 11:30, 11:30 a 14:30.
- **Contextos:** ninguno; movimiento fresco (ayer no fue para ese lado más de 0,3 ATR, el factor que resistió en momentum); sesión a favor (el precio ya está de ese lado del cierre de ayer).
- Son 5 × 2 × 4 × 3 = **120 celdas** con los ocho mercados juntos; después por grupo.
- **Control:** la misma entrada en la misma hora, lado y stop, en otras fechas. El azar de la mejor celda se mide cambiando el signo de meses enteros del exceso centrado.
- **Vara para seguir:** neto > 0 con t ≥ 2, exceso contra el control con t ≥ 2, mismo signo en años pares e impares y antes y desde 2018, y al menos 5 días por mes. Después, la cuenta con ORB_NQ y la mitad de la ventaja.

## Segunda parte, escrita después de ver la primera y antes de medirla

Las cinco entradas no tienen bruto. Con un empuje constante, la ganancia por dólar arriesgado casi no mejora al achicar el stop pasado cierto punto, y el costo sube: el stop chico sólo sirve **donde ya hay empuje** y en el contrato más barato.

- **Empuje:** las ocho reglas nocturnas de índices (`avisos_nocturnos_rep_holdout_20261227`: +0,042 ATR por operación fuera de DESC, la mitad que adentro).
- **Regla principal:** un solo MNQ si avisa una o más; compra 18:30, stop 0,25 del rango medio de sesión, sale 15:55. Sin reentrada.
- **Vecinas:** stop 0,10 a 0,40 y sin stop; una reentrada una hora después de saltar el stop; ES, YM y RTY. Son 4 × 7 × 2 = 56 celdas.
- **Control:** la misma compra con el mismo stop en noches sin aviso, y avisos corridos de fecha.
- **Cuenta:** Lucid Flex 50K con ORB_NQ, en DESC desde 2020, con la ventaja entera, la mitad, un cuarto y cero. Pasa si con la mitad gana más que ORB sola (+625) y pierde menos (39 %).
