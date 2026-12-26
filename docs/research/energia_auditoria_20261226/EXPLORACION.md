# Auditoría de ENERGIA_AL_REVES: el cálculo está bien, la ventaja esperable es chica

Estado: EXPLORACION, sólo DESC. Nada confirmado.

**Respuesta:** no encontré errores: rehecha desde las velas da las mismas 425 operaciones. Pero después de descontar que salió de un mapa de 7.680 celdas, lo razonable es esperar **cerca de +0,01 ATR neto por operación, no +0,05**, con un margen que incluye el cero. No alcanza para operarla ni para gastar REP.

Unidad: ATR = rango medio de 20 sesiones. Costo: MCL y NG grande. El +0,054 publicado es **por día**; por operación son +0,047.

## La regla cortada por cada sospecha
| Sospecha | Ops | Neto por op | t por día | Lectura |
|---|---:|---:|---:|---|
| **Regla rehecha** | 425 | **+0,047** | 1,8 | igual al repo operación por operación (diferencia < 0,00001) |
| CL / NG | 215 / 210 | +0,041 / +0,053 | 1,1 / 1,7 | ninguno llega solo a t 2 |
| **Sin el 9-mar-2026 (CL)** | 424 | **+0,038** | 1,6 | **un solo día dio +3,91 ATR, el 20 % de toda la ganancia**; CL queda en +0,022 (t 0,7) |
| Sin los 10 mejores días | – | +0,006 por día | – | sin los 10 peores, +0,094: colas para los dos lados |
| Ventana de roll del calendario | 164 | −0,002 | −0,1 | el roll no explica la ganancia |
| Fuera de esa ventana | 261 | +0,078 | 2,2 | diferencia compatible con el azar (p 0,12); no usar como filtro |
| Día de inventarios (mié CL, jue NG) | 85 | −0,003 | −0,1 | la ganancia no viene del informe |
| Otros días | 340 | +0,059 | 2,3 | diferencia compatible con el azar (p 0,30) |
| Ayer fue sesión corta | 13 | +0,319 | 1,8 | 13 casos dan el 21 % de la ganancia; sin ellas, +0,038 (t 1,5) |
| Volatilidad en puntos, sin dividir por precio | 414 | +0,032 | 1,3 | afloja algo |
| Cada rango dividido por su propio precio | 434 | +0,045 | 1,9 | no cambia |
| Percentil sin contar el día de hoy | 425 | +0,047 | 1,8 | no cambia |
| Entrar 09:32 / 09:36 / 10:45 | 425 | +0,043 / +0,046 / +0,051 | 1,7 a 2,2 | no depende del minuto; bruto casi todo entre 10:45 y 14:30 |
| Sin 2020 | 349 | +0,049 | 1,7 | no depende de 2020 |
| Hasta 2013 / 2014-19 / desde 2020 | 66 / 150 / 209 | −0,033 / +0,066 / +0,059 | −0,6 / 1,8 / 1,4 | ningún tramo llega a t 2 |
| Gas a 2 / 3 veces el costo | 425 | +0,036 / +0,025 | 1,4 / 1,0 | aguanta, pero el micro del gas sigue sin medir |
| Volatilidad baja (control) | 1.133 | −0,027 | −1,9 | |

Re-muestreando meses enteros (62 meses con operaciones), el neto por operación va de **−0,001 a +0,095** (95 %).

- **Contrato:** ayer y hoy se miden cada uno dentro de su sesión, así que el salto entre contratos no entra en la ganancia. Un salto interno mayor a 0,4 ATR apareció una sola vez y fue antes de la entrada. La ventana de roll es de calendario (CL días 12 a 22, NG desde el 22): el archivo no trae el contrato.
- **Abril de 2020:** es HOLDOUT, no se leyó. El precio más bajo de CL en los datos es 18,05. Con CL debajo de 30 hay sólo 6 operaciones. **Ojo para confirmar:** ese mes tiene precios negativos y ahí dividir por el precio se rompe; hay que fijar antes qué se hace.
- **Horario de verano:** bien. El salto de las 10:30 en día de inventarios aparece igual en invierno y verano (CL 1,9 veces lo normal en ambos; NG 3,9 y 4,2). La ganancia sí se junta en los meses fríos: diciembre a febrero +0,081, contra +0,011 de abril a octubre. Es un corte más, no una regla.
- **Futuro:** no hay. El rango, el percentil, el desvío y el movimiento de ayer están cerrados antes de las 09:31.
- **Inventarios:** no se corrigieron los informes corridos por feriado.

## Cuánto queda después de haber elegido
Se compara cuánto varían de verdad las celdas (años impares contra pares) con el error de ésta. Ese cociente es lo que se conserva del bruto (+0,068, error 0,024); después se resta el costo (0,021).

| Con qué celdas se compara | Conserva | Neto esperable |
|---|---:|---:|
| Todo el mapa | 33 % | +0,002 |
| Sólo energía | 15 % | −0,011 |
| **Energía con volatilidad alta** | **42 %** | **+0,007 (± 0,016)** |
| Volatilidad alta, todos los mercados | 58 % | +0,018 |
| Misma ventana, volatilidad alta | 72 % | +0,028 |

- Las dos últimas son generosas: «volatilidad alta» también se eligió mirando el mapa.
- Prueba directa: las 10 mejores celdas de energía con volatilidad alta en media muestra daban +0,077 y en la otra mitad +0,031; las 50 mejores, de +0,053 a +0,002.
- La celda no se destaca: su versión de umbral 1 está en el puesto 174 de 7.621 y la de 0,5 en el 301. Con esa fuerza hay 175 y 304 celdas, y el azar solo daría unas 51 y 106: cerca de 3 de cada 10 serían falsas.
- **Fuera de energía no se repite parejo.** Misma celda (umbral 0,5) neta: índices +0,035, metales −0,006, bonos −0,031, divisas −0,055. Los índices ya se conocían (reversión con miedo).

**Potencia:** con +0,015 por día harían falta unos 11.000 días con operación para verla con claridad; con +0,03, unos 2.800. Hay 365. REP no puede decidirlo.

## Qué se miró
Una regla ya elegida, unos 35 cortes de control y la contracción sobre el mapa existente. Ninguna variante se propone como mejora.

## Qué sigue
- No nominar ni ponerle dinero. Dejarla como pista y presupuestar **+0,01**, no +0,05.
- Lo único que la puede levantar es evidencia nueva sin gastar REP: gasolina, gasoil y Brent, con esta misma regla sin tocar.
- Corregir la ficha (dueño: el coordinador): aclarar «por día» contra «por operación», y agregar el 9-mar-2026 y las sesiones cortas a los cuidados.

Línea de factor propuesta: `F-ENERGIA-AL-REVES-AUDITADA`, estado PISTA: «cálculo correcto; +0,047 por operación (t 1,8), 20 % de un solo día; esperable tras la selección +0,007 (rango por método −0,011 a +0,028)».

Rehacer: `base.py <base.pkl>`, `romper.py <base.pkl>`, `contraccion.py <mapa.pkl>`. Los controles de sesión del 9-mar, el cotejo con el repo y los p por permutación se corrieron a mano y no quedaron en un script.
