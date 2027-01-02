# Seguir a ayer en bonos y divisas con volatilidad alta: no paga

Estado: EXPLORACION, sólo DESC. Nada confirmado.

**Respuesta: no.** Que AYER_AL_REVES pierda ahí no quiere decir que el movimiento de ayer continúe.
- **Divisas:** la mitad de la pérdida (−0,044) es costo. Queda una continuación bruta de +0,022 (t 1,3), que el costo se come entera: neto +0,001.
- **Bonos:** es al revés de lo pensado. En bruto el movimiento se devuelve (+0,039, t 1,7), pero el costo es 0,061. No pagan ni la continuación ni la reversión.
- **Pares que no participaron:** ni siquiera hay continuación bruta (−0,004, t −0,2). El resultado negativo no depende del costo supuesto.

**La pista salió de los mismos datos:** la hipótesis se armó mirando el signo de esta misma regla en 6E, 6B, ZN y ZB. La tabla de futuros describe ese dato; la única prueba independiente es la de los pares al contado.

**Regla:** si ayer se movió más de 0,75 desvíos (60 sesiones) de 09:31 a 15:55 y la volatilidad propia está en el 30 % más alto del año, hoy se sigue ese lado de 09:31 a 15:55 NY. Unidad: rango medio de 20 sesiones. Resultado por día; t entre paréntesis.

| Grupo | Ops / días | Bruto | **Neto** | Antes de 2020 | Desde 2020 | Años impares / pares | Neto con vol. baja |
|---|---:|---:|---:|---:|---:|---:|---:|
| Divisas (6E, 6B) | 518 / 432 | +0,022 (1,3) | **+0,001 (0,1)** | +0,002 | −0,001 | +0,015 / −0,007 | −0,037 (−3,1) |
| Bonos (ZN, ZB) | 464 / 349 | −0,039 (−1,7) | **−0,099 (−4,3)** | −0,127 | −0,047 | −0,109 / −0,091 | −0,104 (−6,3) |
| Contado: AUD, CHF, JPY | 789 / 573 | −0,004 (−0,2) | **−0,038 (−2,5)** | −0,051 | −0,010 | −0,048 / −0,031 | −0,064 (−6,3) |
| Contado, con USDCAD | 1.062 / 674 | −0,009 (−0,7) | **−0,043 (−3,2)** | −0,056 | −0,017 | −0,050 / −0,039 | −0,060 (−6,2) |

Por mercado, neto: 6E +0,005; 6B +0,017 (t 0,7); ZN −0,101; ZB −0,087; AUDUSD −0,034; USDCHF −0,062; USDJPY −0,052; USDCAD −0,039.

## Vecinas y controles
150 vecinas por grupo: 5 entradas (18:05, 02:00, 08:20, 09:31, 10:30), 2 salidas (14:00, 15:55), 5 umbrales (0 a 1,25) y 3 cortes de volatilidad (60, 70 y 80 %).

| Grupo | Ganan en bruto | Ganan neto | Neto antes **y** desde 2020 | Neto medio | La mejor de 150 |
|---|---:|---:|---:|---:|---|
| Divisas | 91 % | 37 % | 26 % | −0,003 | +0,036 (t 1,7) |
| Bonos | 0 % | 0 % | 0 % | −0,112 | −0,082 |
| Contado, tres pares | 63 % | 11 % | 1 % | −0,026 | +0,016 (t 0,6) |

- **Mismas rachas de volatilidad en otras fechas** (300 corridas, bruto): divisas +0,010 contra +0,022 real, p 0,21; bonos p 0,72; tres pares p 0,07; cuatro pares p 0,24. La volatilidad alta no elige días de continuación.
- **Sin los 10 mejores días:** divisas −0,022. **Costo doble:** −0,020. **Un minuto tarde:** igual.
- **Compras / ventas en divisas:** +0,018 (t 0,8) / −0,017.

## Qué está a favor y qué limita
- A favor de una continuación chica en 6E y 6B: el bruto es positivo en el 91 % de las vecinas, crece con el umbral y con la volatilidad, y la volatilidad alta es menos mala que la baja en todas las divisas. No alcanza para el costo ni se repite afuera.
- Con 432 días, el error es de 0,017: una ventaja neta menor a 0,034 no se distinguiría de cero. En 6E y 6B no queda descartada una ventaja chica, pero nada la muestra y afuera no aparece.
- Costos: futuros con `costo_puntos(…, "base")`, contrato grande (6E 0,024 y 6B 0,034 del rango; ZN 0,086; ZB 0,078, en promedio de toda la historia). **Contado supuesto, no medido: 0,034 del rango ida y vuelta**, el mismo de `futuros_flujos_hora_fija_20261225`.
- El contado trae sólo aperturas de minuto (HistData, 2005 a noviembre de 2025), así que el rango sale apenas menor que con máximos y mínimos. Los pares comparten el dólar: no son tres pruebas independientes entre sí, y el CHF se mueve parecido al 6E. Parte de los años ya estaba bajada con el mismo programa y se reutilizó; dos años bajados de nuevo dieron idénticos.

**Variantes miradas:** 1 regla, 150 vecinas y 6 cortes en cada grupo (divisas, bonos, tres pares, cuatro pares) y los 8 mercados sueltos.

## Qué sigue
Nada por acá: no probar más horarios ni umbrales. `AYER_AL_REVES` queda sólo para energía.

Líneas propuestas para el registro de factores (no cargadas):
- `F-SEGUIR-A-AYER-DIVISAS-BONOS-NO` · NO_REPETIR · Seguir el movimiento de ayer (09:31–15:55) en 6E, 6B, ZN y ZB con volatilidad propia alta · DESC: divisas neto +0,001 (t 0,1, 518 ops); bonos −0,099 (t −4,3); AUD, CHF y JPY al contado, que no participaron, −0,038 neto y −0,004 bruto · siguiente: ninguno; la pérdida de la regla inversa en bonos era costo; en divisas, mitad costo y mitad una continuación bruta que no paga ni se repite afuera.

Rehacer: `bajar_histdata.py <carpeta> audusd:2005:2025 usdchf:2005:2025 usdjpy:2005:2025 usdcad:2005:2025`; `medir.py futuros`; `medir.py contado <carpeta>` (da los cuatro pares; con sólo los tres archivos, los tres pares).
