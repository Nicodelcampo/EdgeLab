# Los indicadores de Nico como filtro de todas las estrategias

Estado: EXPLORACION, sólo DESC. No se abre familia nueva.

**Pregunta (Nico):** ¿los indicadores, incluidos los que necesitan ticks, sirven para filtrar las estrategias de un minuto? ¿Qué corridas sugieren?

**Qué se midió.** 218.187 operaciones en 14 futuros: las 24 estrategias auditadas (11.689) y once entradas genéricas sin condición, que sólo dan
casos. En el instante de entrar se calcularon hasta 205 rasgos:
- Diez lógicas por cada juego de zonas: distancia libre adelante, apoyo detrás, cuántas hay de cada lado, balance, recién nacidas, sesgo, estar adentro.
- Juegos de un minuto: LUX-IMB (M1, M5, M15, M60), huecos de tres velas, máximos y mínimos iguales, máximos y mínimos de M15 y M60.
- Juegos de ticks: BigTrap2, AVCL, AVZP2, AVZRG, HFTNQ, HFT2 y las absorciones de BigTrap2.
- Además VWAP, perfil de volumen de ayer, volumen relativo, esfuerzo sin avance, impulso limpio, delta y contexto.

**Variantes miradas: unas 8.500** (8.094 en la tabla general, el resto en los pasos 3 a 8). Contra eso: el mejor t que da el azar al mirar tantos
rasgos (resultados corridos en el tiempo) y las mismas zonas miradas desde otro precio. Unidad: rango medio de 20 sesiones de cada mercado.

## Resultado general

| | Un minuto, 2006-26 | Ticks, 2025-26 |
|---|---:|---:|
| Combinaciones que superan al azar | 31 de 5.257 | 2 de 2.837 |
| Filtros con t mayor que 2 en la primera mitad | 360 (t medio 2,44) | 40 (t medio 2,18) |
| Los mismos en la segunda mitad | t medio 0,59: queda el 24 % | t medio 0,07: queda el 3 % |

- **Ningún filtro vuelve rentable una entrada genérica.** El costo es 0,034 y lo que agrega el mejor es 0,03. Juntar todos los rasgos tampoco alcanza.
- **Lo que más se sostiene:** perfil de volumen de ayer (t 1,68 en la segunda mitad), máximos y mínimos iguales M5 (1,27) y volumen relativo (1,04).
- **Lo que no:** LUX-IMB en M1, M5 y M60 (de −0,01 a 0,19). En M15 acompaña a las rupturas, pero las zonas falsas hacen lo mismo: marca un día movido, no un nivel.
- **Ticks: sin veredicto.** Hay 83 a 85 sesiones de DESC. Ninguno muestra algo grande; un efecto chico no se vería.
- **ORB_NQ y RUPTURA_PREVIA:** ningún filtro supera al azar.

## La pista: caída limpia

En las estrategias de noche mejora comprar cuando se cumplen dos cosas: **no hay ningún máximo de 15 minutos sin tocar a menos de medio rango por
encima, y el precio está por debajo del más operado de ayer**. Sin repetir noches, t 4,2 y 4,4 contra 2,4 del azar.

Sola, sin ninguna estrategia: **comprar NQ, ES, YM, RTY y EMD a las 18:00 y salir 15:55 de la misma sesión.**

| | Operaciones | Noches | Neto | t |
|---|---:|---:|---:|---:|
| Todas las noches | 8.067 | 2.154 | −0,007 | −0,5 |
| Caída limpia | 838 | 410 | **+0,189** | 4,1 |
| Ayer cayó fuerte, sin caída limpia | 1.162 | 545 | +0,025 | 0,8 |
| Zona falsa y bajo el más operado | 1.161 | 714 | +0,061 | 2,1 |
| Fuera de las noches de PÁNICO | 593 | 319 | +0,143 | 2,9 |
| PÁNICO con caída limpia | 216 | 89 | +0,343 | 3,3 |
| PÁNICO sin caída limpia | 225 | 100 | +0,067 | 0,8 |

