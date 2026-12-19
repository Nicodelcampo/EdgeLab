# Detector adaptativo V2: máximo conjunto sobre pesos de apoyo — plan previo

Estado: PREREGISTRADO (2026-12-18), antes de correr el piloto principal. Sólo se corrió una prueba de humo al 1 % (110 mundos) para medir el tiempo, y no se leyó su resultado.

Frecuencia: no aplica. Son paneles artificiales de 958 sesiones × 20 columnas, sin precios ni operaciones reales.

Lectura en dos preguntas: no aplica (no hay resultado económico). Las preguntas de método:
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
| par | 1.000 | 2 con señal (es la estructura del manifiesto V1: familias ES/NQ) |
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
