# Payout temprano en futuros con datos de descubrimiento

Estado: EXPLORACION. Peso real cero. Trabajo local sobre 7aed5ea43. No se abrió REP, HOLDOUT ni TERMINAL para generar señales ni resultados. Las pruebas anteriores de una familia no se reinician por cambiar el stop.

**Decisión.** Mantener en papel ORB_NQ, TERCER_VIERNES, TESTIMONIO y BCE_SIGUE. No comprar evaluaciones a partir de esta prueba. El objetivo de corto plazo todavía queda lejos. La mediana de la primera solicitud simulada entre quienes cobran dentro del año ronda 133 sesiones con la canasta de cuatro al 50 % de ventaja y el plan Flex50_50. El modelo no incluye demoras entre aprobación y transferencia.

## Aporte a la cuenta

Escenarios, no predicciones. Dos semillas de 4.000 caminos, mismos días para todas las patas, bloques de cinco sesiones de descubrimiento, 969 fechas de calendario CME desde 2020. Un contrato por señal. Si el mismo contrato recibe dos estrategias, tiene prioridad la primera que entra ese día. USD 500 de reserva con recompras, precio supuesto USD 97,60 y consistencia 50 % en evaluación según la configuración del repo. Las cuotas y reglas comerciales deben comprobarse antes de comprar. Se cobra apenas el motor lo permite. Se cuenta cada camino, incluidos aquellos que nunca cobran. Aproximadamente 63 sesiones equivalen a 90 días corridos.

Se reduce la media neta positiva de cada pata al porcentaje supuesto sin reducir su dispersión. Las muestras no son resultados independientes de validación. La suma de mínimos de cada operación es conservadora en días con varias. Los mínimos se obtienen de M1. No representa la secuencia exacta de fills, latencia ni riesgo de rechazo. La base se homogeneiza al último precio de referencia en DESC para estimar el tamaño actual. Las patas nuevas usan precios históricos. En la base coinciden las 665 entradas con M1. Las sesiones sin señales se incluyen como ceros.

| Canasta al 50 % de ventaja | Cobra en 63 sesiones | En 252 | Pierde dinero a 252 |
|---|---:|---:|---:|
| ORB | 2,96 % | 54,22 % | 47,28 % |
| Cuatro | 5,19 % | 62,48 % | 40,39 % |
| Cuatro + dos variantes de crudo con prioridad única | 5,75 % | 63,34 % | 40,00 % |
| Cuatro + 6J con stop | 6,4 % | 66,7 % | 36,7 % |

Con 25 % de la ventaja, la base pierde dinero en 55,1 % de caminos y con yen en 53,7 %. Si el crudo agrega cero ventaja a la base al 50 %, las dos variantes aún elevan los cobros tempranos a 5,56 % pero la probabilidad de pérdida anual aumenta a 41,7 %. Ganar rapidez por mayor dispersión no acredita un edge. En la base al 50 % el plan FTMO Futures Growth modelado en el repo cobra en 63 sesiones en 1,51 % y Flex estándar en 3,70 %. FTMO de CFD de dos fases no entra en esta comparación.

## Búsqueda y controles

- M1. 16 mercados por cuatro reglas fijas, 63 con operaciones, NG fin de mes sin observaciones por exclusión de roll. 27.019 observaciones de reglas, con días compartidos. Ventanas de roll completas excluidas, especialmente restrictivas para CL. Se requieren barras a las horas de referencia y salida, lo que puede sesgar días incompletos. El par EMD/HG es exploratorio y no tiene justificación económica sólida. Costo de los micros sobre señales del contrato grande. El historial anterior al lanzamiento de los micros es una aproximación. No reemplaza una prueba con cotizaciones propias del micro.
- Crudo. Una entrada por sesión con un MCL, 11:06 a 14:21 Nueva York. El nombre inventario describe una reversión de precio, no un dato de reservas EIA. En 231 casos, +8,73 USD por operación contra +3,76 del control. Continuidad, 296 casos, +7,21 contra +1,35. Ambas cubren costo adverso y un minuto de demora. Sólo 8 de 19 años de inventario positivos. Desde 2025 la continuidad pierde 18,14 USD por operación en 24 casos. Los t de 1,58 y 1,53 son descriptivos y no justifican validación tras 64 intentos. Los intervalos de CRUDO.csv remuestrean años y no corrigen selección. Desde 2020 las dos reglas comparten 27 fechas y suman 72 días fuera de la canasta. La combinación posterior da prioridad a inventario. No son dos apuestas independientes.
- Nocturnas. Tres hipótesis y un stop adicional de USD 240 por hipótesis. Con el historial restringido se reinicia el promedio de rango tras saltos de más de cinco días. El yen usa el calendario bancario japonés, no la versión sin feriados. Hay 60 ocasiones desde 2020, con costos de 6J. Es una familia ya expuesta, necesita datos nuevos. La plata tiene sólo 15 ocasiones recientes, tres ganancias explican más que todo el saldo y el peor momento sin stop supera USD 2.200 de pérdida. Se descarta.
- Flujo. Ocho instrumentos y dos cruces. Sólo sesiones aprobadas por RESOLVER v2. Tres resultados positivos con costo adverso, oro con 27 eventos y los cruces de índices con 7 y 14. Sin potencia suficiente. No se añadieron.
- Los resultados de selección se resumen en M1.csv. Los vectores en M1_OPS.csv.gz sirven para análisis de estados de mercado. PLAZOS.csv contiene 21, 30, 42, 60, 63, 90 y 252 sesiones, no días corridos. APORTE.csv y CRUDO_CUENTA.csv detallan las sensibilidades. Las reglas consumidas se mantienen fuera de una segunda lectura. Sin pruebas reales de NT8 o MT5. La copia de NinjaScript sólo permite modo histórico, un contrato y stops gestionados desde la entrada. No se compiló.

