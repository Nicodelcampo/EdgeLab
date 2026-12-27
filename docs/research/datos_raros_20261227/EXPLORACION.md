# Datos raros y búsqueda sin hipótesis: nada paga; la única información real es una reversión de un día entre futuros que no cubre el costo

Estado: EXPLORACION (sólo DESC). No confirma nada y no gasta REP ni HOLDOUT.
Frecuencia: no queda ninguna regla para operar. La reversión simple daba de 15 a 97 operaciones por mes.
Lectura en dos preguntas: (1) ¿gana neto? No. (2) ¿De dónde sale lo que se ve? De comprar los futuros que ayer cerraron abajo y vender los que cerraron arriba; vale menos que su costo.

Pedido de Nico: cambiar radicalmente el enfoque y probar hasta lo que el modelo no puede estimar. Ideas y protocolo escritos antes de cada parte: `IDEAS.md`. Se leyó el historial en resumen (684 factores que no son palancas de diseño, recortados a 150 caracteres). **Se miraron unas 57.500 combinaciones.** Números en ATR de 20 sesiones salvo que diga R.

| Qué se probó | Combinaciones | Resultado contra el azar | ¿Paga? |
|---|---|---|---|
| 85 series diarias que el repo nunca usó (clima, Kp, luna, sismos, posteos de Trump, Wikipedia, EPU, riesgo geopolítico, sentimiento, EFFR y SOFR, GDELT, SEC) contra 16 futuros y 5 formas de operar | 48.155 | correlación entre mitades 0,003 (p 0,43); las elegidas dan −0,001 en la otra mitad | no |
| Dibujos de 23 horas con filtros al azar | 1 | bruto +0,014 (t 1,6; p 0,07 a 0,20) | no, costo 0,041 |
| Los 50 días más parecidos | 1 | correlación 0,017 (p 0,05), bruto +0,010 | no, costo 0,040 |
| Hechos con minuto exacto (Trump, 8-K de gigantes, sismos) | 384 + 348 | 18 de 348 con t mayor que 2; lo esperable por azar son unas 17 | no |
| Números redondos en 16 futuros | 68 | diferencia con un nivel cualquiera +0,002 a +0,008 (t menor que 1,2) | no |
| 4.000 fórmulas al azar que ordenan los 16 futuros, 09:31→15:55 | 4.000 | correlación entre mitades 0,22 (p 0,03) | no, bruto 0,003 a 0,017 |
| Las mismas, 18:05→15:55 | 4.000 | correlación 0,13 (p 0,37) | no |

**¿El aparato ve algo si lo hay?** Sí (`POTENCIA.csv`). Detecta por encima del azar un efecto plantado de 0,20 con 500 días (96 %) o de 0,15 con 1.000 (98 %), y PÁNICO en NQ sale en las dos mitades (+0,26 y +0,22). No ve efectos de 0,05, ni de 0,10 con pocos días. Entonces se descartan ventajas grandes y frecuentes en estos datos, no las chicas ni las muy raras.

## El posteo de Trump: parecía bueno y era un error mío
En la primera pasada, si NQ o ES se movían 0,05 ATR en los 5 minutos posteriores a un posteo del grupo «bolsa», seguían hasta el cierre (+0,15 y +0,20; t 3,1 y 2,9). La búsqueda «dow» también tomaba «down» y «window»: 2.340 hechos, contra 317 con la palabra bien escrita (`POSTEOS.csv`, 328 cortes).
- Con la palabra bien escrita y sin umbral, NQ da 0,000 neto y ES +0,053 (p 0,10); con umbral quedan menos de 25 días.
- El efecto venía de los posteos con «down», sin motivo posible. Con 10 minutos en vez de 5, ES y YM quedan en cero.
- Todos los posteos juntos: −0,012 neto en NQ y en ES.

## Lo único real: reversión de un día entre mercados
Las fórmulas elegidas en una mitad de los años y sumadas ganan en la otra +0,013 bruto por operación (t 3,4; p 0,024, el mínimo posible con 40 sorteos). Su orden se parece a «al revés del cierre de ayer dentro del rango» (−0,69) y del movimiento de ayer (−0,62). El signo se da en 14 de 16 mercados y crece: +0,007 en 2006–2010 y +0,021 desde 2020 (`DE_QUE_ESTA_HECHA.csv`).
- **Regla simple** (`REVERSION.csv`, 81 variantes): la de mayor t compra el que más cayó y vende el que más subió. Bruto +0,026, t 3,5, p 0,010 contra la mejor de las 81. Costo 0,040 y neto −0,018; desde 2020, −0,007.
- Sin índices sigue (+0,013, t 3,0), así que no es sólo la reversión ya conocida de EE. UU.
- Con mercados baratos el promedio de las variantes da −0,009 neto. La mejor da +0,012, pero su p contra todas es 0,33.
- El 10 % más extremo de las fórmulas en mercados baratos deja +0,018 neto (p 0,05), una entre 30 maneras de mirar: no alcanza.

## ¿Sirve como filtro gratis en las rupturas que ya operan? No
Las rupturas de NQ sin contexto que siguen al cierre extremo de ayer rinden −0,199 R contra −0,067 (p 0,001). Pero con el contexto que ya usa ORB_NQ la diferencia desaparece: +0,050 las que persiguen y +0,037 el resto. En ES, YM y RTY con contexto, p 0,34 a 0,55 (`NO_PERSEGUIR.csv`, 54 cortes; `EN_ORB.csv`, 8). El contexto actual ya limpia ese problema. No se cambia nada.

## Controles y límites
- El retorno 09:31→15:55 se recalculó desde el archivo crudo con otro código en CL, NQ y GC: 8.094 de 8.094 iguales.
- Las visitas, los posteos y las noticias se comparan con el mismo día de la semana, y la SEC usa sólo días hábiles. Sin eso, «bajo» quería decir «es lunes».
- GDELT cortó la descarga: quedaron 4 de 24 series. Faltan Bitcoin y Margin en Wikipedia. EPU, riesgo geopolítico, sentimiento y clima son versiones de hoy y pudieron revisarse; como no dieron nada, no cambia la lectura.
- La tabla de minutos se rehízo con la palabra corregida; la primera pasada (384 celdas) sólo queda contada acá.

## Qué sigue
1. No seguir con estos datos ni con más búsqueda a ciegas de sólo precio diario entre futuros: ya se sabe adónde llega.
2. La reversión entre mercados vale entre un tercio y la mitad de su costo. Sólo tendría sentido si el costo bajara a la mitad (orden límite), y el repo ya midió que la orden límite se llena más cuando conviene menos.
