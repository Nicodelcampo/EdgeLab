# M1 V5: control real del buscador con IBS · resultado

Estado: CERRADO (2026-12-18). Plan previo: [M1_V5_CONTROL_IBS_PLAN.md](M1_V5_CONTROL_IBS_PLAN.md), commit af16e5438. Sólo DESC ya leído; sin REP, HOLDOUT ni TERMINAL; no agrega pruebas.
Frecuencia: diaria; entre 87 y 115 operaciones IBS por índice en 1.472 sesiones DESC (2016-01-04 a 2025-11-27), unas 10 por año y por índice.
Lectura en dos preguntas: Pregunta 1 (¿el buscador nuevo encuentra una ventaja real conocida?): sí; `completo_ambos` confirma IBS en NQ (z 2,86, 102 operaciones, +0,25 R netos por operación). Pregunta 2 (¿y el actual?): `base` elige la misma columna en la primera mitad, pero no la confirma en la segunda: allí NQ suma sólo +0,87 R en 56 operaciones. **El control pasa.**

| Índice | Operaciones | R neto por operación | z (todo DESC) | Suma 1.ª mitad | Suma 2.ª mitad |
|---|---|---|---|---|---|
| ES | 106 | +0,147 | 1,82 | +11,8 | +3,7 |
| NQ | 102 | +0,252 | 2,86 | +24,8 | +0,9 |
| YM | 93 | +0,125 | 1,45 | +2,9 | +8,8 |
| RTY | 87 | +0,089 | 0,96 | +1,7 | +6,0 |
| EMD | 115 | +0,116 | 1,46 | +9,1 | +4,2 |

Las mitades se cortan en la sesión 2021-01-05. Las 5 columnas son positivas en las dos mitades.

Fuente: `runs/kreg4local/control_ibs.json`, ignorado por git; regenerar con `python -m edgelab.discovery.control_ibs E:/EdgeLab-fabrica/data/m1nt8 <salida> 20261221`.

## Lectura

- Pasa lo mismo que en los mundos sintéticos: partir el período en dos le saca potencia a cada mitad y el buscador actual pierde una ventaja real.
- Advertencia para la auditoría: la consistencia entre mitades es una condición débil. NQ pasó con +0,9 R en la segunda mitad, muy cerca de cero. La réplica de verdad tiene que seguir en REP.
- El control mide sensibilidad, no falsos positivos. Los falsos salen de los 600 mundos nulos de las comparaciones sintéticas (2 %).

## Cambio de código asociado

`forma_m1.leer` validaba el precio sólo en cuartos de punto. Ahora usa el tick de cada instrumento (`PASOS`: RTY y EMD en décimas) y tiene huellas SHA para YM, RTY y EMD.
