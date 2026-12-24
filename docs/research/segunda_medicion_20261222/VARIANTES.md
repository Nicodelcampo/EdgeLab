Estado: EXPLORACION_DESC (declaración de variantes).

# Segunda medición de lo que falló con ganancia bruta (declarado antes de correr, 2026-12-22). Sólo DESC A5.
Común: ES, NQ, YM, RTY; M1 NT8; costo base de edgelab/costos.py; pb del precio; t agrupada por día (los 4 índices del mismo día son uno).
Períodos: hasta 2017 / 2018-21 / 2022-26. Nada de acá confirma: REP y HOLDOUT no se abren.

1. UN SOLO COSTO (14 variantes). Antes: unas 8 señales intradía con bruto real, cada una pagando su costo. Ahora: 17 señales conocidas a la
   hora de decidir forman UN pronóstico y UNA posición hasta 15:55. Horas 10:00, 11:00, 12:30, 14:00. Ridge, sólo con años anteriores (desde
   2012), penalidad elegida dejando un año afuera dentro del pasado. Por hora: todas las señales / tercio más fuerte = 8. Combinada de las 4
   horas (posición media, costo sólo por el cambio) = 1. Rivales a las 10:00 y 11:00: pesos iguales con signo del pasado (2), random forest
   (2), y combinada con pesos iguales (1). Control: siempre largo. Placebo: señales corridas en círculo 200 veces, mismo ajuste.
2. NOCHE CON VOLATILIDAD COMPRIMIDA (6). Antes: stop 0,5 ATR y resultado en R: el costo se comía 3/4 del bruto. Ahora: en pb, sin stop o con
   stop de 1,5 ATR; compra 18:05, 20:00 o 03:00 y sale 09:25. Control: todas las noches.
3. SALTO SIN NOTICIA (8). Antes: stop pegado al salto (ganaba 25 %). Ahora: sin stop, 60 minutos o hasta 15:55; k 4 o 6; ambos o sólo caídas.
   Control: misma hora y lado, otros días del mismo año.
4. EXTREMO TARDÍO CONTRA TEMPRANO (5). Antes quedó sin explicar un placebo de -11,5 pb. Cierre de ayer cerca del mínimo (IBS<0,3) o del máximo
   (>0,7), con ese extremo hecho antes o después de las 15:00; retorno de hoy 09:30-15:55: 4 celdas + la regla compuesta (extremo temprano:
   seguir; tardío: volver). Sin stop.
Total: 33.

## Vuelta 2 de la idea 1 (declarada después de ver que 2022-26 da cero; 5 variantes más, total 38)
Sesgo buscado: aprender de toda la historia llega tarde a un cambio. Mismo ridge, aprendiendo sólo de los 3 años anteriores: 4 horas (tercio fuerte) + combinada.
Se mira 2022-26. Si no gana ahí, la idea se cierra en esta forma. Aparte, descriptivo: correlación de cada señal por período, para ver qué cambió.
# Petróleo intradía: sorpresa del informe semanal de inventarios (declarado antes de correr, 2026-12-22). Sólo DESC A5, CL, M1 NT8.
Novedad frente a F-FLUJOS-HORA-FIJA-NO: aquella usó la hora; ésta usa el número publicado (EIA, existencias semanales).
Sorpresa S = cambio semanal menos el cambio medio de esa semana del año en los 5 años previos, dividido por el desvío de las 52 sorpresas anteriores.
Dos medidas: crudo; y total (crudo + nafta + destilados). Publicación: miércoles 10:30 NY; se excluyen semanas con feriado de lunes a miércoles.
Control positivo (no es una regla): el salto 10:29 -> 10:32 tiene que ir contra S. Si no aparece, el dato o la hora están mal y no se lee nada.
Entrada 10:33, salida 14:25, sin stop, costo base canónico. 5 reglas x 2 medidas = 10 variantes:
 A contra S siempre; B contra S si |S|>1; C número y salto de acuerdo; D en desacuerdo, seguir el salto; E mayor |salto| (tercio alto de los 52 previos), seguirlo.
 (E no depende de la medida: 9 variantes distintas.) Placebo: S barajada dentro del año, 500 veces.
Límites: la serie bajada es la versión actual (puede tener revisiones); la sorpresa verdadera del mercado es contra el consenso, que no tenemos.
