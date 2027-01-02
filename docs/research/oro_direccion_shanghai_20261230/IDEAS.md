# ¿Qué decide para dónde va el oro cuando explota el volumen en Shanghái? (2026-12-30)

Escrito y subido antes de medir. Sólo DESC, GC desde 2009. Lo pidió Nico: medir muchos factores, con datos que ya están y con nuevos.

**Qué se puede cobrar.** En los 5 minutos que siguen a las 05:30 UTC (02:30 de Argentina) el oro recorre 0,028 rangos y operarlo cuesta 0,034: ni acertando siempre alcanza. Hay que predecir dos horas o más. Acierto mínimo para empatar: 64 % a 120 minutos y 57 % hasta las 08:15 de Nueva York. Con el oro de 2023 en adelante el costo pesa 0,020 y el mínimo baja.

**Tres momentos para decidir:** justo antes de las 02:30; seis minutos después, ya visto el salto; y justo antes de las 22:00, la apertura de la mañana. **Dos salidas:** a los 120 minutos y a las 08:15 de Nueva York.

**Factores: unos 300 por momento.**
- Lo que hicieron 15 mercados en ocho ventanas de 5 a 240 minutos, la noche, el día previo y 5 y 20 días.
- Volumen de oro con el signo del precio, lugar en el rango y distancia a los extremos de ayer.
- El salto mismo: tamaño, volumen y si plata, cobre y divisas lo acompañan.
- **Nuevo:** futuros de oro, plata y cobre de Shanghái, precio de referencia de su bolsa (la prima china del mismo día), yuan, feriados chinos y tasa real de EE. UU.
- Oro del fondo GLD, posiciones de fondos y productores, VIX, día de la semana y mes.

Cada uno se cruza con 22 estados altos o bajos (volatilidad, volumen, prima, tasa real y otros). Son de 11.000 a 14.000 por momento, unas 76.000 pruebas con las dos salidas.

**Contado antes de medir:** 2.518 días. Ninguna fila cambia si se alteran precios y volúmenes desde la decisión (0 de 18 días probados).

## Ocho con motivo y signo escrito
| Factor | Motivo | Signo |
|---|---|---|
| Prima china de esta mañana | el chino paga de más: hay demanda local | sigue |
| Prima china de ayer a la tarde | lo mismo, un día antes | sigue |
| Oro desde la referencia de la mañana | lo que corrió sin que Shanghái pudiera ajustar | sigue |
| Volumen firmado de las dos horas previas | alguien grande está comprando o vendiendo | sigue |
| Yuan más débil en 5 días | el ahorrista chino se cubre con oro | sube |
| Interés abierto en Shanghái con el signo del día | entró plata nueva, no cierre de posiciones | sigue |
| Toneladas que entraron a GLD | el fondo tarda en completar la compra | sube |
| Tasa real de 10 años que subió ayer | el oro no paga interés | baja |

## Criterio
1. **El conjunto:** ¿hay más factores con t mayor que 3 que por azar? ¿Lo elegido en años impares sirve en los pares y al revés? El azar se mide corriendo el resultado en el tiempo.
2. **Uno sin motivo** pasa si su t supera el tope del azar entre todos los de su momento (p de 0,01 o menos, porque hay seis tablas) y gana neto en las dos mitades y desde 2020.
3. **Uno con motivo** pasa con t de 2,7 o más, el signo escrito y el mismo signo en las dos mitades y desde 2020.

Lo que pase se vuelve regla con stop y se mide contra su control. No se abre REP ni HOLDOUT.

## Segunda vuelta (escrita después de la primera tabla y antes de medir esto)
La primera vuelta encontró información real: de las 02:30 a las 08:15 de Nueva York pasan de t 3 204 factores contra 27 por azar, y lo elegido en una mitad de los años conserva en la otra (p 0,017). Pasan el criterio tres:
- **R1:** seguir lo que corrió el oro en los 90 minutos previos si ayer hubo mucho volumen de plata en Shanghái (t 4,8).
- **R2:** a las 22:00, seguir la prima china de ayer a la tarde si el oro viene moviéndose mucho; salir a los 120 minutos (t 5,1).
- **R3:** seguir lo que corrió el oro desde la referencia de la mañana en Shanghái (con motivo, t 3,0).

Se agrega **R4** porque aparece en muchas filas: ir al revés de lo que hicieron las acciones de EE. UU. en la noche (ES desde las 18). Motivo: si las acciones caen de noche, el que busca refugio compra oro.

**Qué se mide, en `reglas.py`:** se opera cuando el factor está en la mitad más fuerte de sus 250 días previos, con stop de 0,5 rangos y costo.
1. Las cuatro como reglas, en dólares y con la vara de la cuenta.
2. La misma regla decidida a otras horas: si da igual, no es del salto de volumen.
3. Sin los diez mejores días.
4. Todos los factores juntos: un modelo lineal que aprende sólo con años anteriores y se prueba año por año desde 2014, contra 200 corridas con el resultado corrido en el tiempo.
5. R1 + R3 + R4 votando: se opera si dos o más coinciden y ninguna se opone.

Pasa a candidata la que gane neto con t de 2 o más, en las dos mitades y desde 2020, gane a su control y siga ganando sin los diez mejores días. R1, R2 y R4 se eligieron mirando estos mismos datos: su t está inflado y sólo REP podría confirmarlas.
