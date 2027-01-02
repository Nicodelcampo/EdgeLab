# Datos raros a ciegas: ideas y protocolo, escritos antes de medir (2026-12-27)

**Pedido de Nico:** cambiar radicalmente el enfoque, leer el historial y probar hasta lo que el modelo no puede estimar.

**Qué muestra el historial (684 factores leídos en resumen):** se buscó con precio, volumen, ticks, opciones, posiciones, calendario y macro; a ciegas (14 millones de celdas) y con causa (27 flujos, 121 ideas). No aparece ninguna medición con clima, texto de noticias, posteos, atención pública, sol, luna ni presentaciones a la SEC. Se cambian los datos, no la forma de mirar el precio.

**Series diarias (valor conocido con el atraso de publicación entre paréntesis, en días corridos):** clima de 12 ciudades y demanda de calefacción y frío (1), índice geomagnético Kp y manchas (1), luna (0), sismos (1), posteos de Trump por cantidad, hora y palabra (1), visitas de Wikipedia por artículo (2), incertidumbre política EPU (2), riesgo geopolítico GPR (2), sentimiento de noticias de la Fed de San Francisco (8), tasas EFFR y SOFR (2), noticias GDELT por tema, volumen y tono (2), presentaciones a la SEC por tipo (1).
**Riesgo declarado:** EPU, GPR, sentimiento y clima se bajan hoy y pudieron revisarse. Si algo sale de ahí, hay que verificarlo con la versión publicada en su día.

**Transformaciones (3):** nivel, cambio de un día y promedio de 5 días, cada uno en desvíos de sus 60 valores previos. **Condición (3):** alto (> 1), bajo (< −1), o los dos con signo.
**Resultados (5 por mercado, 16 futuros):** 18:05→15:55, 18:05→09:25, 09:31→15:55, seguir la primera hora (10:31→15:55) y seguir la noche (09:31→15:55), en ATR de 20 sesiones. A las 18:05 el atraso suma un día.
**Elección y prueba:** sólo DESC. Se elige en años pares y se mide en impares, y al revés. Cada retorno va menos el promedio de ese mercado y ventana en el año, para no premiar la deriva.
**Control:** las mismas series corridas en el tiempo (300 corridas, todas juntas), que conserva la persistencia y el parecido entre mercados. Hay señal si la prueba de las elegidas supera al 95 % de las corridas.
**Después, sólo si algo pasa:** neto con costo, sin los tres mejores días, vecinos y causa.

**Aparte, por minuto:** seguir o contrariar el movimiento de los 5 minutos que siguen a un posteo de Trump sobre aranceles, Fed, China, petróleo o bolsa, en NQ, ES, CL, GC, ZN y 6E, con salida a 30, 60, 120 minutos y al cierre, contra la misma cuenta en minutos al azar de la misma hora con un movimiento parecido.

## Segunda parte, escrita después de ver que el cruce diario dio cero y antes de medir esto

1. **Fórmulas al azar entre mercados (`formulas.py`).** 4.000 fórmulas generadas al azar con 12 datos por sesión y operadores de tiempo; cada día ordenan los 16 futuros, compran unos y venden otros. Hay 16 apuestas por día en vez de una, así que ve efectos más chicos. Dos ventanas: 09:31→15:55 y 18:05→15:55. Se elige en años pares y se prueba en impares, y al revés; control: 200 corridas con las posiciones corridas en el tiempo.
2. **Reconocer dibujos sin decirle cuáles (`dibujos.py`).** 1.000 filtros al azar sobre las últimas 24 horas de cada mercado, de ES, ZN y 6E en velas de 5 minutos, y aparte los 50 días más parecidos de la otra mitad de los años. Predice 09:31→15:55. Control: los mismos dibujos con los resultados corridos en el tiempo.
3. **Hechos con minuto exacto (`minutos.py`).** Posteos de Trump por tema, 8-K de las 8 gigantes en horario de rueda, sismos de 6,5 o más cerca de Japón y cruces de números redondos en los 16 futuros. Se sigue el movimiento de los 5 minutos posteriores y se sale a 30, 60, 120 minutos y a las 15:55. Control: el mismo minuto de otros días con un movimiento parecido.

**Se avanza sólo con lo que supere al 95 % de su control en las dos mitades.** Todo en DESC; nada de esto abre REP ni HOLDOUT.

## Tercera parte, escrita antes de medirla
Las fórmulas juntas resultaron ser reversión de un día entre mercados. Versión simple (`reversion.py`): puntaje = dónde cerró ayer dentro de su rango, movimiento de ayer en ATR, o el promedio de los dos puestos. Se compran los k de puntaje más bajo y se venden los k más altos (k 1, 2, 3), de 09:31 a 15:55; todos los mercados o sólo los de costo menor que 0,03 ATR; las dos patas, sólo compras o sólo ventas. Son 81 variantes (acá decía 54: conté mal, faltaba un universo). Control: posiciones corridas en el tiempo (300), con el máximo de todas como vara. Se mira aparte si es sólo la reversión de índices ya conocida (sin ES, NQ, YM, RTY, EMD).

## Cuarta parte, escrita antes de medirla: no perseguir el cierre de ayer
En `EN_ORB.csv` (visto) las rupturas de NQ hacia el lado donde ayer ya se cerró en el extremo rinden peor. Se mide si vale donde no se vio: la versión con contexto, la otra ruptura (RUPTURA_PREVIA) y ES, YM, RTY. «Persigue» = el cierre de ayer quedó en el cuarto extremo del rango (18:00–15:55) del mismo lado de la entrada; vecinos 15 % y 35 % del centro. Controles: el mismo dato de dos sesiones atrás y 1.000 sorteos de qué operaciones se marcan. Son 48 cortes más 6 con ES, YM y RTY juntos.
