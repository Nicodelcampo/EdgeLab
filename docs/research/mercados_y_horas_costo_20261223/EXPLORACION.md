# Otros mercados y otros horarios: el costo es la pared (exploración, 2026-12-23)

Estado: EXPLORACIÓN cerrada — sólo DESC, 2008 a 2026, costo del repo, 16 mercados.

**Por qué:** la forja ya había buscado mercado por mercado y horario por horario (43.486 bases) sin encontrar nada. En vez de repetir eso, tres preguntas con mecanismo.

| Pregunta | Bruto | ¿Paga? |
|---|---|---|
| ORB con 2 de 3 contextos, regla congelada, en 10 mercados que no son índices (2018+) | mejor que con contexto de otras fechas en 9 de 10; +0,007 ATR de exceso | sólo empata en oro (+0,001); el resto pierde |
| Lo mismo en 6 índices (2018+) | mejor en 6 de 6; +0,019 de exceso | NQ (+0,042), ES (+0,018, t 1,5) y RTY (+0,006, t 0,5) positivos |
| Seguir el signo de la misma media hora de los últimos 250 días | +0,0005 ATR, t 4,0, 14 de 16 mercados | no: costo medio 0,036 |
| Ir contra la media de 5 días del mismo tramo de 3 horas, sólo desvíos grandes | índices +0,012 a +0,023, t 1,8 a 3,8 en ES, NQ e YM en las dos épocas | no: neto entre −0,024 y +0,001 en esos tres |

**Costo típico sobre ATR (2018+):** NQ 0,006; RTY 0,011; YM 0,012; ES 0,017; CL 0,019; GC 0,023; NG 0,026; HG 0,026; 6E 0,028; 6J 0,036; SI 0,038; 6B 0,040; NKD 0,045; ZB 0,080; ZN 0,092.

**Lectura**
- El contexto dice algo del día también fuera de los índices: apoya que el mecanismo es real. No es una prueba independiente: las fechas y el VIX son comunes.
- Fuera de NQ, una ventaja intradía tiene que ser entre 2 y 15 veces mayor para pagar el costo. Las que aparecen son de 0,01 a 0,02 ATR.

**Variantes:** 32 pruebas de la regla congelada (16 mercados, 2 épocas), 15 de repetición por hora y 9 de reversión con sus controles. La reversión se siguió después de ver la tabla de repetición.

**Qué sigue:** no mandar la forja a otros mercados u horarios con reglas intradía. Intradía, NQ. En los demás, sólo operaciones de varios días, donde el mismo costo pesa menos.
