# Nuevas fuentes para la canasta de futuros
Estado: EXPLORACION. Sólo DESC. Las 19 hipótesis se fijaron en IDEAS_3.md.

**Decisión. Mantener la canasta en papel y reservar la validación.** Cinco medias positivas entre 15 reglas con operaciones, cuatro sin activaciones y ninguna que pase los criterios. Foco inmediato en registrar las coincidencias de señales de Nasdaq. Una cuenta nueva o un aumento de tamaño hoy implicaría financiar una ventaja que todavía no se demostró.

## Qué investigar primero

1. Registrar en papel la señal de rescate de Nasdaq cada día a las 10:02 de Nueva York, junto a la hora efectiva de publicación de los dos flujos. Si luego aparece ORB_NQ, conservar las dos operaciones teóricas con el mismo costo y anotar su peor pérdida intradía. Comparar ORB en esos días con ORB en otros días del mismo año, lado y tamaño de movimiento. No bloquear órdenes con esta observación.
2. Para la canasta T+R+Z del estudio más reciente, el dato que falta es su serie diaria DESC con beneficio bruto, costos, peor excursión simultánea, horarios y exposición por contrato. Las operaciones originales se generan localmente bajo licencia. Con esa serie se puede medir el plazo realista de la propuesta más actual sin reconstruir la licencia ni seleccionar con meses reservados. Conservar T original como referencia y medir solapamiento antes de sumar riesgo.
3. Ampliar el historial intradiario de volatilidad y agresión sincronizada. La prueba de ocho sensores simultáneos hoy sólo cubre 72 días comunes. Después de exigir señal, barras completas y excluir el cambio de contrato queda en cero operaciones. Conservar el umbral. Para opciones harían falta posición intradía y hora de publicación. Para subastas, desbalances con sello horario.

## Requerimientos y fuentes

El plan previo está en `IDEAS_3.md`, commit `255dd84`. `CATALOGO_3.csv` lista las 20 entradas del catálogo de #240 y tres complementos. El inventario anterior de Kaggle y este catálogo cubren ámbitos distintos. Se revisaron las novedades de [#240](https://github.com/Nicodelcampo/EdgeLab/pull/240) hasta c958668 y [#243](https://github.com/Nicodelcampo/EdgeLab/pull/243) en 8af83c8. Los informes de esas ramas incluyen antecedentes de validaciones ya publicadas. Esta corrida no consultó operaciones reservadas ni generó resultados nuevos en REP, HOLDOUT o terminal. Una familia ensayada anteriormente puede haber consumido parte de sus validaciones.

| Información requerida | Evidencia y decisión |
|---|---|
| Reglas previas y canasta | Las dos primeras tandas de esta rama cubrieron 64 y 44 pruebas de mercado y sesión. En #240, 383 combinaciones dejaron T+R+Z como referencia de investigación. La composición cambia entre años pares e impares. T con tamaño doble aumenta el riesgo de pérdida en la simulación de 50K. |
| Fondos y volatilidad | SERIES de cadenas causales contiene participaciones y activos ProShares, State Street, volumen corto FINRA y un proxy VX/VIX de Cboe. D−2 bursátil para fondos por demora de publicación. D−1 para FINRA, curva y amplitud. La mezcla de vencimientos es una aproximación. No se certificaron las versiones históricas disponibles en tiempo real. |
| Acciones | AMPLITUD de BNF mide la proporción de acciones alejadas de su media de 25 ruedas. El informe atribuye gran parte del rebote al pánico y a la noche. Se usó como contexto de refugio, sin reoptimizar umbrales. |
| Minutos y contratos | M1 de ES, NQ, YM, RTY, CL, HG y GC. Precios sin ajustar, calendario NYSE, horas NY, fecha de sesión CME. Se excluye la ventana de roll y se exige una barra por minuto hasta la salida. Ese último filtro conocido al final puede sesgar la muestra. No se imputan ruedas selladas. |
| Volatilidad intradía | Kaggle rechazó la lectura del paquete privado de VOL.IDX/USD con HTTP 403. Es un CFD de Dukascopy desde octubre de 2022. El contraste de #240 a igual magnitud debilita la pista de 15 minutos de #243. La de 30 minutos y el filtro de N siguen pendientes. |
| Volumen firmado | También hubo 403 en el paquete privado v2 de 14 futuros. Se procesaron los ocho agregados disponibles, con contratos aprobados por RESOLVER. YM 102, RTY 96, MBT 96, GC 99, ZB 102, 6B 113, 6E 114 y 6J 111 sesiones. Los seis adicionales sólo se pudieron estudiar mediante sus informes. |
| Costo, cuenta y potencia | Fricción del repo, stop de hasta USD 240 antes de huecos, estrés de costo, demora de un minuto, mínimos intradía, control por año, lado y tercil de magnitud y dos épocas. Se requiere diversificación y estabilidad además de una media positiva. |

