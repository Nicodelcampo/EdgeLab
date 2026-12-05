# BUILDER-PILOTO: resultado (2026-12-02)

Estado: RESULTADO — NO_CONCLUYENTE (regla pre-registrada). Pre-registro: `PREREGISTRO.md`. Datos: `RESULTADO.json`, `DATABANK_*.json`.

## Datos
- **Montaje:** EURUSD H1, 2003-06 → 2011-12, 90 min por corrida, misma configuración.
- **Métrica:** Sharpe IS de las 1000 mejores que guarda el databank (tope de SQX).

| Corrida | Generadas | q50 | q90 | q99 | Máx |
|---|---|---|---|---|---|
| REAL (re-corrida tras el reinicio) | 11.792 | **1,01** | **1,31** | **1,52** | 1,71 |
| Placebo b1 | 55.147 | 0,96 | 1,14 | 1,40 | 1,71 |
| Placebo b2 | 28.244 | 0,59 | 0,80 | 0,95 | 1,19 |
| Placebo b3 | 19.642 | 0,80 | 1,06 | 1,32 | 1,48 |

## Lectura
- **Separación:** el real supera a los 3 placebos en q50, q90 y q99; en el máximo empata con b1. La regla exigía también el máximo →
  NO_CONCLUYENTE.
- **A favor del real:** generó MENOS candidatas (11,8 mil contra 19–55 mil). Buscar más sube los cuantiles del top-1000, así que la
  ventaja del real no viene de más búsqueda.
- **En contra (límites):**
  - 3 placebos con mucha dispersión entre sí (b2 muy por debajo de b1).
  - Métrica IS sin costos realistas (spread de la configuración de Nico, 0,3 pips).
  - Top-1000 truncado: sólo dice si el Builder separa en EURUSD H1 2003–2011, no que haya una regla operable.
  - Presupuesto por tiempo, no por número de candidatas: real y placebos no evaluaron la misma cantidad.
- **Alcance:** EURUSD H1, esta configuración, 2003–2011. No transporta a otros mercados.

## Siguiente paso (según el pre-registro)
- **Más placebos con presupuesto igual en candidatas:** 7 más (`NULO_EURUSD_M1_dukas_M1_b4..b10`) con StopCondition por número de
  estrategias en vez de tiempo, y costos realistas (spread 2).
- **Si el real sigue arriba del q90 de 10 placebos:** el Builder pasa a ser generador de ideas. Se extraen los bloques recurrentes del
  top real, se reescriben como reglas fijas y se miden en ≥ 2012 con la cadena normal.

## Corrección 2026-12-02 10:4x: las corridas se superpusieron (defecto que debilita el resultado)
- **Qué pasó:** la StopCondition por tiempo de SQX NO detuvo los proyectos, y `correr` tenía la detención desactivada (`if False`).
  Cada proyecto siguió corriendo después de sus 90 min. Tiempos acumulados: b1 39.546 s, b2 30.500 s, b3 21.452 s, REAL 11.937 s.
  La REAL corrió en paralelo con los 3 placebos.
- **Consecuencia:** el databank de cada corrida se leyó a los ~90 min de SU arranque, pero con la CPU repartida entre varios proyectos.
  Por eso el presupuesto efectivo no es comparable entre corridas, lo que explica la diferencia en candidatas generadas.
- **El resultado queda como NO_CONCLUYENTE, debilitado.** La réplica (10 placebos, presupuesto por número de candidatas, spread 2,
  una corrida por vez) es la que decide.
- **Corrección en código:** `tools/sqx_builder_piloto.py` detiene explícitamente cada proyecto antes de leer su databank. Los 4 proyectos
  se detuvieron a mano (stop_project, sin borrar datos).
