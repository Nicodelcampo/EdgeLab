# MINI_BUILDER_TOM_VENTANA: resultado (2026-12-05)

Estado: RESULTADO — EF2. Calibración del constructor en los meses DESC de A5 (REP, HOLDOUT A5 y TERMINAL sin leer).
- Pre-registro: `PREREGISTRO.md`, con 1 prueba en la familia MINI_BUILDER_BLOQUES_NATIVOS.
- Datos crudos: `RESULTADO.json`.
- North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.

## Veredicto: NO_CONCLUYENTE, en la dirección esperada y sin potencia
Fin de mes corregido (`GAT_TOM_VENTANA_LONG`: entrada al cierre del penúltimo día hábil, 4 sesiones de tenencia). Placebo: una sesión
al azar del mismo mes. Unidad: 2 ATR20 de 1 h.

| Índice | n | Exceso sobre el placebo | p |
|---|---|---|---|
| ES | 69 | +0,36 | 0,20 |
| NQ | 69 | +0,28 | 0,25 |
| YM | 69 | +0,20 | 0,32 |
| RTY (desde 2017) | 29 | −0,47 | 0,79 |
| EMD | 69 | +0,03 | 0,49 |

- p_Fisher 0,42; el exceso medio es +0,08 y es positivo en 4 de 5 índices.
- La versión anterior (día −2) daba −0,11 a −0,15 en los mismos índices. Corregir la ventana dio vuelta el signo en ES, NQ y YM, como
  predice el mecanismo. Pero el N no alcanza para separarlo del placebo.

## Por qué falta N: la ventana cruza el mes y A5 es mensual
- Disparó 69 veces por índice en vez de ≈ 123 (uno por mes DESC).
- La ventana termina en el mes siguiente, que es DESC sólo 7 de cada 12 veces; cuando no lo es, la tenencia cruza un hueco y no cuenta.
- Cualquier mecanismo que cruce de un mes al otro pierde así casi la mitad de su N dentro de una partición mensual, y esto pasa en todos
  los bloques A5.
- La potencia previa supuso 123 operaciones por índice; con 69 queda ≈ 0,5.

Diagnóstico de grilla: sin grilla. Operaciones: 69 por índice (RTY 29). Sin stop: la tenencia de 4 sesiones puede cruzar un roll, lo que
es simétrico entre el real y el placebo (K68, declarado).
Episodios: el R por año está en `RESULTADO.json` (`R_por_anio`), con los años positivos por índice.

## Qué cambia
- `GAT_TOM_VENTANA_LONG` queda en el catálogo v3 como **NO_CONCLUYENTE**. No se habilita como bloque calibrado.
- Medirlo bien exige leer las ventanas que cruzan meses no-DESC. Se puede en REP + HOLDOUT A5 una vez por familia, o en forward.
- El constructor sigue con un solo bloque nuevo calibrado: IBS.

Aporte al referente: confirma que el fin de mes del constructor ahora apunta al mecanismo correcto (signo dado vuelta en ES, NQ y YM).
Deja medida una limitación estructural de A5 para mecanismos que cruzan meses, que hay que considerar en el plan de potencia de toda
la materia prima de fin y principio de mes.
