# Estructura temporal de volatilidad en sesión CME: índices, oro, bonos y yen

Estado: EXPLORACION (sólo DESC; REP y HOLDOUT sin abrir). Nada de esto está confirmado.

**Qué se miró:** 1.646 variantes en 7 tandas (TANDA1..7.csv); 138 usan la apertura del VIX9D y se anulan por dato viciado, quedan 1.508. Los cortes por época también se cuentan.
Señal: cierre CBOE de la víspera (16:15 NY), entrada 18:30. Las filas CBOE fuera de DESC se borran antes de calcular, así que se pierden los primeros ~5 días de cada tramo. Costos de `edgelab/costos.py` más medio spread extra a las 18:30 (en RTY y ZN el extra es supuesto; el de 6J a las 18:30 ya está medido, 1,1 ticks: costo_1805_multiactivo_20261221).

## Qué queda

**Yen (6J) comprado una sesión después de que se desinfla un pico de volatilidad.** Bruto +0,307 R, neto +0,256 R (adverso +0,230), 262 días, 1,9 por mes medido (2,4 sin los huecos entre bloques), Sharpe 1,10; desde 2022, 1,26. p 0,0001, q 0,025 entre las 1.508 válidas; Bonferroni 0,16.
- 16 de 20 años, las 5 épocas y las 4 curvas por separado son positivas. Umbral de caída x0,6 a x1,4: neto +0,17 a +0,26; en x1,6 baja a +0,08.
- Controles sin la señal: yen que cayó +0,012, índices que subieron +0,006, VIX que cayó fuerte −0,029. Mismo calendario corrido: −0,02 (p 0,0025, el mínimo posible).
- Correlación mensual con IBS10 −0,01 y con ID08 +0,18.
- 6J se miró después de ver oro y bonos: fue uno de 4 mercados nuevos (SI y HG dieron cero, 6E +0,22 con una curva y +0,05 con las cuatro).
- Débil: menos de 4 operaciones por mes; miércoles a viernes concentran la ganancia; sin los 10 mejores días baja a +0,12 R.

**Canasta GC+ZN+ZB+6J con la misma señal:** neto +0,140 R, Sharpe 0,83 (desde 2022 0,79), 17/20 años, q 0,14. No va como candidata: el umbral elegido es un pico (vecinos x0,8 y x1,2: +0,06 y +0,08; desde 2022 ≈ 0) y sin 6J baja a Sharpe 0,49.

## Qué se descarta

- **Curva VIX9D/VIX a la apertura (dos lados, 09:35 o 10:00):** parecía la mejor (Sharpe 0,93), pero en 2011–2013 `vix9d_open` es igual al cierre del mismo día (99–100 % de los días en 2011–2012, 85 % en 2013): mira el futuro. Desde 2014 casi todo desaparece. Igual pasa con `vix1d_open` (2022 y 15 % de 2023) y `gvz_open` (25 % de 2008).
- **ID08 más frecuente en índices:** con 1,10 y 3 sesiones, neto +0,119 R (Sharpe 0,59; desde 2022 0,34; 0,85 por mes). Bajar el umbral a 1,05 o 1,00 lo lleva a +0,033 y +0,010; la descompresión desde el pico propio da −0,049 a −0,124. La meseta 33/33 son casi los mismos 93 días.
- **Corto en índices** por inversión, velocidad o tras la descompresión: nada pasa; el mejor, +0,089 R con p 0,21.
- **GVZ alto, índices largos:** +0,073 R, 3,6 por mes, Sharpe 0,65; los 12 vecinos positivos y VIX/VXN de control ≈ 0, pero 9/18 años y la ganancia está en 2020–2023. Pista débil, no candidata.
- **Mantener el refugio más de una sesión:** el segundo día da −0,24 R y ponerse corto ese día tampoco cubre el costo.

## Sigue

Decide Nico si se congela la regla del yen para una lectura de REP. Antes: `python -m edgelab potencia`.
Reproducir: `extraer.py`, `extraer2.py`, `extraer3.py`, `medir.py`, `tanda2.py` a `tanda7.py`, `cierre.py`.
