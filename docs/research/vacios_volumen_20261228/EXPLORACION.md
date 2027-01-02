# Vacíos de volumen en el perfil armado con velas M1 (2026-12-28)

Estado: EXPLORACION, línea cerrada (sólo DESC; plan y vara en `IDEAS.md`, escritos antes de cada tanda). REP, HOLDOUT y último holdout sin leer.

Frecuencia: de 5 a 1.900 señales por mes DESC sumando 15 mercados, según la regla; la única que empata el costo da 11.
Lectura en dos preguntas: Pregunta 1, no gana neto: 209 de 210 variantes pierden y la otra empata. Pregunta 2, lo que hay de bruto en esa variante sale de pocos días de 2020 y 2026 y no de los índices.

Sigue lo que dejó Codex en `codex/payout-desc-90` (tandas 8, 9 y 10): el precio que entra a una zona de poco volumen, con una zona densa adelante y camino al precio más negociado (POC), avanza más de lo normal.

**Cuánto se miró:** 210 variantes (6 reglas; 5 perfiles chicos y 2 grandes; 5 salidas), 8,8 millones de señales guardadas en 15 futuros, y después una mirada por dentro de la mejor.

## Primero: el código ve lo mismo que Codex
| Mañana direccional, vacío con pared, 10 minutos | Fechas | Avance en zonas |
|---|---:|---:|
| Sus seis mercados | 210 | +0,27 (t 3,2) |
| Los seis, desde 2020 | 82 | +0,14 (t 1,1) |
| **Los otros nueve, que él no miró** | 320 | **+0,05 (t 0,5)** |
| Segundo intento tras uno hondo, sus seis | 85 | +0,48 (t 2,7) |
| Segundo intento tras uno hondo, los otros nueve | 132 | +0,16 (t 1,2) |

La pista existe donde se encontró y casi desaparece donde no se había buscado.

## Tanda chica: la zona es más angosta que el costo
Una zona mide entre 0,02 y 0,04 del rango diario. Operar cuesta entre 0,02 y 0,04. Avanzar 0,3 de zona no puede pagar.

- **150 de 150 pierden.** La mejor (la de Codex, a 60 minutos) deja 0,010 bruto contra 0,032 de costo.
- **No se repite en otros perfiles.** La misma regla a 30 minutos da +0,007 con el perfil de la mañana, +0,001 con el de la noche, +0,001 con el de ayer y negativo con los que se rehacen cada una o dos horas. Si el vacío «atrajera», tendría que verse en todos.
- **El segundo intento** tampoco: entre −0,002 y +0,001 a 30 minutos.

## Tanda grande: perfiles de 5 y 20 días
Con zonas diez veces más anchas el costo deja de mandar, y ahí se ve si el efecto está.

| 20 días, vacío con pared hacia el POC, al cierre | Operaciones | Bruto | Costo | Neto |
|---|---:|---:|---:|---:|
| **Con volumen** | 1.580 | +0,043 (t 1,9) | 0,042 | +0,001 |
| Con tiempo en vez de volumen | 3.781 | −0,001 | 0,041 | −0,042 |
| Con el volumen de otro día | 3.943 | +0,004 | 0,042 | −0,038 |
| Zona de volumen normal | 43.889 | +0,001 | 0,041 | −0,040 |
| Con volumen, desde 2020 | 555 | +0,083 (t 1,8) | 0,038 | +0,045 (t 1,0) |

Es la mejor de las 60 y le gana a los tres controles, pero **no cumple la vara**:
- El mejor de 60 por azar llega a t 3,1; ésta da 1,9.
- Pierde en los años pares y en 9 de 15 mercados. Sin sus cinco mejores días, −0,021; desde 2020, −0,011.
- 2020 y 2026 ponen la ganancia. 2012, 2016 a 2019 y 2024 pierden.
- **En los índices da −0,031 bruto; en el Nasdaq, −0,197.** Lo positivo está en metales, yen y crudo, con 20 a 60 días cada uno.
- Tomando sólo la primera señal del día sube a +0,081 neto desde 2020 (t 1,7), con 4,7 operaciones por mes sumando los 15 mercados. Se miró después de ver los datos: es descripción, no una regla.

## Qué queda
- **Los vacíos no dan una regla para cuentas prop**, ni chicos ni grandes. No se siguen probando anchos, umbrales ni definiciones de vacío. Tampoco hace falta reconstruirlos con ticks: aun con el efecto exacto de Codex falta el triple para cubrir el costo.
- **Lo que enseña:** antes de medir una idea dentro de la sesión conviene comparar el tamaño de su «zona» con el costo. Si el recorrido esperado no es varias veces el costo, no hay forma de que pague.
- Coincide con `../perfil_hondo_20261226/EXPLORACION.md` (los perfiles de 5 y 20 días no mejoran los filtros) y con `../rangos_volumen_20261227/EXPLORACION.md` (lo que sigue sale de zonas muy operadas, no hacia el vacío).

## Controles
- **Nada mira el futuro:** se alteró todo lo posterior a 125 señales de cuatro mercados en la escala chica y 63 en la grande. Todas siguieron apareciendo con los mismos rasgos y todos los resultados cambiaron.
- **Un tropiezo del control, corregido:** en la escala grande marcó una y dos diferencias. Eran sesiones alteradas a propósito que entraban en el perfil de 20 días de otra señal. Con una por año no hay ninguna.
- Zonas y reparto del volumen iguales a los de Codex. Se separan 10 minutos las entradas a la misma zona (60 en la grande). Las que saltan una zona entera no cuentan, igual que en su trabajo.

```bash
python eventos.py <matrices> <carpeta> chica && python medir.py <carpeta> chica     # y lo mismo con «grande»
python control.py <matrices> chica NQ GC && python mirar.py <carpeta grande>
```
