# Mejorar las reglas que cobran un exceso: ¿cuánto queda por devolver? (escrito el 2026-12-30, antes de medir)

Pedido de Nico: en vez de buscar reglas nuevas, mejorar las poco trabajadas, algo inestables pero con una ventaja real detrás. Primero intradía.

**Qué reglas.** Cuatro familias que viven de lo mismo: alguien obligado empujó el precio de más y después se devuelve. Todas de día, planas a las 15:55.

| Familia | Quién empujó | Señal (sin cambiar) | Mercados | Desde / hasta dónde fue el empujón |
|---|---|---|---|---|
| CIERRE | los que ajustan posición al cierre | `DEVUELVE` | ES NQ YM RTY | ayer 15:30 a 15:50 |
| SOBREVENTA | los que venden por miedo o por límite de pérdida | `REVERSION_DE_DIA`, `IBS10` o `PANICO`, una sola operación por día y mercado | ES NQ YM RTY | ayer 09:31 a 15:55 |
| ENERGIA | coberturas en días violentos | `AYER_AL_REVES` con `VOLATILIDAD_PROPIA` | CL NG | ayer 09:31 a 15:55 |
| JAPON | el Nikkei se separó del S&P en Tokio | Nikkei menos ES de 19:00 a 02:00, tercio más alto de 250 sesiones | ES NQ YM RTY | lo que se separó; se descuenta lo que el índice ya corrió desde las 02:00 |

**Los cambios, los mismos para las cuatro.** Ninguna regla mira cuánto queda del exceso cuando entra.
1. **QUEDA:** entrar sólo si a las 09:30 se devolvió menos de la mitad. Si la noche ya lo devolvió, el que empujó ya fue compensado y no queda nada que cobrar.
2. **PACIENCIA:** entrar con límite 0,15 rangos en contra, viva hasta las 12:00. El que ofrece liquidez cobra; el que cruza, paga. En IBS ya había sumado (`F-IBS-RETROCESO-FILL-REAL`).
3. **META:** cerrar cuando se devolvió todo (precio de donde salió el empujón). Más allá, la causa se terminó.

**Lo que ya se sabía.** En PÁNICO la parte de noche ya ganada ordenaba un poco (+0,107 contra +0,040, `s2i_reversion_20261224`), así que ahí el cambio 1 no es virgen. JAPON con entrada fija no pasó antes de 2015, con costos viejos y casi sin velas del Nikkei. SOBREVENTA y ENERGIA ya gastaron REP y HOLDOUT con su versión sin cambios.

**Cómo se juzga (sólo DESC, stop de 1 rango en todo).**
- QUEDA pasa si, con las cuatro juntas: las que quedan ganan neto con t de 2 o más, antes y después de 2020; le ganan a las que se sacan con p de 0,05 o menos repartiendo la etiqueta dentro del año; la diferencia tiene el mismo signo en 3 de 4 familias y con cortes de 0,3 y 0,7; y el mismo corte en días sin señal no muestra lo mismo.
- PACIENCIA y META pasan si la diferencia por día contra la original (la que no se llena vale cero) tiene t de 2 o más y va para el mismo lado en 3 de 4 familias.
- Lo que pase se mira en dólares de cuenta contra lo que pide `exige`. Son tres cambios: con tres pruebas el p se lee contra 0,017.

## Segunda vuelta: las que siguen el movimiento (escrita después de ver que la primera falla y antes de medir esta)
La primera vuelta falló entera: las operaciones que ya habían devuelto ganan igual o más.

Las otras poco trabajadas son las seis de `momentum_con_motivo_20261226` (stops frescos, acuerdo, noche atrapada, cierre confirmado, squeeze, imán), con su versión base y sin tocar parámetros. Nunca se les aplicaron las dos palancas que sí separaron en las rupturas del Nasdaq:
4. **PAREJO:** entrar sólo si desde la apertura el precio venía a favor, con movimiento grande y avance sobre recorrido alto (los dos sobre su percentil 60 de 250 sesiones a esa misma hora). Motivo: detrás hay una orden grande partida en pedazos que todavía no terminó. Es la definición de `orden_en_pedazos_20261229` sin la condición de la vela mayor, que ahí sobraba.
5. **CONTEXTO:** entrar sólo con dos de tres (ayer de ida y vuelta, VIX sin salto, noche a favor), igual que ORB_NQ. Sólo en índices. Motivo: el movimiento del día no compite con uno viejo ni con un susto.

**Criterio.** Pasa la palanca que, con las seis juntas: separa con t de 2,2 o más (dos pruebas) y p de 0,025 o menos repartiendo la etiqueta por regla y año; separa antes y después de 2018; va para el mismo lado en 4 de 6 reglas (3 de 5 en índices si una no opera); y lo que queda gana neto con t de 2 o más. En las operaciones de control de esas mismas reglas (sin el motivo) la separación tiene que ser menor: si no, es la palanca sola y ya se sabe que sola no paga.
**Aviso:** CIERRE_CONFIRMADO y ACUERDO_FRESCO ya gastaron REP y HOLDOUT sin palanca (bruto afuera +0,031 y 0,000). Lo que salga es una pista de DESC.

## Tercera vuelta: salir cuando la causa ya cobró (escrita después de ver las dos primeras y antes de medir esta)
Las palancas 4 y 5 no cumplen: PAREJO no separa (t −0,5) y CONTEXTO va bien orientado en 5 de 6 reglas y en las dos épocas, pero con t 1,1.
6. **CORTA:** salir a los 60, 120 o 180 minutos de la entrada en vez de sostener hasta las 15:55. Motivo: el que está obligado opera al principio (la nota de momentum ya decía que casi todo el recorrido llega en la primera hora); lo que sigue agrega riesgo y no ganancia, y a una cuenta prop le importa la ganancia por unidad de riesgo. El costo es el mismo, así que la ganancia bruta que se pierde pesa entera.

Se prueba en las cuatro familias que devuelven y en las seis que siguen, cada regla con la misma salida para todos sus mercados. Se elige dejando un año afuera, una sola salida por mitad (devuelven, siguen), por el t del resultado neto diario.
**Criterio.** Pasa si, en los años que no eligieron, el Sharpe sube 0,2 o más contra la original, la diferencia sale positiva en 95 % de los sorteos por bloques de meses, y sube en más de la mitad de las reglas. Es la última vuelta de esta tanda: si no pasa, se cierra.
