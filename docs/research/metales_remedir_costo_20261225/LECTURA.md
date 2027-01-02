# Metales: descartes intradía que murieron por costo, a precio de hoy

Estado: EXPLORACION, sólo días DESC.
Escrito el 2026-12-25 antes de medir. Sin reglas nuevas ni umbrales tocados.

## Reglas (6, cerradas)
| # | Regla | Metales | De dónde sale | Bruto publicado |
|---|---|---|---|---|
| 1 | Las 4 condiciones (volumen relativo > 1,15; empuje de 30 min > 0,15 ATR; banda de ruido > 1; rango de ayer < 0,95) sobre seis disparos: ORB 5, 30 y 60, banda 1,5, vuelta al VWAP, vela con volumen; stop 0,4 ATR, al cierre | GC, SI, HG; CL informativo | `factores_transferibles_20261223` (final.py, gen.py, pan5.py) | 0,043 con las cuatro materias juntas |
| 2 | Venta de 12:00 a 15:00 de Londres, hacia el fix PM | GC | `oro_a5_20261201`, operaciones guardadas | +0,023 R, p 0,007 |
| 3 | Venta de 08:00 a 10:30 de Londres, hacia el fix AM | GC | ídem | +0,011 R, p 0,017 |
| 4 | Última hora antes de la liquidación, a favor del movimiento desde la liquidación previa si pasa 0,5 | SI y GC | `opus_nuevo_flujos_20261222`, B_letf 60 min | SI +0,022, t 3,3; GC +0,008, t 1,4 |
| 5 | Banda de ATR desde la apertura (FM2) | GC | `flujos_macro_20261119`, operaciones guardadas | +0,057 R con cuatro mercados; p 0,003 |
| 6 | Relevo de Londres tras una Asia quieta | SI, HG | `commodities_intradia_20261217`, operaciones guardadas | +0,017 R, sin significancia; se incluye porque se pidió |

La regla 1 se rehace con el código original. Con operaciones guardadas se usan sólo las filas DESC. El stop en ellas es 0,75 ATR (2 y 3).

## Cuenta
- Neto real: costo del micro en puntos dividido por la unidad de riesgo de la época. **A precio de hoy:** ese costo × precio de la época ÷ último precio DESC, como `regimenes_oro_20261225`.
- Costo: comisión y deslizamiento del repo más medio spread medido a la hora de entrada y de salida.
- Bruto y neto agrupados por día. El corte de decisión es **sin 2025-26**.

## Vara
Neto a precio de hoy mayor que cero con t ≥ 2 sin 2025-26, 60 % de los años, gana a su placebo y aguanta costo doble o cinco minutos tarde. Placebos: en la 1, los mismos disparos con 0 a 2 condiciones y las señales en otra sesión (rotación de 37, 101, 223 y 347); en 2 y 3, el control guardado (la misma venta tres horas antes); en 4, lado al azar; en 5, su control FM2N.
Si algo pasa: correlación con el ORB y la reapertura, operaciones por mes, USD por micro desde 2019 y peor caída.
Miradas: 6 reglas, con cortes por metal; ninguna variante.
