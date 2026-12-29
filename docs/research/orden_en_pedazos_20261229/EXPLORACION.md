# La orden en pedazos: no es una regla nueva, pero T y ORB_NQ ganan más cuando llegan parejo (2026-12-29)

Estado: EXPLORACION, sólo DESC. Plan previo: [IDEAS.md](IDEAS.md). Código: `medir.py`, `filtro.py`, `indagar.py`, `uso.py`.
Frecuencia: las reglas nuevas, 4 a 20 días por mes; T y ORB_NQ que llegan parejo, 8 días por mes de los 18 que operan.
Lectura en dos preguntas: ¿gana? Las diez reglas nuevas, no. T y ORB_NQ ganan +0,058 rangos netos si llegan parejo y +0,013 si no. ¿De dónde sale? De la ruptura: lo parejo solo no paga en ningún mercado.

**Cuánto se miró:** 11 reglas escritas antes; después, 18 celdas de dosis, 37 revisiones de la regla 11 y 20 cuentas.

## Las diez reglas nuevas: ninguna paga
Bruto de −0,012 a +0,019 rangos contra 0,032 a 0,043 de costo; las diez pierden neto. Mejor de diez al azar: t 2,55; la mejor de acá, 2,0 (DE_NOCHE, +0,015 bruto). Más parejo no sigue más: de mañana, del quinto más bajo al 5 % más alto, el bruto va de +0,002 a +0,005 (`DOSIS.csv`). De noche el 5 % más parejo da +0,039 (t 2,4) contra 0,041 de costo.

## La regla 11: sí separa
T y ORB_NQ cuando el avance desde las 09:30 es a favor, grande y parejo para su propia historia.

| Neto por operación, en rangos | Llega parejo | El resto | Diferencia | t |
|---|---:|---:|---:|---:|
| Todo DESC | +0,058 (1.332) | +0,013 (2.216) | +0,047 | 3,4 |
| Desde 2018 | +0,084 | +0,022 | +0,063 | 3,2 |
| Antes de 2018 | +0,031 | +0,003 | +0,031 | 1,6 |

- **No es sólo venir a favor:** entre las que ya vienen a favor y con movimiento grande, las parejas dan +0,058 y las otras −0,010 (t 2,7).
- **Aguanta** igualando cuánto venía a favor (t 2,3), la media hora (3,0), las causas del día (3,3) y si va acompañada (2,1). Las dos cosas suman por separado.
- **Meseta:** 13 de 13 vecinos a favor, t 1,8 a 3,4. La condición de la vela más grande sobra: alcanza con avance sobre recorrido.
- **En una regla que no participó:** RUPTURA_PREVIA +0,118 contra +0,017 (t 3,2). En las otras once es desparejo: a favor en F y V desde 2018, en contra en E y P antes.
- **Por año:** lo parejo es positivo los nueve años desde 2018.

## Por qué no conviene usarla todavía
«Acompañada» se veía igual de bien y afuera quedó un tercio. Un micro cada una, mismo desvío diario, Sharpe desde 2018:

| Reparto (parejo : resto) | Si queda entera | La mitad | Un tercio | Nada |
|---|---:|---:|---:|---:|
| 1 : 1 | 2,25 | 2,28 | 2,28 | 2,30 |
| 1,25 : 0,75 | 2,37 | 2,27 | 2,24 | 2,17 |
| 1,5 : 0,5 | 2,36 | 2,14 | 2,07 | 1,92 |
| 1 : 0 | 2,09 | 1,71 | 1,59 | 1,33 |

- Entera suma 0,12; a la mitad no suma nada; con menos, resta. Operar sólo las parejas pierde siempre.
- **No se nomina:** una lectura de REP y HOLDOUT tendría 90 % de chances de verla si queda entera, 43 % a la mitad y 25 % a un tercio. No vale gastarla.

## Para qué sirve
- **Para diseñar:** una ruptura nueva en el Nasdaq debería pedir llegada pareja desde el principio, en vez de agregarla después.
- **Para elegir** entre dos señales cuando falta cupo o margen.

## Control de errores
En la regla 11 usé primero la columna de la matriz como si fuera el minuto; el código se cortó y no dio ningún número. Quedó un control que exige que el minuto de entrada esté entre las 09:30 y las 16:00.
