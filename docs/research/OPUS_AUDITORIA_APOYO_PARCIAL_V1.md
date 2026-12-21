# Auditoría Opus del piloto «apoyo parcial V1» de Astra

Estado: AUDITORIA (2026-12-18). Revisión independiente del piloto de ingeniería de Astra en `runs/evidencia_v1` de su worktree (sin commitear). No se modificó nada de Astra; se copiaron `apoyo.py` y `piloto.py` a una carpeta local ignorada y se repitieron los mismos mundos guardando el p de cada detector.

Frecuencia: no aplica. Son matrices artificiales de 958 sesiones × 20 columnas; no hay operaciones reales.

Lectura en dos preguntas: no aplica (no hay resultado económico). Las preguntas de método:
1. ¿El detector de apoyo parcial encuentra más fuentes plantadas que el máximo individual a igual tasa de falsos?
2. ¿Cuánto de la mejora informada viene de la arquitectura y cuánto del umbral más exigente?

## Identidad

| Archivo (Astra) | SHA256 |
|---|---|
| `apoyo.py` | `ddea4686fb8de83ce28aeaae8efb95f427544c0b259f60c234721e49bb71ee01` |
| `piloto.py` | `5b66e660ff8dac170dae485768cd4658f51c80d7aaf79c04d267bfdca5508b97` |
| `PLAN.md` | `20e0e5b253282475caab38809a1d32cbb6a65b1687398798dd56b9c37867c796` |
| `piloto.jsonl` | `ce555d4e2b0c7bd3fcf055a59df37a5203be55fba0cbc5aa7d0aa1960f7b52b2` |

- **Reproducción exacta:** nulo 162 contra 80 rechazos de 3.000; compartida 391 contra 486 aciertos de 1.000. Coincide con `piloto.jsonl`.
- **Método del reanálisis:** misma `mundo()` y mismas semillas. Para cada mundo y detector se guardan la columna elegida, el p y la condición de mitades. Así se puede comparar a cualquier umbral sin volver a sortear. El umbral a igual tasa de falsos se calibra en los nulos pares y se reporta en los impares (1.500 y 1.500).

## Resultados

Acierto = confirmar una sola columna que sea una de las plantadas (definición de Astra). En porcentaje sobre 1.000 mundos por escenario.

| Escenario | Astra (ref 5 %, apoyo 2,5 %) | Igual α 0,05 | Igual α 0,025 | **Igual tasa de falsos 5 %** | Igual tasa de falsos 2,5 % |
|---|---|---|---|---|---|
| Falsos en nulo simétrico | 5,40 / 2,67 | 5,40 / 4,87 | 2,93 / 2,67 | **3,73 / 5,00** (impares) | 1,47 / 1,73 |
| 4 con señal | 39,1 / 48,6 | 39,1 / 58,2 | 28,0 / 48,6 | **35,9 / 58,2** (224 contra 1) | 22,0 / 41,4 |
| 2 con señal | 25,4 / 18,8 | 25,4 / 25,7 | 18,0 / 18,8 | **22,6 / 25,7** (57 contra 26) | 14,6 / 14,0 |
| 1 con señal | 13,1 / 6,5 | 13,1 / 10,0 | 9,4 / 6,5 | **11,6 / 10,0** (19 contra 35) | 6,6 / 4,1 |
| 4, carga familiar alta | 32,9 / 28,0 | 32,9 / 38,1 | 22,7 / 28,0 | **28,7 / 38,1** (102 contra 8) | 16,3 / 20,5 |
| Falsos en nulo de estrés | 1,2 / 0,9 | — | — | **0,9 / 2,0** | 0,3 / 0,4 |

Cada celda muestra referencia / apoyo. Entre paréntesis van los mundos discordantes, primero los que sólo acierta el apoyo y después los que sólo acierta la referencia. Los umbrales calibrados son p ≤ 0,040 para la referencia y p ≤ 0,050 para el apoyo (al 5 %), y 0,015 para ambos (al 2,5 %).

## Hallazgos

