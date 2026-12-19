# Detector adaptativo V2: máximo conjunto sobre pesos de apoyo — plan previo y resultado

Estado: RESULTADO (2026-12-18). El plan se commiteó antes de correr (96f8a8fe2) y la corrida no cambió ningún criterio. Antes sólo hubo una prueba de humo al 1 % (110 mundos), para medir el tiempo, sin leer su resultado.

Frecuencia: no aplica. Son paneles artificiales de 958 sesiones × 20 columnas, sin precios ni operaciones reales.

Lectura en dos preguntas: no hay resultado económico (Pregunta 1: no aplica; Pregunta 2: los «placebos» son los nulos, y la tasa de falsos de V2 en los impares es del 3,7 %). Las preguntas de método:
1. A igual tasa de falsos, ¿el adaptativo recupera la ventaja compartida como el apoyo parcial sin perder la aislada como éste?
2. ¿Qué pasa con las familias mal declaradas y con los nulos fuera de supuestos?

## Detectores (`edgelab/discovery/detector_adaptativo.py`)

Los tres usan el mismo código, el mismo nulo de signos por sesión (199 sorteos), el mínimo de 30 operaciones y la condición de suma propia positiva en cada mitad.

| Nombre | Pesos de apoyo λ | Qué es |
|---|---|---|
| R | 0 | máximo individual (el ranking del motor actual) |
| V1 | 0,5 | apoyo parcial de Astra (reimplementado) |
| V2 | 0, 0,5 y 1 | máximo sobre la unión de los tres paneles, calibrado como un único máximo |

V2 no elige entre detectores mirando el p. El costo de buscar entre pesos queda dentro de su nulo.

## Paneles (`panel_artificial`)

Siguen la especificación del piloto de Astra. Un test verifica que, con sus semillas, los mundos son idénticos byte a byte. Semilla nueva: 20261219.

| Caso | Mundos | Qué prueba |
|---|---|---|
| nulo | 3.000 | pares calibran el umbral, impares reportan falsos |
| compartida | 1.000 | 4 hermanas con señal |
| par | 1.000 | 2 con señal dentro de una familia de 4 (no es lo mismo que las familias de 2 del manifiesto V1) |
| aislada | 1.000 | 1 con señal |
| correlacion | 1.000 | 4 con señal y carga familiar 0,93 |
| opuesta | 1.000 | nuevo: una hermana con +efecto y otra con −efecto |
| mal_declarada | 1.000 | nuevo: 4 con señal, pero las etiquetas de familia barajadas |
| estres | 1.000 | nulo asimétrico y con dependencia temporal en el ruido común |
| estres_familiar | 1.000 | nuevo: nulo con factor familiar asimétrico y autocorrelacionado (ρ = 0,5) |

## Lectura fijada antes de correr

- **Comparación:** siempre a igual tasa empírica de falsos, del 5 % (principal) y del 2,5 % (secundaria). El umbral de cada detector se calibra en los nulos pares y se reporta en los impares. Nunca a α distintos.
- **Acierto:** confirmar una sola columna que sea una de las plantadas. Un empate no identifica.
- **Contrastes primarios (V2 contra R, pareados, 4 cotas unilaterales al 98,75 % con Clopper-Pearson sobre discordantes, como Astra):**
  - H1, compartida: la cota inferior de la ganancia de V2 sobre R es mayor que 0;
  - H2, aislada: la cota inferior de V2 − R es mayor que −3 puntos (no inferioridad).
- **Recomendación para el evaluador:**
  - si H1 y H2 se cumplen y los falsos impares de V2 son ≤ 5 % más el error de Clopper-Pearson, V2 pasa a ser el candidato para enfrentarse al banco realista junto a R y V1;
  - si no, se informa qué falló.
- **Descriptivo, no decide:** el resto de los escenarios, V2 contra V1, los errores de atribución, el λ que eligió V2 en sus aciertos y los falsos en los dos nulos de estrés con los umbrales calibrados.
- **No medido:**
  - potencia económica en R;
  - 4 falsas cada 10.000 (la resolución con 199 sorteos es 0,005);
  - rendimiento en precios: eso es el paso siguiente, con el evaluador V2 y familias de 2.

## Costo

Unos 11.000 mundos × 3 detectores tardan unos 3 minutos en esta PC (humo: 110 mundos en 1,7 s).

## Reproducción

```powershell
python tools/detectores/piloto_adaptativo.py correr runs/detector_v2/piloto.jsonl --semilla 20261219
```

