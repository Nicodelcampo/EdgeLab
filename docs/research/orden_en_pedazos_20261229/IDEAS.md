# La orden grande partida en pedazos: avance parejo contra salto (2026-12-29)

Estado: PLAN, escrito y subido antes de medir. Sólo DESC.

**De dónde sale:** hoy se vio en tres tandas que el salto de una noticia se agota en minutos. Lo contrario sería un avance parejo, sin saltos.
**Quién está obligado:** un fondo que tiene que mover mucho no puede hacerlo de una vez: parte la orden y la ejecuta durante horas, muchas veces con plazo al cierre o en varios días. Mientras no termina, sigue empujando para el mismo lado; cuando termina, el empuje desaparece y parte se devuelve.
**Cómo se reconoce sin ver órdenes:** velas de 5 minutos de la ventana. Movimiento grande para ese mercado y hora (arriba del 60 % de sus 250 sesiones previas) y además:
- **PAREJO:** avance sobre recorrido total arriba del 60 % de su historia, y la vela más grande aporta menos que lo normal (abajo del 50 %).
- **SALTO (control):** igual de grande, pero la vela más grande aporta arriba del 60 %.

Cada umbral es propio de cada mercado y ventana, y sólo usa sesiones anteriores. Apertura propia: índices 09:30, bonos y metales 08:20, petróleo y gas 09:00, divisas 03:00.

| # | Regla | Qué se hace | Mercados | Control |
|---|---|---|---|---|
| 1 | MANANA | Parejo desde la apertura hasta las 11:30: seguir hasta las 15:55 | 16 | Salto |
| 2 | CON_PLAZO | Parejo desde la apertura hasta las 14:00: seguir hasta las 15:55 | 16 | Salto |
| 3 | DE_NOCHE | Parejo de 18:05 a 09:25: seguir de 09:31 a 15:55 | 16 | Salto |
| 4 | EUROPA_TERMINA | Parejo de 03:00 a 11:30: ir en contra hasta las 15:55 | 16 | Salto |
| 5 | CANASTA | Tres o cuatro índices parejos para el mismo lado a las 11:30: seguir en los cuatro | 4 | Tres o cuatro con movimiento grande sin ser parejos |
| 6 | VARIOS_DIAS | Ayer parejo toda la sesión: seguir hoy desde la apertura hasta las 15:55 | 16 | Ayer salto |
| 7 | SE_DEVUELVE | Ayer parejo toda la sesión: en contra de 18:30 a 08:20 | 16 | Ayer salto |
| 8 | AGUANTA_EL_MEDIODIA | Mañana pareja y de 11:30 a 13:30 devolvió menos de un tercio: seguir hasta las 15:55 | 16 | Devolvió un tercio o más |
| 9 | EN_MARCHA | Primera vez entre 10:30 y 14:00 en que los últimos 90 minutos son parejos: seguir 3 horas | 16 | Primera vez con salto |
| 10 | HASTA_LA_LIQUIDACION | Parejo desde la apertura hasta una hora antes de la liquidación: seguir hasta ella | CL, NG, GC, SI, HG | Salto |
| 11 | LO_QUE_YA_ANDA | T y ORB_NQ cuando llegan a la entrada con avance parejo desde las 09:30 | NQ | Las demás entradas |

**Qué tiene que pasar:** bruto mayor que el costo; neto t 2,5 o más; antes y después de 2018 a favor; más que su control; bruto sobre el 95 % del mejor de once al azar; más de la mitad de los mercados a favor.
**La pregunta de fondo**, aunque ninguna pague: ¿lo parejo sigue más que el salto en todos los mercados a la vez?
