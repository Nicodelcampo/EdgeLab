# Desarmar O hasta sus piezas (2026-12-28)

Pedido de Nico: llevar la estrategia a su mínima expresión, entender qué da ventaja y qué no, y recién con las piezas buscar con qué combinarlas. Carril EXPLORAR, sólo DESC, 2006 a 2025. Escrito y subido antes de medir. `mejorar_modulo_o_20261228` ya sacó condiciones de a una; acá se mide lo que aporta cada una con las otras fijas, la forma de cada una y de qué está hecha la ganancia.

## Paso 1. Las piezas
**De qué está hecha la ganancia**
1. MERCADO: ¿es la suba de todos los índices o algo propio de NQ? Se parte NQ en «promedio de ES e YM» y «NQ menos ese promedio».
2. HORARIO: 18:05 a 3:00, 3:00 a 9:30 y, como control, 9:30 a 15:55.
3. FORMA: cuántas veces acierta, cuánto gana y pierde, y cuánto depende de pocas noches.
4. SUBA DE FONDO: cuánto daba comprar todas las noches, sin ninguna condición.

**De qué está hecha la señal** (todas juntas en una sola regresión, así cada una se mide con las otras fijas)
5. SOBRE: cierre sobre su media de 20. 6. SUBE: la media sube. 7. CALMA: rango de ayer. 8. DOMINGO: no operar esa noche.
Y los cruces de a dos entre 5, 6 y 7. Además, cada una como número y no como sí o no, en cinco escalones contra los 250 días previos: si es una causa real, el efecto crece de a poco; si aparece sólo en el corte de fábrica, es casualidad.

**Una pieza sirve** si su signo es el mismo en las tres épocas (2006 a mayo de 2010, junio de 2010 a 2017, desde 2018) y su t con todo junto es de 2,5 o más. Si sólo vale desde 2018, se llama «de esta época» y pide t de 3 desde 2018.

## Paso 2. Con qué combinarlas
Sólo para lo que quede en pie. Quince factores ya conocidos a las 18:00, como percentil contra los 250 días previos, sin elegir cortes:
VIX, cambio del VIX en 5 días, VIX contra su media de 10, VIX9D sobre VIX, noche anterior, cuerpo del día, lugar del cierre en el rango, última media hora, cambio de 5 días, distancia a la media de 200, lugar en el mes, víspera de la Fed, sesgo de opciones (`skew25`), prima de QQQ y gamma.
De cada uno: su efecto solo y su cruce con la pieza. **Pasa** con t de 2,5 en años impares y en pares por separado, o t de 3,5 en total con el mismo signo en las tres épocas. Son 15 factores por hasta 2 efectos: por azar se esperan menos de 0,1.

Lo que pase se convierte en una regla con costo, se compara con O y con comprar todas las noches, y va a la cuenta junto a ORB_NQ.

## Resultado del paso 1 y paso 3, escrito antes de medirlo
La única pieza que sirve es SOBRE × SUBE sobre lo **propio** de NQ (NQ menos ES e YM, de noche): t 3,4 y el mismo signo en las tres épocas. La parte de mercado cambia de signo. El paso 2 se hace sobre lo propio de noche.

**Paso 3. La pieza con su propia señal.** Si lo que sigue es la fuerza relativa, la señal correcta es la tendencia de la **diferencia** entre los dos mercados, no la de NQ. Motivo: quien rota de un índice a otro lo hace en varios días y con órdenes repartidas; el lado que viene ganando sigue recibiendo compras.
- Diferencia diaria = cambio de A en sus rangos menos cambio de B en los suyos, acumulada. Señal: la acumulada sobre su media de 20 y la media subiendo contra 6 días atrás → comprar A y vender B; al revés → lo contrario. Mismos números que O, sin elegir.
- Pares de índices: NQ−ES, NQ−YM, RTY−ES, YM−ES, NQ−RTY. Control en parientes de otras clases: GC−SI, ZB−ZN, 6E−6B.
- Noche (18:05 a 9:30) y día (9:30 a 15:55), con el costo de las dos patas.
- **Pasa** si los cinco pares de índices juntos dan t de 3 o más con el mismo signo en las tres épocas, y neto positivo desde 2018.
- Uso que se mide si pasa: el par en la cuenta, o elegir qué índice comprar en las reglas nocturnas que ya tenemos.