```powershell
python tools/detectores/piloto_adaptativo.py leer runs/detector_v2/piloto.jsonl
```

## Resultados (11.000 mundos, 2 min 29 s)

**Veredicto preregistrado: V2 cumple H1 y H2 al 5 %.** Pasa a ser el candidato para enfrentarse al banco realista junto a R y V1.

### Igual tasa de falsos del 5 % (principal)

Umbrales calibrados en los nulos pares: R p ≤ 0,040, V1 p ≤ 0,035, V2 p ≤ 0,040. Falsos en los 1.500 nulos impares: R 3,5 %, V1 3,6 %, V2 3,7 %.

| Escenario (1.000 mundos) | R | V1 | V2 | V2 − R: discordantes y cota 98,75 % | V2 − V1: discordantes y cota |
|---|---|---|---|---|---|
| compartida (4 con señal) | 32,9 | 51,6 | **53,6** | 211:4, [+17,1; +24,1] **H1 ✓** | 35:15, [−0,3; +4,3] |
| par (2) | 21,0 | 20,9 | 22,1 | 26:15, [−1,0; +3,2] | 25:13, [−0,8; +3,2] |
| aislada (1) | 9,3 | 7,1 | 8,6 | 7:14, [−2,2; +0,9] **H2 ✓** (> −3) | 21:6, [−0,2; +3,2] |
| correlación alta | 30,1 | 32,8 | 31,0 | 17:8, [−0,8; +2,6] | 10:28, [−3,8; +0,2] |
| opuesta (nuevo) | 12,1 | **4,2** | 10,3 | 0:18, [−3,0; −0,6] | 62:1, [+4,0; +8,1] |
| mal_declarada (nuevo) | 35,6 | 35,2 | 38,0 | 49:25, [−0,4; +5,1] | 45:17, [+0,3; +5,3] |

Aciertos en %. Los errores de atribución (confirma una columna sin señal o un empate) van de 2 a 4 % en todos los detectores. En mal_declarada V2 tiene 39 errores contra 22 de R.

| Nulo fuera de supuestos (1.000) | R | V1 | V2 |
|---|---|---|---|
| estrés en el ruido común | 1,1 % | 1,3 % | 1,6 % |
| estrés familiar (asimétrico, ρ = 0,5) | **5,3 %** | 4,2 % | 4,6 % |

### Igual tasa de falsos del 2,5 % (secundaria)

- compartida: V2 − R [+12,5; +19,4];
- aislada: V2 − R [−3,1; −0,3], así que H2 **no** se cumple a esta tasa (pierde 1,7 puntos, 73 contra 56 aciertos);
- falsos impares: R 2,7 %, V1 2,5 %, V2 2,1 %.

### Qué peso de apoyo usa V2 cuando acierta

| Escenario | λ = 0 | λ = 0,5 | λ = 1 |
|---|---|---|---|
| compartida | 11 | 84 | 441 |
| par | 90 | 74 | 57 |
| aislada | 59 | 20 | 7 |
| opuesta | 101 | 1 | 1 |

Se adapta como se buscaba: usa el apoyo cuando la ventaja es compartida y lo apaga cuando es aislada u opuesta.

## Lectura

1. **El adaptativo recupera casi toda la ganancia del apoyo sin su costo.**
   - Ventaja compartida: 54 % contra 33 % del actual, igual o algo mejor que V1.
   - Ventaja aislada: 8,6 % contra 9,3 %, dentro del margen preregistrado. V1 cae a 7,1 %.
2. **El apoyo fijo (V1) es frágil ante una familia mal declarada en el sentido.** En «opuesta» cae de 12 % a 4 %. V2 casi no lo sufre (10 %), porque el panel λ = 0 sigue disponible.
3. **Etiquetas de familia barajadas no rompen nada.** Ningún detector pierde (V2 hasta gana 2,4 puntos), pero V2 atribuye mal más seguido (3,9 % contra 2,2 %).
4. **Para el manifiesto V1 (familias de 2) no está medido.** «par» son 2 con señal dentro de una familia de 4: ahí gana +1,1 puntos, sin significancia. Las familias de 2 reales tienen además un empate estructural (ver la revisión) que el piloto no ejercitó. El valor claro aparece con 4 hermanas con señal.
5. **El nulo de estrés familiar es el riesgo común de todos.** Con un factor familiar asimétrico y autocorrelacionado, el umbral calibrado en el nulo simétrico da 4,2–5,3 % de falsos, y el detector actual (R) es el peor. El nulo de signos por sesión no protege contra la dependencia temporal. Antes de usar cualquiera en real hay que calibrar con nulos que conserven esa dependencia (por ejemplo, signos por bloques de sesiones).

