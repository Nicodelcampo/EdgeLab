# Por qué los picos mejoran ORO_MADRUGADA, y dónde no sirven

Estado: EXPLORACION, sólo días DESC, 2026-12-27. Seis explicaciones escritas antes de medir y una predicción escrita antes de probarla (`IDEAS.md`). Miradas: 13 rasgos en el oro, 15 futuros con niveles falsos, 4 rasgos por 6 grupos y 6 horas, y un repaso de energía hecho después de ver el resultado.
Frecuencia: ORO_MADRUGADA tiene 530 operaciones DESC; no se propone ninguna regla nueva.
Lectura en dos preguntas: ¿gana neto? Fuera del oro, no: seguir el movimiento con picos por delante da −0,027 ATR neto en los 12 mercados que decidían. ¿De dónde sale en el oro? De que el movimiento nace dentro de una zona con giros recientes; el pico no empuja al precio.

> **Corregido el mismo día** (`oro_picos_versiones_20261227`): con más versiones de pico y sólo de noche, el efecto bruto sí aparece en otros mercados (+0,049 ATR, t 2,5), pero no paga el costo fuera de oro y plata. Para operar, la respuesta de abajo sigue valiendo.

**Respuesta: no llevar el filtro a otras estrategias.** En el oro marca un tipo de día, no una fuerza que atraiga al precio, y esa explicación falló cuando se la puso a prueba en otros mercados.

## 1. Qué pasa en el oro
Con picos a menos de 0,25 ATR por delante gana +0,132 R; sin ellos, −0,020.

| Explicación | Resultado |
|---|---|
| **Imán** | **No.** En 910.890 casos el precio llega al pico el 33,3 % de las veces y a un nivel falso a igual distancia el 34,7 % (t −19). Al cruzarlo sigue sólo +0,007 ATR más, muy por debajo del costo |
| Ya estaba estirado | No. Fuera del rango de 5 días la regla gana +0,04 a +0,06. La que pierde es otra: dentro del rango, extremo lejos y sin picos, −0,098 (128 ops, t −2,1) |
| Zona muy operada | No. Velas que pasaron por ahí y nodo de volumen no separan cuando se los mide junto con los picos |
| Calma previa | En parte. Ayer angosto y extremo cerca separan casi tanto, y los picos siguen contando junto a cada uno (t de 2 a 4) |
| Stops, costo o un solo lado | No alcanza. Ganan compras y ventas; el costo es igual; hay menos stops (30 contra 50) |

- **La diferencia se hace entre las 08:20 y las 11:00 de Nueva York**, no cuando se cruza el pico (mediana, 03:19).
- El 89 % de las operaciones con picos cruza el más cercano: está a 0,07 ATR. Las que no lo cruzan pierden 0,355. Entrar recién al cruce es una idea, sin validar: esa cuenta elige con el resultado a la vista.

## 2. La predicción falló
La explicación candidata era «mercado comprimido»: giros cerca, extremo cerca y ayer angosto. Debía servir en cualquier regla que siga un movimiento durante horas. Diferencia bruta con el rasgo y sin él, en ATR:

| Rasgo | 12 mercados sin metales (decide) | Metales (ya vistos) | Energía |
|---|---|---|---|
| Picos por delante | +0,011 (t 1,2) | +0,031 (t 2,5) | +0,025 (t 1,4) |
| Los tres juntos | −0,003 (t 0,1) | +0,021 (t 2,4) | +0,049 (t 3,0) |

Hacía falta t de 2 en la primera columna. Índices, bonos y divisas dan cero. Coincide con lo ya medido: en ORB_NQ y RUPTURA_PREVIA no separa, y en SIGUE_FED va al revés.

## 3. Energía, mirada aparte
Es uno de cinco grupos y se miró después, así que vale poco. A las 08:20, petróleo y gas comprimidos dan +0,041 neto (799 ops, t 2,2), pero +0,081 hasta 2015 y +0,021 desde 2016, el tercio más comprimido no es el mejor y a las 09:30 queda en +0,014 (t 0,9). No alcanza para una regla.

## Controles
Los niveles falsos se redondean al tick: sin eso, los reales parecían atraer porque caen justo sobre precios operables. Las señales usan velas cerradas. Contratos ajustados.

## Qué sigue
- No volver a probar picos como filtro en índices, bonos ni divisas.
- Cerrar la pregunta 3 del pendiente de picos: no son imán, frenan un poco y son una seña del tipo de día.

Archivos: `explicar.py`, `iman.py`, `prediccion.py`, `energia.py`; tablas `EXPLICACIONES.csv`, `IMAN.csv`, `PREDICCION.csv`.
