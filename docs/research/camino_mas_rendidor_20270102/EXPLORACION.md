# El camino con más retorno esperado, y qué tocó K88 en cripto (2027-01-02)

Estado: EXPLORACION (sólo DESC; no se abrió ningún bloque sellado). No se compró ni activó nada.

Frecuencia: T+R+Z, unas 22 operaciones por mes; CRIPTO_COMBO rebalancea todos los días.
Lectura en dos preguntas: Pregunta 1, a 66 % de la ventaja de T+R+Z y mitad de la de COMBO, el plan Lucid más HyroTrader deja 2.234 USD de media en 12 meses con 500 puestos y pierde en 0,31. Pregunta 2, sale de T+R+Z: si no tuviera ventaja quedan 117 de media y pierde en 0,62.

Variantes: ninguna regla nueva. 8 caminos ya declarados el 25-dic, por 3 capitales y 4 niveles de ventaja; FC84 medida una vez más.

## K88 en lo ya medido de cripto
| Qué | ¿Recortaba? | Efecto |
|---|---|---|
| CRIPTO_COMBO (original, réplica, cuenta HyroTrader, tope por moneda) | No: calcula con toda la historia y filtra al final | Los 942 días DESC tienen posición, sin un día en cero. Sharpe 1,46 queda igual |
| CM4, flujo comprador, cobro de funding, posiciones abiertas, grupos de monedas | No: filtran los resultados, no los precios | Ninguno |
| FC84 | **Sí** | De 669 a 932 días: Sharpe 2,10 a **1,13** (t 1,85). Los 263 días que faltaban dan −0,20 |
| Ruptura de Nueva York | **Sí** | Ya corregida: +36,0 a +22,9 pb |
| Familia S2I, tercera fuente, criptos en juego, barridos intradía e interdía de Kaggle | Sí, pierden el comienzo de cada tramo | Todas quedaron descartadas; no se rehacen |

FC84 deja de ser candidata: no le gana a COMBO (1,46), que es más simple y ya pasó por HOLDOUT.

## Los caminos con la misma vara
Mismo cálculo del plan del 25-dic (`plan_cuentas_conjunto_20261225`), rehecho; a mitad de ventaja repite lo publicado con 5 % de diferencia como máximo. Lo nuevo es el nivel de T+R+Z: aquel día no estaba leída afuera, y el 28-dic conservó 66 %. COMBO sigue a mitad, porque depende de pocas monedas. «Crecer» es comprar cuentas sólo con lo cobrado.

USD netos a 12 meses, media (lo habitual) y chance de perder:

| Camino | 500 | 1.000 | 2.000 |
|---|---:|---:|---:|
| Capital propio (núcleo) | 56 (53), 0,27 | 113 (105), 0,27 | 226 (210), 0,27 |
| HyroTrader con COMBO | 372 (154), 0,41 | 956 (416), 0,41 | 2.008 (925), 0,40 |
| Lucid con T+R+Z, sin crecer | 1.606 (689), 0,27 | 3.212 (1.379), 0,27 | 6.423 (2.758), 0,27 |
| Lucid con T+R+Z, crecer | 2.076 (526), 0,36 | 4.132 (969), 0,36 | 7.974 (3.115), 0,35 |
| **Lucid más HyroTrader, crecer** | **2.234 (576), 0,31** | 2.601 (669), 0,29 | 5.224 (1.707), 0,30 |
| FTMO con T+R+Z (falta probar el robot) | 1.325 (789), 0,19 | 3.305 (1.971), 0,19 | 6.886 (4.236), 0,18 |
| Las tres, crecer (falta probar el robot) | 3.100 (1.101), 0,19 | 3.911 (1.244), 0,19 | 5.928 (2.074), 0,28 |

Si T+R+Z no tuviera ventaja: Lucid sola con 500 pierde en 0,72 a 0,77; Lucid más HyroTrader, en 0,62.

## Qué se elige
1. **T+R+Z en Lucid Flex 50K, un micro de cada una, más COMBO en una HyroTrader de 10K.** Con 500 USD es lo que más deja de lo que se puede hacer hoy. Desde 1.000, Lucid sola deja más de media y el par pierde menos seguido.
2. **Destrabar FTMO.** Es lo que más suma: con 500 USD lleva la media de 2.234 a 3.100 y la chance de perder de 0,31 a 0,19. El gemelo de C# ya repite 99 a 100 % de las entradas de Python, pero el robot **nunca se corrió en MT5**: está pedido desde el 23-dic en cuatro documentos. Falta el probador de MT5, con fechas anteriores a octubre, en la PC de Nico. Antes hay que arreglar que el archivo de operaciones se borra si el robot se reinicia (`auditoria_seis_agentes_20261224/conexion.md`).
3. Seguir buscando reglas nuevas rinde menos por ahora: de lo medido, ninguna otra suma a la cuenta. Lo que falta es operar lo que ya aguantó.

## Límites
- El plan en sí no es nuevo: las cuentas ya se habían comparado el 25-dic. Acá sólo cambia el nivel de T+R+Z.
- T, R y Z son de un producto comercial y su vendedor vio 2020 a 2026: ni REP ni HOLDOUT son del todo limpios para ellas, y por eso la cuenta no usa el 100 %. Hay que preguntar por escrito a Lucid si lo acepta. FTMO avisa que un robot de terceros usado por muchos puede costar la cuenta.
- Lo habitual es mucho menos que la media: la media la hacen los casos en que se llega a varias cuentas. Los montos a 24 meses están en `CAMINOS.csv` y son un techo.
- Supone que las firmas pagan y no cambian reglas. El precio de Lucid es de terceros.

Herramientas: `fc84_completa.py` y `comparar.py` (usa `flujos.py` y `plan.py` del plan conjunto). Datos: `CAMINOS.csv`.
