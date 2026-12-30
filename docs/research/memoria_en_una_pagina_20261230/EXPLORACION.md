# El repo no entra en el contexto: qué se midió y qué se cambió

Estado: EXPLORACION (método; no toca precios ni gasta lecturas). 2026-12-30. Pedido de Nico: reducir la fricción que empeora los planteos y la lectura de resultados.
Frecuencia: no aplica.
Lectura en dos preguntas: 1) ¿gana? No es una regla: mide cuánto cuesta encontrar lo que ya se sabe. 2) ¿de dónde sale la mejora? De pesar las palabras por rareza y de leer una página en vez del archivo.

## Dónde se iba el contexto
Una sesión larga completa, 28,4 MB de salidas de herramientas:

| Qué | Parte |
|---|---|
| Releer código entero (1.223 veces; `senales.py` 187, `fichas.py` 149) | 28 % |
| Leer la memoria de factores (524 veces; pesa 830 KB) | 13 % |
| Leer informes | 7 % |
| Buscar texto a mano | 4 % |

## El problema de fondo: el buscador no encontraba
Para 296 ideas ya medidas se buscó el título del plan escrito **antes** de medir y se miró si aparecía la nota que dejó esa corrida (`medir.py`). El plan no está en el índice.

| Entre los primeros | 3 | 6 | 12 |
|---|---|---|---|
| Buscador de antes | 57 % | 68 % | 77 % |
| Nuevo, mirando sólo la nota | 85 % | 91 % | 95 % |
| Nuevo, nota e informe | 91 % | 95 % | 98 % |

Una de cada tres veces se planteaba sin ver el antecedente directo. Contaba palabras: «de» valía lo mismo que «madrugada», y las repetidas sumaban de nuevo.
Límite: el título del plan y la nota los escribió el mismo agente, así que una idea contada con otras palabras va a salir algo peor.

## Qué cambió
- `buscar "<idea>"`: una página de unos 4 KB (eran 16) con lo más parecido, fichas medidas, piezas, código y ramas abiertas. `--largo` trae lo de antes.
- `nota <id>`: una nota entera. `pistas [palabras]`: lo que sigue abierto. `codigo <función o módulo>`: sólo ese pedazo.
- `leer <lote|archivo>`: cómo se lee un resultado, siempre igual: por época, mercado y lado, contra el control, sin los diez mejores días, qué ventaja se podía ver con esa cantidad y qué dieron afuera las reglas parecidas.
- Cerrar una pista nombrándola sin `reemplaza` ahora da error. Había seis para revisar: dos ya estaban cerradas (yen nocturno y Z en Russell) y seguían como vivas.
- Un error en un comando imprimía 6 KB de código; ya no.

## Qué no resuelve
No hace mejor una idea floja. Lo que evita es repetir algo cerrado y leer mal un resultado. Si el contexto alcanza más se va a ver en las próximas tandas; todavía no está medido.
