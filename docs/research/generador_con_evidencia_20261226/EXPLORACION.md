# Un generador de reglas que nace de la evidencia

Estado: EXPLORACION, sólo DESC. Nada confirmado.

**Escrito antes de medir.** Se examina el proceso, no una regla.

1. **Piezas.** Sólo lo que ya mostró algo: comprar una caída de los índices, tener varios días, salir cuando un cierre queda arriba (IBS > 0,7 o 5 sesiones). Doce formas de ver la caída × tres contextos (ninguno,
   VIX sobre su media de 10, precio sobre su media de 200) = 36 reglas. Cada regla es el promedio de tres parámetros vecinos: no se elige ninguno.
2. **Filtro.** En los años de aprendizaje: bruto mayor a 1,5 veces el costo y neto por operación mayor al de comprar cualquier día con la misma salida.
3. **Que no se parezcan.** Se agrega de a una la que más aporta después de descontar lo que ya explica la canasta, con correlación diaria menor a 0,6 con cada una de las elegidas. Hasta 6. Peso por riesgo del aprendizaje.
4. **Examen.** Aprender en unos años y medir en los otros (cuatro cortes), y después aprender en todo DESC 2006–2026 y medir en SPY, MDY, DIA, QQQ e IWM de 1993 a 2005, entrando a la apertura siguiente.

**Sirve si:** (a) afuera le gana a la mediana de 6 reglas al azar de la misma gramática y a usar las 36; (b) el proceso entero repetido con las señales corridas a otras fechas lo iguala menos de 5 de cada 100 veces;
(c) en 1993–2005 gana neto y también después de descontar la suba del mercado; (d) la canasta vale por tres apuestas o más. Si falla (a), alcanza con promediar todas. Si falla (d), la familia es una sola apuesta y
la canasta hay que armarla con otras razones, no con más variantes de esta.

**Segunda parte, escrita antes de medirla.** La unidad pasa a ser la familia: el promedio de sus 36 reglas, sin elegir. Cuatro lógicas (comprar la caída, vender la suba, comprar la suba, vender la caída) por cinco clases
de mercado (índices, metales, energía, bonos, divisas) = 20 familias. Volver: sale cuando un cierre queda del otro lado o a las 5 sesiones. Seguir: sale a las 5 sesiones. Una familia **entra** si en los años de
aprendizaje su bruto supera 1,5 veces el costo y su Sharpe neto es mayor a 0,3. Se compara lo elegido afuera contra sólo comprar la caída en índices. Después se suman las familias que nacen de otra razón
(opciones, Fed, calendario, rupturas, oro y metales), que ya están auditadas pero se eligieron mirando DESC: de ellas sólo se usa cuánto se parecen, no cuánto ganan.

---

## Resultado

**La idea de fondo es correcta: comprar la caída en índices gana de las 36 formas probadas, y no hace falta elegir. Pero las 36 juntas valen por menos de dos apuestas. La canasta decorrelacionada sale de juntar razones
distintas, no variantes de la misma.**

| Criterio escrito antes | Resultado |
|---|---|
| (a) elegir le gana al azar de la gramática y a usar todas | **No.** Afuera: elegidas 1,12 / 0,50 / 0,82 / 0,65 de Sharpe; las 36 promediadas 1,17 / 0,48 / 0,80 / 0,85 |
| (b) el proceso le gana a fechas corridas | **Al borde.** 0,77 contra 0,41 de mediana (p 0,05, 120 corridas) |
| (c) gana en 1993–2005 y sin la suba del mercado | **Sí.** Elegidas 0,57 y 0,35; las 36 promediadas 0,72 y 0,51 |
| (d) vale por tres apuestas o más | **No.** Las 36 valen por 1,6; las elegidas, entre 1,4 y 1,9 |

### Comprar la caída, sin elegir

| | 2006–2026 (ES, NQ, YM, RTY) | 1993–2005 (cinco ETF) |
|---|---:|---:|
| Reglas que ganan, de 36 | 36 | 35 |
| Sharpe del promedio de las 36 | 0,80 | 0,72 |
| Sin la suba del mercado | 0,56 | 0,51 |
| Neto por operación con 0 formas avisando | +0,035 | +0,020 |
| Con 3 a 6 | +0,08 a +0,12 | +0,05 a +0,11 |
| **Con más de 6 de las 12** | **+0,462** | **+0,351** |

Cuantas más formas avisan juntas, más paga, en las dos épocas. El promedio de las 36 tiene la caída más chica (3,7 R contra 4,7 a 10,8 de operar con un mínimo de avisos), aunque arriesga menos por vez.

### La misma gramática en otros mercados

Sólo la caída en índices pasa. Comprar la suba en índices gana en 82 % de las reglas (Sharpe 0,43), menos que comprar cualquier día (0,57). En metales comprar la caída pierde con 93 % de las reglas: ahí la caída sigue.
Venderla hasta que rebote da 0,32 (0,53 desde 2017, nada antes; plata y cobre), pero se agregó después de mirar. Energía, bonos y divisas: nada. Sumar las otras familias que pasaban el filtro empeoró siempre lo de afuera
(0,43 contra 0,87; −0,08 contra 0,34; 0,08 contra 0,56; 0,57 contra 0,63).

### De dónde sale la decorrelación

Correlación por mes entre razones: Fed, calendario, rupturas y oro y metales están entre −0,07 y 0,17 con la caída en índices y entre ellas. Opciones, 0,50 con la caída: es media apuesta. Las 6 valen por 4,3.
Con esa correlación, seis familias que ganen Sharpe 0,3 cada una dan 0,62 juntas; con 0,2, 0,41. Las que no son de caída se eligieron mirando DESC, así que su ganancia de ahí no se usa. La única lectura limpia de una
canasta parecida (15 patas, REP y HOLDOUT) dio 0,46.

