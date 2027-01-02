# ¿El movimiento se hizo con volumen o en el vacío? (2026-12-28)

Estado: EXPLORACION, sólo DESC. Nada confirmado. REP, HOLDOUT y último holdout sin leer.

Frecuencia: ninguna regla queda para operar; las celdas miradas van de 0,7 a 162 operaciones por mes entre todos los mercados.
Lectura en dos preguntas: Pregunta 1, no: 475 de 488 celdas pierden neto y ninguna pasa el azar. Pregunta 2, el volumen informa algo sobre si un movimiento sigue, pero menos que el costo; lo que parecía útil es el tiempo del precio en la zona, y las causas de T ya lo capturan.

**Cuánto se miró:** 488 celdas, más diagnósticos posteriores: 24 vecinas del mediodía, 9 combinaciones y 16 vecinas de «ayer», 24 cortes de operaciones abiertas, 24 de ganancia abierta, 12 de entrada y 3 cruces con las causas. 16 futuros, 2006 a 2026. Control de futuro: 13.500 medidas, ninguna cambia al alterar lo que viene después.

## Por qué así
Los huecos y paredes del perfil ya no pagaban. Acá el volumen no marca niveles: califica un movimiento de horas y se mantiene hasta el cierre, para que el costo pese menos.

## Qué salió
| Idea | Resultado (ATR) | Decisión |
|---|---|---|
| Vacío se devuelve, aceptado sigue (todos los mercados) | bruto de 0,001 a 0,039 contra costo 0,042 | No |
| Índices, mediodía, con volumen y aceptado, sigue | bruto 0,065 (t 3,1; azar 3,7), neto +0,020; desde 2020 +0,071. Sólo ganan 5 de 24 vecinas, a las 12:00 y 12:30 | No |
| Ayer con volumen **y** rango altos, hoy al revés | bruto 0,055 (t 2,3), neto +0,013; desde 2020 +0,008; sin 5 días −0,014 | No |
| Cerrar antes si el precio está en el vacío | Al revés: es cuando más falta ganar | No |
| Entrar sólo con el precio lejos de lo operado | T: +0,025 contra −0,024 (t 2,6) | Ya está en sus causas |

## Qué se aprendió
- **El volumen sí informa.** En 24 de 24 vecinas, exigir volumen y aceptación da más que exigir rango y tiempo. Pero la diferencia es menor que el costo.
- **Ayer: ni el volumen solo (+0,02) ni el rango solo (0,00) se devuelven; los dos juntos sí (+0,055 a +0,076).** Es lo que predicen Campbell, Grossman y Wang. Crece con el tamaño del movimiento (0,03 con 0,3 ATR, 0,09 con 0,8), pero depende de pocos días y no queda nada desde 2020 fuera de los agitados (−0,044).
- **El vacío es bueno para las reglas de tendencia.** En T, R, Z, N, V y Franklin, con el precio lejos de donde se operó, falta ganar más; pegado a la zona operada, falta casi cero. Contar minutos separa igual o mejor que contar volumen, así que no hace falta el volumen (ni el del CFD, que no es real).
- **No agrega a T:** con siete causas o más, T gana igual pegado (+0,042; +0,086 desde 2020). Sin esas causas, en el vacío queda +0,021. No se cambia ninguna regla.

## Papers
**Del repo.** De los 407 documentos de `corpus/ssrn`, los de volumen tratan casi todos de cómo ejecutar al VWAP. Los tres con regla no sirven de prueba: el de volumen 4 veces mayor declara 90 % de aciertos sin costos ni datos nuevos; el de VWAP con ADX dice que no trae resultados; el de VWAP en QQQ ya se midió como banda y tendencia. `literatura/microestructura.md` trae varios papers de medicina por error de búsqueda y casi todas las fichas sin leer.
**De afuera.** [Ruptura del área de valor en el S&P](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=6350238): 6.284 casos, −2,2 ticks, sin ventaja. [Campbell, Grossman y Wang](https://web.mit.edu/wangj/www/pap/CampbellGrossmanWang93.pdf): el volumen alto anticipa devolución diaria, más fuerte antes de 1975. [Llorente y otros](https://doi.org/10.1093/rfs/15.4.1005) y [futuro de Taiwán](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=725665): sigue si el volumen trae información. [Baltussen y otros](https://doi.org/10.1016/j.jfineco.2021.04.029): el día predice la última media hora en más de 60 futuros; [una tesis con datos hasta 2024](https://aaltodoc.aalto.fi/items/1011f043-edd1-4cb2-9694-b1216d77561f) encuentra que casi nada queda después del costo.

## Qué sigue
Con velas M1 el volumen queda cerrado como señal: perfil, vacíos, aceptación y esfuerzo. No probar otras bandas ni horas. Lo único distinto sería volumen firmado con ticks, y lo ya medido ahí tampoco pagó.

Rehacer: `medir.py`, `vecinas.py`, `ayer.py` con la carpeta de matrices; `abiertas.py`, `entrada.py` y `solape.py` necesitan además las operaciones locales, que no se publican.
