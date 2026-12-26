# Matriz de conocimiento de EdgeLab

Estado: EN_CONSTRUCCION · **Prioridad 1 del sistema** (decisión de Nico, 2026-12-22) · capas de estrategias y de precio examinadas; ver «Exámenes»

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
1. Reunir en un formato común las operaciones ya guardadas. HECHO (62 campañas; los controles se excluyen)
2. Panel de estados causales por día y mercado. HECHO
3. Examen: ¿lo aprendido se repite en otros años? HECHO en estrategias, precio y precio × estados. Falta cobertura
4. Comando del CLI. HECHO para la capa de precio: `python -m edgelab matriz`. `--sugerir` propone qué factor probar en qué regla (2026-12-23). Falta ordenar por valor de la información
5. Que `explorar` y `regla_fija` guarden las operaciones de cada corrida y la alimenten solos. PENDIENTE
6. Medir si las pruebas que propone rinden más que las elegidas sin ella. PRIMERA MEDIDA: más que al azar, algo menos que los mejores factores propios de cada regla

## Cómo usarla
`python -m edgelab matriz --sugerir "orb" --mercado NQ` dice qué factor probar en qué regla.
`python -m edgelab matriz --ideas "fin de mes"` busca entre las 121 ideas ya medidas con causa declarada (se combina con `--mercado`).
`python -m edgelab matriz --mercado CL --hora 09:30` muestra el bruto esperado, su error y el costo. `--examen` comprueba si lo aprendido predice los años no vistos. Antes de proponer una idea de sólo precio, mirar si la casilla paga el costo: hoy 40 de 9.147 lo hacen, todas en el DAX, y ninguna con dos errores de margen.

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

## Exámenes (2026-12-22)
Detalle: `docs/research/matriz_examen_20261222/EXPLORACION.md` y `docs/research/matriz_precio_20261222/EXPLORACION.md`.

| Capa | Veredicto | Para qué se usa |
|---|---|---|
| Estrategias, contraídas por familia | Aprobada: menos error que la media cruda en 3 de 3 | ordenar y descartar |
| Estados sobre estrategias | Aprobada, señal muy chica (correlación 0,02–0,03) | sólo sugerir |
| Precio por mercado y hora, contraído hacia sus parientes | Aprobada por poco: error 174,6 contra 178,6 de la media general y 263,2 del dato crudo | saber si hay recorrido contra el costo |
| Precio × estados | **No pasa:** lo mejor de unos años pierde en los otros, casi igual que el calendario corrido | no recomienda nada |
| Relaciones | Orientativa: carteras elegidas 1,0–1,3 contra 0,0–0,7 de sus hermanas al azar, con reglas ya elegidas mirando DESC | armar combinaciones a probar |
| Ideas con causa (121) | Elegir las mejores de unos años pierde en los otros | saber qué ya se probó y descartar |
| Rachas de cada estrategia | **No pasa:** igual que el placebo | no encender por racha |
| Contexto conjunto, ridge | Señal muy chica (correlación 0,05; bruto +0,012 contra +0,002 del placebo), no paga el costo | probar sobre reglas con bruto propio |
| Fábrica evento × señal × ventana (14,1 M celdas) | **No pasa:** igual que el placebo en años no vistos | no ampliar la grilla |
| Cartera de 35 reglas vivas, peso contraído hacia adelante | **No mejora** a T+R+Z en DESC (2,96 contra 3,36); T+R+Z con un cuarto en reglas propias, 3,55 | seguir en papel la versión con un cuarto |
| Ideas con causa en 41 mercados nuevos (40 ideas, 2.612 combinaciones) | Señal bruta por encima del placebo (Sharpe 1,28 contra máximo 1,04), **no paga** ni medio costo | no repetir sobre los mismos minutos; ver `docs/research/datos_nuevos_intradia_20261223/EXPLORACION.md` |
| Modelo conjunto de precio y puntas, 60 y 120 min | **No pasa:** correlación 0,003, igual que el placebo | no usar |
| Libro de razones económicas (parejas) en índices de EE. UU. | **Pasa:** elegidas hacia adelante, Sharpe neto 0,46–0,77 contra 0,05–0,40 del mejor placebo; el mecanismo es caída con miedo caro | regla PÁNICO en seguimiento; ver `docs/research/libro_de_razones_20261223/EXPLORACION.md` |
| Libro de razones en las otras clases | **No pasa** | no repetir con las mismas razones |
| Sugeridor de factores por firma de la regla (985 filas × 33 factores) | **Pasa por poco** para ordenar pruebas: +0,005 de bruto contra −0,003 del placebo, en los dos sentidos. Como estrategia **no pasa** | `matriz --sugerir`; ver `docs/research/factores_transferibles_20261223/EXPLORACION.md` |
| Qué anticipa que una regla sobreviva (446 reglas, años cruzados) | **El bruto sobre el costo:** debajo de 1 sobrevive hasta 10 %; arriba de 3, 34 %. El t casi no ordena | `explorar` corta solo lo que no cubre el costo; ver `docs/research/tasa_de_descubrimiento_20261226/EXPLORACION.md` |
| Red estrategia × estado (`edgelab sinapsis`, en bruto) | **Pasa:** correlación 0,139 contra 0,084 del mejor gemelo; sabe sobre todo de miedo y tendencia. El clima común de los índices pasa en bruto, pero en neto y en cuentas prop **no le gana al azar**. Elegir un filtro por estrategia **no pasa** | decidir dónde buscar; ver `docs/SINAPSIS.md` |
| Cobertura | Sin examinar | — |

**Corrección:** la primera versión mezclaba las corridas de control de la fábrica SQX y un placebo de H3 con estrategias reales. Se sacaron y se repitió el examen: las conclusiones no cambian.
