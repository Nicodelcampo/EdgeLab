# Métodos del documento sobre @usegapodox: ¿sirve alguno acá? (2027-01-02)

Estado: PLAN, escrito y subido antes de medir. Sólo DESC; los precios de otros bloques entran sólo como pasado.
Origen: resumen que pasó Nico. El perfil no trae reglas con entrada y salida; trae formas de medir. Ya medido acá y no se repite: votación de vecinos sobre reglas propias (F-KNN-VOTO-NO-TRANSFIERE), optimizar parámetros (F-OPTIMIZAR-INTRADIA-NO-PAGA), forma del precio con modelos (F-FORMA-DEL-PRECIO-16-FUTUROS).

**Motivo, con su debilidad dicha antes:** ninguno dice quién paga. Parecerse al pasado no obliga a nadie a operar. Por eso la vara es alta y se mide una vez.

## Seis pruebas fijas
16 futuros, días DESC desde 2010, resultado en rangos medios diarios, costo del repo.
1. **PARECIDO_3.** Los 3 últimos retornos diarios de 16:00 a 16:00, divididos por su desvío de 20 días. Se buscan los 50 días pasados más cercanos del mismo mercado (sólo DESC, resultado ya conocido) y se opera de 09:31 a 15:55 para el lado que tuvo su media, si esa media supera la mediana de las anteriores.
2. **PARECIDO_10.** Igual con 10 días.
3. **DEFORMADO_10.** Igual con 10 días acumulados y distancia que permite correr hasta 2 días (DTW).
4. **REGIMEN_INDICES.** Distancia de Wasserstein entre los últimos 42 retornos diarios y los 42 anteriores, en desvíos. ¿Las reglas de índices publicadas en `docs/estrategias/` ganan menos cuando está en su tercio alto de los últimos 500 días?
5. **REGIMEN_RESTO.** Lo mismo con las reglas de los otros mercados.
6. **UN_DIA_MANDA.** Volatilidad de 42 días contra la misma con el día más grande recortado al segundo: ¿cuál anticipa mejor el movimiento del día siguiente?

## Qué tiene que pasar
- 1 a 3: neto mayor que cero, y bruto por encima de 50 días pasados al azar con p <= 0,01.
- 4 y 5: diferencia con p <= 0,01 barajando meses, y que siga con p <= 0,05 al descontar la volatilidad de 20 días y el cambio de volatilidad, que son la versión barata de lo mismo.
- 6: menor error en los 16 mercados juntos y en 12 o más por separado.
- Si no pasa, no se prueba otro largo, otra cantidad de vecinos ni otra ventana.
