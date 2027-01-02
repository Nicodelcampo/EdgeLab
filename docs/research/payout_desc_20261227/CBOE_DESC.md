# Volatilidad antes de la apertura

Estado: EXPLORACION · Tanda 13 · 46 meses DESC entre enero de 2020 y septiembre de 2026.

**Con VIX previo mayor a 22, la canasta de tres reversiones ganó en promedio USD 12,22 netos por operación simulada.** Hubo 21 meses sin actividad. Cinco fechas explican el 83 % del saldo. Se conserva como pista para complementar otras reglas. No se incorpora a producción.

## Verificación de fuentes

Se verificaron los SHA-256 de ambos Parquet diarios de [Kaggle](https://www.kaggle.com/datasets/nicolasbuttaro/edgelab-cboe-vol-11-diario-20261228) con el manifiesto. Las 11 series del archivo base coinciden con las oficiales de Cboe en los cierres DESC de sesiones NYSE desde 2006 hasta el corte, con tolerancia absoluta de 0,00001. El extendido añade 2.371 observaciones en seis series, contando por símbolo. Se mantuvo separado. Los tres orígenes reprodujeron exactamente las mismas selecciones y resultados desde 2020. VVIX se inventarió por separado desde Cboe.

## Método

Se conservaron las ejecuciones y costos de micro de OPERACIONES6, con ventanas de empalme excluidas. Si el tramo de 09:30 a 10:00 NY contradice el de 03:00 a 09:30, se opera en el sentido de la apertura a las 10:02 con salida prevista a las 14:21 y el stop original. Se exigieron los dos cierres NYSE inmediatamente anteriores, ambos DESC, sin rellenar faltantes. Se usaron 1.018 de 1.091 operaciones. Se supone disponibilidad del cierre anterior a la mañana siguiente. No se auditó hora exacta de publicación ni revisiones históricas.

Se fijaron cuatro filtros en tres mercados. VIX superior a 22, VIX9D mayor que VIX, aumento diario del índice propio y aumento del cociente propio sobre VIX. RVX para Russell, GVZ para oro y VXD para Dow. GVZ deriva de opciones de GLD. Las dos agrupaciones siguientes se eligieron después de observar las doce comparaciones.

| Filtro | Operaciones | Fechas | Ops/mes | Bruto USD | Neto USD | Neto adverso USD | Descartadas neto USD |
|---|---:|---:|---:|---:|---:|---:|---:|
| VIX > 22 | 321 | 206 | 6,98 | 16,63 | 12,22 | 10,92 | −6,38 |
| VIX9D > VIX | 211 | 144 | 4,59 | 18,37 | 13,79 | 12,43 | −4,25 |

Promedios por operación de un micro. Se admiten varios mercados simultáneos. Las operaciones descartadas son el complemento en la misma muestra. Los dos filtros se solapan y no deben sumarse.

| Filtro | Saldo USD | Sin 5 mejores fechas | Meses positivos | Meses activos | R/mes | t mensual |
|---|---:|---:|---:|---:|---:|---:|
| VIX > 22 | 3.923,89 | 660,53 | 16 | 25 | 0,356 | 1,86 |
| VIX9D > VIX | 2.909,06 | −89,43 | 17 | 37 | 0,264 | 1,55 |

Con VIX alto, Russell dio USD 7,54 netos por entrada, oro 19,91 y Dow 10,19. En 2020 y 2022 se concentraron 235 de 321 operaciones. Los filtros específicos fueron inconsistentes entre mercados. Russell con RVX/VIX en aumento dio 4,41 entradas por mes y USD 6,95 netos, con t mensual 1,37.

Con 14 meses proyectados por calendario, las agrupaciones darían 97,7 y 64,2 operaciones respectivamente. Ambas quedan debajo de 100. No se acreditó potencia alternativa, independencia de la canasta vigente ni cumplimiento de límites intradía de una cuenta. REP y HOLDOUT siguen reservados.

## Reproducción

CBOE_DIR apunta a los CSV oficiales con nombres como RVX.csv, según las URL de COBERTURA13.csv. KAGGLE_DIARIO apunta a la carpeta privada del manifiesto y ambos Parquet. Ejecutar cboe13.py, cotejo13.py y canasta13.py. CASOS13.csv guarda indicadores booleanos y resultados por operación. CBOE13.csv incluye tres bases y doce contrastes. CANASTA13.csv contiene los cortes por año, sin 2020 y totales. Los archivos fuente y las credenciales quedan fuera del repo.
