# Metales: los descartes por costo no reviven a precio de hoy

Estado: EXPLORACION, sólo días DESC; REP y HOLDOUT sin leer. 2026-12-25.
Miradas: 6 reglas ya existentes, sin umbrales nuevos, con cortes por metal, controles y atrasos (24 filas en `TABLA.csv`, más el cotejo). Unidad: ATR de 20 sesiones en 1 y 4; riesgo de la operación (R) en 2, 3, 5 y 6.

## Respuesta
**Ninguna de las seis pasa la vara.** Con el precio actual el costo baja a la mitad o menos, y varias pasan de perder a quedar cerca de cero. Pero el bruto viejo es demasiado chico. La más cercana es la de cuatro condiciones, sólo en oro: +0,041 por operación, t 1,8; por día da −0,005.

## Tabla (sin 2025-26)
| Regla | Ops | Bruto | t | Neto real | Costo hoy | **Neto a precio de hoy** | t | Años + | Costo doble | 2025-26 real |
|---|---|---|---|---|---|---|---|---|---|---|
| 1. Cuatro condiciones, GC+SI+HG, por operación | 3.333 | +0,034 | 2,1 | −0,014 | 0,018 | **+0,016** | 1,0 | 10/17 | −0,001 | −0,057 |
| 1. Sólo GC, por operación | 1.340 | +0,054 | 2,4 | +0,016 | 0,013 | **+0,041** | 1,8 | 12/17 | +0,028 | |
| 1. Sólo SI, por operación | 1.268 | +0,038 | 1,6 | −0,020 | 0,019 | **+0,019** | 0,8 | 11/17 | 0,000 | |
| 1. Sólo HG, por operación | 725 | −0,010 | −0,4 | −0,061 | 0,024 | **−0,034** | −1,4 | 7/13 | −0,057 | |
| 1. Los tres, promedio por día | 3.333 | −0,008 | −0,6 | −0,056 | | **−0,026** | −2,0 | 5/17 | −0,043 | −0,108 |
| 2. Venta al fix PM de Londres, GC | 2.452 | +0,021 | 2,2 | −0,028 | 0,017 | **+0,004** | 0,4 | 11/17 | −0,013 | +0,044 |
| 3. Venta al fix AM de Londres, GC | 2.452 | +0,013 | 2,5 | −0,038 | 0,018 | **−0,005** | −0,9 | 7/17 | −0,022 | −0,057 |
| 4. Hacia la liquidación de 13:25, SI | 782 | +0,027 | 3,8 | −0,022 | 0,016 | **+0,011** | 1,5 | 9/17 | −0,006 | −0,041 |
| 4. La misma, GC | 763 | +0,010 | 1,6 | −0,026 | 0,013 | **−0,002** | −0,4 | 7/17 | −0,015 | −0,021 |
| 5. Banda de ATR desde la apertura (FM2), GC | 537 | +0,067 | 1,9 | −0,015 | 0,029 | **+0,038** | 1,1 | 11/17 | +0,009 | −0,116 |
| 6. Relevo de Londres, SI+HG | 364 | −0,009 | −0,2 | −0,126 | 0,046 | **−0,055** | −1,1 | 7/16 | −0,101 | +0,022 |

Neto real por época en `TABLA.csv`. CL, informativo, por operación: bruto +0,027, neto a precio de hoy +0,004 (t 0,2).

## La regla de cuatro condiciones, por dentro
- **No reproduje el bruto publicado.** Da +0,031 en las cuatro materias (4.672 operaciones), contra 0,043. En las mitades originales, +0,019 y +0,048: ya no es parejo. Probé el reloj corrido un minuto (0,032 a 0,036) y no lo explica. La causa probable es que el panel original promediaba sobre sesiones de otros bloques y acá sólo hay DESC. No se comprobó, porque exigía leer REP.
- El orden sí se repite: −0,011, −0,004, +0,007, +0,017 y +0,031 con 0, 1, 2, 3 y 4 condiciones.
- **El promedio por operación engaña.** Los seis disparos suelen saltar el mismo día y del mismo lado, y los días con muchas señales son los de tendencia. Por día, el bruto en metales es −0,008. Una sola entrada por día y metal deja −0,001 a precio de hoy (t −0,1).
- Cinco minutos tarde da lo mismo: −0,026 por día. En 2025-26 el bruto es negativo en los tres metales.

## Qué se aprende
- Lo que mataba a estas reglas era el costo **y** un bruto de 0,01 a 0,03. Con un costo actual de 0,013 a 0,018 el margen es de 0,01 o menos.
- Las reglas 2 a 5 tienen bruto y le ganan a su control (venta tres horas antes: +0,006 y −0,003; FM2N: +0,001). El efecto de horario es real, pero no deja plata.
- La reapertura sigue siendo distinta: bruto viejo +0,066 (t 5,0), tres veces el de estas.

## En contra
- El precio de hoy supone que el ATR relativo y el spread en ticks no cambian.
- Las reglas 2, 3, 5 y 6 usan operaciones guardadas; no se midió el atraso de cinco minutos porque ya fallan antes.
- En la 6 se dejó afuera el crudo: por eso su bruto difiere del publicado (+0,017).

## Qué sigue
Nada pasa a papel. No remedir más descartes intradía de metales por costo si el bruto viejo no supera 0,04 por día.

Reproducir: `PYTHONPATH=/home/user/EdgeLab medir.py` y `cotejo.py`.
