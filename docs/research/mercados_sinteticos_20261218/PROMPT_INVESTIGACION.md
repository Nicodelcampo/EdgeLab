# Prompt de investigación profunda: mercados sintéticos para descubrir ventajas

Estado: LISTO PARA USAR (2026-12-18). Pegar completo en una herramienta de investigación profunda (Gemini, ChatGPT o Claude Deep Research).

---

## Contexto

Trabajo en un laboratorio cuantitativo personal que busca ventajas de trading netas de costos, válidas fuera de muestra y ejecutables en cuentas prop de futuros intradía. Los datos son M1 de 14 futuros CME (ES, NQ, YM, RTY, GC, CL, 6E y otros) desde 2006, más ticks y libro L2 en algunos mercados. La partición temporal es intercalada: 7 meses de desarrollo, 2 de réplica y 3 sellados. Las ventajas reales que encontramos son chicas: entre 0,05 y 0,15 desvíos de la sesión por operación neta, con 4 a 20 operaciones por mes. Con esos tamaños, la historia real no alcanza para que el motor de búsqueda distinga ventaja de ruido.

Queremos construir **mercados artificiales que imiten al real**, con ventajas plantadas de tamaño conocido. Sirven para medir y mejorar el motor de descubrimiento con muchísimo más N (potencia, falsos positivos, sesgos) y, eventualmente, para entrenar detectores aprendidos, de forma análoga a cómo se usan datos sintéticos para entrenar modelos de IA.

El riesgo central es que el motor aprenda a encontrar ventajas *del simulador* y no las del mercado real. La ventaja artificial tiene que descubrirse por el mismo camino que una real.

## Preguntas (responder todas, con fuentes)

1. **Generación de mercados sintéticos realistas en frecuencia intradía:**
   - Comparar bootstrap por bloques y estacionario (incluido el remuestreo de sesiones enteras multi-mercado), modelos paramétricos (GARCH con saltos, Hawkes, cambio de régimen de Markov, volatilidad rugosa), modelos basados en agentes (ABIDES y similares) y generativos profundos (QuantGAN, TimeGAN, Sig-Wasserstein GAN, modelos de difusión para series y para libro de órdenes).
   - Para cada uno: qué hechos estilizados reproduce (Cont 2001: colas, agrupamiento de volatilidad, efecto apalancamiento, perfil intradía en U, huecos nocturnos, correlación entre mercados), costo de cómputo, y si sirve para M1 multi-mercado con 15–20 años.
2. **Cómo medir el parecido:**
   - métricas de fidelidad: puntaje discriminativo, entrenar en sintético y probar en real (TSTR), distancias de distribución, firma o signature, pruebas de hechos estilizados;
   - cuál predice mejor que *un detector de ventajas* se comporte igual en ambos mundos. Busco evidencia de que fidelidad estadística no implica fidelidad para la tarea.
3. **Plantar ventajas como mecanismos y no como reglas:**
   - literatura sobre inyectar señal en datos sintéticos de mercado: tilting exponencial, procesos de inventario o liquidez, flujos programados;
   - cómo lograr que la señal plantada deje las mismas huellas indirectas que una real;
   - cómo evitar que el plantado sea más fácil de detectar que lo real.
4. **Sim-to-real:**
   - aleatorización del dominio, inferencia basada en simulación (SBI, inferencia amortizada), calibración de simuladores contra datos reales (método de momentos simulado, ABC);
   - qué funcionó en robótica, epidemiología, física y finanzas;
   - cómo se valida que un sistema entrenado en simulación transfiere.
5. **Más sensibilidad para efectos chicos sin más falsos positivos:**
   - estimación jerárquica o encogimiento entre mercados y épocas;
   - N efectivo con dependencia;
   - variables de control y reducción de varianza (CUPED, diferencias pareadas);
   - FDR ponderado por priors (BH ponderado, LORD/SAFFRON, e-valores);
   - model-X knockoffs y copias sintéticas para controlar FDR;
   - umbrales calibrados con nulos simulados;
   - qué combinación da más potencia en el rango de 0,05–0,15 desvíos.
6. **Sobreajuste de la búsqueda:**
   - Bailey y López de Prado (PBO, Sharpe deflactado, CSCV);
   - López de Prado sobre datos sintéticos para backtesting y elegir reglas de salida (procesos Ornstein-Uhlenbeck);
   - Harvey, Liu y Zhu sobre factor zoo y múltiples pruebas;
   - cómo usan bancos sintéticos los fondos cuantitativos o la academia para medir su proceso de investigación, y no sólo sus estrategias.
7. **Colapso por datos sintéticos:**
   - qué dice la literatura de IA sobre entrenar con datos generados (colapso del modelo, pérdida de colas);
   - qué protecciones se usan (mezclar con real, anclar en controles reales, filtrar);
   - cómo se traduce eso a mercados.
8. **Controles positivos reales:** ejemplos de anomalías conocidas que sirven para validar un motor de descubrimiento, como efecto fin de mes, deriva previa a la Fed, reversión tras IBS bajo y deriva nocturna en índices. ¿Su tamaño publicado coincide con el tamaño en futuros intradía recientes?

## Formato de la respuesta

- Un resumen de 10 líneas con la arquitectura recomendada para nuestro caso (M1 multi-mercado, ventajas chicas, potencia baja).
- Una tabla comparativa de métodos de generación: realismo, costo y riesgo de sesgo para el detector.
- Un protocolo paso a paso para validar que el banco sintético es útil para el detector real, con criterios numéricos de aceptación.
- Una lista de 5–10 métodos estadísticos para ganar sensibilidad, ordenados por ganancia esperada y riesgo de falsos positivos.
- Las referencias con link: papers primero, después repositorios de código abiertos (Python).
- Separar lo que está establecido de lo especulativo. Si no hay evidencia, decirlo.

## Restricciones

- No proponer usar los datos de réplica ni los sellados para calibrar el simulador.
- No recomendar operaciones ni dar consejo de inversión: es diseño de método.
- Preferir métodos implementables en Python con numpy, pandas y numba, en una PC de 16 GB, o en notebooks de Kaggle.
