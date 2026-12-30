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
