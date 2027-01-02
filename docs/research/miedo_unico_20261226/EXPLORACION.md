# Una sola regla de miedo: PÁNICO, PRIMA_QQQ o SKEW25, con el precio bajo la mitad de ayer

Estado: EXPLORACION, sólo DESC. Nada confirmado.

**Escrito antes de medir.** Comprar ES, NQ, YM y RTY a las 18:30 de Nueva York y vender 15:55, sin stop, si avisa al menos una de las tres señales (con sus umbrales de siempre) y el precio está bajo la
mitad del rango de ayer. Una operación por mercado y por noche; se promedian los mercados. 18:30 porque es la hora a la que ya entraba SKEW25.

**Lo que se decide.** PÁNICO sola ya está medida, así que la pregunta es si las opciones agregan. La regla única reemplaza a PÁNICO sólo si se cumplen las cuatro:
1. las noches que agregan las opciones (sin PÁNICO) ganan neto, con t mayor que 1,5, y también desde 2020;
2. el Sharpe mensual de la unión supera al de PÁNICO sola en los mismos meses;
3. le gana al 95 % de las uniones con las señales de opciones corridas en el tiempo;
4. da positivo en EMD, que no eligió ninguna de las tres.

Si las noches agregadas dan neto cero o menos, se descarta. En el medio, no concluye. Se informa también la potencia que tendría en REP, sin leerlo.

---

## Resultado: la regla única gana, pero no reemplaza a PÁNICO

Neto por noche en rangos medios de sesión, 98 meses con las tres señales (2012 a 2025):

| | Noches | Neto | t | Desde 2020 | Desde 2022 | Sharpe mensual |
|---|---:|---:|---:|---:|---:|---:|
| **Regla única** | 308 | +0,138 | 3,4 | +0,112 | +0,035 | 1,29 |
| PÁNICO sola, precio abajo | 84 | **+0,285** | 3,1 | +0,258 | +0,178 | **1,39** |
| Agregadas por las opciones | 241 | +0,087 | 2,0 | +0,071 (t 1,1) | 0,000 | |
| Precio abajo, sin aviso | 515 | −0,033 | −1,3 | −0,068 | −0,061 | |

1. Noches agregadas: ganan (t 2,0), positivas desde 2020 pero con t 1,1, y cero desde 2022. **A medias.**
2. Sharpe de la unión contra PÁNICO: 1,29 contra 1,39 (diferencia entre −0,68 y +0,56 sorteando meses). **No cumple.**
3. Señales de opciones corridas en el tiempo: le gana al 96,0 %. Cumple, justo.
4. EMD, que no eligió nada: +0,146 (129 noches, t 2,1). Cumple, aunque se mueve casi igual que los otros.

**No se cumplen las cuatro: las opciones suman noches, no calidad.**

Lo que sí ordena bien es **cuántos avisos coinciden**: uno +0,076 (216 noches), dos +0,207 (78), tres +0,393 (31). Es una lectura hecha después de ver la tabla. Con dos o más: 104 noches, +0,269,
Sharpe 1,31, parecido a PÁNICO sola. Sirve para decidir tamaño, no como regla nueva.

Potencia en REP si el efecto fuera el de DESC: 77 % la única y 82 % PÁNICO; con la mitad del efecto, 40 % y 43 %. No se leyó.

## Entrada y salida

En `ENTRADA_SALIDA.md`: de 117 variantes, ninguna mejora la ganancia.

## Dos errores propios, corregidos antes de concluir

- La pieza `MIEDO_UNICO` miraba la apertura de la misma vela de las 18:30 en que entra. Lo detectó `python -m edgelab revisar`. Ahora usa el último cierre anterior; cambió una noche de 307 y todo se repitió. El
  estudio `perfil_hondo_20261226` toma el precio de entrada como referencia, con el mismo detalle: afecta a unas 10 de 2.800 sesiones por mercado.
- Al quedarse varios días, una noche salteada por estar ya adentro se contaba como operada.

Verificado aparte: 393 de 393 operaciones de PÁNICO están en su registro (correlación 0,993) y 8 de 8 recalculadas a mano coinciden (`verificar.py`).

Frecuencia: 3,1 noches por mes la regla única; 0,9 PÁNICO sola; 1,1 con dos avisos o más.

Lectura en dos preguntas: (1) ¿gana neto? Sí en DESC, con señales elegidas en esos mismos años. (2) ¿De dónde sale? De la reversión tras miedo; cuanto más miedo coincide, más paga.

Se miraron 12 grupos, 2 horas de entrada, 4 cortes, 4 mercados y 5 formas de juntar avisos, más las 117 variantes por 2 contextos.
