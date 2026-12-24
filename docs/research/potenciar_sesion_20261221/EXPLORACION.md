# ¿Sumar señales sobre la misma sesión potencia la ventaja? (2026-12-21)

Estado: EXPLORACION (sólo DESC; nada confirmado). Medido con `python -m edgelab explorar potenciar_sesion_20261221`; tabla completa en `TABLA.md`.

- **Qué se miró:** 36 variantes (6 combinaciones de IBS, estrés de VIX, C2_VZ y descompresión de VIX9D × 3 ventanas × con y sin stop) y 4 cortes de control de IBS con estrés contra IBS sin estrés (2 ventanas × 2 unidades). Las combinaciones se armaron después de ver el mapa de tramos: sus p son optimistas.
- **Más frecuencia, mismo Sharpe:** IBS o C2_VZ en la sesión entera da 5,7 días por mes, Sharpe 0,78 (0,67 con stop de 1,5 ATR), 4/4 mercados. Sirve para llegar al mínimo de operaciones de una cuenta prop, pero son dos patas ya conocidas y desde 2022 deja +0,022 R.
- **IBS con estrés de VIX (> 1,15 × su media de 20) parecía el multiplicador:** +0,259 R por operación contra +0,074 R sin estrés, estable en las tres épocas y 4/4 mercados.
- **El control lo achica.** Con la unidad en volatilidad implícita, que ya refleja el salto de la volatilidad, la diferencia baja de +0,19 a +0,12 R y el sorteo dentro de los días de IBS da p 0,13. Además es la regla IBS-VIX de CARRIL2: no es nueva.
- **Lectura:** pista débil, no se nomina. Coincide con `F-COBERTURA-COLA-IBS-DESC-NO`: no conviene recortar el tamaño del IBS cuando sube el VIX.
- **Qué sigue:** estas señales ya dieron lo que tienen dentro del día. Para props intradía hacen falta patas nuevas (frente 1).
