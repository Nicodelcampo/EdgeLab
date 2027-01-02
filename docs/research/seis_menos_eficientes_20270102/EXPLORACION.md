# Seis ideas en mercados menos eficientes: ninguna paga

Estado: NO PASA. Sólo DESC; REP y HOLDOUT sin medir. Motivos y reglas escritos y subidos antes (`IDEAS.md`).

Frecuencia: de 2 operaciones por año (granos y fondos en diciembre) a unas 11 por mes DESC (bonos).
Lectura en dos preguntas: Pregunta 1, ninguna gana neto con t 2; la mejor es granos, con t 0,9. Pregunta 2, en cuatro hay algo real antes del costo (bonos, Buenos Aires contra Nueva York, CEDEAR y fondos cerrados baratos todo el año: el azar casi nunca las iguala), pero es más chico que lo que cuesta cobrarlo.

**Cuánto se miró:** 40 variantes, 25 escritas antes y 15 agregadas después al controlar la idea 1.

| Idea, regla principal | Operaciones | Bruto % | Costo % | Neto % | t | El azar la iguala |
|---|---:|---:|---:|---:|---:|---:|
| 1. Buenos Aires contra Nueva York (caso más favorable) | 528 | +0,28 | 1,40 | −1,12 | −8,0 | 0 % |
| 2. CEDEAR contra original (caso más favorable) | 204 | +0,26 | 1,40 | −1,14 | −4,8 | 1 % |
| 3. Granos según la época | 72 | +1,75 | 0,15 | +1,60 | 0,9 | 4 % |
| 4. Fondos cerrados, diciembre y enero | 26 | −0,18 | 0,20 | −0,38 | −1,1 | 70 % |
| 5. Pares de Brasil | 524 | +1,13 | 0,30 | +0,83 | 0,7 | 6 % |
| 6. Bonos argentinos con banda | 378 | +0,32 | 0,36 | −0,04 | −0,3 | 0 % |

## Qué se aprendió de cada una
- **1. Buenos Aires contra Nueva York.** El desvío existe (3 % en promedio al avisar), pero la mitad se cierra en la rueda siguiente, antes de poder operar con cierres. Quien comprara en esa apertura ganaría +0,51 % contra las demás hasta el cierre (t 5,2): un tercio del costo. Entrar a 4 % da +0,53 % brutos. Comprar y tener 5, 10 o 20 ruedas no suma nada.
- **2. CEDEAR.** Lo mismo. Desde septiembre de 2019 el bruto de la principal es cero o negativo.
- **3. Granos.** A favor en los tres tramos y en 15 de 26 años, pero la ganancia por año tiene t 1,05. Vender antes de la cosecha pasó de −0,6 a +3,0 y +6,6 % por tramo; comprar en la cosecha hizo el camino inverso (+4,9, +0,3, −5,4). Las dos mitades se contradicen: no es una regla estable. Una temporada por año no alcanza para decidirlo.
- **4. Fondos cerrados.** En diciembre no hay rebote contra sus pares: 6 de 17 temporadas a favor. Todo el año, comprar el más barato de 63 ruedas da +0,27 % brutos (azar 0 %) contra 0,20 de costo: neto +0,07 (t 0,9) y negativo con 0,40.
- **5. Brasil.** Todo viene de 2005-2010 (+5,0 %). De 2011 a 2018, +0,6; desde 2019, −0,9. El adelanto de los papers ya no está.
- **6. Bonos.** Con la banda en 2 desvíos queda +0,11 % neto (t 0,9), todo del cepo (+0,25). Desde abril de 2025 el bruto es 0,06 a 0,11 % contra 0,36 de costo.

## Patrón común
Donde el mercado es ineficiente, el costo lo explica: el desvío que queda a la vista es más chico que lo que cobra la plaza. Para aprovecharlo haría falta operar mucho más barato (un tercio del costo actual en acciones argentinas) o dentro del día con puntas en vivo.

## Errores evitados
- **Contra la mediana, todo parece ganar.** La acción local barata daba +1,33 % en las 9 ruedas siguientes (t 4,9) contra la mediana del grupo; contra el promedio, +0,43 (t 1,6). Una acción nerviosa le gana a la mediana sin tener nada.
- **Operar con el mismo cierre que avisa** cobra el salto entre puntas. `edgelab/sdk/desvio.py` no lo permite y tiene la prueba.

## Límites
Sólo figuran las empresas y fondos que cotizan hoy, lo que infla los resultados y no cambia la conclusión. Costos anotados a mano, no están en `edgelab/costos.py`. En verano Buenos Aires y Nueva York cierran con una hora de diferencia. En granos, 2000-2015 usa un futuro continuo público sin las ruedas del 12 al 18 de los meses de vencimiento. La idea 4 se midió sin el valor de la cartera de cada fondo.

Datos: dataset privado de Kaggle `edgelab-cierres-diarios-ar-eeuu-20270102` (`acciones_ar.de_kaggle`); bajado de nuevo, da los mismos números.

Cifras completas: `MEDIDA.json`. Se repite con `bajar.py`, `medir.py`, `medir_eeuu.py`, `cuando_cierra.py` y `tenerla.py`.

Aporte al referente: seis ideas fuera del Nasdaq cerradas; lo que sobra en esas plazas no alcanza para pagar su costo.
