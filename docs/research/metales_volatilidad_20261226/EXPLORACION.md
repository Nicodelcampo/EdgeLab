# Oro, plata y cobre según su volatilidad propia

Estado: EXPLORACION, sólo DESC. Nada confirmado.
2026-12-26. Reglas miradas: 616 (140 del plan, 68 iguales con el lado dado vuelta, 408 de control), partidas por nivel de volatilidad.

## Respuesta
**No hay una regla nueva en metales.** Filtrar por volatilidad propia alta abarata el costo relativo, pero no crea ventaja: ninguna de las nueve familias gana neto, ni con volatilidad alta, ni media, ni baja.

## Las familias del plan, con volatilidad propia alta (percentil mayor a 0,70)
Unidad: rango medio de 20 sesiones. Costo de MGC, SIL y MHG por hora. Promedio de toda la familia en los tres metales donde aplica.

| Familia | Variantes | Ops por variante | Bruto | Placebo (bruto) | Neto | t | Antes / desde 2020 | Neto con volatilidad baja (≤ 0,35) |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| Ruptura del rango de Asia, en Londres | 12 | 406 | +0,002 | −0,001 | −0,027 | −2,0 | −0,057 / −0,001 | −0,028 |
| Ruptura del rango de Londres | 12 | 486 | −0,015 | −0,002 | −0,044 | −4,5 | −0,057 / −0,033 | −0,048 |
| Ruptura de la apertura COMEX (08:20) | 12 | 557 | −0,007 | −0,001 | −0,036 | −4,4 | −0,051 / −0,025 | −0,060 |
| Ruptura de la apertura de la bolsa (09:30) | 12 | 528 | −0,005 | −0,001 | −0,035 | −4,5 | −0,045 / −0,027 | −0,053 |
| Oro-plata: el rezagado alcanza, de noche | 24 | 70 | −0,041 | +0,006 | −0,067 | −2,8 | −0,081 / −0,055 | −0,057 |
| Oro-plata: el rezagado alcanza, en NY | 24 | 42 | −0,052 | +0,001 | −0,076 | −3,6 | −0,082 / −0,072 | −0,043 |
| Cobre alcanza al ES, de noche | 12 | 102 | −0,050 | −0,003 | −0,085 | −3,3 | −0,116 / −0,066 | −0,057 |
| Cobre alcanza al ES, en NY | 8 | 124 | −0,005 | −0,007 | −0,040 | −2,2 | −0,065 / −0,024 | −0,078 |
| Seguir a Asia (18:05-02:00) desde 02:00 o 03:00 | 24 | 258 | +0,023 | +0,005 | −0,006 | −0,3 | −0,040 / +0,018 | −0,022 |

- El placebo toma la hora y el lado de otra fecha, del mismo nivel de volatilidad y de la misma época.
- Seguir a Asia ya estaba medido. Lo nuevo es el corte: en **oro** da +0,021 con volatilidad alta (t 0,8; 7 de 8 variantes) y −0,020 con baja. En plata y cobre no gana. La diferencia es chica y no prueba nada.

## El que se queda atrás no alcanza: va al revés
Se miró después de ver la tabla, así que es una pista elegida por el resultado. Con volatilidad alta, operar el metal rezagado **contra** el otro (la plata sube, el oro no acompaña: vender oro). Familia ampliada: 51 variantes por fila.

| Caso | Bruto | Neto | t | Antes / desde 2020 | Pares / impares | Ganan | Sin 10 mejores días |
|---|---:|---:|---:|---|---|---:|---:|
| **Oro rezagado, contra la plata** | +0,044 | +0,019 | 0,9 | +0,028 / +0,012 | +0,035 / +0,002 | 73 % | −0,018 |
| Oro que acompaña, contra la plata (control) | −0,011 | −0,035 | −2,1 | −0,037 / −0,033 | −0,028 / −0,045 | 8 % | −0,056 |
| Plata rezagada, contra el oro | +0,031 | +0,005 | 0,2 | +0,008 / +0,003 | +0,008 / +0,002 | 53 % | −0,035 |
| Cobre rezagado, contra la plata (no participó) | −0,015 | −0,050 | −3,5 | −0,060 / −0,044 | −0,055 / −0,046 | 6 % | −0,070 |
| Cobre rezagado, contra el oro (no participó) | −0,032 | −0,067 | −4,6 | −0,094 / −0,050 | −0,058 / −0,076 | 4 % | −0,088 |
| Oro rezagado con volatilidad ≤ 0,70 | +0,012 | −0,028 | −2,2 | −0,042 / −0,004 | −0,032 / −0,026 | 18 % | −0,047 |

Subir el corte de volatilidad mejora el oro (0,60: +0,009; 0,70: +0,019; 0,80: +0,031), pero t nunca pasa de 1,2.

## En contra
- La primera versión del lado contrario daba en el oro +0,046 (t 1,9, NY) y la mejor variante +0,090 (t 2,4). Al ampliar horas y umbrales baja a +0,019: era en parte elección.
- Son pocas operaciones: unas 72 por variante en todo DESC.
- No se traslada al cobre, y sin los 10 mejores días pierde.
- La unidad de rango falta en cerca de un tercio de las sesiones; esas no se cuentan.
- La ruptura cuenta el primer cierre de un minuto fuera del rango. No se probó con reingreso ni con otro tipo de orden.

## Sigue
Cerrar rupturas y seguimiento entre metales, con o sin filtro de volatilidad. El oro rezagado contra la plata no justifica REP ni papel por sí solo.
Aviso útil para otras reglas: no operar el oro a favor de la plata cuando el oro se quedó atrás; en DESC perdió −0,09 a −0,10 neto con volatilidad alta (buena parte es costo y stop).

## Líneas de factor propuestas (sin cargar)
- `F-METALES-VOL-PROPIA-RUPTURA-NO`, NO_REPETIR: rupturas de Asia, Londres, COMEX y bolsa en GC, SI y HG por nivel de volatilidad propia: neto −0,027 a −0,044 con alta y −0,028 a −0,060 con baja.
- `F-METALES-REZAGADO-NO-ALCANZA`, NO_REPETIR: oro-plata y cobre-ES, el rezagado no alcanza (−0,040 a −0,085 neto). El lado contrario en oro da +0,019, t 0,9, y no pasa al cobre.

## Archivos
`medir.py` (familias y placebo) → `leer.py` (tabla), `remate.py` (lado contrario y controles). Las 68 dadas vuelta son `medir.py` con el signo cambiado en las familias de rezagado.
