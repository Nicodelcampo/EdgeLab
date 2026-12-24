# Value area (ruptura, retesteo del extremo, rechazo) y disparadores de absorción

Estado: EXPLORACION_DESC. Sólo DESC A5; REP y HOLDOUT sin abrir. Nada confirmado. 1.525 pruebas. Retornos en ATR de 5 min.

**A. Value area con M1/M5** (NQ, ES, YM, RTY, GC, CL; 2018-01 a 2026-07; 192 variantes).
- A 60 min, promedio simple de las 156 entradas: bruto +0,03, neto −0,18. 2 de 156 entradas dan neto positivo y ninguna en 2018-21 y 2022-26 a la vez. Todas las salidas dan neto negativo.
- El paso que falla es el central: retestear el extremo real no se distingue de retestear un nivel inventado (−0,02 a +0,02; t < 1).
- Esperar retesteo y rechazo no mejora frente a entrar en la ruptura. La tendencia (EMA50) suma +0,07 a +0,08 en M1 con el value area previo, menos que el costo.

**B. Absorción con ticks** (NQ, ES, YM, RTY, GC; 6E sólo Iceberg; 130 días, 2025-07-21 a 2026-07-31; 13 indicadores).
- Ninguno sobrevive la corrección. Solos: 1 de 55 variantes con neto positivo; mediana del exceso 0,00 y neto −0,08, que es el costo.
- BigTrap2Absorption, neto a 60 min: 97,5/100 solo −0,07 y en el extremo RTH +0,19 (t 1,0); 90/200 solo −0,06 y +0,18 (t 1,3).
- Unión de disparadores en el extremo RTH, mirada después de ver la tabla: +0,15 sobre niveles falsos (t 1,5), toda en la segunda mitad, neto +0,01. No nominar.

**Límites.** 130 días es poca muestra: la parte B no permite descartar un efecto chico o mediano en el extremo. El dataset de ticks sigue como «candidata, sin aprobar».
Los puertos no tienen paridad con NinjaTrader, salvo BigTrap2Absorption; son adaptaciones de indicadores de terceros y quedan fuera del repo público.
Donde el indicador no marca entrada, la dirección es interpretación nuestra. Los scripts leen datos fuera del repo.
