# Optimizar las intradía: salidas, entradas y parámetros (2026-12-28)

Estado: EXPLORACION (sólo DESC; REP y HOLDOUT no se leyeron). Ideas y criterio escritos antes de medir en `IDEAS.md`.

Frecuencia: la de cada regla; ninguna variante que opere más mejoró la calidad.
Lectura en dos preguntas: Pregunta 1, las reglas originales siguen ganando neto desde 2018; ninguna variante les gana en años que no la eligieron. Pregunta 2, lo que parece mejora viene de elegir: +62,8 rangos en los años que eligen, +15,9 (t 1,0) en el año afuera y −39,5 antes de 2018.

**Cuánto se miró:** 3.555 variantes: 119 salidas y 10 entradas sobre 26 tablas de regla y mercado, y 201 cambios de parámetro en 15 reglas. Se elige dejando un año afuera desde 2018.

## Resultado: dejar las reglas como están
| Familia | Elegir dentro | Año afuera | Antes de 2018 |
|---|---|---|---|
| Salidas (stop, objetivo y hora juntos) | +62,8 | +15,9 (t 1,0) | −39,5 |
| Entradas (demorar, confirmar, volver a entrar) | +28,1 | +7,5 (t 0,7) | −10,5 |
| Parámetros de la señal (69 perillas) | +4,4 | −3,3 (t −0,7) | +6,5 |

En rangos medios de 20 días, sumando todas las reglas. Ninguna cumple el criterio escrito antes (t de 2 en el año afuera, más de la mitad de los años y no empeorar antes de 2018).
- **La que más se acercó: E**, sosteniendo hasta el cierre con stop 0,60 (año afuera t 2,1, 7 de 9 años) o volviendo a entrar (t 2,0). Las dos restan antes de 2018 (−7,5 y −1,6). No pasan.
- **Confirmar la entrada en RUPTURA_PREVIA** (entrar sólo si avanza un poco más): +30,1 contra +27,9 desde 2018 y +15,5 contra +13,7 antes, con un 19 % menos de operaciones. En dólares desde 2020 es casi lo mismo (528 contra 512 por mes) y en el año afuera resta 5,1. No alcanza para cambiarla. En ORB_NQ empeora.
- **Volver a entrar** suma tamaño, no calidad.
- **Lo bueno:** las perillas forman mesetas. En T, objetivo, disparo y vecinos se mueven sin romperla; en ORB_NQ, stop de 0,20 a 0,60 da entre +37 y +42. La ganancia no cuelga de un número exacto. Más sensibles: la hora de Som, el umbral y la media de R y el tope de 100 puntos de T si se achica.

## R y Z con stop: un seguro, no una mejora
Un micro cada una, DESC desde 2020. Cuenta Lucid Flex 50K a 12 meses, si queda la mitad de la ventaja, con T al lado.

| Stop en R y Z (rangos) | R+Z por mes | Peor día de R+Z | T+R+Z por mes | Peor día de las tres | La cuenta deja | Pierde |
|---|---|---|---|---|---|---|
| Sin stop (hoy) | 842 | −1.469 | 1.741 | −1.961 | 1.448 | 38 % |
| 0,60 | 779 | −1.184 | 1.678 | −1.284 | 1.628 | 34 % |
| 0,50 | 812 | −988 | 1.711 | −1.141 | 1.723 | 33 % |
| **0,40** | 785 | −791 | 1.684 | −1.177 | 1.787 | 31 % |
| 0,30 | 694 | −626 | 1.593 | −1.130 | 1.659 | 33 % |
| 0,20 | 631 | −490 | 1.530 | −965 | 1.611 | 32 % |

- Entre 0,20 y 0,60 la cuenta mejora siempre: es meseta. Con 0,40 se resigna un 3 % por mes, y el peor momento de R y Z baja de 2.012 a 791 USD.
- Por etapa, a R el stop la ayuda antes de 2020 y le resta desde 2023; a Z le resta en casi todas. Por eso es un seguro.
- El 0,40 se vio en los mismos datos: no está confirmado. Nico aprobó ponerlo en la boleta el 2026-12-28.

## Errores encontrados y cómo quedaron trabados
La primera versión decía que confirmar la entrada en RUPTURA_PREVIA mejoraba con t 2,0 en el año afuera y t 4,4 antes de 2018. **Era falso:** el minuto de entrada estaba corrido uno y se salteaban pérdidas. Al revisar aparecieron otros cinco:
- Franklin, AFLOJA y TARDE dicen que salieron al cierre aunque el stop hubiera saltado antes;
- Som marca velas de cinco minutos;
- C tenía un minuto de más;
- las órdenes se llenaban entre dos ticks;
- le pasé a la cuenta el peor momento con el signo cambiado (la cuenta sin stop parecía dejar 2.801 y deja 1.448).

Todo se repitió corregido; los números de arriba son los buenos. Ahora lo frena el código (K74): `edgelab/sdk/variantes.py` rechaza la tabla, `prueba_neutra` corre cada cambio en doce mercados al azar donde nadie puede ganar, `en_cuenta.cuenta` rechaza el signo cambiado y `tests/test_variantes.py` reproduce los errores y no deja entrar estudios que recorran velas por su cuenta. Los resultados netos ya publicados y lo leído en REP y HOLDOUT no cambian.

**Qué sigue:** no gastar más tiempo en perillas de estas reglas. La mejora que queda está en reglas distintas que acompañen a T+R+Z.
