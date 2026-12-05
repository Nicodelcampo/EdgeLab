# ¿Se puede validar el Mini-Builder de Kaggle como motor, igual que el Builder de SQX? (2026-12-04)

Estado: DISEÑO — sin corrida ni pruebas contadas. Si se implementa, lleva su propio pre-registro (familia hija de `MINI_BUILDER`).
North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.

## Respuesta: sí, y es más barato y más limpio que en SQX
- **El motor** = la grilla fija del Mini-Builder más su regla de selección (top-K por contraste contra placebo en NQ, meses DESC), congelados.
- **Corrida nula** = el mismo motor sobre una serie de precio sintética (bootstrap por bloques de días completos de NQ, que conserva la
  volatilidad intradía y destruye la estructura de más de un día). Un sign-flip de retornos no sirve: el motor tiene que **elegir** sobre
  el nulo, no sólo evaluarse sobre él.
- **Lectura**: las K reglas que eligió cada corrida (real o nula) se evalúan en los meses **REP** reales de NQ (sin mirar), con el motor
  calibrado de la Fase 2 y costos canónicos. Estadístico = mediana del R neto por operación de las K reglas; p = rango de la real entre ≥ 39 nulas.
- Datos ya en Kaggle (`edgelab-nt8-m1-futuros`); se puede repetir en ES y YM para el mismo control de transferencia que en SQX.

## Por qué vale la pena
- Es un **control cruzado** del motor de SQX: otro buscador, otro instrumento, la misma pregunta («¿lo elegido sobre datos reales rinde
  fuera de muestra más que lo elegido sobre ruido?»). Si los dos motores pasan, la señal es de los datos, no de un buscador.
- Al revés que SQX, las 40 corridas son automáticas (≈ 8 h de Kaggle con 5 placebos internos por corrida), sin trabajo manual.

## Antes de pre-registrarlo
- La v2 dio 0/6.930 hipótesis en la prueba por regla: el motor puede tener señal débil a nivel proceso aunque ninguna regla pase sola, que
  es justamente lo que esto mide. Pero el exceso esperado es chico: con K = 30 y ≈ 190 operaciones por regla en REP, hace falta medir la
  potencia con `tools/potencia_previa.py` sobre los R de DESC ya mirados antes de comprometer las 8 h.
- Falta código: generador del nulo por bloques de días en `loader_datos.py` (hoy `generar_nulos_con_tendencia` es para placebos internos)
  y un modo `--corrida-nula <semilla>` en `run_kaggle_mini_builder.py` que guarde las K elegidas.