## El método que queda: `python -m edgelab aporte`

1. **Escribir la razón**: quién está obligado a operar. Si ya está en `config/familias_razon.json`, es otra variante de esa familia, no una regla nueva.
2. **Generar 6 a 12 formas de ver lo mismo, con parámetros vecinos**, con `armar` y `explorar --todo`.
3. **Juzgar la familia entera** con `aporte <lote>`: paga (bruto 1,5 veces el costo y 70 % de las variantes ganan), aguanta (los cuatro cortes de años) y suma (menos de 0,3 de parecido con cada familia y algo propio).
4. **Operar el promedio**, no la mejor. Peso parejo por razón, no por regla.
5. Confirmar la canasta de razones, no cada pata.

Pasado por las estrategias auditadas, salen como apuesta propia SIGUE_FED, TERCER_VIERNES, ORO_MADRUGADA, TESTIMONIO, PRE_FOMC y ENERGIA_AL_REVES. Las de índices salen como la misma. Los topes 1,5, 70 % y 0,3 son convenciones.

## Tercera parte: reglas propias de cada período (pedido de Nico; escrito antes de medirlo)

Idea: resignar años a cambio de más R por operación, sin sobreajustar. Dos listas de reglas, cada una promedio de tres parámetros vecinos: (1) **caída en índices más específica**: 12 formas por 5 contextos (ninguno,
VIX sobre y bajo su media de 10, precio sobre y bajo su media de 200) y las 66 parejas de formas a la vez, 126 reglas; (2) **todos los mercados**: 12 formas por 4 lógicas por 5 clases, 240 reglas.
Se eligen las 5 con mayor piso (media menos un error estándar, por día de señal, con 15 días o más).

- **Prueba A, ¿especializarse sirve dentro del período?** Tres períodos: 2006–2012, 2013–2019 y 2020 en adelante. Se elige con la mitad de los meses del período y se mide en la otra mitad, 200 repartos.
  Contra: elegir con el resto de los años y sin elegir. Azar: los mismos meses con los años mezclados. **Pasa** si especializarse le gana a elegir con los otros años en 2 de 3 períodos y p < 0,05.
- **Prueba B, ¿se puede hacer en vivo?** Cada año desde 2011 se elige con los últimos 2, 3, 5 u 8 años y se mide en ese año, contra elegir con toda la historia. **Pasa** si le ganan 3 de las 4 ventanas (meseta) en la lista.

### Resultado: específicas por condición sí, por período no

**Prueba A: no pasa.** Neto por día de señal, medido siempre en la mitad que no eligió (caída en índices):

| Período | Prometía adentro | Elegida en el período | Elegida en otros años | Otros años, misma cantidad de meses | Sin elegir |
|---|---:|---:|---:|---:|---:|
| 2006–2012 | +0,49 | +0,13 | +0,43 | +0,21 | +0,15 |
| 2013–2019 | +0,46 | +0,20 | +0,36 | +0,24 | +0,19 |
| 2020 en adelante | +0,39 | +0,12 | +0,30 | +0,20 | +0,15 |

Más de la mitad de lo que promete la regla del período se pierde en los meses de al lado (p 1,00 contra mezclar los años). En todos los mercados tampoco (p 0,74).

**Prueba B: no pasa.** En vivo, 2011–2026: últimos 2 años +0,21, 3 años +0,14, 5 años +0,17, 8 años +0,20, **toda la historia +0,26** (promedio de los años). Desde 2020, 0,08 a 0,14 contra 0,25. En todos los
mercados, −0,08 a +0,06 contra +0,11. Darle más peso a lo reciente tampoco ayuda (Sharpe 0,63; 0,86; 0,86 contra 0,99).

**Lo que sí da más R es pedir dos formas de caída a la vez**, sin elegir ninguna. Esto se miró después y no estaba escrito antes:

| Promedio de todas, sin elegir | Neto 2011–2026 | Sharpe | Neto 1993–2005 | Sharpe |
|---|---:|---:|---:|---:|
| 60 reglas de una sola forma, con contexto | +0,108 | 0,71 | +0,108 | 1,07 |
| **66 parejas de formas** | **+0,181** | **0,93** | **+0,161** | **1,47** |

Las parejas dan 50 a 70 % más por operación en las dos épocas y más R por mes (0,31 contra 0,25; 0,35 contra 0,30), con 1,7 días de señal por mes cada una. Elegir las 5 mejores sube a +0,228 en vivo, pero en los ETF viejos
empata con el promedio (+0,162 contra +0,161): conviene el promedio. El orden de las reglas se parece entre épocas (0,54).

**No responde** por ORB ni RUPTURA_PREVIA: sus datos empiezan en 2018. Ahí «desde 2020» puede tener una causa (opciones que vencen en el día) y no se probó acá.
Miradas en esta parte: 366 reglas, 5 ventanas, 3 pesos.

## Sigue

- Aplicar el método a razones donde hay una sola regla: Fed, calendario y Asia. Ahí falta generar, no en la caída de índices.
- La caída en índices, como una sola pata: el promedio de las 66 parejas, que es más tamaño cuantas más formas avisan juntas.

Reproducir: `generar.py`, `familias.py`, `votos.py`, `periodo.py` y `especificas.py`. Los diarios viejos son de Yahoo (SPY, MDY, DIA, QQQ, IWM y ^VIX) y no se guardan en el repo.