## Reproducción
Desde esta carpeta, en un checkout completo de EdgeLab, instalar numpy, pandas, numba, pyarrow, pandas_market_calendars y pytest. Configurar M1_DIR con los archivos originales de edgelab-nt8-m1-futuros y edgelab-nt8-m1-6j-nkd. FLUJO_DIR apunta al directorio out del kernel privado nicobuttaro/edgelab-flujo-desc-90d. Ejecutar en orden:

    python evaluar.py
    python flujos_desc.py
    python aporte.py
    python m1.py
    python crudo.py
    python flujo.py
    python -m pytest -q test_desc.py

Los archivos de datos originales deben mantenerse fuera del repositorio.

## Tanda 10 · Memoria del vacío

Dos definiciones de reentrada, cuatro desenlaces previos, tres comparaciones de esfuerzo y una agrupación posterior de cruce con rechazo profundo. 139 resúmenes superpuestos, cero estrategias nominadas. Segunda señal +0,597 anchos en 62 fechas tras contacto profundo o cruce. Siguientes +0,031. Explorar recuperación por densidad frontal y permanencia. Ver [memoria](MEMORIA_DESC.md).

## Tanda 11 · Densidad y recuperación

Tres niveles frontales, dos controles pareados y cuatro contextos de dirección. Después se examinaron 23 celdas de densidad ocupadas y tres extensiones. 248 resúmenes superpuestos, cero estrategias nominadas. La franja de 0,50 a 0,75 frente a pared cambia de signo según la mañana. Probar desplazamientos del perfil antes de ampliar. Ver [informe](DENSIDAD_DESC.md).

## Tanda 12 · Sensibilidad al origen

Tres ramas por tres posiciones de perfil y una unión de reversión con control horario. Dos ramas cambian de signo y la unión pierde USD 1,36 netos por micro reciente. No seleccionar origen. Próxima hipótesis con ventanas centradas en el precio observado. Ver [informe](ORIGEN_DESC.md).

## Tanda 13 · Tensión de opciones

Cuatro filtros en tres mercados y dos agrupaciones posteriores. VIX previo mayor a 22 deja 321 operaciones, 21 meses sin actividad y 97,7 operaciones proyectadas. Sin nominación. Ver [fuentes, costos y concentración](CBOE_DESC.md).

## Tanda 14 · Transferencia de volatilidad

405 comparaciones en cada época, seis complementos de cartera y sensibilidad del tamaño de cierre. Ninguna pasa BH. Priorizar en papel Nasdaq de 15:02 a 15:55 bajo tensión diaria si está libre. El filtro falla en el tramo anterior y depende del control. Sin nominaciones. Ver [transferencia](TRANSFERENCIA_DESC.md).

## Tanda 15 · Mecanismo del cierre

Cinco factores, dos comparaciones emparejadas, cambio de calendario, dos rezagos de QQQ, cinco variantes de cartera. La mejora ya estaba antes de octubre de 2022. Las ventas contribuyen más. El ajuste selectivo sube la media y pierde el piso de frecuencia. Mantener sólo en papel el cierre original. Ver [informe](CIERRE_DESC.md).

## Tanda 16 · Presión vendedora y compras rezagadas

Cinco factores primarios de venta, ninguno supera BH. Seguimiento posterior de cinco variantes. Filtrar sólo compras rezagadas alcanza cuatro operaciones por mes y cambia poco el cobro. Se aislaron tres sesiones de octubre de 2020 por posible anomalía de reloj. Ver [informe](PRESION_DESC.md). Sin nominación.
