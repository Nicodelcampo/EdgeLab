# Ideas intradía sobre los datos nuevos

Estado: EXPLORACION (sólo DESC A5; no confirma nada). Pedido de Nico, 2026-12-23: estrategias intradía nuevas con los datos recién descargados.

Datos: minutos con precio, spread y volumen ofrecido a cada lado de 41 mercados de Dukascopy (energía, metales, agro, índices europeos, bonos, divisas), 2016 a 2026-09-30 22:00 UTC. Costo: 1,25 veces el spread propio de esa hora más 0,6 puntos básicos.

## Resultado
Ninguna estrategia nueva queda en pie. Hay algo de información, pero vale menos que el costo.

| Prueba | Tamaño | Resultado |
|---|---|---|
| Ideas con causa (apertura, rezagos, fijaciones, desbalance de puntas, spread, sesiones, inventarios, volatilidad) | 40 ideas, 283 variantes, 2.612 combinaciones con mercado | 143 superan al placebo por 2 desvíos antes del costo (por azar, unas 60; no son independientes). Netas con t > 2: 3, menos que por azar |
| Dos patas compensadas | 28 pares, 336 variantes | 16 con t bruto > 2; mejor t neto +0,4 |
| Modelo conjunto (205 rasgos, 18 mercados, 60 y 120 min) | hacia adelante 2019–2026 | correlación 0,003; igual que tres placebos |
| Cartera elegida sólo con años previos, sin costo | 2019–2026 | Sharpe +1,28; placebo −0,05, máximo de 16: +1,04 |
| La misma con medio costo | | −1,70 a −0,77 según el corte |
| La misma con costo real | | −1,89 a −0,20 |
| Entrada con límite a 0,03 y 0,08 ATR, 18 mercados | | −1,83 a −0,74 con costo pasivo |

## Lectura
- La ventaja bruta es real como conjunto, pero ni a mitad de costo es operable. Bajar el costo con órdenes límite no la rescata: el que espera pierde las operaciones que arrancan a favor.
- Volumen ofrecido y spread, nunca usados antes: sin ventaja neta.
- Brent contra WTI es la reversión más clara (t bruto 3,5), pero cuesta unas 6 a 12 veces lo que rinde en estas cotizaciones.
- Para mirar, no para operar: con VIX muy bajo contra VIX a 3 meses (dato de ayer), DAX y Nasdaq suben desde su apertura (t neto 2,8 y 2,4). En los siete mercados juntos rinde cero desde 2021 y es la mejor de 283 variantes.
- Se hicieron 16 placebos por celda corriendo la señal entre 7 y 300 ruedas.

## Límites
- La grilla es precio medio; el llenado de la orden límite es optimista, y aun así no alcanza.
- El algodón, el VIX y los bonos tienen spread demasiado grande en Dukascopy. En futuros el costo es otro y no se midió.
- Las cinco series más viejas no traen volumen por lado.

## Qué sigue
No generar más ideas de este tipo sobre los mismos minutos. Donde el costo pesa menos: menos operaciones con más recorrido por operación, o futuros completos en vez de micros o CFD.