## Investigación y justificación

- Los [flujos de capital de ETF apalancados](https://www.sciencedirect.com/science/article/pii/S1386418117302604) pueden compensar o reforzar la demanda de rebalanceo. El estudio de cadenas ya agotó miles de combinaciones diarias. Se ensayó una única hora de cierre por índice y una única regla de reversión tras creaciones coincidentes. XLK y MDY son aproximaciones sectorial y de capitalización, respectivamente.
- [FINRA](https://www.finra.org/sites/default/files/2019-07/information-notice-051019.pdf) distingue ventas en corto de posiciones abiertas. Se contrastó cada ETF contra el total diario. Hay un cambio de cobertura del archivo Nasdaq al consolidado en 2018 que limita la comparación temporal.
- La [estructura temporal del VIX](https://www.cambridge.org/core/journals/journal-of-financial-and-quantitative-analysis/article/abs/risk-premia-and-the-vix-term-structure/56572D1F060448571BD8F597C732D9C3) incorpora primas por riesgo. Se probó como contexto de tensión junto con amplitud y dirección de ES. Las tres operaciones en materias primas perdieron neto en promedio.
- La [CFTC](https://www.cftc.gov/MarketReports/CommitmentsofTraders/index.htm) publica posiciones semanales con demora. El corte del martes no habilita operar el miércoles con esa información. Los antecedentes de COT en EdgeLab ya probaron 18 variantes y 40 estados sin mejora suficiente. El [interés abierto](https://www.optionseducation.org/referencelibrary/faq/general-information) tampoco revela por sí solo el inventario de dealers. El estudio de griegas de #240 encontró un efecto de gamma al cierre menor que la fricción. Sin mejores tiempos de publicación o inventario, se descartó otra grilla de COT, vanna, charm, IV frente a RV y 0DTE.
- En el trabajo de optimización de #240, 3.555 cambios sobre reglas existentes mostraron poco beneficio al separar años de elección y evaluación. Las rupturas europeas, las combinaciones y el trabajo sobre duración de factores apuntan a exigir una comparación temporal. Aquí se mantuvieron los parámetros fijos de las estrategias base.

## Resultados de las pruebas

Cada cifra es USD netos medios por operación de un micro, después de fricción. El número entre paréntesis es la cantidad de eventos. Las cuatro columnas de índices comparten buena parte de sus movimientos.

| Mecanismo | Nasdaq | S&P 500 | Russell 2000 | Dow |
|---|---:|---:|---:|---:|
| Rescate de fondos | +1,11 (129) | −2,22 (136) | +3,00 (46) | +1,33 (140) |
| Ventas en corto | −14,08 (107) | +0,98 (127) | −7,40 (115) | −13,95 (117) |
| Réplica al cierre | −0,92 (521) | −7,42 (433) | +4,81 (140) | −3,62 (272) |
| Desarme por flujo | 0 eventos | 0 eventos | 0 eventos | 0 eventos |

Refugio dejó −13,74 en oro (95), −22,57 en crudo (41) y −26,55 en cobre (35). Las cinco medias positivas fueron negativas antes de 2020.

**Russell al cierre** fue la mejor por t mensual, 1,38. Bruto 7,69, costo 2,88, neto 4,81, adverso 3,81, demora 4,43, exceso frente al control 3,54. Al quitar las cinco mejores operaciones quedan 0,56. El intervalo exploratorio de 95 % por bloques va de −1,25 a +10,62. Antes de 2020 hubo 20 operaciones a −1,86 y desde 2020 hubo 120 a +5,92. Falla tamaño por época, estabilidad, relación bruto/costo y significación.

El SDK calcula p mensual y un placebo simple. Se agregan 10.000 sorteos circulares de bloques de tres meses DESC disponibles y corrección Benjamini-Hochberg para las 19 pruebas, asignando p igual a 1 cuando no hubo eventos. Para Russell, p por bloques 0,065 y q de 1. Las comparaciones emparejadas por magnitud son diagnósticas. Los huecos entre bloques A5 y la búsqueda anterior impiden interpretar estas cifras como evidencia independiente.

## Primera solicitud de retiro

**Escenario simulado en 969 sesiones DESC desde 2020.** Una cuenta por vez, presupuesto inicial USD 500, dos semillas de 4.000 caminos, bloques de cinco sesiones y prioridad a la primera señal por contrato y día. Los 63 días son ruedas, aproximadamente tres meses. La simulación registra la primera solicitud elegible como si se pagara. No estima aprobación, trámites, tiempos de transferencia ni impuestos. Pérdida anual significa caja neta negativa después de cuotas y retiros.

| Escenario | Solicitud a 63 ruedas | Solicitud a 252 | Pérdida a 252 |
|---|---:|---:|---:|
| Lucid base 30 % | 3,93 % | 51,30 % | 52,28 % |
| Lucid base 50 % | 5,19 % | 62,48 % | 40,39 % |
| Lucid 50 % con Russell al cierre | 5,31 % | 62,73 % | 40,24 % |
| Lucid 50 % con rescate Nasdaq | 6,19 % | 65,68 % | 37,36 % |
| FTMO Growth base 30 % | 0,85 % | 9,28 % | 92,83 % |
| FTMO Growth base 50 % | 1,51 % | 14,36 % | 88,31 % |
| FTMO Growth 50 % con rescate Nasdaq | 2,10 % | 16,59 % | 86,44 % |

**El aparente aporte de Nasdaq se explica en gran medida por la selección de entradas.** Al suprimir su ventaja bruta y conservar su fricción, Lucid al 50 % sigue en 6,16 % frente al 6,19 % original. Las 30 operaciones que entran agregan 18 días nuevos y desplazan 15 operaciones ORB con saldo histórico normalizado de −2.475 USD. Las 30 dejan +8,81 por operación y −47,16 sin las cinco mejores. En 10.000 selecciones al azar de ORB elegibles del mismo año y lado, 1,12 % perdió tanto o más. Este contraste surgió después de observar el resultado, sin ajuste por la búsqueda. Conviene medir de aquí en adelante si sirve para evitar pérdidas. No justifica introducir un filtro ahora.

### Alcance económico

La base de esta rama es ORB_NQ, TERCER_VIERNES, TESTIMONIO y BCE_SIGUE, con precios normalizados al último precio de referencia de cada estrategia. Las nuevas señales usan precios históricos y un micro. Para comparar con la campaña anterior se conserva el 30 % o el 50 % de la media neta positiva de la base, mientras que a la incorporación se le descuenta ventaja bruta y se paga toda la fricción. La suma de mínimos es conservadora. Las cifras son sensibles a estas decisiones. Las alternativas se agregan una por vez, no se suman sus resultados. No se simularon T+R+Z ni cuentas reales.

La estimación previa de la vara económica se hizo con ORB de esta rama, ajustando conjuntamente la escala de rendimiento y excursión. Al actualizar la función de #240 en c958668, para cinco días al mes y desvío USD 175–200, la referencia de bruto pasó de 33–41 a 33–44 USD. Es una ilustración de sensibilidad. Las decisiones anteriores se mantienen.

Se contrastaron las reglas públicas de [evaluación LucidFlex](https://support.lucidtrading.com/en/articles/12945790-lucidflex-evaluation-account), [retiros](https://support.lucidtrading.com/en/articles/12945796-lucidflex-payouts) y [FTMO Futures](https://ftmo.com/en/futures/faq/how-do-the-growth-and-pro-products-differ/). Lucid 50K se modela con el adicional de consistencia del 50 %, cinco días de al menos USD 150, ciclo positivo, mínimo USD 500 y hasta mitad de beneficio con tope USD 2.000. El motor de esta rama fija USD 97,60 por evaluación Lucid y USD 119 por mes en Growth. Son supuestos históricos. Growth tiene límite diario blando en la etapa financiada que el preset de esta rama omite. No usar la diferencia entre firmas para contratar sin recalibrar tarifas, límites y condiciones vigentes.

## Reproducción

Desde la raíz de esta rama, con dependencias del repo, M1 y los ocho agregados de flujo disponibles en las rutas indicadas. El ZIP contiene investigación y resultados, necesita el repo para ejecutar el SDK. Los CSV diarios se verifican por SHA-256.

```bash
git fetch origin refs/pull/240/head
git show adbb391a9e3277ddcab309b03a56ffa7f3adde8e:docs/research/cadenas_causales_20261227/SERIES.csv.gz > /tmp/serie.gz
git show adbb391a9e3277ddcab309b03a56ffa7f3adde8e:docs/research/bnf_desviacion_20261227/AMPLITUD.csv.gz > /tmp/ampl.gz
cd docs/research/payout_desc_20261227
export M1_DIR=/tmp/m1 FLUJO_DIR=/tmp/out/out SERIES=/tmp/serie.gz AMPLITUD=/tmp/ampl.gz
python fuentes.py
python cuenta_fuentes.py
python desplazamiento.py
python -m pytest -q test_desc.py test_fuentes.py
```

`FUENTES.csv` guarda los 19 contrastes, `FUENTES_OPS.csv.gz` sus operaciones y controles y `FUENTES_CUENTA.csv` los 104 escenarios, incluidas ambas semillas y los casos con ventaja adicional cero. No se enviaron órdenes ni se modificaron las estrategias de producción.
