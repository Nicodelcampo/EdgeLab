# Una sola orden en el S&P 500 a partir del flujo en otros mercados

Estado: EXPLORACION · Tandas 17–19 · Sólo DESC, sin abrir REP, HOLDOUT ni terminal.

**Encontramos una combinación que cubrió costos, pero no alcanza la frecuencia requerida.** En 54 operaciones simuladas de un MES dio USD 41,59 netos de media. El filtro mejoró la media por entrada, pero dejó pasar suficientes operaciones positivas como para reducir el beneficio acumulado frente al petróleo solo en los años activos. La prioridad de investigación es comprobar el mecanismo del petróleo y el calendario. Peso operativo cero.

## Qué se midió

[Plan 17](IDEAS_17.md) · [Plan 18](IDEAS_18.md) · [Diagnóstico 19](IDEAS_19.md)

Se usaron futuros M1 de ES, NQ, YM, RTY, CL, GC y HG. La presión de una hora es la suma de volumen por cuerpo firmado dividido por rango de cada minuto, contando cero en velas sin rango. Es una aproximación al flujo. Se observaron 09:30–10:29 y 12:00–12:59 de Nueva York. Entrada a las 10:32 o 13:02 y salida dos horas después, o por stop nominal de USD 240 incluido costo base. Señales y precios del contrato grande, multiplicador y fricción de un micro según edgelab.costos. No se midieron ejecuciones reales ni la economía de una cuenta prop.

| Familia, una posición por ventana | Operaciones | Bruto USD/op | Neto USD/op | Costo adverso, neto USD/op |
|---|---:|---:|---:|---:|
| Votos débiles del mismo activo | 1.550 | −0,93 | −5,70 | −7,34 |
| Absorción en el extremo del rango | 323 | −4,05 | −9,23 | −10,97 |
| Consenso entre bloques externos | 623 | −1,69 | −6,26 | −7,80 |
| Sólo cuando el receptor venía rezagado | 374 | −2,94 | −7,73 | −9,31 |
| Sólo cuando el receptor confirmaba | 344 | −0,47 | −5,16 | −6,75 |

Cada fila se prueba por separado. Las variantes de consenso se superponen y pueden elegir otro mercado según disponibilidad. En 17, de 42 señales locales con bruto entre cero y el costo en 2008–2019, sólo 13 mantuvieron bruto positivo desde 2020, y una cubrió el costo. El problema empieza antes de la comisión.

## La excepción de las 10:32

En 18 se volvió a elegir cada enero desde 2020 usando sólo años DESC anteriores desde 2008. Para cada mercado receptor se probaron los signos de presión de otros seis activos. Se retuvieron los que daban un bruto positivo en las dos mitades cronológicas y menor al costo en conjunto, con 200 observaciones como mínimo. Se exigió unanimidad en al menos dos bloques entre índices, metales y energía. Cada señal se evaluó contra el resultado futuro del receptor. **Sólo se paga la ida y vuelta del receptor.**

Para ES de mañana los votos efectivos fueron RTY contra CL en 2020, NQ contra CL en 2021–22 y YM invertido junto a CL invertido en 2026. Cuando coinciden los votos transformados se opera en esa dirección. En 2023–24 sólo calificaron índices y en 2025 sólo energía. En esos tres años el algoritmo no habría entrado.

| Sensores en los años activos con datos coincidentes | Operaciones | Neto USD/op | Sin las cinco mejores | Total neto USD |
|---|---:|---:|---:|---:|
| Petróleo invertido | 142 | 22,02 | 11,32 | 3.127,45 |
| Voto del índice elegido | 142 | 4,90 | −5,22 | 696,20 |
| Ambos de acuerdo | 54 | 41,59 | 18,87 | 2.245,65 |
| Petróleo cuando discrepan | 88 | 10,02 | −7,58 | 881,80 |

Este desglose es retrospectivo. Las 54 entradas dieron USD 47,36 brutos menos 5,775 de costo, USD 39,09 netos con fricción adversa y USD 35,68 netos antes de 2023 frente a 64,68 después, estos últimos **sólo 11 operaciones de 2026**. Las 54 tienen 1,17 operaciones por mes DESC y 16,4 proyectadas en REP frente a los mínimos de 4 y 100. No se calculó potencia alternativa.

Se hicieron 28 contrastes locales en 17 y 42 externos en 18, además de referencias y diagnósticos posteriores. Para esta celda el cambio aleatorio del signo del neto por mes da p unilateral 0,00085 y Holm 0,0357 dentro de las 42. El control del mismo año, mercado, hora y lado da −5,73 por operación, p ajustada del exceso 0,0147. Restringido a días con ambos datos da −3,73. El ajuste no cubre las otras tandas ni la selección del mecanismo. El p del neto no prueba que la combinación mejore al petróleo solo.

## Qué falló al intentar generalizar

- La combinación fija YM y RTY de acuerdo frente a CL inverso dejó +6,20 en ES por la mañana desde 2020, −12,88 sin las mejores cinco, −16,83 en 2023–24 y −21,78 en el tramo anterior a 2020 con datos comunes. Las tardes dieron −0,98. El mismo patrón en NQ dio +31,16 y −0,89 sin las cinco mejores.
- Al juntar los cuatro índices de mañana por prioridad fija se llega a 271 operaciones, 5,89 mensuales, +4,47 netos y −1,04 sin las mejores cinco. La ampliación no resuelve la fragilidad.
- Un primer cálculo exigía que el sensor tuviera barras hasta la salida. Se descartó porque esa disponibilidad no se conoce al entrar. Al exigirle sólo sus 60 minutos cerrados cambiaron los votos anuales y ES pasó de 72 a 54 operaciones. El receptor todavía requiere ventana completa para poder evaluar precios. Pueden quedar sesgos por faltantes. Se excluyeron las tres fechas de reloj de la tanda 16 y los empalmes por calendario K68.
- El calendario conservador de CL excluye los días 5 a 25 de cada mes. El resultado puede capturar flujos de cambio de mes. Para distinguirlo, la próxima prueba debería usar identificación de contrato vigente conocida antes de cada rueda, excluir los rollovers reales y contrastar principio y fin contra mitad de mes, con un placebo dentro de cada franja. Si no se puede separar calendario de petróleo, descartar la interpretación causal.

## Reproducir

Con M1_DIR apuntando a los parquet M1, ejecutar en esta carpeta union17.py, medir17.py, externos18.py, ciclicos19.py y auditar19.py en ese orden. Contrastar con test_union17.py. Los archivos PANEL17, SENSORES18, OPS17 y OPS18 conservan señales y operaciones DESC. CELDAS17 y CELDAS18 incluyen las celdas sin éxito. PESOS18 fija los signos por año. ATRIBUCION19 y CICLICOS19 separan los diagnósticos posteriores. La disponibilidad anterior a 2020 depende del mercado.
