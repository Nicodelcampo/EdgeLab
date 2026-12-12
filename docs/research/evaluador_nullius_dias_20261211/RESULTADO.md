# EVALUADOR_NULLIUS: el control contra cero con sorteo por días enteros tampoco se adopta (resultado, 2026-12-11)

Estado: RESULTADO — EF2 pre-registrado en [PREREGISTRO.md](PREREGISTRO.md) (`3` pruebas, familia `EVALUADOR_NULLIUS`, registro global
`EVALUADOR_NULLIUS_DIAS_20261211`, commit `6371d13a` antes de correr). Código fijo: rama `6371d13a` + banco de PR 210 `8a198622`.
Corrida: los mismos 3.600 mundos que [evaluador_nullius_banco_20261211](../evaluador_nullius_banco_20261211/RESULTADO.md), 10.000
sorteos por celda, 1.018 s en la nube de Duet (Kaggle: la cuenta principal tenía 5 sesiones ocupadas por otros frentes; la segunda no
tiene internet para bajar el repo). Mismo código y mismas semillas que donde se corra.

**Repite la corrida anterior**: las 21.600 filas de E, E0, N, N_ctrl, N_rec y E0_np son idénticas a las de la medición anterior.

## Qué cambia respecto del control de Nullius
- **Contra cero**: el pool de entradas al azar se centra en cero (se le resta su media). La pregunta pasa a ser «¿gana más que cero?»,
  como la cadena estándar, y no «¿pierde menos que el promedio de su forma?».
- **Por días enteros**: cada sorteo toma, para cada día de la celda, un día al azar del pool y dentro de él tantas entradas como la
  celda tuvo ese día. Respeta que las operaciones de un mismo día van juntas.
- Z_ctrl = este control + BH q 0,10 + media > 0 + ≥ 30 sesiones. Z_rec = lo mismo con media recortada. Z = Z_ctrl + las dos puertas de
  Nullius (sin el 5 % mejor > 0, slippage doble > 0).

## Lo que importa
Con las 4 familias juntas y los mismos mundos para todos (IC 95 % por bootstrap de mundos):

| Protocolo | Potencia a 0,10 R | P(algún falso) nulo neto_cero | P(algún falso) nulo realista | FDR a 0,10 R |
|---|---|---|---|---|
| E (vigente) | 0,158 | 0,010 | 0,000 | 0,000 |
| E0 (sin MDE, ronda 2) | 0,378 | 0,061 | 0,016 | 0,010 |
| N_ctrl (control de Nullius) | 0,498 | 0,048 | 0,064 | 0,026 |
| Z_ctrl (contra cero, por días) | 0,405 | 0,096 | 0,051 | 0,011 |
| Z_rec (ídem, media recortada) | 0,398 | 0,089 | 0,034 | 0,010 |
| Z (Z_ctrl + puertas) | 0,392 | 0,084 | 0,051 | 0,013 |

Decisiones pre-registradas:
1. **Z_ctrl no reemplaza a E0.** Detecta +0,028 [0,000, +0,058] más, con la cota inferior en cero (la regla pedía > 0), y sube los
   falsos en los dos nulos: neto_cero +0,035 [+0,020, +0,051], realista +0,035 [+0,023, +0,049] (la regla pedía ≤ +0,01). El FDR sí
   cumple (0,011 contra 0,010).
2. **Z_rec tampoco.** +0,020 [−0,008, +0,048] de potencia; falsos +0,028 [+0,014, +0,041] en neto_cero y +0,018 [+0,008, +0,029] en
   realista. La media recortada queda como forma preferida: contra la media pierde potencia en 2 de 4 familias (la regla devolvía la
   media con 3 o más) y tiene menos falsos en el nulo realista (−0,018 [−0,029, −0,008]).
3. **Las puertas no se suman.** Z contra Z_ctrl: −0,013 [−0,025, −0,003] de potencia; baja los falsos en neto_cero (−0,013) pero no en
   realista (0,000). La regla pedía que bajaran en los dos.
