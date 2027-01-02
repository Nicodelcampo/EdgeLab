# Remedir las pistas intradía con el rango medio por tramo (escrito antes de medir)

Estado: EXPLORACION, sólo días DESC.

**Pregunta.** ¿Qué queda de cada pista cuando el rango medio de 20 sesiones no pega tramos DESC separados por meses?

**Lista cerrada.** Las 14 del pedido. Primero se lee el código. La que calculó el rango con todas las sesiones seguidas y marcó DESC recién al final no tiene el defecto y no se rehace.

Se rehacen (código con el defecto):
1. DEVUELVE: ventana única 15:30-15:50 con 0,15 (NQ y cuatro índices) y versión congelada promediada con 0,14.
2. Reversión de día: IBS < 0,10 o PÁNICO amplio, con caída al cierre mayor que 0,14.
3. Tercer viernes, corto en NQ de 09:31 a 11:00.
4. Gas, panel de 5 minutos y versión desde el minuto crudo.
5. Yen, día 25 y último hábil, 09:55 de Tokio a 02:00 de Nueva York.
6. Futuros en juego a las 10:00.
Control extra: PÁNICO de sesión entera en la réplica de `s2i_reversion_20261224`, que sí usa el panel con el defecto.

**Cómo.** Mismos cachés y mismas funciones de cada carpeta; se cambia sólo la unidad. Se conserva el mínimo de sesiones de cada código (15, 8 o 20) para no agregar otro cambio. Ningún umbral se toca.
Tres columnas por regla, para separar dos efectos:
- VIEJO: como se publicó (control de réplica).
- VIEJO, MISMOS DÍAS: rango viejo sólo en los días que el nuevo puede medir.
- NUEVO: rango por tramo.
La diferencia entre la segunda y la tercera es el defecto; entre la primera y la segunda, sólo días perdidos al arrancar cada tramo.
Sensibilidades declaradas: mínimo de 10 sesiones; en gas, además, desvíos por tramo; en futuros en juego, además, volumen normal por tramo.

**Medidas.** Operaciones, bruto, neto, t de la suma por día, años pares e impares, desde 2019, sin los 10 mejores días, a precio y costo de hoy con y sin 2025-26, y mitad.

**Clasificación, fijada antes.** Aguanta: neto nuevo al menos 80 % del publicado y t al menos 2. Se cae: neto nuevo cero o menos, o t menor que 1. Se achica: lo demás. Si lo publicado ya tenía t menor que 2, se dice aparte.
