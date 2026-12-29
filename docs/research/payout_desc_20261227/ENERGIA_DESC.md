# Cuándo usar el petróleo para filtrar una entrada en el S&P 500

Estado: EXPLORACION · Tandas 20 a 23 · Sólo DESC. Sin REP, HOLDOUT ni terminal.

**Mantener en simulación.** La coincidencia permanente entre Nasdaq y petróleo inverso descarta operaciones rentables en mañanas tranquilas. Usar el crudo sólo cuando su rango matinal supera el 1 % mejoró el resultado de 2020 en adelante. El umbral surgió tras observar los datos. La regla perdió antes de 2020 y la caja esperada a 90 ruedas es negativa en todos los tamaños probados a mitad de ventaja.

## Regla nueva

Con las 60 velas M1 cerradas de 09:30 a 10:29 Nueva York, sumar en cada futuro volumen por (cierre menos apertura) dividido por rango de la vela. Las velas sin rango aportan cero. Es una aproximación a la presión, sin datos de agresión real.

1. Seguir en un micro del S&P 500 el signo de presión del Nasdaq. Sólo se estudian ruedas con datos completos y ambas señales distintas de cero.
2. Si el rango de la hora del petróleo supera 1 % del valor absoluto de su apertura y ambos signos coinciden, omitir la operación. Si el rango es menor o igual al 1 %, ignorar el signo de CL.
3. Entrada simulada a las 10:32. Salida a las 12:32 o al tocar el stop nominal de USD 240 por micro incluido costo base. Precios ES, economía MES. Un hueco puede exceder el stop.

## Descubrimiento desde 2020

| Variante | Operaciones | Neto USD/op | Neto adverso | Sin 5 mejores | Total USD |
|---|---:|---:|---:|---:|---:|
| Sólo petróleo inverso | 791 | 1,29 | −1,21 | −2,37 | 1.022 |
| Sólo Nasdaq | 791 | 3,33 | 0,83 | 0,49 | 2.632 |
| Exigir siempre oposición NQ y CL | 375 | 9,40 | 6,90 | 3,98 | 3.524 |
| Descartar todas las mañanas de CL agitado | 364 | 9,07 | 6,57 | 4,57 | 3.303 |
| Veto condicional del 1 % | 563 | 10,56 | 8,06 | 6,62 | 5.944 |

La regla condicional dejó USD 16,33 brutos por entrada y pagó 5,775 de fricción canónica. Al retrasar la entrada un minuto con salida horaria fija dejó 10,01 netos. En los 46 meses DESC recientes hace 12,24 operaciones por mes y proyecta 171 en REP sólo por calendario. La caída máxima de resultados cerrados fue USD 1.017. Las barras del contrato grande y las fechas completas exigidas para valorar la salida pueden diferir de lo ejecutable.

**Aporte del filtro.** En mañanas agitadas, excluir las 228 entradas donde CL acompaña a NQ evitó una pérdida total de USD 3.312. En mañanas tranquilas el mismo filtro habría dejado afuera USD 2.419 positivos. Al comparar la regla con retirar igual exposición dentro de mes, franja, régimen y lado, la mejora media sobre las 563 entradas es USD 2,34 (p unilateral nominal 0,040 por cambios de signo mensuales). La evidencia fue seleccionada en varias tandas y ese valor no corrige la búsqueda. Los grupos sin alternativa aportan cero al contraste.

## Qué reveló el calendario

En las tandas previas el filtro conservador de empalmes quitaba los días 5 a 25 de CL. Ahora el sensor sólo usa una hora sin cruzar sesiones. ES conserva los filtros originales. No se dispone de identificador de contrato de CL, por lo que **se separó la franja del mes y queda sin identificar el efecto exacto del cambio de contrato**.

| USD netos por entrada | Días 1–4 y 26 al fin | Días 5–25 |
|---|---:|---:|
| Petróleo inverso | 8,14 | −2,16 |
| Selector anual de la tanda 18, sólo años activos | 41,59 | 8,35 |
| Pareja fija Nasdaq y petróleo | 16,85 | 5,49 |
| Veto condicional | 12,20 | 9,75 |

En el centro, los cuatro contrastes principales de la tanda 20 contra controles de calendario y caja de CL solo no superaron Holm al 5 % (mínimo ajustado 0,124). Además la pareja fija perdió USD 224 de caja frente a NQ solo en esa franja. El veto condicional surgió después de esos contrastes. Para atribuir el efecto a shocks energéticos falta distinguirlo de la volatilidad común. En el desglose posterior, el aporte de CL agitado se concentró en días con rango simultáneo de ES superior a 0,5 %.

## Pruebas adversas del veto

- Antes de 2020, 935 entradas dejaron −USD 5,86 netos por operación. En 2020–22 fueron +14,88 y desde 2023 +7,76. En 2023 perdió. Quitando 2022, quedan +8,11, y sin las cinco mejores del resto +3,66.
- Umbrales vecinos 0,8 % y 1,2 % dieron +11,51 y +6,54 desde 2020. Se mantuvo 1 % como referencia. Los datos recientes ya participaron en el diseño.
- La siguiente prueba útil es reproducir la regla congelada sobre cotizaciones MES y contratos CL identificados en DESC, con comisiones y deslizamiento medidos, y comparar su aporte marginal en días sin posición de la canasta. No abrir validación por este resultado.

## Cuenta simulada

Lucid Flex 50K al 40 % según el motor del repo, USD 500 de reserva, tarifa modelada de USD 89,90, 8.000 caminos por escenario en dos semillas y bloques de cinco sesiones. Se conserva la mitad de la media neta positiva y la dispersión histórica. Se escala linealmente sin impacto adicional. Los retiros simulados dependen de los supuestos del plan.

| Micros | Retiro a 90 ruedas | Caja media 90 | Retiro a 252 | Caja media 252 | Caja negativa 252 |
|---|---:|---:|---:|---:|---:|
| 1 | 0 % | −90 | 0,10 % | −92 | 99,90 % |
| 2 | 0,25 % | −98 | 13,58 % | −26 | 86,42 % |
| 3 | 3,51 % | −101 | 32,90 % | +142 | 67,10 % |
| 4 | 9,51 % | −83 | 45,09 % | +303 | 56,14 % |

Incluso al conservar toda la ventaja, cuatro micros dan +USD 38 de media a 90 ruedas y pérdida en el 82 % de los caminos. No comprar una evaluación por esta regla sola.

## Reproducción

En docs/research/payout_desc_20261227, con M1_DIR apuntando a los parquet M1 y los paneles de 17–19, ejecutar calendario20.py, aporte21.py, energia22.py, veto23.py, cuenta23.py y tamano23.py. Los planes IDEAS_20 a IDEAS_23 documentan cuándo se formuló cada hipótesis. OPS23 contiene oportunidades y descartes con la columna veto. Los resultados anteriores a 2020 se presentan por separado.
