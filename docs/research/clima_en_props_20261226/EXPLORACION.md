# ¿El clima sirve para operar en cuentas prop? (2026-12-26)

Estado: EXPLORACION, sólo DESC. Nada confirmado.
Frecuencia: 12 a 18 días operados por mes sin filtrar; 8 a 11 sin los días malos.
Lectura en dos preguntas: ¿gana neto? Las estrategias sí, con o sin clima; filtrarlas por clima no agrega nada probado. ¿De dónde sale? De la estrategia, no del clima.

## Respuesta
**No conviene apagar los días de clima malo.** Las 17 estrategias rinden algo más en clima bueno, pero no más de lo que logra un calendario falso, y casi todas siguen ganando en el malo. En una cuenta Lucid Flex 50K, operar menos días baja lo cobrado.

## Números (neto, 1 micro de NQ a precio de hoy)
Diferencia entre clima bueno y malo: +0,028 desvíos por día. El azar llega a +0,094 (percentil 95 de 40 climas falsos); el real le gana al 68 %. A favor, 67 % de las estrategias.

| Canasta y versión | Días/mes | Sharpe | Neto a 12 meses | Pierde | Neto con clima falso |
|---|---:|---:|---:|---:|---:|
| 14 propias, un micro repartido: todos los días | 12,2 | 1,28 | 1.804 USD | 21 % | |
| sin los malos | 8,2 | 1,04 | 1.159 | 36 % | 1.085 |
| nada en malo, doble en bueno | 8,2 | 0,99 | 2.560 | 24 % | 2.174 |
| T+R+Z, un micro cada una: todos los días | 17,6 | 2,08 | 4.273 | 7 % | |
| sin los malos | 11,1 | 1,77 | 2.970 | 11 % | 2.706 |
| nada en malo, doble en bueno | 11,1 | 1,54 | 4.318 | 14 % | 4.212 |

- Desde 2020, lo mismo: el Sharpe baja de 1,20 a 0,88 al sacar los días malos.
- La que más se separa es `ORB_NQ`: 16 USD por día en malo y 88 en bueno (t 1,7). Es la mejor de 17 miradas, así que no alcanza.
- El doble tamaño cobra algo más porque arriesga más, no por el clima: con clima falso pasa casi lo mismo.

## Cómo se midió
El clima de cada día se aprende en los años de la otra paridad y sólo de estrategias que no ganan los mismos días que la medida. Las 14 propias salen de `docs/estrategias/`; T, R y Z, de la serie diaria ya usada para el plan de cuentas. Simulador `rotacion.py` sin cambios, 1.200 caminos, 500 USD de reserva. Se miraron 17 estrategias y 9 combinaciones de canasta y versión.

## En contra
- **Los niveles de la tabla son optimistas:** no cuentan la pérdida dentro del día, y las reglas se eligieron mirando DESC. Sirven para comparar versiones, no para esperar esa plata.
- La primera corrida tenía un error mío: tomaba el resultado en stops como si fuera en rangos e inflaba tres estrategias. Se corrigió con los precios de entrada y salida.
- Varias propias se activan con miedo, que es de lo que está hecho el clima: ahí queda poco para agregar.

Rehacer: `medir.py <props.npz>`, con el archivo que deja `canon_props_intradia_20261225/series.py`.
