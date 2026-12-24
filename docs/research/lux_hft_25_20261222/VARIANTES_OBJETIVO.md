Estado: EXPLORACION_DESC (declaración de variantes).

# Variantes declaradas ANTES de correr: el 25 % como objetivo de salida (2026-12-22)
Sólo DESC (a5_bloque == "DESC" por día), < 2026-10-01. Unidad: ATR diario de 20 sesiones previo. Costo: edgelab.costos base.

**Fuentes (17):** Lux FVG/OG/VI × 1/5/15/60 min (12; 7 mercados; vida 500 min) · racimos HFT Envolvente, Overlap, K4 (3; NQ y ES; vida 100 min) ·
O2 impulso del visor (D3_20, amplitud >= p60 causal sin piso) con zonas OG/VI en su primer 25 %: n>=1 y n>=3 (2; 7 mercados).
La zona vive sólo dentro de su sesión y sólo mientras no se tocó su borde cercano.
**Entradas (6):** E1 cierre de la vela creadora · E2 (0,25 y 0,5 ATR de alejamiento y vela de 5 min de vuelta) · E3 (igual + rompe extremo de 3 velas de 5 min) ·
E4 09:30, zonas sin tocar a <0,5 ATR, lado del primer cierre de 5 min (no aplica a O2). Entrada a mercado en la apertura M1 siguiente, entre 18:00 y 15:50 NY.
**Objetivos (5):** O1: 0 / 12,5 / 25 / 50 / 100 % de profundidad de la zona. O2: retroceso hasta A + {0,50; 0,375; 0,25 (=franja); 0,125; 0} × impulso.
**Stops (4):** distancia al objetivo ×1 · ×0,5 · detrás del extremo del alejamiento (+1 tick) · sin stop (sólo para «se llega»).
**Salida:** 15:55 NY. Objetivo: hay que atravesarlo 1 tick. Stop y objetivo en la misma M1: stop.
**Controles:** C1 otro día DESC, misma hora, ATR entre 0,8 y 1,25 veces, mismas distancias en ATR · C2 misma entrada, lado contrario, mismas distancias ·
C3 nivel falso sin zona (otro día, misma distancia en ATR, mismo alejamiento y giro, sin zona viva de esa fuente en el camino); en O2: impulsos con 0 zonas en la franja.
**Muestra:** hasta 1.500 zonas por (mercado, familia, marco, período) con semilla fija; E4 usa todas las zonas vivas. Períodos 2006-17 (segunda muestra), 2018-21, 2022-26. HFT: 2025-26 (ES 1 de cada 3 sesiones).
**Métricas:** llega al objetivo (%), llega en <=30 min, minutos, bruto, neto; diferencia contra cada control y neto(25 %) - neto(otro objetivo) en las mismas operaciones; t agrupada por día.
**Celdas:** 17 fuentes × 6 entradas × 5 objetivos × 4 stops = 2.040 (O2 sin E4: 2.000 efectivas), por 3 períodos.

# El 25 % inicial como salida de estrategias con entrada propia (declarado antes de correr, 2026-12-22). DESC, NQ, 2018-26.
Reglas (4): banda A2, RQ5, T, R. La operación base queda igual; se agrega una salida límite en la zona Lux contraria (OG/VI/FVG) más cercana adelante, conocida al entrar, de las últimas 72 h y sin tocar.
Marco 5/15/60 min (3) x profundidad 0/25/50/100 % (4) x distancia mínima 0,5 y 1 vez el riesgo (2) x salir entero o la mitad (2) = 48 por regla, 192 en total; 48 son del 25 %.
Medidas: diferencia contra la salida propia en las MISMAS operaciones; y contra un objetivo falso (la distancia que le tocó a otra operación, 300 sorteos). Se exige ganar en las dos.
Llenado: atravesar 1 tick; en el minuto de salida de la base manda la base. Riesgo en R: el diario de 20 sesiones no se conoce, se usa el desvío del bruto.

## Camino libre (declarado antes de correr; nació de mirar la tabla de NQ 2018-26, así que ahí es post hoc)
Hipótesis: la banda A2 gana cuando NO hay una zona Lux contraria sin tocar (72 h) a 0,5 R o más por delante. Marcos 5, 15 y 60 min; el principal es 5.
Prueba en datos que no la sugirieron: NQ 2006-17, y ES/YM/RTY 2018-26. RQ5 y T en NQ como transferencia.
Control clave: ¿es la zona, o sólo estar en un extremo nuevo de 72 h? Se cruza con «queda lugar hasta el extremo de 72 h (>= 0,5 R)». Placebo: etiqueta permutada dentro del año, 2000 veces.
