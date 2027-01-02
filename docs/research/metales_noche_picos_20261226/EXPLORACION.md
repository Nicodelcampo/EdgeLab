# Metales de noche: los picos sirven, las rupturas no

Estado: EXPLORACION, sólo días DESC, 2026-12-26. Lista cerrada en `IDEAS.md`; 1.367 variantes de noche, 216 más los 24 cortes sobre ORO_MADRUGADA y una lectura congelada en platino y paladio (`LECTURA.md`).
Frecuencia: ORO_MADRUGADA pasa de 4,1 a 3,0 operaciones por mes con el filtro nuevo.
Lectura en dos preguntas: ¿gana neto? ORO_MADRUGADA con el filtro, +0,123 ATR por operación (t 4,1), elegido en los mismos datos; las rupturas de noche, no. ¿De dónde sale? De no operar cuando el oro ya salió a terreno sin picos después de un día agitado.

## 1. Lo que apareció: ORO_MADRUGADA con picos por delante
La regla sigue lo que hizo Asia, desde las 15:05 de Shanghái hasta las 16:30 de Nueva York. Sola da +0,056 (530 operaciones, t 2,2). «Picos por delante»: giros de velas de 15 minutos de hoy y de las 5 sesiones previas, del lado hacia donde va la operación, a menos de un cuarto de ATR.

| Reparto 50/50 (*k* = 8, 0,25 ATR) | Ops | Neto | t | Años impares | Años pares | Desde 2020 |
|---|---|---|---|---|---|---|
| Hay picos por delante | 265 | **+0,132** | 3,5 | +0,119 | +0,145 | +0,194 |
| No hay | 265 | −0,020 | −0,6 | −0,019 | −0,020 | +0,022 |

- **No depende del parámetro:** en los 24 puntajes probados (*k* 2, 4 y 8; cuatro distancias; suma o cantidad) «hay» gana más que «no hay», de +0,08 a +0,15 contra −0,02 a +0,03.
- **No es lo mismo que «ayer quieto»**, el filtro ya conocido (correlación −0,14):

| | Ops | Neto | t |
|---|---|---|---|
| Picos y ayer quieto | 143 | +0,145 | 2,8 |
| Picos, ayer agitado | 122 | +0,117 | 2,1 |
| Sin picos, ayer quieto | 122 | +0,102 | 2,0 |
| **Sin picos, ayer agitado** | 143 | **−0,124** | −2,6 |
| **Al menos uno de los dos** | 387 | **+0,123** | 4,1 |

  Con «al menos uno» queda el 73 % de las operaciones, +0,198 desde 2020, y +0,074 sin las 10 mejores.
- **Motivo posible:** los picos cercanos juntan órdenes de stop y el precio va a buscarlas; sin picos, el oro ya se estiró.
- **Lo que falta para creerlo:** el corte se eligió mirando estos datos. El mejor filtro tiene z 2,9 y el azar, sobre toda la lista, llega a 3,4 el 5 % de las veces. REP y HOLDOUT de esta regla ya se gastaron. En platino y paladio la regla base no gana y los picos no la arreglan; en plata y cobre la diferencia es chica (+0,059 contra +0,040 bruto). Oro 2005–2008 va a favor, con sólo 26 días.

## 2. La reapertura: el filtro de picos hacia el stop no pasó la comprobación
En oro, plata y cobre, ir contra el golpe de 0,2 ATR rinde más cuando hay pocos picos entre la entrada y el stop: bruto +0,077 contra +0,042. Es la idea de Nico y va igual con todos los *k*. Se congeló y se leyó una vez en platino y paladio:

| Bruto en ATR | Pocos picos | Muchos | Diferencia | t |
|---|---|---|---|---|
| **Principal, golpe 0,2** | +0,058 | +0,051 | +0,007 | 0,3 |
| A la vista, golpe 0,3 | +0,141 | +0,049 | +0,091 | 1,9 |

La principal falla. Con 0,3 va para el mismo lado que en futuros (+0,073), pero no era lo que decidía: queda como indicio. El stop que sigue los picos mejora un poco en futuros (+0,008) y empeora en platino y paladio (−0,004): no se usa.

## 3. Lo que no sirve
- **Romper de noche pierde siempre.** 44 combinaciones de nivel, confirmación y horario: el bruto a favor va de −0,02 a +0,01 y el costo es 0,04. Romper el extremo de ayer desde la reapertura se da vuelta (bruto en contra +0,020, t 3,8), pero es la mitad del costo.
- **Salidas en picos y en estirones:** cobrar en estirones baja la ganancia en las dos reglas; cobrar en el pico previo da casi lo mismo en la madrugada (+0,058 contra +0,056) y menos en la reapertura.
- **Metal más fuerte o más débil, dólar, bolsa, bonos, volumen y velocidad del golpe:** nada supera al azar y los años impares no anticipan a los pares.
- La madrugada cortada a las 08:20 no paga (−0,015): la ganancia está en Londres y Nueva York.

## Qué sigue
Llevar «al menos uno» como versión candidata de ORO_MADRUGADA. No cambia la regla vigente hasta que Nico lo decida.

Archivos: `noche.py`, `afuera.py`, `madrugada.py`, `cruce.py`; tablas `CELDAS.csv`, `AFUERA.csv`, `MADRUGADA.csv`, `CRUCE.txt`.
