# Mejorar todas las estrategias, una por una (2026-12-27)

Estado: EXPLORACION (sólo DESC; nada confirmado). Ideas escritas antes de medir en `IDEAS.md`.

Frecuencia: la de cada regla; T con 7 causas o más opera unas 4 a 5 veces por mes y C poco más de una.
Lectura en dos preguntas: Pregunta 1, las 19 reglas juntas ganan neto desde 2018 (+0,024 rangos por operación, t 5,0) y casi nada antes (+0,009, t 1,9). Pregunta 2, cambiar el manejo no agrega; juntar causas mejora T y C más de lo que da el azar.

**Cuánto se miró:** 19 reglas por 5 cambios de manejo y un puntaje de 10 causas, en dos etapas; después, 4 niveles de sumar unidad en 17 reglas, 5 de límite en 3, y U1. Elegir antes de 2018, controlar después. Todo en rangos medios de 20 días y neto.

## Qué mejora
| Regla | Cambio | Antes de 2018 | Desde 2018 | Contra azar del mismo año |
|---|---|---|---|---|
| **T** | distinguir los días con 7 causas o más de 10 | a favor (t 1,6) | +0,075 por operación contra +0,025 el resto; con doble tamaño esos días, el t pasa de 3,6 a 4,1 | p 0,02 |
| **C** | operar sólo con 7 causas o más | plano (t 0,4) | +0,069 contra −0,006 el resto; t de 1,0 a 2,9 (85 operaciones) | p 0,02 |
| **Franklin ES** | operar sólo con 7 causas o más | plano (t 0,5) | +0,060 contra −0,016; t 1,5 | p 0,02 |

Son 3 de 19 con p de 0,023 o menos; por azar se esperaba menos de una. Aviso: las cinco causas viejas ya se habían visto en estas reglas, así que la prueba no es virgen.

## Qué no mejora
- **Salir de otra forma** (sostener hasta el cierre, cortar a los 60 minutos si pierde, perder como mucho 0,25): con todas juntas, cero o peor. Cortar temprano resta 0,006 por operación (t −4,0) y achicar la pérdida 0,005 (t −3,7).
- **Entrar con orden límite:** resta 0,013 (t −4,6). Se pierden las que salen derecho, que son las buenas. En Q parecía sumar, pero sólo descarta ganadoras chicas y perdedoras; por operación llenada pierde antes de 2018 y gana después.
- **Sumar otra unidad cuando va 0,15 a favor:** la unidad agregada gana (ORB_NQ +0,065, t 4,0, y también antes de 2018; Som +0,049, t 3,1; R +0,184, t 3,9), pero **es más tamaño, no más calidad**: sumar a la misma hora sin mirar si va ganando da casi lo mismo (+0,023 contra +0,027), y el resultado por riesgo queda igual o baja. Sólo en N, Som y ORB_NQ (ganancia sobre caída de 16 a 20) da algo mejor. Franklin en ES se da vuelta: sumar ahí pierde.
- **ORB_NQ, Som, Franklin NQ, A20, F, N, S, V, R, Q, E, P, O, Z y las dos combinaciones:** el puntaje de causas no las mejora de forma creíble.
- De las causas nuevas, la tendencia de 20 días ayuda desde 2018 (t 2,7) y no antes; «queda recorrido» va al revés en las dos etapas.

## U1 cruzado: apareció el peor momento
- Con los minutos del NQ, en 66 operaciones DESC desde agosto de 2025 (+31,8 puntos, t 4,8): las ganadoras tocan el 22 % de su stop en la mediana y el 79 % en el decil más duro.
- Con ese dato, en Lucid Flex 50K, 12 meses:

| | 1 micro | pierde | 2 micros | pierde |
|---|---|---|---|---|
| Sigue como hasta hoy | +1.734 | 9 % | +4.374 | 1 % |
| Queda la mitad | +195 | 67 % | +1.107 | 26 % |
| Queda el 30 % | −39 | 91 % | +357 | 51 % |

- Achicar el stop la arruina (de +31,8 a entre +6 y +15). Se deja como está.
- Sigue valiendo lo importante: son 16 meses, la regla se eligió en parte de ellos y en el CFD de 2023 a julio de 2025 perdía (−4,2). Con 2 micros, el stop más grande (2.626 USD) supera la caída permitida: haría falta saltear esas operaciones.

## Errores corregidos en el camino
**K74 (2026-12-28):** los cambios de salida y entrada usaron horas mal puestas en ORB_NQ, Franklin, AFLOJA y TARDE. El error favorecía al cambio y aun así nada sumó, así que la conclusión queda; los números por regla de esas cuatro no se citan. Repetido bien en `optimizar_intradia_20261228`.

En los archivos de U1 para NQ, `lado` es el lado de la zona y no el de la operación; mi primera lectura mostraba ganadoras más allá de su stop. La dirección se toma ahora del stop. El resultado publicado no cambia.

**Qué sigue:** T con uno o dos micros según las causas es la mejora con más respaldo, y U1 con dos micros y tope de stop.
