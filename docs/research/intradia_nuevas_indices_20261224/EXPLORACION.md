# Intradía nuevas en índices de EE. UU. (sin ORB)

Estado: EXPLORACION (sólo DESC, 2006–2026-07; REP y HOLDOUT sin leer; nada confirmado).
Datos: futuros M1 de NT8, 144 meses DESC (RTY 63), costo de `edgelab/costos.py`, sin días de empalme. Unidad: ATR de 20 sesiones previas (18:00–17:00).
Entrada en la apertura de la vela siguiente a la señal. Reproducir: `INTA=<carpeta temporal> .venv/bin/python tandaN.py`.

## Lo que queda: devolver al día siguiente el movimiento de 15:30–15:50
- **Regla:** si NQ se movió más de 0,15 ATR entre las 15:30 y las 15:50 de ayer, hoy se opera al revés de 09:31 a 15:55.
- **Razón supuesta:** ETF apalancados, coberturas de opciones y minoristas deben operar antes del cierre y pagan liquidez; el precio la devuelve después. No se midió el flujo: es hipótesis.

| Variante | Ops/mes | Bruto | Neto | pb | t | Sharpe | Sin 3 mejores meses | 2006–17 | 2018+ | 2022+ | Pares / impares | Años + |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| NQ solo | 3,0 | 0,146 | 0,118 | 21,6 | 3,6 | 1,05 | 0,92 | 0,093 | 0,161 | 0,091 | 0,119 / 0,117 | 14/21 |
| NQ, ES, YM y RTY, cada uno con su señal | 11,2 (4,8 días) | 0,102 | 0,074 | 14,0 | 1,4* | 0,81 | 0,64 | 0,048 | 0,109 | 0,049 | 0,077 / 0,070 | 16/21 |
| NQ cuando 2 de 4 índices pasan 0,15 | 3,5 | 0,127 | 0,100 | 19,4 | 3,4 | 1,03 | 0,89 | 0,071 | 0,146 | 0,034 | 0,117 / 0,077 | 15/21 |

\* t del promedio por día. Con la suma por día (pesan más los días en que coinciden varios), el t bruto es 3,75.

A favor
- Azar de toda la búsqueda (cambio de signo por día, 184 variantes × 2 canastas de las tandas 1, 2, 4 y la meseta): p 0,0005 en NQ y 0,025 en la canasta.
- Meseta: de 72 combinaciones de inicio, fin y umbral, NQ gana neto en 71 y la canasta en 69 (57 desde 2022). 15:30–15:50 es la mejor zona, elegida después de ver 15:30–16:00.
- Control de momento: la misma regla con 11:00–11:30, 09:30–10:00 o 14:30–15:00 no paga; con el movimiento de hace 2, 3 y 4 días, tampoco. 13:00–13:30 da algo (t 1,5).
- No es IBS: en regresión con IBS, día, noche y VIX, el tramo conserva t −3,0 (−2,2 y −2,3 por época) e IBS t −0,5. Sin los días de IBS < 0,10: +0,092, t 2,5. Correlación mensual con IBS 0,29.
- EMD, fuera de la canasta: +0,060 neto, t 1,8.

En contra
- **Vive del miedo.** VIX 10 % sobre su media de 10 días: canasta +0,179; sin miedo +0,014. Con la señal promedio, NQ sin miedo pierde. En días de miedo sin caída previa, comprar pierde (−0,076): el tramo agrega algo al miedo.
- **Las compras cargan casi todo:** NQ +0,182 (19/21 años) contra +0,048 en ventas.
- **No pasa a otras plazas:** Francia, Reino Unido, Australia y Japón, bruto entre −0,022 y +0,034. En el S&P de otra fuente se repite (+0,147, t 2,6), pero son las mismas fechas.
- NQ no gana en 2019, 2021, 2022 ni 2024. Sin las 10 mejores operaciones baja a +0,069.
- NQ solo queda en 3,0 operaciones por mes, debajo del mínimo de 4. Bajar el umbral a 0,10 da 5,7 y neto +0,058, pero sólo +0,008 desde 2022.
- El stop resta. Con 0,75 ATR: NQ +0,100 R, Sharpe 0,71; la canasta, +0,060 R y 0,52. Con 0,5 ATR: 0,57 y 0,27.

## Verificación aparte: el efecto existe, pero esperar la mitad
Se movió el inicio de 15:25 a 15:35 y el fin de 15:45 a 15:55, minuto a minuto (`verificacion.py`, 121 ventanas por índice).
- Todas ganan en NQ, ES y casi todas en YM y RTY. No es un accidente de una ventana.
- La ventana elegida está casi en el pico: NQ +0,121, contra una media de vecinas de **+0,065**. ES 0,040, YM 0,046, RTY 0,065. Correr todo un minuto (15:31 a 15:51) baja NQ a +0,077.
- Promediando todas las ventanas en una sola señal, con igual cantidad de operaciones: NQ +0,101 (t 2,9), ES +0,054, YM +0,064, RTY +0,079.
- **Expectativa para planear:** cerca de +0,065 ATR en NQ y +0,05 en la canasta. Para congelar conviene la señal promediada, no 15:30–15:50 justo.

