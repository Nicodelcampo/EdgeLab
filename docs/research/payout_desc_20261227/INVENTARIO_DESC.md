# Oro y Russell ante el miedo del mercado
Estado: EXPLORACION. Sólo DESC. Plan inicial f609d880. Peso real cero.

**Decisión.** Mantener la dupla original en papel como referencia de velocidad. Registrar aparte la reversión de Russell con VIX superior a 22. De doce contrastes, una señal se destacó después del ajuste estadístico, pero ninguna cumplió todos los requisitos de muestra y robustez. Ninguna de las seis carteras filtradas superó simultáneamente a la base y a la dupla en primera solicitud y pérdida anual bajo las dos semillas y los dos escenarios.

## Qué se midió

Se reutilizaron 228 operaciones de oro y 125 de Russell de la tanda 4 con huecos internos admitidos. Si el cambio absoluto de 03:00 a 09:30 NY superó el percentil 75 de los 60 antecedentes DESC disponibles (mínimo 40) y la apertura de 09:30 a 10:00 fue en contra, se sigue la reversión a las 10:02 hasta las 14:21, con un micro y stop cercano a USD 240 incluida fricción antes de huecos. Sin modificar ejecuciones ni las cuatro estrategias de referencia. Las señales usan precios del contrato de referencia y economía del micro. El historial conserva limitaciones de cobertura de minutos y selección por disponibilidad de la salida.

| Condición adicional | Oro, USD netos (n) | Russell, USD netos (n) |
|---|---:|---:|
| VIX anterior superior a 22 | 21,28 (55) | 32,49 (38) |
| Volumen creciente entre cuartos de hora | 18,69 (54) | 55,37 (2) |
| Recuperó al menos la mitad del movimiento | 0,43 (23) | −5,16 (61) |
| Confirmación de bono y euro | −0,22 (56) | 7,45 (23) |
| Nasdaq volvió al rango inicial tras perforarlo | −0,88 (73) | 5,55 (51) |
| Al menos tres de cinco con datos completos | 22,02 (17) | 8,03 (17) |

Se tomó el [VIX diario de Cboe](https://cdn.cboe.com/api/global/us_indices/daily_prices/VIX_History.csv) de la rueda NYSE inmediatamente anterior, sólo si también era DESC. El nivel 22 procede de DEVUELVE_CON_MIEDO. El VIX aproxima tensión de renta variable estadounidense. No mide directamente la volatilidad implícita de oro ni Russell. Faltó el dato admisible en 7 fechas de oro y 3 de Russell. Un faltante impide la entrada filtrada. Las comparaciones por filtro se restringen a las fechas con lectura. La disponibilidad es diferente entre filtros.

## La señal que merece seguimiento

En Russell, 38 de 122 oportunidades elegibles dejaron USD 35,37 brutos y 32,49 netos por operación, 31,49 con fricción adversa y 32,08 demorando un minuto. Sin las cinco mejores quedan USD 4,85. En oro, el VIX selecciona operaciones de USD 21,28 contra USD 21,14 del control. Apenas aporta información adicional en ese mercado.

- **Control original.** Diez mil selecciones sin reposición con idéntica cantidad por año, mercado y dirección. En Russell, media de USD 9,22, p unilateral 0,0046 y q de Benjamini-Hochberg 0,0552 entre las doce pruebas. El ajuste sólo cubre esta tanda. La dependencia entre fechas y el historial de selección de las reglas originales limitan la inferencia.
- **Control posterior.** Al separar también por la mediana anual de magnitud de la apertura de cada mercado, el control sube a USD 13,11, p 0,0156 sin corregir. Esa mediana se usa para comparar después de la operación. Al excluir un año por vez la señal deja entre USD 21,62 y 50,23 por operación y supera al control en todos los recortes.
- **Concentración.** Se exigían 60 eventos y al menos 15 por época. Sólo 3 son anteriores a 2020. Los años 2020 y 2022 reúnen 24 de los 38 casos. Los dos eventos de 2026 suman −USD 125,76. No se puede asumir estabilidad fuera de la muestra.

## Impacto sobre Lucid Flex 50K

| Complemento de la base | Solicitud 63 ruedas al 30 % | Pérdida 252 al 30 % | Solicitud 63 al 50 % | Pérdida 252 al 50 % |
|---|---:|---:|---:|---:|
| Ninguno | 3,93 % | 52,28 % | 5,19 % | 40,39 % |
| Dupla original | 4,75 % | 51,69 % | 6,51 % | 37,80 % |
| Ambos con VIX alto | 4,21 % | 51,39 % | 5,96 % | 37,94 % |
| Oro original y Russell con VIX alto | 4,56 % | 51,34 % | 6,48 % | 37,58 % |

La última combinación es un séptimo diagnóstico elegido al ver los resultados. Suma 62 días nuevos frente a 93 de la dupla original. En 54 fechas compartidas con la base su correlación fue −0,067. En las 27 fechas de pérdida compartidas aportó USD 720,60. Al 50 % su media anual de caja fue USD 750 frente a USD 731 de la dupla. La diferencia temprana es de tres caminos entre 8.000, demasiado pequeña para decidir. Con ventaja adicional cero la cartera mixta todavía logra 5,91 % de solicitudes tempranas y pierde en 41,13 % de caminos anuales.

Los porcentajes de retención son escenarios. Se conserva parte de la media neta positiva de la base y de la bruta positiva de cada complemento, con su fricción entera. La base incluye ORB_NQ, TERCER_VIERNES, TESTIMONIO y BCE_SIGUE. Se mantienen los supuestos de COMPLEMENTOS_DESC.md, 969 fechas desde 2020, dos semillas de 4.000 caminos por bloques de cinco ruedas, presupuesto de USD 500 y adicional de consistencia al 50 %. Se modela elegibilidad para solicitar, sin garantía de pago. No se simula T+R+Z por falta de sus operaciones locales. No se consultaron REP, HOLDOUT ni terminal para esta prueba.

## Reproducción

Desde esta carpeta en el repo con los M1 de la tanda anterior. SENALES5.csv congela los insumos usados en cada oportunidad. FILTROS5.csv conserva todos los contrastes. CUENTAS5.csv y RESUMEN5.csv incluyen las alternativas principales. CONTROL5.csv y MIXTA5.csv son diagnósticos posteriores.

```bash
export M1_DIR=/tmp/m1 VIX_CSV=/tmp/vix5.csv
curl -fsSL https://cdn.cboe.com/api/global/us_indices/daily_prices/VIX_History.csv -o "$VIX_CSV"
python inventario5.py
python resumen5.py
python control5.py
python -m pytest -q test*.py
```

En la siguiente iteración conviene medir la regla de tensión en otra familia que cubra más años, con un indicador específico de su mercado. Registrar en papel todas las oportunidades del Russell con y sin VIX alto para conservar el control.
