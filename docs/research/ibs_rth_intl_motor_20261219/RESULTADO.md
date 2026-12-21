# El IBS no se cobra en la sesión local siguiente de los índices internacionales: el motor no nomina y no se gasta REP (resultado, 2026-12-19)

Estado: RESULTADO de [PREREGISTRO.md](PREREGISTRO.md) (`IBS_RTH_INTL_MOTOR_20261219`). Generado por `python -m edgelab cerrar` desde `LECTURA.json` y los JSON de la corrida; no editar a mano.
Herramientas: `tools/ibs_rth_intl_motor_20261219.py`, `edgelab/discovery/politica_motor.py`.

**Veredicto: NO_NOMINA: la mejor celda (Australia, IBS < 0,20) da t 1,72 contra un corte calibrado de 2,07; la contraída queda sin pesos positivos. No se armó ni se leyó REP.**

Lectura en dos preguntas: ¿gana? No. En DESC (70 meses, 23,7 operaciones por mes con IBS < 0,20), 9 de las 12 celdas tienen neto mensual negativo: DAX −0,1639 R/mes, CAC −0,1874, FTSE −0,4139, Nikkei −0,0327, Hang Seng −0,2206. Sólo Australia es positiva (t 1,72) y no supera el corte de la búsqueda. ¿De dónde? De ningún lado que la búsqueda pueda distinguir del azar: el corte para la mejor de 12 celdas bajo 200 placebos de IBS barajado es t 2,07; el de la contraída, 2,63. Lo que en EE. UU. se cobra de día (ibs_dia_siguiente_rth_20261217) no viaja a la sesión local de Europa ni de Asia.

## t mensual y neto mensual (R) por celda en DESC
| Mercado | t IBS < 0,10 | t IBS < 0,20 | Neto/mes IBS < 0,20 |
|---|---|---|---|
| DAX | −1,07 | −0,75 | −0,1639 |
| CAC | −0,65 | −0,62 | −0,1874 |
| FTSE | 0,43 | −1,09 | −0,4139 |
| Nikkei | −0,68 | −0,14 | −0,0327 |
| ASX | 1,37 | 1,72 | 0,4391 |
| Hang Seng | −1,22 | −1,02 | −0,2206 |

## Qué se aprendió
- Primera aplicación real de la política doble del motor (edgelab.discovery.politica_motor): decidió en DESC sin gastar la apertura de REP de la familia.
- El IBS de cierre en la sesión local siguiente no funciona en 5 de 6 índices internacionales, incluido el DAX (cuyo IBS de cierre a cierre era PISTA_VIVA): la ventaja de IBS fuera de EE. UU., si existe, no es de la sesión siguiente.
- Australia es la excepción (t 1,72 con IBS < 0,20) pero, dentro de una búsqueda de 12 celdas, no se distingue del azar.

## Límites
- DESC de Dukascopy empieza en 2016: 70 meses.
- El costo es el spread medido al cierre; el de la apertura (más ancho) no se mide: el neto real sería peor, lo que refuerza el resultado.
- CFD con precio medio bid-ask; sin swap porque la operación es plana de noche.

## Sin medir
- IBS de cierre a cierre (con noche) del DAX en REP: sigue como PISTA_VIVA separada (F-IBS-DAX-DESC).
- Australia con un mecanismo propio declarado antes.

Frecuencia: 23,7 operaciones por mes en los 6 índices con IBS < 0,20, una sesión cada una, plana de noche.
Diagnóstico de grilla: menú de 12 celdas (6 mercados × 2 umbrales) resuelto por la política doble con cortes de 200 placebos de IBS barajado.
Episodios: No aplica: no hay estrategia nominada.
K68: excluye — pares de sesiones no contiguas (otro bloque A5 o hueco > 4 días).
