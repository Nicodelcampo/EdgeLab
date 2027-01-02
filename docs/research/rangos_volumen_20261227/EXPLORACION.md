# Rupturas de rangos con volumen, picos, nodos y VWAP: el efecto existe y no paga el costo

Estado: EXPLORACION, sólo DESC, 2026-12-27. Lista cerrada en `IDEAS.md`. 102.640 combinaciones de rango, mercado, salida y una o dos condiciones.
Frecuencia: 659.787 eventos en 15 futuros; el grupo más filtrado, 1.950.
Lectura en dos preguntas: ¿gana neto? No: las 100 mejores de media historia dan −0,020 ATR en la otra mitad (t −5,5). ¿De dónde sale? Hay una ventaja bruta chica y ordenada, de 0,01 a 0,02 ATR, contra 0,04 de costo.

Movimientos en ATR del día. Ruptura al primer cierre de 5 minutos afuera; la falsa, al volver adentro en 30 minutos.

## 1. Cada idea, sola (rupturas, todos los mercados)

| Idea | Bruto a 2 h | t | Costo |
|---|---|---|---|
| Sin filtro | −0,001 | −0,7 | 0,040 |
| Rango de **bajo** volumen / de alto volumen | +0,003 / −0,004 | 2,5 / −3,6 | 0,038 / 0,041 |
| Vela que rompe con poco / mucho volumen | +0,001 / −0,002 | 1,0 / −1,8 | 0,039 / 0,042 |
| Volumen de esa vela del lado contrario / del lado de la ruptura | −0,000 / +0,001 | −0,2 / 0,7 | 0,040 |
| Absorción detrás / por delante | −0,001 / −0,000 | −1,0 / −0,2 | 0,042 |
| Fakeout: antes barrió el otro lado | +0,004 | 2,6 | 0,039 |
| **Muchos** picos por delante / pocos | +0,005 / −0,008 | 4,5 / −7,1 | 0,040 |
| **Mucha** historia hacia el stop / poca | +0,009 / −0,005 | 6,8 / −4,5 | 0,040 |
| Rango dentro de un **nodo de alto volumen** | +0,007 | 5,2 | 0,040 |
| Hacia el VWAP / alejándose | −0,008 / +0,001 | −5,9 / 0,6 | 0,038 / 0,040 |
| Alejándose, a más de 2 desvíos | +0,002 | 1,2 | 0,041 |

- **Falsa ruptura en contra:** +0,003 (t 4,8) contra 0,038 de costo. Hacia el VWAP da lo mismo que alejándose. Desde más de 2 desvíos, −0,004.
- **Horario:** ninguna franja pasa de +0,005 bruto.
- **Picos hacia el stop en futuros:** al revés que en acciones. Evitarlos empeora la ruptura.

## 2. Juntas
Sumando las seis a favor (picos por delante, historia detrás, nodo, poco volumen en el rango, barrido previo, no ir hacia el VWAP), a la salida larga:

| Condiciones a favor | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|---|
| Bruto | −0,008 | −0,008 | +0,001 | +0,006 | +0,017 | +0,010 | **+0,022** (t 3,1) |
| Costo | 0,039 | 0,041 | 0,040 | 0,040 | 0,039 | 0,039 | 0,037 |

Energía llega a +0,046 con las seis. Esta suma se armó después de ver la tabla de arriba. **Lo que se aprende:** la ruptura que sigue es la que sale de una zona muy operada, en calma y con precio previo alrededor; no la que sale a terreno vacío. Pero mueve la mitad de lo que cuesta.

## 3. Como filtro de lo que ya gana
Se agregó después: los mismos datos sobre 17 reglas con ventaja (`GANADORAS.csv`). 218 comparaciones, 11 con |t| mayor a 2; **por azar se esperan 11**. ORB_NQ y RUPTURA_PREVIA no cambian con ninguno. Lo único que se repite es ORO_MADRUGADA con picos por delante (t 2,7), ya conocido.

## 4. Controles
- Alterando los precios y volúmenes posteriores a la entrada en 117 señales de NQ y GC, ningún filtro cambia (`control.py`).
- Elegir en una mitad y medir en la otra reemplazó a la vara con resultados mezclados: como fuera de la mitad elegida pierde, no hacía falta.
- La absorción es una aproximación con velas de 1 minuto; con ticks sólo se había medido sobre otras reglas. Los tercios usan toda la historia, lo que sólo podría favorecer.

## Qué sigue
No insistir con rupturas de rango en futuros a estos costos. Los picos quedan pendientes, por la forma de detectarlos (`docs/ESTADO_Y_PENDIENTES.md`).