1. **La reducción de falsos informada viene del umbral, no de la arquitectura.** Con α igual, el apoyo da 4,87 % de falsos contra 5,40 %. El «50,6 % menos de falsos» sale de comparar α 0,025 con α 0,05.
2. **La arquitectura es mejor de lo que informó Astra, no peor.** A igual tasa de falsos del 5 %:
   - con 4 columnas con señal gana 22 puntos (36 → 58 %), y la referencia sólo acierta sola en 1 de 1.000 mundos;
   - con 2 con señal empata o gana un poco (23 → 26 %);
   - con carga familiar alta gana 9 puntos;
   - sólo pierde con una única columna con señal: 1,6 puntos (35 contra 19 discordantes, McNemar p ≈ 0,03).

   Las pérdidas de 6,6 puntos en «par» y «aislada» que informó Astra son casi enteras del umbral más exigente.
3. **A diferencia de C y D en Frontera V2, aquí el ranking cambia.** El apoyo elige otra columna en el 10 al 16 % de los mundos. Es una diferencia de arquitectura de verdad, no sólo de cómo se confirma.
4. **El nulo de estrés merece seguimiento.** Con los umbrales calibrados, el apoyo duplica los falsos bajo asimetría y dependencia temporal (2,0 % contra 0,9 %). Sigue debajo del 5 %, pero es la dirección en que fallaría en mercados reales: el apoyo suma ruido común de las hermanas.
5. **Relevancia para el manifiesto V1: chica.** En `candidatos_v1.json` cada familia (misma exposición, sentido y régimen) tiene 2 columnas, ES y NQ. Es el escenario «par», donde el apoyo apenas gana (+3 puntos a igual tasa de falsos). El apoyo rinde con familias de 4 o más: el mismo mecanismo en ES/NQ/YM/RTY, o ventanas emparentadas declaradas como familia antes de mirar.
6. **Supuestos favorables del piloto, sin probar:**
   - la familia se conoce completa y sin errores;
   - el efecto tiene el mismo signo y tamaño en todas las hermanas;
   - la actividad está sincronizada dentro de la familia.

   Falta probar una familia mal declarada, con hermanas de sentido opuesto o sin relación. Ese es el modo de falla real.
7. **Resolución.** Con 199 sorteos el p mínimo es 0,005, como ya dice Astra. Sirve para el 5 % y el 2,5 %, no para 4 en 10.000.

## Recomendación

- **Que Astra siga con su propuesta.** La evidencia a favor de cambiar cómo se combina la evidencia es más fuerte de lo que ella misma informó.
- **El adaptativo V2 se mide contra un único umbral.** Hay que comparar siempre a igual tasa de falsos empírica, calibrada en nulos propios y reportada en otros. Nunca a α distintos ni eligiendo entre detectores después de ver el p (Astra ya mostró que la unión da 5,77 %). Su idea de un máximo conjunto recalibrado por sorteo sobre los paneles base y apoyo es la forma correcta.
- **El terreno está listo en el evaluador V2** (`edgelab/discovery/evaluador_fuentes.py`):
  - `mundo_evaluacion(..., detectores={...})` corre varios detectores sobre las mismas matrices anonimizadas y los adjudica por separado;
  - `familias_anonimas` entrega etiquetas de familia sin nombres, ventanas ni verdad;
  - la interfaz es `f(M, N, familias) -> dict(cols, p, z, elegibles)`.

  `apoyo.comparar` se adapta con una envoltura de pocas líneas. En V1 las familias son de 2, así que el banco realista va a medir el escenario «par», salvo que se agreguen instrumentos o familias más anchas.
- **Antes de llevarlo a datos reales:** probar familias mal declaradas y el nulo de estrés con más sorteos.

## Reproducción

- Copia local: `runs/auditoria_evidencia_v1/` (ignorada por git). Contiene `apoyo.py` y `piloto.py` copiados sin cambios (hashes de arriba) y `reanalisis.py`, que repite `piloto.mundo` y guarda p, columnas y mitades por detector en `reanalisis.json`. Tarda unos 60 s.
- Los archivos de Astra no se publican aquí: son trabajo suyo sin commitear.
