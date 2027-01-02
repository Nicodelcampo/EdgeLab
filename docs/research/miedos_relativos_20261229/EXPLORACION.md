# Un miedo contra otro: los once índices de volatilidad no agregan nada al VIX (2026-12-29)

Estado: EXPLORACION, sólo DESC. Plan escrito y subido antes de medir: [IDEAS.md](IDEAS.md). Números: `REGLAS.csv`, `FILTROS.csv`, `CURVA.csv`. Código: `miedos.py`, `reglas.py`, `filtros.py`, `curva.py`.
Frecuencia: las reglas nuevas operan de 0,5 a 6 días por mes; los filtros no agregan operaciones, las quitan.
Lectura en dos preguntas: ¿gana? No: siete de las ocho reglas nuevas pierden y la otra da t 1,4. ¿De dónde sale lo que hay? Del nivel del VIX, que ya estaba medido.

**Variantes miradas:** 8 reglas, 210 cruces de filtro (8 medidas por 26 reglas y 2 grupos; entran los de 25 operaciones o más por tercio) y 48 renglones mirados después (`CURVA.csv`).

## Reglas nuevas (en rangos medios)
| Regla | Días | Bruto | Costo | Neto | t neto | Control (bruto) |
|---|---|---|---|---|---|---|
| MIEDO_PROPIO: comprar el índice cuyo miedo subió de más, vender ES | 1.072 | +0,010 | 0,041 | −0,031 | −4,6 | −0,012 |
| PROTECCION_SIN_CAIDA: suben OVX o GVZ y el precio no se movió, vender | 165 | −0,085 | 0,030 | −0,116 | −3,2 | +0,031 |
| SOLO_PETROLEO: seguir al crudo si sólo sube su miedo | 129 | −0,011 | 0,020 | −0,031 | −0,7 | −0,037 |
| TODOS_SUBEN: vender índices si suben los cinco miedos | 203 | −0,022 | 0,034 | −0,056 | −1,4 | −0,015 |
| SOLO_BOLSA: comprar índices si el miedo no contagia | 81 | −0,006 | 0,037 | −0,042 | −0,7 | +0,017 |
| CEDE_LA_CURVA: comprar tres días al normalizarse la curva | 175 | +0,090 | 0,033 | +0,057 | +1,4 | −0,034 |
| SIN_SEGURO: vender la debilidad cuando nadie tiene protección | 105 | −0,024 | 0,041 | −0,066 | −1,7 | +0,004 |
| ORO_REFUGIO: comprar oro tras susto doble | 118 | −0,061 | 0,036 | −0,098 | −2,2 | +0,042 |

- CEDE_LA_CURVA es la única con neto positivo en las dos épocas (+0,071 y +0,031), pero t 1,4 y un día por mes. El mejor de ocho al azar llega a t 2,5 de bruto; tuvo 2,2.
- PROTECCION_SIN_CAIDA sale al revés: después de que sube el miedo sin que caiga el precio, crudo y oro suben (bruto 0,085, t 2,4). **Signo visto después de medir:** no se usa.

## Filtros sobre las reglas que ya existen
- **Pasa 1 de 210:** las seguidoras juntas ganan más cuando VIX3M/VIX1Y está alto (+0,034 contra +0,004; p 0,0003).
- **No es nuevo: es el nivel del VIX.** Las dos medidas tienen correlación 0,88. Puestas juntas, a la curva le queda t 0,5.
- **Y se apagó:** la diferencia era 0,045 antes de 2018 y 0,015 después (sola, desde 2018, t 0,7).
- **ORB_NQ:** con curva alta +0,088 y baja +0,018, pero desde 2018 el lado bajo igual gana (+0,041 contra +0,072). Filtrar quitaría operaciones que ganan. No se filtra.
- **T:** ninguna de las ocho medidas la mejora. La más cerca es RVX/VIX (p 0,022, no pasa).
- **VXN contra VIX, lo que se esperaba más útil para el Nasdaq, no separa nada:** seguidoras p 0,79, ORB_NQ t −0,3, T t 0,2.

## Control de errores
- Sólo cierres de una fecha anterior. Cambiando todos los índices desde el 5/6/2019, las operaciones hasta ese día quedan idénticas: 0 distintas de 5.950.
- **Error mío corregido:** el plan decía 300 corrimientos. Con eso el p mínimo posible es 0,0033 y la corrección sobre 210 cruces pide menos que eso en los primeros puestos: la prueba no podía aprobar casi nada. Pasó a 3.000 y `filtros.py` frena si vuelve a faltar.

## Qué queda
El dato sirve como contexto y queda guardado, pero la volatilidad diaria está agotada como fuente de reglas intradía: llega una vez por día, la ve todo el mundo y ya está en el precio a la apertura. Lo único que había servido es el VIX **por minuto** en el módulo N (`vix_minuto_20261228`).
