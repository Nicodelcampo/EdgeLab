# EVALUADOR_CANASTA: agrupar parcialmente la canasta de mercados no mejora la confirmación. No se adopta (resultado, 2026-12-11)

Estado: RESULTADO — EF2 pre-registrado en [PREREGISTRO.md](PREREGISTRO.md) (`2` pruebas, familia `EVALUADOR_CANASTA`, registro global
`EVALUADOR_CANASTA_20261211`, commit `34d6c79b` antes de correr). Código fijo: rama `34d6c79b` + banco de PR 210 `8a198622` + canasta
de PR 205 `b4e0ef89`. Corrida: 4 familias × (200 + 200 nulos + 3 escenarios × 5 efectos × 100), 2.143 s en 4 núcleos de la nube de
Duet (Kaggle no estuvo disponible en la última hora: cuenta principal llena, la segunda sin internet). Mismo código y semillas donde
se corra.

**Repite el banco**: en «una_celda», E y E0 dan exactamente la potencia y los falsos de las mediciones anteriores (E0 0,378 a 0,10 R;
falsos 0,061 y 0,016).

## Lo que importa
Potencia a 0,10 R y P(algún falso) en los nulos, 4 familias juntas, mismos mundos para todos:

| Protocolo | una_celda | parcial | canasta | Falsos neto_cero | Falsos realista |
|---|---|---|---|---|---|
| E0 (vigente tras la ronda 2) | 0,378 | 0,505 | 0,738 | 0,061 | 0,016 |
| E0_fecha (referencia) | 0,378 | 0,490 | 0,710 | 0,062 | 0,019 |
| J (todos los mercados) | 0,230 | 0,480 | 0,742 | 0,058 | 0,005 |
| J_corr (canasta de PR 205) | 0,238 | 0,472 | 0,770 | 0,058 | 0,005 |

Decisión pre-registrada (IC 95 % por bootstrap de mundos): **ni J ni J_corr se adoptan; E0 sigue.**
1. **«parcial» (la idea funciona en la mitad de sus mercados), la condición para adoptar: no detecta más.** J −0,025 [−0,052, +0,003]
   contra E0; J_corr −0,033 [−0,060, −0,005].
2. **«una_celda» (un solo mercado): pierde mucho.** J −0,147 [−0,188, −0,112]; J_corr −0,140 [−0,177, −0,105]. La regla toleraba −0,02.
3. **Falsos: bajan en el nulo realista y quedan igual en neto_cero.** Realista −0,011 [−0,021, −0,003] (0,016 → 0,005); neto_cero −0,004
   [−0,021, +0,014]. La regla pedía cota superior ≤ +0,01 en los dos: en neto_cero el IC llega a +0,014, así que tampoco cumple.
4. FDR a 0,10 R: dentro del margen en los tres escenarios (J 0,002 / 0,021 / 0,006 contra E0 0,010 / 0,016 / 0,007).

«canasta» (la idea funciona en todos los mercados de su canasta) se informa y no decide: J +0,005 [−0,020, +0,030]; J_corr +0,033
[+0,005, +0,062]. La ventaja de J_corr viene de orb_v3, la única familia donde la canasta de PR 205 deja afuera un mercado, y ahí la
siembra cae justo en esa canasta: favorece a J_corr por construcción, como decía el pre-registro.

Potencia a 0,10 R por familia (E0 / J): una_celda externas 0,30 / 0,17, orb_v2 0,46 / 0,19, orb_v3 0,44 / 0,37, reversión 0,31 / 0,19;
parcial 0,27 / 0,30, 0,74 / 0,69, 0,61 / 0,59, 0,40 / 0,34.

## Por qué no ayuda (lectura)
- **El corte «todos» ya agrupa del todo.** E0 explora a la vez las celdas de cada mercado y la celda «todos» de la misma idea, y se queda
  con la que tenga más evidencia. Cuando la idea funciona en todos los mercados, la celda «todos» ya la encuentra (E0 0,738 en
  «canasta»); el agrupamiento parcial no tiene qué agregar (+0,005).
