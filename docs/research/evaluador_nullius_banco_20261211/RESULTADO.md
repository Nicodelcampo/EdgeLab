# EVALUADOR_NULLIUS: el control de Nullius detecta más, pero sube los falsos. No se adopta (resultado, 2026-12-11)

Estado: RESULTADO — EF2 pre-registrado en [PREREGISTRO.md](PREREGISTRO.md) (`6` pruebas, familia `EVALUADOR_NULLIUS`, registro global
`EVALUADOR_NULLIUS_BANCO_20261211`, commit `d11ec51c` antes de correr). Código fijo: rama `d11ec51c` + banco de PR 210 `8a198622`.
Corrida: 4 familias × (200 + 200 mundos nulos + 5 efectos × 100), 10.000 corridas al azar por celda, 516 s en 4 núcleos de la nube de
Duet. Kaggle no estuvo disponible: la cuenta principal tenía 5 sesiones ocupadas por otros frentes y la segunda cuenta no tiene
internet para bajar el repo. El cálculo no depende de dónde corre: mismo código, mismas semillas.

**Reproduce el banco**: E y E0 dan, familia por familia, exactamente los números de `banco_plantado_20261211/resumen_banco.csv`
(potencia a 0,10 R: E 0,13 / 0,17 / 0,28 / 0,05 y E0 0,30 / 0,46 / 0,44 / 0,31; falsos en los nulos, iguales).

## Lo que importa
Con las 4 familias juntas y los mismos mundos para todos (IC 95 % por bootstrap de mundos):

| Protocolo | Potencia a 0,10 R | P(algún falso) nulo neto_cero | P(algún falso) nulo realista | FDR a 0,10 R |
|---|---|---|---|---|
| E (vigente) | 0,158 | 0,010 | 0,000 | 0,000 |
| E0 (sin MDE, ronda 2) | 0,378 | 0,061 | 0,016 | 0,010 |
| N (Nullius completo) | 0,432 | 0,039 | 0,060 | 0,030 |
| N_ctrl (sólo el control) | 0,498 | 0,048 | 0,064 | 0,026 |
| N_rec (control recortado) | 0,510 | 0,048 | 0,048 | 0,020 |
| E0_np (E0 + concentración + slippage doble) | 0,365 | 0,059 | 0,016 | 0,011 |

Decisiones pre-registradas:
1. **N no se adopta.** Detecta más que E (+0,275 [+0,228, +0,320]) y que E0 (+0,055 [+0,018, +0,090]), pero sube los falsos en el nulo
   realista: +0,060 [+0,044, +0,077] contra E y +0,044 [+0,029, +0,060] contra E0. La regla pedía cota superior ≤ +0,01. En el nulo
   neto_cero queda debajo de E0 (−0,022) pero encima de E (+0,029).
2. **Las dos puertas de Nullius no se suman.** Concentración del 5 % mejor y slippage doble sobre E0 cuestan 0,013 de potencia
   [−0,025, −0,003] y no bajan los falsos: realista igual (0,016), neto_cero −0,003 [−0,006, 0,000].
3. **La media recortada de la ronda 2 queda.** Contra el control con media, la recortada pierde potencia en 1 de 4 familias (la regla
   devolvía la media con 3 o más). Además tiene menos falsos en el nulo realista (−0,016 [−0,028, −0,005]).

## Por qué el control sube los falsos (diagnóstico)
- **Compara contra entradas al azar, no contra cero.** En el nulo realista toda celda pierde su fricción; las entradas al azar de la misma
  forma también. Una celda que sólo pierde menos que el promedio de su forma pasa el control, y si además su media en pseudo-REP sale
  positiva por ruido, N la confirma. Por eso los falsos aparecen en el nulo realista (0,060) y no tanto en el neto_cero (0,039), donde el
  pool está centrado en cero. La cadena estándar pregunta otra cosa: ¿gana neto, más que cero?
- **Ignora que las operaciones de un mismo día van juntas.** El control sortea entradas sueltas; la celda tiene sus operaciones
  agrupadas en menos días, así que su media es más variable que la de las corridas y el p sale chico de más. El p por signo de sesión de
  la cadena estándar respeta esa dependencia. Este punto estaba anticipado en el pre-registro.
- **Las puertas no filtran ruido.** En un mundo sin ventaja, «sin el 5 % mejor > 0» y «slippage doble > 0» pasan casi siempre que la
  media ya pasó el p y es positiva; sólo cortan señales verdaderas finas.

Frecuencia: no aplica — no es una estrategia que opere. Las celdas del banco van de 60 a miles de operaciones; la potencia por familia
está en `resumen.csv`.

Lectura en dos preguntas: no aplica a operaciones; aplicada al evaluador → pregunta 1 (¿detecta más?) sí, N +0,055 sobre E0 con IC sobre
cero; pregunta 2 (¿de dónde?) del control al azar (N_ctrl +0,120 sobre E0), y a costa de falsos (+0,048 en el nulo realista). Las puertas
restan (E0_np −0,013). Lo que separa a E de E0 es la puerta MDE (+0,220), ya decidido por la ronda 2.

Diagnóstico de grilla: no aplica — la grilla es la del banco (celdas corte × definición × ejecución × filtro), igual para los seis
protocolos; no se eligió ninguna perilla después de ver resultados.

Episodios: no aplica — no hay serie de operaciones de una estrategia; cada mundo es una réplica con el signo de cada día sorteado.

## Recomendación
- La confirmación sigue siendo la cadena estándar con la puerta MDE reemplazada por potencia antes de gastar la REP (E0, ronda 2).
- No se suman el control al azar ni las puertas de concentración y slippage doble.
- Si se quiere el aumento de potencia del control sin sus falsos, la versión a probar es otra pregunta y otro pre-registro: control
  centrado en cero (restar la media del pool) y sorteo por bloques de días en vez de entradas sueltas. No se corrió.

Aporte al referente: el evaluador es el filtro de todo lo que el motor propone; esta medición evita sumarle una regla que aparenta
detectar más (+0,055 sobre E0) a costa de casi cuadruplicar los falsos en el mundo realista (0,016 → 0,060), y confirma con tablas reales la
elección de la ronda 2 (media recortada) que se había hecho con datos sintéticos.

## Archivos
- `RESULTADO.json`: la regla aplicada, todas las diferencias pareadas con su IC, potencia por familia.
- `resumen.csv`: potencia, P(algún falso) y FDR por familia, mundo, protocolo y efecto (y «todas»).
- `filas.csv.gz`: una fila por familia, mundo, protocolo, efecto y réplica.
- `MEDIDO_Y_NO_MEDIDO.md`.
