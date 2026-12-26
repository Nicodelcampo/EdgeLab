# Amplitud interna de acciones para operar ES, NQ, YM y RTY dentro del día

Estado: EXPLORACION terminada (sólo DESC, 2010-07 a 2026-03; REP y HOLDOUT sin leer). Nada confirmado.

## Respuesta: no
Saber cuántas acciones suben, cuán dispersas están o cuánto pesan las 10 más negociadas **no dio una regla que pague** en los futuros de índices.
- En los meses de elección, la mejor de 2.769 reglas tiene t 3,41. El azar, con la misma búsqueda, da 3,42 de mediana (p 0,51).
- Las tres mejores ideas se congelaron y se leyeron una vez en los meses reservados: **las tres pierden plata**.
- No hay nada para agregar a T+R+Z ni a ORB, así que no se midió el aporte en Lucid.

| Regla congelada (4 índices, salida 15:55) | Elección: bruto / neto | Reserva: ops, días | Reserva: bruto / neto | t neto | p contra azar | Neto del control |
|---|---:|---:|---:|---:|---:|---:|
| A · 11:30, seguir la amplitud que sobra sobre el índice | +0,025 / −0,003 | 1.090, 436 | +0,003 / **−0,017** | −1,0 | 0,43 | −0,067 |
| B · 10:30, mucho volumen en acciones: seguir al índice | +0,079 / +0,048 | 336, 127 | −0,017 / **−0,043** | −0,7 | 0,52 | +0,041 |
| C · 11:30, mercado flojo y concentrado: vender | +0,101 / +0,084 | 160, 42 | −0,091 / **−0,104** | −1,6 | 0,90 | +0,005 |

Unidades: ATR de 20 días por operación. Errores agrupados por día. Controles: A, ir contra el índice; B, seguirlo los días sin volumen; C, vender con el
índice flojo. B pierde incluso contra seguir al índice **sin** el filtro de volumen. Un minuto de atraso no cambia nada.

## Cómo se midió
- Unas 870 acciones por día (más de 30 millones de dólares diarios, medido con días previos), cada 5 minutos. 883 días de elección y 491 reservados.
- La amplitud de una hora se conoce un minuto después; se entra en la apertura siguiente. Costos de `edgelab/costos.py`. Sin días de empalme.
- Reloj: SPY contra ES a la misma marca, correlación 0,979.
- **Error corregido antes de leer la reserva:** la primera versión de B miraba la vela en la que entraba (un minuto de futuro). Corregido, su
  neto de elección bajó de +0,060 a +0,048. Nunca se leyó la reserva con la versión mala.

## Las seis familias, en elección
| Familia | Reglas con 25 o más ops | Bruto medio | Neto medio | Mejor t bruto | Lectura |
|---|---:|---:|---:|---:|---|
| 1 Divergencia índice contra mayoría | 1.006 | +0,009 | −0,016 | 3,4 | leve inclinación a que gane la mayoría; no paga |
| 2 Empuje de 70 a 90 % del mismo lado | 264 | +0,017 | −0,011 | 2,6 | ni sigue ni se agota de forma usable |
| 3 Filtro de comprar o vender a hora fija | 240 | +0,010 | −0,017 | 3,0 | menos que el costo |
| 4 Dispersión, correlación, concentración, volumen | 360 | +0,005 | −0,023 | 2,7 | no separan día de tendencia de ida y vuelta |
| 5 RTY menos NQ (en %, dos costos) | 60 | +0,044 | +0,008 | 3,2 | sólo desde 2017, 47 a 104 días; dentro del azar, no se leyó en reserva |
| 6 Corto | 839 | −0,003 | −0,028 | 2,6 | 1,4 % de las reglas con t > 2: menos que por azar |

**Sobre ORB (sólo elección, 230 operaciones):** acuerdo de la amplitud con el lado de la entrada contra el resultado, correlación 0,03 a 0,06. Con el
recorrido del índice en la misma cuenta, t entre −0,1 y 0,8. No sirve de filtro.

## Control obligatorio: ¿agrega algo sobre el propio índice?
- **Regresión con los dos, 476 pruebas:** 10 % con |t| > 2, casi todas positivas en ES, YM y RTY hacia las 11:30. Contra 200 barajadas de días, el
  promedio de esas t tiene p 0,025 y el máximo p 0,11. Era la única señal de que la amplitud podía agregar algo.
- **Esa señal es la regla A, y en la reserva se achicó de +0,025 a +0,003 ATR.** En NQ, el índice más barato de operar, tampoco estaba en elección.
- **Todas las medidas juntas**, prediciendo cada bloque de meses con los demás: correlación media con el resto del día −0,03 con el índice solo,
  −0,03 con la amplitud sola y −0,01 con los dos. Neto negativo en los tres casos.

## Límites
- La amplitud es del mercado líquido entero, no de los integrantes de cada índice. Una medida exacta del Nasdaq 100 no se probó.
- El control por barajado de A y B conserva los días y cambia el lado; el de C cambia los días.
- La reserva de A descarta efectos grandes, no chicos: con 95 % de confianza el bruto queda entre −0,03 y +0,04 ATR. C tiene sólo 42 días.
- El costo fijo en puntos castiga los años viejos. Aun así, desde 2018 las tres pierden en la reserva (−0,032, −0,037 y −0,095).
- Los meses reservados ya fueron leídos para esta idea: no sirven para otra vuelta con amplitud.

## Cuántas cosas se miraron
Unas 5.200 en elección: 3.584 reglas (2.769 con 25 o más operaciones), 476 regresiones, 612 variantes de indagación, 330 de la señal compuesta,
154 celdas de la curva por hora y unas 70 sueltas. (`CONGELADAS.md` dice 638 de indagación: la cuenta era incompleta.) En reserva: 3 reglas, una vez.

## Qué sigue
- Cerrar la amplitud intradía como señal y como filtro de índices. No probar más umbrales ni horas.
- El corto intradía sigue sin una fuente propia. Si se insiste, que sea con un dato que no salga de precios de acciones.

## Reproducir (con `.venv/bin/python`, en esta carpeta)
`panel_amplitud.py <n1> eleccion|reserva <salida.npz>` arma el panel; después `medir_amplitud.py`, `sobrante.py`, `indagar.py` y `azar.py` con el panel
de elección, y `probar_amplitud.py <eleccion> <panel> <nombre>`. `comun_amp.py` lee los paneles de futuros de la carpeta temporal `p2/inta`, que se
rehacen con `intradia_nuevas_indices_20261224/base.py`.
