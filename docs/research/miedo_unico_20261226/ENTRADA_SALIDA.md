# Entrada y salida dentro del contexto de miedo

Estado: EXPLORACION, sólo DESC. Nada confirmado.

**Escrito antes de medir.** La señal (`MIEDO_UNICO`) no se toca: elige la noche. Se prueba **cómo** entrar y salir. Base: 18:30 a 15:55, sin stop. Toda variante se mide por noche de contexto, y la noche en
que no entra vale cero: si no, esperar el precio perfecto parecería gratis. Se compara de a pares contra la base, misma noche.

Entradas: 12 horas; límite más abajo (4 distancias, con y sin entrada de respaldo 09:30); 10 disparadores (retroceso, giro, barrida, rango fallido, ruptura, VWAP, clímax) desde las 18:30, 03:00 y 09:30, con y sin
stop en la estructura; y entrar 03:00, 09:30 o 12:00 sólo si venía ganando o perdiendo. Salidas: 11 horas, 4 stops, 5 objetivos, 6 pares de stop y objetivo, 5 formas de quedarse más días.
Dos contextos: 1 aviso o más (más noches) y 2 o más (más fuerte).

**Mejora** si la diferencia con la base supera lo que da el azar de probar todas (95 %, cambiando el signo de noches enteras). **Pista** si tiene t mayor que 1,5 en las dos mitades de los años, sus vecinas también
mejoran y en EMD va para el mismo lado. Si no, queda la entrada simple. Además: elegida la mejor en una mitad, cuánto da en la otra. Y si la variante mejora igual en noches sin señal, es una mejora
general, no de este contexto.

---

## Resultado: ninguna de las 117 mejora la ganancia

| Contexto | Noches | Base | Mejor diferencia | Lo que da el azar |
|---|---:|---:|---|---:|
| 1 aviso o más | 308 | +0,130 | salir 16:35: +0,010, t 0,9 | t 2,9 |
| 2 o más | 104 | +0,262 | salir 16:35: +0,011, t 0,5 | t 2,9 |

- **Esperar mejor precio cuesta.** Un límite 0,3 más abajo entra el 62 % de las noches y pierde un tercio de la ganancia: las que se escapan son las buenas.
- **Confirmar también.** Rupturas, giros, VWAP y barridas entran más tarde y más caro. Con stop en la estructura, la ganancia desaparece.
- **Quedarse más días** (hasta IBS 0,7) da +0,037 con un aviso (t 0,8) y −0,120 con dos o más. No se sostiene.
- Elegidas las 5 mejores en una mitad de los años, en la otra dan +0,030 y +0,005 (un aviso), y −0,039 y −0,033 (dos o más). No hay nada que elegir.
- La ganancia se junta despacio: con dos avisos, a las 03:00 va +0,05, a las 12:00 +0,14 y al cierre +0,26.

## Lo útil: el stop, por riesgo y no por ganancia

| 2 avisos o más | Neto | Desde 2020 | Peor operación | Mayor caída |
|---|---:|---:|---:|---:|
| Sin stop | +0,262 | +0,239 | −2,84 | 3,47 |
| **Stop 1,0 rango** | +0,238 | +0,242 | **−1,08** | 3,08 |
| Stop 0,75 | +0,218 | +0,225 | −0,83 | 3,45 |
| Stop 0,5 | +0,123 | +0,070 | −0,58 | 5,55 |

Un stop de 1 rango cuesta cerca de 9 % de la ganancia y achica la peor operación a menos de la mitad. Con menos de 0,75 se rompe. Con un solo aviso cuesta más: de +0,130 a +0,097.
Es una descripción sobre los mismos datos, no una mejora probada. No se probó stop que sigue al precio: el motor no lo tiene.

**Decisión:** queda entrar 18:30 y salir 15:55. Para cuentas con límite de pérdida, stop de 1 rango. No seguir buscando entradas ni salidas para esta señal.
