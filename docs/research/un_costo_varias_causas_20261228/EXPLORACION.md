# Un solo costo, varias causas (2026-12-28)

Estado: EXPLORACION, sólo DESC. Nada confirmado. Plan escrito antes en `IDEAS.md`.

Frecuencia: ninguna regla queda para operar; las medidas van de 1 a 43 operaciones por mes entre todos los mercados.
Lectura en dos preguntas: Pregunta 1, no: ningún grupo gana neto con el corte fijado de antemano. Pregunta 2, sumar causas mueve el bruto para el lado esperado, pero de a 0,002 a 0,005 ATR por causa contra un costo de 0,042.

**Cuánto se miró:** 3 grupos (uno en dos horarios), con 18 causas y un corte por grupo; 68.500 operaciones en 16 futuros. Control de futuro: 1.365 datos revisados, ninguno cambia.

| Grupo | Bruto por causa agregada | Con el corte fijado | Decisión |
|---|---|---|---|
| Devolver lo de ayer | +0,005 (t 1,7), igual antes y desde 2020 | bruto 0,008, neto −0,032 | No |
| Seguir el día a las 10:00 / 12:00 | +0,002 (t 0,6 / 0,8) | neto −0,033 / −0,039 | No |
| Devolver el golpe nocturno en metales | +0,037 (t 2,2) | bruto 0,076, neto +0,034 (t 1,4), una operación por mes; el azar lo iguala 48 de 100 veces | No |

- Con las siete causas juntas, devolver lo de ayer da 0,077 bruto y +0,042 neto (t 1,0; 297 operaciones). Se vio después y no alcanza.
- En metales la única causa que separa es que el dólar no explique el golpe (0,081 contra −0,013; t 2,5). La regla de base ya falló en REP (`METALES_03`).
- **Por qué no alcanza:** la mayoría de las causas aporta cero cuando se la mira sola en 16 mercados. Sumar a partes iguales diluye las dos o tres que importan. Lo que sigue es buscar cuáles se potencian: `../factores_que_se_potencian_20261228/`.
