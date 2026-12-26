# ¿El corte en bloques hizo calcular mal alguna regla, o esconder alguna? (exploración, 2026-12-26)

Estado: EXPLORACION. Sólo resultados de DESC. Los precios de otros bloques entran sólo como pasado del indicador; ningún resultado de REP ni de HOLDOUT se muestra acá.

**Respuesta: sí se calcularon mal, pero casi siempre para arriba. No apareció ninguna regla nueva escondida.**

## Por qué pasa
Los bloques son meses salteados: 31 de las 69 rachas de DESC duran un solo mes. Si se carga sólo DESC, un rango medio de 20 sesiones no existe en los primeros 10 a 15 días de cada racha, y un percentil de 250 sesiones pega meses que no son vecinos.

## Qué se midió
Cada regla en los mismos días de DESC con dos historiales: sólo DESC y completo. Son 24 reglas vivas (23 perdían días), 32 señales del catálogo con su versión básica y 10 indicadores de memoria larga (medias de 50 y 200, momentum de 60 y 250, rupturas de 20 y 55 días, distancia al máximo del año, caída corta sobre y bajo la media de 200) en 2 horarios y 5 grupos: 100 celdas.

## Resultados
- **Faltaban operaciones:** esas 23 reglas tenían 10.977 y se perdían otras 4.585 que también son de DESC.
- **Esos días perdidos son una prueba casi limpia.** El neto medio de las 23 reglas baja de 0,132 a 0,075; 20 de 23 siguen positivas.
- **Aguantan o mejoran:** ORB_NQ 0,157 → 0,191 (t 2,6), ORO_MADRUGADA 0,078 → 0,133, SKEW25 0,062 → 0,085, NOCHE_ARRIBA 0,306 → 0,266.
- **Estaban infladas:** REVERSION_DE_DIA 0,197 → −0,024, IBS_SESION 0,070 → −0,032, C2VZ 0,039 → −0,020, PRIMA_QQQ 0,130 → 0,023, DEVUELVE_CON_MIEDO 0,143 → 0,054.
- **Señales descartadas:** ninguna se rescata con el historial completo. La única que cambia de signo, PREDATO, queda en +0,025 (t 0,3).
- **Memoria larga, de un día o menos:** 1 de 100 celdas paga con t mayor que 2: comprar índices tras una caída corta por debajo de la media de 200 (+0,137, t 2,6). Es la misma familia del rebote, y con sólo DESC daba el doble (+0,277).

## Lo que sí queda sin poder verse
Operaciones que duran mucho: de las que empiezan en DESC, terminan en DESC el 89 % de las de 5 días, el 56 % de las de 20, el 14 % de las de 60 y menos del 1 % de las de 120. Con este reparto no se puede juzgar una tendencia de meses en futuros. Se midió en ETF (`F-TENDENCIA-NO-EQUITY-MENSUAL`: débil). No afecta a las reglas intradía.

## Límites
- Los días perdidos no son del todo vírgenes: estudios viejos con otro cargador pudieron usarlos.
- No corrieron por falta de datos o porque su hora no admite la versión básica: COMBINADA, COT, IV_NASDAQ, JAPON_COMPUESTO y VOL_SURFACE; IBS10_HOY e IBS_CIERRE, aunque la segunda se cubre con IBS_US2.
- Las lecturas de hoy de REP y HOLDOUT (ORB, PÁNICO y la canasta) ya usaron el historial completo.

Hecho el 2026-12-26: el motor carga siempre el historial completo como pasado y muestra sólo el bloque pedido. Al hacerlo apareció otro defecto en las reglas que cruzan días: `docs/incidents/HISTORIAL_CORTADO_SOLO_DESC_2026-12-26.md`. Los números de acá son de antes de ese segundo arreglo.

Archivos: `medir.py`, `dias_perdidos.py`, `COMPARACION.csv`, `DIAS_PERDIDOS.json`.