4. **Cuánto cuesta corregir el control**: Z_ctrl detecta 0,093 [0,055, 0,130] menos que N_ctrl. Casi todo el aumento de potencia del
   control de Nullius venía de comparar contra el promedio de su forma en lugar de contra cero. Corregido eso, queda +0,028 sobre E0,
   sin IC sobre cero.

Potencia a 0,10 R por familia (E0 / Z_ctrl / Z_rec): externas 0,30 / 0,32 / 0,33; orb_v2 0,46 / 0,49 / 0,47; orb_v3 0,44 / 0,45 / 0,45;
reversión 0,31 / 0,36 / 0,34.

## Por qué sube los falsos en el nulo neto_cero (diagnóstico, no confirmado)
- El nulo realista mejoró respecto de N_ctrl (0,064 → 0,051): centrar en cero corrigió parte del problema de comparar contra un pool que
  pierde. Pero el nulo neto_cero empeoró (0,048 → 0,096), al doble que E0.
- Un chequeo exploratorio (20 mundos neto_cero de reversión, no es una prueba contada) da que la varianza de la media diaria de las
  celdas es apenas mayor que la del sorteo por días (razón 1,09). Esa diferencia es chica y no alcanza a explicar el doble de falsos.
- La explicación más probable, sin confirmar: E0 exige además ≥ 4/5 bloques con R neto > 0 y usa el p por signo de sesión, que es
  invariante a la escala de cada día. Z sólo exige media > 0 y ≥ 30 sesiones. Para probarlo habría que medir Z con el requisito de
  bloques, otra pregunta con su propio pre-registro.

Frecuencia: no aplica — no es una estrategia que opere. Las celdas del banco van de 60 a miles de operaciones; la potencia por familia
está en `resumen.csv`.

Lectura en dos preguntas: no aplica a operaciones; aplicada al evaluador → pregunta 1 (¿detecta más que E0?) no con certeza: +0,028 con
IC que toca cero; pregunta 2 (¿de dónde venía la potencia del control de Nullius?) del sesgo de comparar contra entradas que pierden:
corregido, se pierden 0,093 de las 0,120 que N_ctrl le sacaba a E0.

Diagnóstico de grilla: no aplica — la grilla es la del banco (celdas corte × definición × ejecución × filtro), igual para los nueve
protocolos; no se eligió ninguna perilla después de ver resultados.

Episodios: no aplica — no hay serie de operaciones de una estrategia; cada mundo es una réplica con el signo de cada día sorteado.

## Recomendación
- La confirmación sigue siendo E0 (cadena estándar con la puerta MDE reemplazada por potencia antes de gastar la REP), con media
  recortada donde la ronda 2 la puso.
- Se cierra la línea «control al azar como reemplazo del p por signo de sesión»: ni contra el pool ni contra cero mejora a E0 sin subir
  los falsos.
- Si alguien quiere seguir, lo único que queda abierto es Z con el requisito de ≥ 4/5 bloques de E0; con +0,028 de techo de potencia, la
  ganancia posible es chica.

Aporte al referente: el evaluador filtra todo lo que el motor propone. Esta medición separa de dónde venía la potencia extra del control
de Nullius (de una comparación sesgada, no de mirar mejor) y evita adoptar una variante que parecía la corrección natural pero duplica
los falsos en el mundo sin ventaja (0,061 → 0,096).

## Archivos
- `RESULTADO.json`: la regla aplicada, todas las diferencias pareadas con su IC, potencia por familia.
- `resumen.csv`: potencia, P(algún falso) y FDR por familia, mundo, protocolo y efecto (y «todas»).
- `filas.csv.gz`: una fila por familia, mundo, protocolo, efecto y réplica (los nueve protocolos).
- `MEDIDO_Y_NO_MEDIDO.md`.