## Limitaciones

- Paneles artificiales: la familia y el efecto son conocidos y el efecto tiene el mismo tamaño en todas las hermanas.
- 199 sorteos: no sirven para tasas de 4 en 10.000.
- La grilla de λ (0; 0,5; 1) se fijó a mano antes de correr. Otras grillas no se probaron.
- El humo en el evaluador real (1 mundo, LNY ES base cont, intensidad 2, 2 réplicas) da «exacta» para C, R, V1 y V2. Sólo prueba que la conexión funciona.

## Próximo paso propuesto

- Enfrentar C (el actual), V1 y V2 en el evaluador V2 una vez que Astra lo apruebe: mismos mundos, `detectores=`, umbral calibrado por detector con los nulos del banco.
- Agregar un nulo por bloques de sesiones al calibrador.
- Con familias de 2 no se espera ganancia. Si se quiere medir el beneficio real, hace falta un manifiesto con familias más anchas (ES/NQ/YM/RTY o ventanas emparentadas declaradas antes de mirar).

## Revisión adversarial (3 agentes independientes, sólo lectura)

**Recálculo independiente.** Con código propio, sin importar la herramienta, coinciden las 306 cifras de `lectura.json` y de las tablas de arriba. H1 y H2 se cumplen al 5 %; H2 no se cumple al 2,5 %.

**Validez del nulo, confirmada:**
- las normas de las columnas no cambian al invertir el signo de una sesión;
- con 4.000 nulos nuevos (semilla 4242) y p nominal ≤ 0,05, la tasa de falsos dio R 4,98 %, V1 4,8 % y V2 4,95 %;
- 150 mundos permutados y renombrados dan resultados idénticos;
- no hay fuga de la verdad al detector;
- las cotas de Clopper-Pearson coinciden con los cuantiles beta.

**Hallazgos y qué se hizo:**

| Hallazgo | Gravedad | Arreglo |
|---|---|---|
| Con familias de 2 y λ = 1 las dos hermanas tienen paneles idénticos y V2 devuelve un empate de 2 columnas: en un mini piloto con pares ES/NQ, 19 de 60 confirmaciones | importante | Dentro de un empate se conserva la columna de mayor z propio; el p no cambia. Test `test_familias_de_dos_eligen_una_columna...`. El piloto no tuvo ningún empate (las 33.000 salidas tienen una columna), así que sus números no cambian. |
| La «igual tasa empírica de falsos» depende del escalón de la grilla de p (paso 0,005): con otra semilla los umbrales pueden caer en escalones distintos | importante | Abajo va la lectura a α nominal, que es exacta bajo nulo simétrico y común a todos. Da el mismo cuadro. |
| Las etiquetas de tipos distintos (1 y «1») se confundían | menor | Se mapean por igualdad de Python. Test agregado. |
| λ = 0,5 no colapsa copias exactas como el código de Astra | menor | Documentado en el módulo. |

### Lectura a α nominal (complementaria)

| Escenario | α 0,05: R | V1 | V2 | α 0,025: R | V1 | V2 |
|---|---|---|---|---|---|---|
| nulo (falsos, 3.000) | 5,1 | 5,8 | 5,2 | 2,6 | 2,8 | 2,7 |
| compartida | 36,7 | 56,8 | 56,3 | 26,5 | 45,5 | 45,7 |
| par | 22,8 | 24,2 | 24,1 | 16,6 | 18,6 | 17,0 |
| aislada | 10,5 | 9,1 | 9,7 | 7,3 | 5,2 | 6,0 |
| correlación alta | 32,5 | 36,8 | 34,6 | 24,6 | 28,8 | 27,0 |
| opuesta | 13,7 | 5,5 | 11,9 | 9,5 | 3,1 | 7,9 |
| mal_declarada | 40,0 | 40,7 | 41,2 | 27,9 | 30,7 | 29,5 |
| estrés (falsos) | 1,6 | 2,3 | 2,3 | 0,4 | 1,0 | 0,9 |
| estrés familiar (falsos) | 6,3 | 6,5 | 6,2 | 3,0 | 2,7 | 2,8 |

El mismo cuadro que con umbral calibrado:
- V2 recupera la ganancia compartida de V1;
- pierde menos que V1 en la aislada y aguanta en «opuesta»;
- el estrés familiar supera el nominal en los tres (6,2–6,5 % a α 0,05).
