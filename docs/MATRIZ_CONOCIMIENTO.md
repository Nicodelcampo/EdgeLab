# Matriz de conocimiento de EdgeLab

Estado: EN_CONSTRUCCION · **Prioridad 1 del sistema** (decisión de Nico, 2026-12-22) · primera versión sin validar

## Para qué
Hay más combinaciones de las que se pueden probar. La matriz guarda, medido igual para todo, cómo se comportó cada estrategia y cada mercado en cada estado, para que un agente elija la próxima prueba por lo que se sabe y no por intuición. Hasta hoy el repo guardaba el resultado final de cada regla (neto, Sharpe, p), que no dice cuándo gana ni con qué se combina.

## Qué guarda
| Capa | Filas | Columnas |
|---|---|---|
| 1. Estrategias | toda regla con operaciones guardadas, también las que fallaron | estados del mercado conocidos antes de operar |
| 2. Precio | mercado × franja horaria | los mismos estados: sigue, vuelve, cuánto recorre contra el costo |
| 3. Relaciones | pares de estrategias | días en común, correlación, quién gana cuando la otra pierde |
| 4. Cobertura | mercado × horario × mecanismo | cuánto se probó y qué falta |

## Reglas que no se negocian
1. **Sólo DESC.** REP y HOLDOUT nunca entran: si entraran, dejarían de servir para confirmar todo lo que la matriz sugiera.
2. **Los fracasos entran igual que los éxitos.** Sin ellos se aprende de la suerte.
3. **Cada estado se conoce antes de la operación.**
4. **La matriz se examina a sí misma:** lo que aprende en unos años tiene que repetirse en otros mejor que con los estados barajados. La capa que no pase ese examen no se usa para recomendar.
5. **Mirar la matriz cuenta como mirar:** toda sugerencia lleva la cantidad de casillas miradas.
6. Lo que sugiere es una pista; se confirma en datos que no eligieron la regla.

## Orden de trabajo
1. Reunir en un formato común las operaciones ya guardadas. EN CURSO
2. Panel de estados causales por día y mercado. PENDIENTE
3. Examen: ¿lo aprendido se repite en otros años? PENDIENTE. Decide qué capas se usan
4. Comando del CLI que la arma, la consulta y propone pruebas ordenadas por valor esperado. PENDIENTE
5. Que `explorar` y `regla_fija` guarden las operaciones de cada corrida y la alimenten solos. PENDIENTE
6. Medir si las pruebas que propone rinden más que las elegidas sin ella. PENDIENTE

## Qué aprendizaje automático usar (investigado el 2026-12-22)
El problema es chico y ruidoso: cientos de estrategias, un par de miles de días y señales muy débiles. Eso descarta los modelos grandes. Todo lo de abajo entrena en esta PC en minutos y sin GPU.

| Orden | Mecanismo | Para qué | Sustento |
|---:|---|---|---|
| 1 | **Contracción jerárquica** (Bayes empírico por familia, mecanismo y mercado) | estimar cuánto queda de verdad de cada casilla, prestando información entre parientes | Jensen, Kelly y Pedersen (2023); Chen y Velikov (2022). En casa: lo elegido en una sola criba conserva ≈ 0 (`F-CONTRACCION-EMPIRICA-EMBUDO`) |
| 2 | **Regresión ridge conjunta** sobre los estados | cuándo operar cada estrategia | Shen y Xiu (2025): con señales débiles ridge le gana a predecir cero y lasso no; Lehnherr, Mehta y Nagel (2025): la contracción es lo que hace servir al timing |
| 3 | **Valor de la información** (y muestreo de Thompson) | elegir la próxima prueba: chance de que sirva × lo que aporta ÷ lo que cuesta | diseño bayesiano de experimentos; se puede unir a LORD++ con pesos previos fijados antes (Ramdas y otros, 2017) |
| 4 | **Vecinos parecidos** sobre los estados | «¿qué pasó en los días más parecidos a hoy?» | un trabajo a favor con factores de acciones; en casa el voto KNN no transfirió (`F-KNN-VOTO-NO-TRANSFIERE`): sólo si pasa el examen |
| 5 | **Random forest** muy podado | interacciones entre estados | en Shen y Xiu, mejor que el boosting con señales débiles |

**No por ahora:** boosting, lasso, redes profundas y aprendizaje por refuerzo (con tan pocos datos memorizan). TabPFN, modelo tabular ya entrenado, queda como comparación posible: es fuerte en tablas chicas, pero un preprint de 2026 lo encuentra demasiado confiado en series financieras; antes hay que revisar su licencia.

**El agente de IA** no predice precios. Lee la matriz y las estimaciones ya contraídas, propone mecanismos y arma fichas. Los números los ponen los modelos de arriba y cada propuesta queda registrada con su pronóstico, para medir después si acertó. No hace falta entrenar un modelo de lenguaje.

**Vara:** ningún modelo entra si no le gana, en años que no vio, a no predecir nada y a los mismos estados con el calendario corrido.

Fuentes: doi 10.1111/jofi.13249 · 10.1017/S0022109022000874 · 10.3386/w33421 · 10.1080/0015198X.2025.2474385 · arXiv 1710.00499 · 10.1038/s41586-024-08328-6 · 10.5281/zenodo.23506853. Leídos en resumen y extractos, no completos.

## Primer examen (2026-12-22)
Detalle: `docs/research/matriz_examen_20261222/EXPLORACION.md`.
- **Aprobada para ordenar y descartar:** estimar cada estrategia contraída por familia (menos error que la media cruda en 3 de 3 pruebas).
- **Aprobada sólo para sugerir:** estados del mercado, con vecinos parecidos o random forest (correlación 0,02–0,03; mejor que el calendario corrido en 3 de 3). Los vecinos parecidos suben al segundo lugar; ridge quedó más flojo de lo esperado.
- **Sin examinar:** precio × estados, relaciones y cobertura.
