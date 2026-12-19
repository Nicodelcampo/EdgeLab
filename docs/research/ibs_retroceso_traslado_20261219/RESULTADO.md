# El retroceso IBS de sesión siguiente no se traslada a EMD, y NKD no tiene datos en el horario de la regla: la pata queda en ES, NQ, YM y RTY (resultado, 2026-12-19)

Estado: RESULTADO de [PREREGISTRO.md](PREREGISTRO.md) (`IBS_RETROCESO_TRASLADO_20261219`). Generado por `python -m edgelab cerrar` desde `LECTURA.json` y los JSON de la corrida; no editar a mano.
Herramientas: `tools/ibs_retroceso_traslado_20261219.py`.

**Veredicto: NO_PASA_DESC: EMD deja −0,0246 R neto en DESC (bruto 0,0356 contra costo 0,0602; t −0,18). NKD queda fuera por datos: 2 operaciones con señal en DESC.**

Lectura en dos preguntas: ¿gana? No. En EMD el bruto (0,0356 R) es una octava parte del de los cuatro índices (≈ 0,28 R) y no paga el costo; 0,73 operaciones por mes. ¿De dónde? La señal sí separa días (p de placebo 0,0249: la sesión de EMD sin señal rinde menos), pero el tamaño no alcanza para el costo del contrato completo. Lo que en ES, NQ, YM y RTY se cobra de día no se cobra igual en el MidCap.

## EMD en DESC (R por operación, 1 R = desvío de 120 sesiones)
| Ops | Bruto | Costo | Neto | Neto adverso | t mensual | p | p placebo |
|---|---|---|---|---|---|---|---|
| 85 | 0,0356 | 0,0602 | −0,0246 | −0,0438 | −0,18 | 0,5753 | 0,0249 |

## Qué se aprendió
- No hay más índices de CME en los datos donde sumar la pata: EMD no paga el costo y NKD no tiene velas en el horario de Nueva York de la regla.
- La pata IBS con retroceso queda en ES, NQ, YM y RTY (≈ 4,4 operaciones por mes, ≈ 2 días distintos).

## Límites
- EMD con costo del contrato completo (no hay micro con costo canónico).
- NKD sin medir: la regla necesita precios a las 09:30 y 15:55 NY.

## Sin medir
- NKD con otra fuente de datos.
- Micros MME y MNK (sin costo canónico).

Frecuencia: EMD 0,73 operaciones por mes; NKD sin datos.
Diagnóstico de grilla: regla congelada en dos mercados; criterio de suficiencia de datos agregado antes de ver resultados.
Episodios: No aplica: no nominada.
K68: excluye — sesión con empalme o par de sesiones no contiguas afuera.
