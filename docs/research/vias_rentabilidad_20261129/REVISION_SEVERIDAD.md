# Revisión de severidad: qué fue demasiado tajante, qué se corrige y qué se mantiene (2026-11-29)

Estado: VIGENTE — revisión de criterio, sin mediciones nuevas ni lecturas de holdout. Instala el nivel operativo
`config/cartera/edges_probables.json` → `docs/cartera/EDGES_PROBABLES.md` (`tools/edges_probables.py`).
- North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- Pedido de Nico: «Estas siendo demasiado estricto. Instala en edgelab los edges muy probables y los metodos o estrategias en los que
  fuiste demasiado fulminante (sin ser complaciente)».

## 1. El error de método de fondo
- **Para operar, se usaba la misma vara que para promover.** Un edge que no pasaba el umbral (t ≥ 1,645 con potencia 0,8) quedaba en
  tamaño cero, aunque su probabilidad de ser real fuera 0,85 o 0,9.
- La vara de promoción está bien para no engañarse. Para decidir tamaño es la herramienta equivocada: el costo de no operar un edge del
  90 % también es real.
- **Corrección instalada:** nivel operativo por probabilidad posterior (`tools/edges_probables.py`).

  | Nivel | Condición | Qué se hace |
  |---|---|---|
  | PROBABLE | P(>0) ≥ 0,85 y al menos una muestra limpia | Se opera con un tamaño que crece con P |
  | POSIBLE | 0,65 ≤ P < 0,85 | Sólo en vehículos de pérdida acotada y al mínimo |
  | PISTA | P < 0,65 | Papel |

  - Todo lleva freno: la mitad con −10 % de caída y pausa con −15 %, más el e-proceso.
- **Lo que no cambia:** gates, FDR, holdout, protocolo de apertura y el «0 edges promovidos». Es otra capa, no una vara más baja.

## 2. Dónde fui demasiado tajante (corregido)
| Qué dije | Por qué era demasiado | Lectura corregida | Nivel nuevo |
|---|---|---|---|
| NQ T+R: «p(real) 0,35; con capital propio, tamaño 0» | Dejé afuera evidencia contra el puro ajuste del vendedor: R con las 81 variantes positivas, 16 de 19 años desde 2008 y positiva en ES con el mismo k; T con las 81 variantes positivas desde 2021 y positiva en ES e YM; canasta T+R mensual t 5,55 | p(real) 0,55. Media 0,66, P(>0) 0,77. La duda real se mantiene: 2020–26 está dentro de la muestra del vendedor | **POSIBLE**, factor 0,41: cuenta prop, 1–2 micros |
| OFI: «NO_CONCLUYENTE en lo operable» | La prueba post-margen en spot (17 m, sin potencia) no descuenta 50 m limpios (Stouffer z 2,05–2,26), y en perpetuos la pata vendida es operable | P(>0) 0,91 | **PROBABLE**, factor 0,88 |
| Motor V2: «confirma por poco; no es ventaja operable» | Con la corrección K66 el holdout en exceso de caja da 0,84 (t 1,73). Exigir más con 51 meses fijos equivale a no operarlo nunca | P(>0) 0,86 | **PROBABLE**, factor 0,71 |
| «Más de X meses de forward antes de cualquier tamaño» | Tratar la confirmación como binaria. El tamaño puede crecer con la evidencia, y el freno acota el error | Tamaño = factor × peso de la vía | Regla general |
| K27 en ventanas A5: «esperar más datos» | La ventana A5 es historia fija: su potencia no crece nunca. Bloquear es no abrir jamás | Abrir o no se decide por el valor de la información, con autorización de Nico (como el 29-nov) | Práctica; el gate sigue siendo de Nico |
| Potencia con «la mitad del efecto» | EdgeLab tiene su propia contracción empírica: DESC → HOLDOUT 0,70 en el pozo de 40 series (`canasta_amplia_20261127`). La mitad es más dura que lo medido | **Propuesta para Nico** (cambia la semántica de K27): usar 0,70 con su fuente | Sin instalar: decisión humana |

## 3. Dónde la severidad se mantiene (no sería honesto aflojar)
| Qué | Por qué se mantiene |
|---|---|
| Canastas del embudo v2/v3/v4 (footprint, zonas, CVGAP, PREAPERTURA) | Refutadas en 18 años de M1 (−193 R; 1 de 8 años positivos). La contracción del embudo es b −0,26 |
| Pre-FOMC | Después de su publicación, t 0,68; sin los 5 mejores eventos, t 0,21. POSIBLE al mínimo, no más |
| RQ5, SOM y Franklin solos | Señal bruta real, pero neto chico (0,03–0,10 R/op), redundantes con T+R. POSIBLE al mínimo; sumarlos alarga la confirmación de T+R |
| Cripto v3 (XSMOM/BAB) | Holdout 0,49 en 18 m y correlación 0,54 con CM4: no suma |
| A20 | n 29 en el holdout terminal, 2 operaciones explican casi todo, 100 % corta. Sin cambio |
| Bonos GD30/AL30 | 11 meses de réplica en contra y sin intradía histórico: falta dato, no criterio |
| K66 (financiación) | Es un error de medida, no severidad: lo que se ganaba por la tasa de la caja no es ventaja. Macro RP queda PROBABLE en el borde (P 0,85) hasta remedirla |

## 4. Qué cambia en la práctica
- **Capital propio:** Carril 2, CM4, OFI, motor V2 y Macro RP se operan, cada uno con su factor × el peso de su vía.
  - Factores: Carril 2 1,0; CM4 y OFI 0,88; motor 0,71; Macro RP 0,68.
  - Ese factor ya incluye la cautela por incertidumbre. No hace falta además «empezar a la mitad», salvo como prueba de ejecución.
- **Prop intradía:** T+R con factor 0,41, en una cuenta, como opción. RQ5, SOM y Franklin, si se suman, al mínimo y aparte.
- **Cómo se actualiza:** cada resultado nuevo (forward, remedición K66, apertura) entra al libro.
  `python tools/vias_rentabilidad.py --write && python tools/edges_probables.py --write` recalcula niveles y tamaños solos: sube o baja
  sin que nadie decida a mano.

Aporte al referente: los edges muy probables pasan a operarse con tamaño proporcional a su probabilidad y con freno, en vez de esperar
una confirmación binaria que algunas ventanas no pueden dar nunca. Lo refutado y lo que no tiene datos queda donde estaba.