- **Con el efecto en pocos mercados, encoger lo diluye.** En «una_celda» la dispersión entre mercados medida en pseudo-DESC casi no se
  mueve con un solo mercado sembrado (peso propio mediano w = 0,27), así que la celda se encoge hacia una canasta sin ventaja. En
  «parcial» el peso propio sube a 0,59 y la pérdida es chica, pero no hay ganancia.
- **Lo único que mejora es el nulo realista**: encoger hacia la canasta frena las celdas que salen positivas por azar en un mercado solo
  (0,016 → 0,005). No compensa la potencia perdida.

Pregunta 2 (¿de dónde?): el agrupamiento en sí (J contra E0_fecha) da −0,147 en una_celda, −0,010 [−0,037, +0,015] en parcial y +0,033
[+0,013, +0,055] en canasta. El sorteo por día (E0_fecha contra E0) no cambia nada en una_celda, −0,015 en parcial y −0,028 [−0,045,
−0,013] en canasta.

Observación lateral (no decide nada): E0 sortea el signo de cada mercado|fecha por separado; en las celdas «todos» eso trata como
independientes a mercados del mismo día, cuando el nulo del banco sortea el día entero. Con el sorteo por día (E0_fecha) la potencia en
«canasta» baja 0,028, pero los falsos no cambian de forma medible (+0,001 en neto_cero, +0,003 en realista, IC sobre cero). No hay
evidencia de que E0 confirme falsos por esto; no se propone cambio.

Frecuencia: no aplica — no es una estrategia que opere. Las celdas del banco van de 60 a miles de operaciones; la potencia por familia
y escenario está en `resumen.csv`.

Lectura en dos preguntas: no aplica a operaciones; aplicada al evaluador → pregunta 1 (¿detecta más?) no: pierde con un mercado y empata
con la mitad; pregunta 2 (¿de dónde?) arriba.

Diagnóstico de grilla: no aplica — la grilla es la del banco (celdas corte × definición × ejecución × filtro), igual para todos los
protocolos; no se eligió ninguna perilla después de ver resultados.

Episodios: no aplica — no hay serie de operaciones de una estrategia; cada mundo es una réplica con el signo de cada día sorteado.

## Recomendación
- La confirmación sigue siendo E0, con la media recortada donde la ronda 2 la puso.
- Se cierra la línea «agrupar mercados en la confirmación»: el corte «todos» ya cubre el caso en que la idea funciona en todos los
  mercados, y encoger hacia la canasta pierde las ideas que funcionan en pocos.
- Con este resultado van tres cambios del estadístico de la confirmación medidos hoy (control de Nullius, control por días contra cero,
  agrupamiento de mercados) y ninguno sube la potencia sin costo. El diagnóstico previo muestra que la exploración ya congela la
  celda verdadera en el 87-90 % de los mundos: lo que falta es muestra en la confirmación, no otro estadístico.

Aporte al referente: el evaluador filtra todo lo que el motor propone. Esta medición evita adoptar el agrupamiento de mercados, que
parecía la forma natural de aprovechar las canastas del generador de PR 205 pero baja la detección de 0,378 a 0,230 cuando la ventaja
vive en un solo mercado, y deja anotado dónde está el cuello de botella: la muestra de la confirmación, no su estadístico.

## Archivos
- `RESULTADO.json`: la regla aplicada, todas las diferencias pareadas con su IC, potencia por familia y escenario, peso propio mediano.
- `resumen.csv`: potencia, P(algún falso) y FDR por familia, escenario, mundo, protocolo y efecto (y «todas»).
- `filas.csv.gz`: una fila por familia, escenario, mundo, protocolo, efecto y réplica.
- `MEDIDO_Y_NO_MEDIDO.md`.
