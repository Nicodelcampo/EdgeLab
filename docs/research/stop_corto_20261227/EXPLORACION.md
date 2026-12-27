# Stop corto y ganancia grande: cinco entradas sin ventaja, y las noches con aviso no entran en la cuenta

Estado: EXPLORACION. No abrió REP ni HOLDOUT. Sólo días DESC, 2008 a 2026 (las noches con aviso, desde 2011).
Frecuencia: de 5 a 20 días por mes las entradas; 12 noches por mes la compra con aviso.
Lectura en dos preguntas: (1) ¿gana neto? Las cinco entradas no: el bruto no paga el costo. La compra de NQ con aviso y stop 0,25 sí en DESC (+54 USD por noche con un micro), pero en la cuenta con ORB_NQ hace perder más seguido. (2) ¿De dónde sale? De las ocho reglas que ya teníamos; el stop corto no agrega ventaja, sólo limita la pérdida.

Plan escrito antes: `IDEAS.md`; la segunda parte se escribió después de ver la primera.

## 1. Cinco entradas donde el mercado deja el stop cerca (`CELDAS.csv`, `AZAR.json`)
Ocho mercados juntos, micros, stop de 0,08 a 0,20 ATR. En R, sin contexto y con salida 16:30:

| Entrada | Mejor franja | Bruto | Costo | Neto |
|---|---|---:|---:|---:|
| Calma rota | 08:30-11:30 | −0,001 | 0,137 | −0,138 |
| Golpe sostenido | 19-02 | +0,044 | 0,230 | −0,187 |
| Primer retroceso | 08:30-11:30 | −0,017 | 0,173 | −0,190 |
| Nivel vuelto a tocar | 19-02 | +0,147 | 0,177 | −0,030 |
| Calma de varias sesiones | 19-02 | +0,151 | 0,131 | +0,019 |

- **120 celdas:** 4 con neto positivo por operación. La mejor tiene t 0,9; por azar, la mejor de tantas llega a 3,2 una de cada 20 veces.
- El costo se lleva entre 0,12 y 0,24 R. Con stop de 40 a 80 USD, un micro paga demasiado.
- Ni el movimiento fresco ni la sesión a favor lo cambian. Por grupo (360 celdas más) tampoco hay ninguna con t mayor a 2 y dos días por mes.

## 2. Stop corto donde ya hay empuje: las noches con aviso (`NOCHE_STOP.csv`)
Un solo MNQ si avisa una o más de las ocho reglas, compra 18:30 y sale 15:55. En ATR de sesión por noche:

| Stop | Noches | Con aviso | t | Sin aviso | Riesgo | Neto por noche | Por dólar arriesgado |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0,10 | 1.299 | +0,035 | 3,6 | +0,005 | 98 | +34 | 0,35 |
| **0,25 (principal)** | 1.299 | **+0,056** | **4,2** | +0,002 | 244 | +54 | 0,22 |
| 0,40 | 1.299 | +0,057 | 3,7 | −0,002 | 391 | +55 | 0,14 |
| sin stop | 1.299 | +0,070 | 3,5 | −0,006 | | +69 | |

- En NQ, achicar el stop sube lo ganado por dólar arriesgado y baja lo ganado por noche. En ES y YM no es parejo y en RTY no hay ventaja (t 0,1 en la principal).
- Desde 2020 la principal baja a +0,032. Volver a entrar después de un stop no ayuda de forma pareja.
- **Es un número de adentro:** las ocho reglas se eligieron con estos años y afuera rindieron cerca de la mitad.

## 3. En la cuenta con ORB_NQ (`NOCHE_CUENTA.csv`)
Lucid Flex 50K, 12 meses. En esta corrida ORB sola da +563 y pierde 40 %.

| Se agrega | Ventaja de DESC | La mitad | Nada |
|---|---|---|---|
| **MNQ, stop 0,25** | +1.822, pierde 47 % | **+862, 65 %** | +140, 80 % |
| MES, stop 0,25 | +834, 43 % | +655, 48 % | +513, 54 % |
| MES, stop 0,40 | +1.247, 40 % | +853, 49 % | +469, 60 % |
| M2K, stop 0,15 | +751, 35 % | +666, 38 % | +581, 40 % |

- **La principal no pasa:** la media sube, pero se pierde 65 de cada 100 veces en vez de 40. Cada noche se mueve unos 530 USD contra una ventaja de 27 (la mitad).
- M2K cumple el criterio en la cuenta con stop 0,15, 0,20 y 0,30 (con 0,25 no), pero su ventaja medida es indistinguible de cero. No se usa.

## Controles y límites
- `verificar.py`, con velas crudas y sin el motor: 150 de 150 señales de calma rota iguales en minuto y lado; en NQ, los 1.299 stops coinciden y 1.295 resultados son iguales. Las otras 4 difieren hasta 0,03 % por el ancho medio después de un hueco.
- La primera versión del verificador restaba un minuto de más; las velas ya marcan el inicio.
- Total mirado: 480 celdas de entradas, 56 de noche y 15 armados en 4 niveles y 2 valores de ORB.
- Los stops se llenan al precio del stop, o en la apertura si salta. Con el costo adverso, la principal baja de 54 a 53 USD por noche.

## Qué sigue
No buscar más entradas de precio con stop chico. Con lo que hay, ORB_NQ sola con un micro sigue siendo la mejor opción para la cuenta de 50K. Las reglas nocturnas quedan para capital propio.
