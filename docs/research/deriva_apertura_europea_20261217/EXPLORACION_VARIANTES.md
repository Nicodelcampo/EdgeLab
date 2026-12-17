# Variantes de la última media hora y de la deriva nocturna: exploración posterior en DESC (2026-12-17)

Estado: EXPLORACION — sólo meses DESC ya vistos, sin pruebas nuevas contadas, sin REP ni HOLDOUT. Sirve para decidir si vale gastar
una réplica, no como evidencia. Datos: [EXPLORACION_VARIANTES_DESC.json](EXPLORACION_VARIANTES_DESC.json); scripts en `exploracion/`.

## Qué se buscó
Variantes con una lógica distinta a la probada, sugeridas por el repo o por el mecanismo:
1. **Costo según el precio de hoy.** El costo es fijo en puntos y los índices valen 4–10 veces más que en 2010: en pb, el micro de ES
   costaba ≈ 9 pb en 2008–2014 y ≈ 2,3 pb en 2022–2026 (NQ: 9,7 → 1,2). FF1 y EOD_MOM promediaron toda la historia.
2. **Deriva nocturna adelantada.** Si la apertura europea se arbitró, la descarga de inventario tras una venta podría haber pasado a Asia.

## Resultado
| Variante | 2008–14 | 2015–21 | 2022–26 | Costo micro hoy |
|---|---|---|---|---|
| Última media hora en días grandes, ES (bruto pb) | +7,8 | −1,8 | +2,5 (t 1,2) | 2,3 |
| Ídem NQ | +4,4 | −0,6 | +1,9 (t 0,7) | 1,2 |
| Apertura europea 01:30–03:30 tras venta, ES | +8,9 | +3,0 | +0,2 | 2,3 |
| Asia 19:00–01:30 tras venta, canasta (neto R) | −0,18 | −0,08 | −0,04 | — |
| Asia 19:00–01:30 tras venta, NQ (bruto pb) | +4,2 | +2,4 | +2,7 | 1,2 |

- El costo según el precio cambia el cuadro en la última media hora, pero el bruto no es estable (2015–2021 negativo en los cuatro
  índices) y en 2022–2026 apenas iguala al costo.
- Tras una venta, la noche asiática rinde más que los otros días en las tres épocas (efecto real y estable), pero son 2–4 pb en un tramo
  que se mueve 35–45 pb: no llega al doble del costo salvo NQ solo, que sería elegir una celda de 16 mirando.
- Entrar a las 18:00 (reapertura de Globex) cuesta el doble: el spread de M2K a esa hora es 3,6 ticks contra 1,8.

## Decisión
No se pre-registra ninguna variante: ninguna pasa «bruto ≥ 2 costos» en la época reciente sin elegir el mercado después de mirar, y
la REP de 2022–2026 tiene ≈ 9 meses (sin potencia para 0,03 desvíos). Queda como uso sin costo adicional la regla de manejo de
`F-EOD-MOM-M1-FRICCION`: sostener hasta el cierre las posiciones intradía que van a favor del día.

**Lección reutilizable:** medir el costo en pb con el precio de cada época (la columna de época de `regla_fija` ya lo hace) y mirar
el bruto de 2022–2026 contra el costo de hoy, no contra el promedio histórico.
