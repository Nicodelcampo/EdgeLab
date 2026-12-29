# Oro y Russell como complementos de la canasta
Estado: EXPLORACION. Sólo DESC. Sin órdenes ni nuevas lecturas de validación.

**Decisión.** Registrar en papel la reversión de inventario en un micro de oro (MGC) y uno de Russell 2000 (M2K). No aumentar exposición real. De 15 pruebas, ocho ganaron en promedio, cuatro además cumplieron los criterios de diversificación y ninguna superó la corrección por búsqueda. Las dos carteras adicionales se eligieron después de ver los resultados.

## Qué cambió

La señal de rescate anterior desplazaba 15 operaciones ORB perdedoras. Esta vez los contratos son distintos y se conservaron todas las operaciones originales. Se probaron tres mecanismos de EdgeLab en cinco mercados. La primera hipótesis invierte rupturas fallidas, la segunda busca reversión tras un movimiento nocturno grande y la tercera cruza el doble barrido de Nasdaq con bonos al alza. Ver IDEAS_4.md, plan inicial c65d5bd. Los controles, datos y costos siguen la metodología de FUENTES_DESC.md.

## Regla para registrar en papel

En cada mercado medir el cambio porcentual entre las aperturas de las 03:00 y 09:30 de Nueva York. Si su magnitud excede el percentil 75 de las 60 observaciones DESC anteriores disponibles (mínimo 40) y el movimiento de 09:30 a 10:00 tiene signo contrario, seguir este último a las 10:02 y cerrar a las 14:21. Un micro por mercado. Stop redondeado a ticks dentro de USD 240 por contrato incluida la fricción base, con riesgo adicional de huecos. Pueden coincidir las dos entradas y la base. No hay límite conjunto adicional. En papel registrar todos los intentos y datos ausentes desde el momento de la decisión.

| Resultado inicial por operación, USD | Oro | Russell | Cobre, ruptura fallida | Dow, inventario |
|---|---:|---:|---:|---:|
| Operaciones | 222 | 125 | 166 | 268 |
| Bruto | 16,16 | 13,14 | 12,02 | 4,90 |
| Neto | 9,24 | 10,26 | 4,26 | 1,16 |
| Costo adverso, neto | 7,24 | 9,26 | 1,76 | 0,16 |
| Neto sin las cinco mejores | 1,72 | −0,70 | −3,57 | −6,12 |
| Neto admitiendo huecos | 9,19 | 10,26 | −2,32 | 1,16 |

Las señales de cobertura tienen entre 2 y 36 eventos por mercado. La mejor t mensual de toda la tanda fue 1,38 en oro y la menor q ajustada fue 0,466. El intervalo exploratorio del neto medio del oro fue de −4,06 a +23,27 USD y el de Russell de −8,54 a +28,86. El bruto del oro no alcanzó el mínimo de tres veces la fricción y Russell depende de sus mejores cinco operaciones.

## Diversificación desde 2020

En 969 fechas DESC de CME, con el historial ampliado, la dupla tuvo 174 días de señal, 93 nuevos y 81 compartidos con la base. Correlación diaria +0,004 y en coincidencias +0,038. En 43 días compartidos con pérdida de la base aportó USD 513,75 en total, unos USD 11,95 por día. La pérdida se conoce al final y nunca decide una entrada. Oro y Russell coincidieron entre sí sólo 13 veces. La correlación baja observada tiene incertidumbre considerable.

La dupla mantuvo media positiva al retirar cualquier año individual desde 2020 sin volver a elegir reglas. Aun así, 2025 aportó USD 1.981,25 y las 18 fechas activas de 2026 disponibles perdieron USD 967,01. Eliminar 2025 deja USD 9,54 por día activo. Esto es sensibilidad dentro de la muestra utilizada para elegir, sin valor de validación independiente.

## Simulación Lucid Flex 50K con adicional de consistencia del 50 %

| Escenario | Primera solicitud en 63 ruedas | En 252 | Pérdida de caja a 252 |
|---|---:|---:|---:|
| Base al 30 % | 3,93 % | 51,30 % | 52,28 % |
| Base y dupla al 30 % | 4,75 % | 52,69 % | 51,69 % |
| Base y cuatro complementos al 30 %, con huecos | 4,90 % | 51,14 % | 54,88 % |
| Base al 50 % | 5,19 % | 62,48 % | 40,39 % |
| Base y dupla al 50 % | 6,51 % | 65,79 % | 37,80 % |
| Base al 50 % y dupla sin ventaja bruta | 5,95 % | 62,16 % | 41,75 % |
| Base y cuatro complementos al 50 %, con huecos | 7,09 % | 64,73 % | 39,98 % |

El aumento de volatilidad por sí solo acelera algunas solicitudes. Al 50 %, de 1,32 puntos porcentuales de mejora temprana frente a la base, apenas 0,56 separan la dupla del control con ventaja bruta cero. El grupo de cuatro acelera más los retiros, pero eleva el riesgo anual en el escenario de 30 %.

**Supuestos.** Dos semillas de 4.000 caminos, bloques de cinco sesiones DESC, bolsillo inicial de USD 500, una cuenta a la vez. Mismos planes históricos y normalización de FUENTES_DESC.md. La base es ORB_NQ, TERCER_VIERNES, TESTIMONIO y BCE_SIGUE. Se conserva una fracción de su media neta positiva y de la media bruta positiva de cada complemento, pagando la fricción entera de éstos. Se suman los peores momentos individuales de manera conservadora. Las simulaciones estiman elegibilidad, no pago efectivo. Falta la serie local licenciada de T+R+Z para contrastar esa otra canasta.

**Calidad de datos.** La muestra inicial requiere continuidad hasta la salida, condición futura. El diagnóstico ampliado permite huecos internos después de las 10:03, con entrada, demora y salida horaria observadas. Se mantiene la apertura completa. El filtro aún depende de disponibilidad posterior y podrían faltar toques de stop. Se excluyen ventanas de empalme. La serie M1 es del contrato de referencia y se utiliza la economía del micro. La selección de las cuatro y luego de las dos reglas usa el mismo DESC. Registrar en adelante fricción, órdenes fallidas, excursión simultánea, coincidencias y resultados sin modificar la regla. REP y HOLDOUT quedan reservados.

## Reproducir

Desde esta carpeta dentro del repo, con los M1 de la campaña previa.

```bash
export M1_DIR=/tmp/m1
python complementos.py
python -c "from cuenta_fuentes import principal; principal('COMPLEMENTOS',('Flex50_50',))"
python cesta4.py
python duo4.py
python -m pytest -q test*.py
```

COMPLEMENTOS.csv y COMPLEMENTOS_OPS.csv.gz incluyen las 15 pruebas y los controles. COMPLEMENTOS_CUENTA.csv conserva el aporte individual. ROBUSTEZ4.csv y HUECOS_OPS.csv.gz permiten revisar continuidad y correlaciones. CESTA4.csv, DUO4.csv y ANIOS4.csv documentan las dos selecciones posteriores.
