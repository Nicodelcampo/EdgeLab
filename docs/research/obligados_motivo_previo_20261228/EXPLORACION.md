# Seis ideas con el motivo escrito antes: ninguna paga (2026-12-28)

Estado: EXPLORACION, sólo DESC. Nada confirmado; REP y HOLDOUT sin leer. Plan subido antes de medir: `IDEAS.md`.

Frecuencia: de 0,7 a 9,6 días por mes según la idea; ninguna queda para operar.
Lectura en dos preguntas: Pregunta 1, no: las seis pierden netas. Pregunta 2, sólo una va para el lado que decía su motivo y mejor que su control (especuladores apretados), pero deja 0,024 ATR contra 0,040 de costo.

**Cuánto se miró:** seis reglas, una versión de cada una, con su control; 7.468 operaciones en 16 futuros. No se probaron variantes, como decía el plan. Control de futuro: 93 señales revisadas y 2.308 cruces, ninguna distinta.

| Idea | Días por mes | Bruto (ATR) | t | Control | Costo | Neto | Mercados a favor |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1 Fondos de tendencia que pierden juntos | 1,0 | −0,026 | −1,0 | −0,030 | 0,039 | −0,066 | 1 de 16 |
| 2 Especuladores apretados, a las 10:00 | 9,6 | +0,024 | 2,1 | 0,000 | 0,040 | −0,017 | 7 de 15 |
| 3 Pedido de garantía al día siguiente | 4,9 | −0,035 | −2,0 | −0,039 | 0,038 | −0,073 | 3 de 15 |
| 4 Acciones y bonos que caen juntos | 0,7 | +0,007 | 0,2 | −0,012 | 0,051 | −0,045 | 2 de 6 |
| 5 Stops de la semana anterior | 8,8 | −0,011 | −1,1 | −0,013 | 0,043 | −0,054 | 3 de 16 |
| 6 Extremo de 100 sesiones | 0,8 | −0,074 | −1,4 | −0,082 | 0,040 | −0,115 | 6 de 16 |

Para ganarle al 95 % del mejor de seis al azar hacía falta t 2,8; el mejor fue 2,1 (p 0,24).

## Qué se aprendió
- **Los stops de la semana no se notan:** el nivel real rinde igual que uno corrido 0,25 ATR. Romper un nivel conocido, solo, no empuja el precio.
- **Al día siguiente de una pérdida grande no hay venta obligada que se vea a las 9:31.** Va un poco al revés (0,026 a 0,035), menos que el costo: tampoco sirve dada vuelta. Si alguien liquida, ya lo hizo.
- **Los especuladores apretados sí empujan el mismo día**, sólo cuando van perdiendo (0,024 contra 0,000 con carga al otro lado). En metales y energía quedó neto +0,017 y +0,021, pero elegirlos ahora sería elegir por resultado.
- **Que haya alguien obligado no alcanza.** Su empuje, repartido hasta el cierre, es de unas centésimas de ATR y el costo es 0,04. Las reglas que pagaron afuera dejan bastante más por operación.

## Diferencias con el plan
La carga de especuladores usa la tabla pública «legacy» de la CFTC (no comerciales), porque la desagregada no está en esta máquina. Antecedentes cercanos que ya habían fallado: `stops_viejos` y `squeeze_cot` en `momentum_con_motivo_20261226` (rupturas de 5 y 20 sesiones).

**Qué sigue:** no repetir ninguna. Antes de medir otro flujo obligado, estimar su tamaño contra el costo; con menos de 0,08 ATR esperados no vale la corrida.
