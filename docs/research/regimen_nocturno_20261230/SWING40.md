# ¿Sumar ORB acerca el primer retiro?

EdgeLab · Tanda 40 · Sólo DESC · 46 meses discontinuos de enero de 2020 a septiembre de 2026

**Mantener espera más ruptura como referencia de menor caída. No pagar una evaluación con esta evidencia.** Sumar ORB subió el beneficio y el Sharpe, pero también la caída máxima. En el diagnóstico de tamaños, todos los escenarios con costos adversos y media bruta reducida tuvieron caja media negativa a 90 ruedas.

## Gestión de una única posición Nasdaq

Las dos carteras swing mantienen sus reglas. Se conservan sus posiciones y se evalúan las entradas intradía por orden temporal, priorizando RUPTURA_PREVIA en empate. Una venta puede neutralizar un largo. La admisión reserva espacio para restaurarlo y para cualquier orden de cierre de las patas intradía. Los stops que coinciden en la misma vela se tratan como abiertos al decidir. Se cobran costos por estrategia aunque sus cantidades se compensen. Es una simulación, no un motor conectado al bróker.

| Cartera con espera 38 | Rupturas | ORB | Neto USD | Caída M1 | Sharpe USD | Meses negativos |
|---|---:|---:|---:|---:|---:|---:|
| Referencia con ruptura | 427 | 0 | 26.308 | 3.235 | 2,11 | 11 |
| Admitir ORB hasta cuatro contratos | 426 | 583 | 38.878 | 4.867 | 2,27 | 11 |
| Máximo un MNQ neto | 396 | 369 | 30.795 | 3.838 | 2,14 | 12 |
| ORB sólo si ruptura está libre | 426 | 349 | 29.527 | 4.098 | 1,99 | 15 |

El cambio completo agregó USD 12.570 y conservó 7.419 al excluir las cinco mejores fechas incrementales. La caída M1 creció en USD 1.633. En las diez peores jornadas de la referencia aportó USD 1.453. En 9.999 permutaciones de días dentro de mes, el 8,8 % igualó o superó ese aporte. La peor rueda se mantuvo en −1.297. Con la base 37, sumar ORB llevó el neto de 25.125 a 37.695 y la caída M1 de 3.591 a 5.010. Las dos carteras comparten la mayoría de sus posiciones.

## Escenarios de retiro

Se usó edgelab.propfirm.cuenta y los dos planes Swing de saldo fijo del repositorio. Son supuestos del catálogo, sin verificación comercial actual. Cuenta USD 100.000, precio USD 580, reparto 80 %, dos objetivos 10 % y 5 %, pérdida diaria 5 % y total 10 %. En la configuración para países seleccionados, segunda etapa 6 % y límite diario 3 %. Usar el plan aplicable sólo después de verificarlo. Se computan recompras al romper y USD 20 por unidad de escala para quedar plano al cambiar de fase o cobrar. No hay un tope de presupuesto de recompras.

Porcentaje de caminos con al menos un retiro **y** caja final positiva para espera, ruptura y ORB en el plan de 10 % y 5 %. Caja media después de tarifas, devoluciones y retiros. Cada celda proviene de 10.000 caminos por bloques de diez ruedas con semilla 40.

| Escala | Máximo equivalente | 90 histórico | 90 estrés | Caja 90 estrés | 252 estrés | Recompra 90 estrés |
|---|---:|---:|---:|---:|---:|---:|
| 1× | 4 | 0 % | 0 % | −580 | 0,44 % | 0 % |
| 2× | 8 | 3,38 % | 0,45 % | −575 | 18,36 % | 1,31 % |
| 3× | 12 | 18,18 % | 4,82 % | −511 | 39,24 % | 18,90 % |
| 4× | 16 | 32,25 % | 10,30 % | −402 | 45,35 % | 49,35 % |

En la escala original a 252 ruedas, el resultado histórico aumentó de 0,51 % a 8,74 % al sumar ORB. Bajo estrés pasó de 0,01 % a 0,44 %. La escala 4× bajo estrés a 90 ruedas dejó una mediana de −580 y un percentil 10 de −1.740. Con límite diario de 3 %, a 4× bajo estrés el porcentaje de retiro con caja positiva cayó al 5,62 %, con caja media −1.385 y 81,47 % de recompras. Las escalas superiores son diagnósticos posteriores y exceden el tope de cuatro. No representan un tamaño recomendado.

## Límites y reproducción

Ocho configuraciones iniciales, dos bases y cuatro políticas. El diagnóstico posterior escaló la referencia y la combinación completa. Se suma el PnL por minuto de las posiciones simultáneas y se marca por fecha de Praga, incluyendo días vacíos. El Sharpe anualiza resultados mensuales en dólares. Las marcas diarias no son las del corte a las 15:55 del estudio anterior. Los mínimos de cierre de minuto no capturan todo el recorrido intraminuto. La tensión resta a cada operación el incremento de fricción y la mitad de la media bruta positiva de su regla. No es una predicción.

No se modelan swaps ni precios CFD reales, margen, calendario real de aprobación, restricciones específicas de contraparte ni profundidad. El remuestreo de días puede cortar posiciones y concatenar bloques separados. El simulador cuenta días con variación de saldo o pérdida abierta como aproximación a días operados. La selección de las estrategias usó investigación previa. No hay validación independiente ni garantía de cobro. REP, HOLDOUT y terminal siguen cerrados.

Desde esta carpeta, con el entorno del repo y M1_DIR, ejecutar python gestion40.py y después python escala40.py. CARTERAS40.csv contiene los resultados históricos. ADMISION40.csv.gz registra las decisiones por entrada. DIAS40.csv.gz contiene los netos y mínimos. RETIROS40.csv y ESCALA40.csv contienen las simulaciones. Los planes PLAN40 y PLAN40B separan las decisiones previas de la sensibilidad posterior.
