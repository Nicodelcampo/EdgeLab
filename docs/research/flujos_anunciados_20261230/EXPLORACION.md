# Flujos que se conocen antes: ninguno paga (2026-12-30)

Estado: CERRADA. Sólo DESC. Motivos subidos antes de medir (`IDEAS.md`, commit b673480bc); la prueba en otros años, antes de correrla (commit c23680116).
Variantes miradas: 5 ideas, una versión de cada una (la 5 no se midió por EN VANO), 15 réplicas informativas y 1 prueba en años que no eligieron la regla.
Frecuencia: de 2,9 a 5,4 operaciones por mes desde 2020 en las medidas.
Lectura en dos preguntas: Pregunta 1 (¿gana neto?): no con firmeza; la mejor da t 1,0. Pregunta 2 (¿de dónde sale?): la causa no separa en ninguna (p de 0,19 a 0,71).

| Idea en el Russell | Operaciones | Bruto (rangos) | Costo | Neto | t neto | p de la causa |
|---|---|---|---|---|---|---|
| 1 Vender el día de una salida a bolsa | 211 | +0,049 | 0,016 | +0,033 | 1,0 | 0,29 |
| 2 Vender con la semana cargada | 296 | +0,016 | 0,016 | −0,001 | 0,0 | 0,71 |
| 3 Comprar en días de cobro | 195 | +0,007 | 0,018 | −0,011 | −0,3 | 0,19 |
| 4 Flujos sumados, 2 o más del mismo lado | 155 | +0,003 | 0,016 | −0,013 | −0,4 | 0,63 |
| 5 Igual, con el precio a favor | — | — | — | — | — | 0,7 días por mes: EN VANO |

- **La única que parecía algo no aguantó otros años.** La idea 1 tenía bruto de tres veces el costo desde 2019 y signo positivo en los cuatro índices. La misma regla en 2008-2018, con 670 días, da bruto −0,007 (t −0,4) contra −0,009 de los días sin salidas; neto −0,060. En esos años el costo pesa más porque el rango en puntos era menor, pero el bruto ya es negativo.
- **Diferencia entre las dos muestras:** la lista vieja no trae precio de colocación, así que incluye empresas chicas. No se probó con filtro de tamaño: sería buscarle la vuelta.
- **Sumar flujos no suma.** Juntar cobro, intereses, recompras, caja y salidas a bolsa da cero.
- **Réplicas:** entre las 12 que tenían días suficientes, el mejor t neto es 0,7. La idea 5 en otros índices muestra números altos con 39 a 49 operaciones y negativos antes de 2020: no dice nada.

**Controles.** Alterar los precios desde la hora de mirar no cambió ningún lado. Las dos listas de salidas dan la misma fecha en 672 de 682 empresas comunes.

**Qué dejó.** `edgelab.sdk.tanda`: una tanda nueva sólo escribe el lado de cada idea; contar, descartar lo EN VANO, probar el futuro, medir y armar las tablas ya está hecho y probado. `edgelab.sdk.flujos_publicos` suma intereses del Tesoro, recompras y dos listas de salidas a bolsa.

**Qué sigue.** Con esto, los flujos públicos de calendario en índices quedan agotados: Fed, caja, intereses, recompras, subastas, salidas a bolsa y cobro. No seguir por calendario.