## Las otras que asoman
- **Tercer viernes, corto en NQ de 09:31 a 11:00.** Las opciones AM del S&P liquidan con la apertura y la literatura describe una suba previa que se devuelve. Neto +0,064, t 2,3, 17/21 años, 1 por mes; p corregido 0,26. Los demás viernes con la noche arriba no lo muestran. Sirve de complemento, no solo.
- **Viernes con VIX > 20, compra 14:00–15:58.** Neto +0,038, t 1,4; p corregido 0,89 o más. Signo contrario al que se esperaba. Los lunes dan casi lo mismo: nada.

## Mecanismos mirados
| Quién está obligado | Qué se midió | Lectura |
|---|---|---|
| ETF apalancados y vendedores de gamma, al cierre | seguir el día desde 14:00, 15:00 y 15:30 | bruto 0,01–0,04; NQ +0,025 desde 2018 entrando 14:00 o 15:00, cero en la historia |
| Órdenes al cierre, dato de 15:50 | seguir 15:50–15:52 | el empuje existe (z 3,7; a las 15:20 no), pero deja 0,007–0,011 contra 0,025 de costo |
| Subasta de cierre | devolver 15:50–16:00 hasta 16:35 | no se devuelve en ese rato |
| Resultados de grandes tras el cierre | seguir 16:00–16:06 hasta 16:38 | NQ z 3,8, no paga |
| Liquidación AM del 3er viernes | corto tras la apertura | pista de baja frecuencia |
| Vencimiento del VIX | corto tras la apertura | pierde |
| Semana de vencimiento y la siguiente | largo / corto | cero / pierde |
| Llamadas de margen tras caída mayor a 1 ATR | corto temprano, largo desde 10:30 | la venta temprana no aparece; el largo da +0,048, t 1,3 (familia PÁNICO) |
| Fondos de control de volatilidad | corto 15:00, 1 y 2 días después | cero |
| Reducir riesgo antes del fin de semana | corto viernes con VIX alto | al revés |
| Rebalanceo de fin de día | devolver ayer 15:30–16:00 | **la pista** |
| Flujo de la primera media hora (Quantpedia 2026, acá aproximado con volumen por vela) | dos días en baja, largo | pierde |
| Cobertura que se da vuelta 14:00–15:00 | seguir el giro o el día | no paga |

No se midieron por estar cerrados en FACTORES o en `cien_ideas_20261222`: primera media hora a última, cierre de Europa, mediodía, datos de 08:30 y 10:00, tarde de la Fed, subastas del Tesoro, NQ contra RTY, barridas de la noche, pinning, recompras y fin de mes.
La venta de los últimos 30 minutos con VIX > 20 comprada a las 18:30 ya estaba anotada (`opus_nuevo_apertura_cierre_20261222`). Lo nuevo es la versión de día, de dos lados, y que el tramo que importa termina a las 15:50.

## Variantes
234 en total: 35 (tanda 1), 57 (tanda 2), 72 de meseta, 32 cortes y 10 filas de stop (tanda 3), 20 (tanda 4), 3 rezagos y 5 mercados externos. Aparte, comparaciones de solape. El p corregido cubre 184; los cortes y stops posteriores no entran.

## Fuentes
- Baltussen, Da, Lammers y Martens (2021), momentum intradía y cobertura: https://www3.nd.edu/~zda/intramom.pdf
- Baltussen, Da y Soebhag (2025), reversión de fin de día en acciones: https://www3.nd.edu/~zda/EOD.pdf
- Boyarchenko, Larsen y Whelan, deriva nocturna: https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr917.pdf
- Bogousslavsky y Muravyev, quién opera al cierre: https://aeaweb.org/conference/2021/preliminary/paper/H9T4hef7
- Suba del tercer viernes: https://www.aeaweb.org/conference/2025/program/paper/N7rsBN2N
- Flujo de la mañana en SPY: https://quantpedia.com/?p=46943

Se leyeron resúmenes de búsqueda y la nota de Quantpedia, no los trabajos completos.

## Qué sigue
1. Congelar una sola regla, sin otra vuelta de umbrales, y seguirla en papel.
2. Medir cuánto agrega a PÁNICO e IBS en la misma cuenta: la parte con miedo se superpone en motivo.
3. REP: t esperado 1,9 y potencia 75 % si el efecto es el medido; 38 % con la mitad. No conviene gastarla sola.
