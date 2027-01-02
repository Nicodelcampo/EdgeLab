# Un modelo que aprende la forma de las buenas campanas y encuentra las mordidas (2026-12-30)

Lo pidió Nico: con datos de ticks, aprender cómo son las mejores campanas del perfil de volumen y reconocer campanas muy buenas a las que les falta volumen en una parte puntual. Escrito y subido antes de medir. Sólo DESC.

**Qué cambia respecto de lo ya cerrado.** `vacios_volumen_20261228` buscó zonas de poco volumen con una regla fija y velas M1; `lux_campanas_20261226` buscó el valle entre dos campanas. Acá el hueco se define contra **la campana que debería haber ahí**: el resto de la forma dice cuánto volumen falta. Y con el volumen real de cada precio.

## Datos
Volumen por minuto y precio de NQ, ES, YM, RTY, GC, 6E, 6J, 6B, ZB y MBT (`edgelab.sdk.ticks`, sesiones DESC, sin rolls): unas 1.080 sesiones entre julio de 2025 y julio de 2026. Es un solo año: sirve para aprender formas, que se repiten miles de veces, y es poco para probar ganancias.

## Candidatas
Cada 30 minutos, el perfil de los últimos 60, 120, 240 y 480 minutos. Cada perfil se parte en sus valles; una candidata es un pedazo o la unión de hasta cuatro vecinos (una mordida honda parte la campana en dos, así que hay que poder juntarla) con 40 % o más del volumen. Se lleva a 48 casilleros entre los precios que dejan 1 % del volumen de cada lado.

## El modelo
1. **Semilla:** el décimo de las candidatas que mejor sube hasta un solo pico y baja después, con las dos puntas flacas.
2. **Aprende a completar:** se le tapa un pedazo al azar (3 a 12 casilleros) y tiene que decir cuánto volumen iba ahí mirando el resto. Dos competidores, una red neuronal chica y una fórmula lineal con las formas aprendidas; queda el que menos se equivoca en meses que no vio. Varas tontas: unir los bordes con una recta y una curva normal ajustada.
3. **Vuelve a elegir** las mejores con lo aprendido y reaprende, tres vueltas.
4. **Nota de campana:** qué tan bien se explica cada parte con el resto. **Mordida:** un pedazo entre los precios que dejan 5 % y 95 %, con mucho menos volumen del que el resto pide, medido contra los errores normales en campanas buenas, y con el resto de la campana entre lo mejor.

Aprende con los dos primeros meses de datos (agosto y noviembre de 2025, más julio en ES) y se examina en los cuatro siguientes.

## Examen del reconocedor
- **Mordidas plantadas:** a campanas buenas de meses no vistos se les saca 40, 60 u 80 % del volumen de un pedazo. Con una falsa alarma cada 100 campanas sanas, cuántas encuentra y si acierta el lugar. **Pasa** si encuentra 70 % o más de las de 60 % y le gana a las varas tontas.
- Dibujos de las mejores reales para que Nico diga si es eso lo que busca.

## Primera mirada de utilidad (no decide nada con un año)
Sólo si pasa el examen. Dos motivos opuestos: el mercado vuelve a completar el volumen que falta, o ese precio fue rechazado y se cruza rápido.
- **U1 ¿vuelve?** Con el precio fuera de la mordida, qué tan seguido la toca en las horas siguientes contra el lugar espejo (misma distancia al precio, para el otro lado) y contra campanas iguales sin mordida, a la misma distancia.
- **U2 ¿la cruza rápido o frena?** Al entrar, minutos y chance de salir por el otro lado contra un pedazo igual sin mordida.
- **U3 en plata:** ir hacia la mordida con objetivo en su centro y stop a la misma distancia; y entrar al borde a favor del cruce. Neto de costos, una por mercado y sesión como mucho.
Se cuentan 3 preguntas × 4 ventanas. Es pista si el exceso contra los dos controles tiene t de 2,5 o más juntando mercados por día, y mismo signo en índices y en el resto.

## Ajuste del reconocedor (después de un primer examen que no pasó, y antes del segundo)
Con «buena» = el décimo mejor, el primer examen con NQ y ES encontró 2 % de las mordidas de 60 %: las propias campanas «buenas» traían huecos. Mirando **sólo los meses de aprendizaje** (aprender hasta octubre de 2025 y probar en noviembre y diciembre) quedó fijo: buena = el 1 % mejor explicado, perfil alisado 0,7 casilleros, pedazos de 4 a 12 casilleros y sólo donde la campana tiene volumen a la vista. El segundo examen es con los diez mercados; NQ y ES ya se habían mirado una vez, por eso se informan aparte los otros ocho.

Antes de mirar la utilidad se agregó una exigencia más: en la mordida tiene que faltar **al menos la mitad** del volumen. Una prueba con campanas armadas mostró que el corte solo marca ruido.
