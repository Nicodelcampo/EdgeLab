# Los días buenos de T y ORB_NQ son de acciones, no de todos los mercados (2026-12-29)

Estado: EXPLORACION, sólo DESC. Plan previo: [IDEAS.md](IDEAS.md). Código: `medir.py`.
Frecuencia: T u ORB_NQ avisan unos 16 días por mes; las ocho reglas nuevas, 3 a 16.
Lectura en dos preguntas: ¿gana? Ninguna de las ocho; todas pierden neto (−0,036 a −0,052 rangos). ¿De dónde sale lo que ganan T y ORB_NQ? De días en que sólo se mueven las acciones.

**Variantes miradas:** 28 descripciones, 6 medidas al entrar y 8 reglas en 11 mercados. Mejor de ocho al azar: t 2,37.

## A. Qué tienen esos días (se sabe recién al final)
Día bueno = operación que deja 0,25 rangos netos o más: 24 % de las 3.548.

| Después de entrar | Días buenos | El resto | t |
|---|---:|---:|---:|
| Nasdaq: avance sobre recorrido | 0,213 | 0,120 | 20,8 |
| Nasdaq: movimiento, en rangos | 0,539 | 0,287 | 18,6 |
| S&P | 0,508 | 0,296 | 13,2 |
| Nikkei, en horario de Nueva York | 0,349 | 0,228 | 9,1 |
| Bono a 30 años | 0,299 | 0,262 | 3,1 |
| Oro | 0,246 | 0,249 | −0,2 |
| Petróleo | 0,309 | 0,300 | 0,7 |
| Euro | 0,236 | 0,236 | 0,0 |

- Bonos, euro, yen, oro y plata siguen un poco el lado que traían: 0,03 a 0,05 rangos. El costo medio es 0,047: **aun sabiendo de antemano que el día sería bueno, casi no se cobraría**.

## B. Qué se ve al entrar: nada que separe
Seis medidas, ninguna llega a t 2 ni en total ni por período. La mejor es DESPIERTOS (+0,040 contra +0,025; t 1,2). JUNTOS sólo existe desde 2018, porque antes no hay datos del Russell. El corte es la mediana de las 250 operaciones previas de cada regla, no de 250 sesiones como decía el plan.

## C. Las ocho reglas en otros mercados

| Regla | Ops | Bruto | Costo | Neto | Control (bruto) | Mercados a favor |
|---|---:|---:|---:|---:|---:|---:|
| MISMO_RATO | 21.482 | +0,002 | 0,046 | −0,044 | −0,005 | 0/11 |
| MISMO_RATO_PAREJO | 7.404 | +0,006 | 0,048 | −0,042 | −0,000 | 1/11 |
| RELACION | 12.491 | +0,010 | 0,049 | −0,038 | −0,000 | 0/11 |
| REZAGADO | 4.703 | +0,011 | 0,047 | −0,036 | +0,010 | 0/11 |
| TODOS_DESPIERTOS | 10.670 | +0,003 | 0,047 | −0,045 | −0,001 | 1/11 |
| DOS_AVISOS | 7.332 | +0,002 | 0,047 | −0,044 | −0,001 | 1/11 |
| DIA_RECONOCIDO | 4.244 | −0,005 | 0,047 | −0,052 | +0,002 | 0/11 |
| NOCHE_SIGUIENTE | 5.503 | +0,004 | 0,048 | −0,045 | +0,001 | 0/11 |

RELACION tiene algo real pero mínimo (bruto t 2,2): un quinto de su costo.

**No se corrió** la prueba de precios alterados: mirar el futuro sólo podría mejorar los números, y ninguna regla se acerca a pagar.

**Cierre:** el motivo escrito (fondos que mueven toda la cartera el mismo día) no se ve durante el horario de Nueva York. No usar el aviso de T u ORB_NQ para operar otro mercado.