A favor:
- Meseta: los 30 pares de umbrales son positivos y suben de forma ordenada.
- Da igual entrar 18:00, 18:05, 18:30 o 20:00 (+0,18 a +0,21). Entrar 18:30 evita el spread de la reapertura.
- Los cinco índices son positivos, aunque RTY y EMD poco (t menor que 1).

En contra:
- **2022-2026 da −0,020** (174 operaciones, 80 noches). Lo ganado es anterior.
- **Una prima muy cercana, comprar tras una caída fuerte, falló en REP** (de +0,173 a −0,057, `docs/research/caida_fuerte_rep_20261221/RESULTADO.md`).
- Salió de mirar miles de combinaciones. No aparece en oro ni petróleo, ni comprando a las 15:55.
- Con stop baja: +0,116 con 0,5 y +0,142 con 1,0. En una de cada diez noches va 1,2 rangos en contra.

Lectura en dos preguntas: ¿gana neto? Sí en DESC, no desde 2022. ¿De dónde sale? Del rebote después de una caída sin pausas; no de cualquier caída.
Frecuencia: 4 noches y 8 operaciones por mes. Lo esperable afuera, con el 24 %, es cerca de +0,04 por operación. No alcanza para gastar REP.

## Próximas corridas, en orden

| # | Corrida | Por qué | Qué la mata |
|---|---|---|---|
| 1 | Caída limpia en DAX, FTSE, Nikkei y Stoxx, con la regla tal cual | datos que no la eligieron, sin gastar REP | neto menor o igual a cero en el conjunto |
| 2 | PÁNICO sólo con caída limpia, en papel | concentra casi toda la ganancia con la mitad de las operaciones | no supera a PÁNICO entero en 30 noches |
| 3 | Perfil de volumen más hondo: más operado de 5 y 20 días, bordes del área | es el rasgo que mejor se sostuvo | no le gana al perfil de ayer en la segunda mitad |
| 4 | Reversiones (DEVUELVE, metales) sólo con más de 0,6 de rango gastado; aparte, con volumen de 30 minutos sobre lo habitual | rango: +0,121 (832 operaciones) contra +0,009; volumen: +0,081 contra +0,006 | no se repite en índices de afuera |
| 5 | Recalcular BigTrap2, AVCL y HFT con ticks anteriores a agosto de 2025 | 85 sesiones no alcanzan para decidir | con 400 sesiones siguen sin superar al azar |

No repetir: LUX-IMB M1, M5 y M60 como filtro; filtros para el ORB del Nasdaq; juntar todos los rasgos en un modelo.

## Un error propio, corregido

En la primera versión, para las entradas de las 18:00 el «precio anterior» era el último de esa misma sesión: futuro. Se corrigió y se repitió
todo; las conclusiones casi no cambiaron. `tests/test_filtros.py` falla con la versión vieja y pasa con la nueva.

## Cómo se usa

`python -m edgelab filtros DEVUELVE ORB_NQ` prueba todos los rasgos sobre cualquier estrategia auditada: contra el azar, contra zonas falsas y con lo
esperable afuera. Las zonas de ticks se leen de `data/zonas_ticks`, que no se sube al repo; sin ellas funciona igual con el resto.

Archivos: `celdas.csv.gz` (toda la tabla), `todo_junto.csv`, `noches.csv`, `umbrales.csv`, `caida_limpia.csv`, `ataque.csv` y los ocho pasos en `.py`.

## Segundo error corregido (2026-12-26)

El día del cambio de contrato se comparaba con el precio del contrato anterior. Corregido y repetido entero: el t que más cambió se movió 0,34 y ninguna conclusión varió. Detalle en
`docs/research/perfil_hondo_20261226/EXPLORACION.md`.
