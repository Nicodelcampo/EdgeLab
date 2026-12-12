# MUESTRA_CONFIRMACION: ninguna fuente de muestra pasa la regla; las dos que más detectan no descartan subir falsos (resultado, 2026-12-12)

Estado: RESULTADO — EF2 pre-registrado en [PREREGISTRO.md](PREREGISTRO.md) (`10` pruebas, familia `MUESTRA_CONFIRMACION`, registro
global `MUESTRA_CONFIRMACION_20261212`, commit `ecc2bea4` antes de correr). Código fijo: rama `ecc2bea4` + banco de PR 210 `8a198622`
+ generador de PR 205 `b4e0ef89`. Corrida: 4 familias × (2 nulos × 200 + 4 efectos × 100 en W1 + 4 × 100 en W2 + 3 escenarios × 4 × 100
en W3), 3.975 s de reloj en 4 núcleos de la nube de Duet (Kaggle no estaba disponible al lanzar: cuenta principal llena, la segunda
sin internet). Sólo filas DESC.

**Repite el banco**: E0 da 0,378 a 0,10 R y P(algún falso) 0,061 en neto_cero y 0,016 en realista, igual que las mediciones anteriores.

## Lo que importa
Potencia a 0,10 R en el escenario principal de cada alternativa y P(algún falso) en los dos nulos, 4 familias juntas, pareado por
mundo contra la base de cada alternativa (IC 95 % por bootstrap):

| Fuente de muestra | Alternativa | Detecta (alt / base) | Diferencia [IC] | Escenario de costo | Falsos neto_cero: dif [IC] | Falsos realista: dif [IC] | Cumple |
|---|---|---|---|---|---|---|---|
| Partición | P13 (1/3 de los meses a réplica) | 0,450 / 0,378 | +0,073 [+0,033, +0,113] | — | +0,023 [+0,003, +0,044] | +0,001 [−0,008, +0,010] | no |
| Partición | P12 (1/2) | 0,525 / 0,378 | **+0,148** [+0,103, +0,193] | — | +0,016 [−0,005, +0,036] | +0,001 [−0,009, +0,011] | no |
| Mercados nuevos | M_comb (réplica + mercados nuevos) | 0,378 / 0,360 | +0,018 [−0,035, +0,070] | no transfiere: 0,012 / 0,342 (−0,330) | +0,031 [+0,009, +0,055] | −0,016 [−0,028, −0,006] | no |
| Mercados nuevos | M_solo (sólo mercados nuevos) | 0,320 / 0,360 | −0,040 [−0,095, +0,015] | no transfiere: −0,343 | +0,016 [−0,009, +0,041] | −0,015 [−0,026, −0,005] | no |
| Historia | H_larga (todos los meses contra los 2/3 recientes) | 0,378 / 0,318 | +0,060 [+0,023, +0,098] | efecto sólo reciente: 0,245 / 0,395 (−0,150) | −0,006 [−0,025, +0,011] | −0,001 [−0,011, +0,009] | no |
| Forward, una mirada | F12 (+12 meses) | 0,440 / 0,338 | +0,103 [+0,065, +0,143] | — | −0,004 [−0,020, +0,014] | −0,001 [−0,010, +0,008] | no |
| Forward, una mirada | F24 (+24 meses) | 0,505 / 0,338 | **+0,168** [+0,123, +0,210] | — | +0,011 [−0,010, +0,031] | +0,003 [−0,009, +0,014] | no |
| Forward, e-proceso | S6 / S12 / S24 (mira cada mes) | 0,045 / 0,068 / 0,118 contra 0,338 | −0,293 / −0,270 / −0,220 | — | −0,061 (cero falsos) | −0,018 (cero falsos) | no |

Decisión pre-registrada: **no se adopta ninguna; E0 sigue.** La regla pedía, además de detectar más, que en los dos nulos la diferencia
de falsos fuera ≤ 0 con cota superior ≤ +0,01. Las que más detectan (F24, P12, F12) no lo cumplen; las que sí lo cumplen (el e-proceso)
detectan mucho menos. El orden pedido («cuál da más detección sin subir falsos») queda vacío entre las que detectan más.

FDR a 0,10 R dentro del margen en todos los escenarios salvo M_comb cuando el efecto no pasa a los mercados nuevos (0,111 contra 0,030).

## Qué da cada fuente y a qué costo
1. **Forward de una sola mirada (F12, F24): la que más detecta y la única con falsos que no suben de forma visible.** +10 puntos con
   12 meses y +17 con 24. En el nulo realista los falsos quedan igual (−0,001 y +0,003); en neto_cero F12 baja (−0,004) pero el IC llega
   a +0,014, y F24 sube +0,011 [−0,010, +0,031]. Costo: 12 o 24 meses de calendario esperando, con la regla congelada y mirando una sola
   vez al final.
2. **Partición (P13, P12): casi lo mismo que F24, sin esperar, pero con más falsos en neto_cero.** P12 +15 puntos; en neto_cero los falsos
   pasan de 0,061 a 0,078 (+0,016, IC hasta +0,036) y con P13 a 0,084 (+0,023, IC sobre cero). Lo más probable (no medido) es que la exploración con menos
   meses congele celdas más ruidosas. Costo: cambia el 7:2 de la enmienda A5, así que pide una enmienda de gobernanza y re-partir los meses.
3. **Mercados nuevos (M_comb, M_solo): sirven sólo si la idea pasa a esos mercados.** Si pasa entera, M_comb sube a 0,785 (+0,41); si
   pasa a la mitad, empata (+0,018); si no pasa, la idea muere (0,012 contra 0,342) y en neto_cero sube los falsos (+0,031). Costo:
   los mercados del PR 214 todavía no tienen tablas de eventos, y hay que tener una razón previa para que la idea transfiera.
4. **Historia más larga (H_larga): +6 puntos si el efecto es estable, −15 si vive sólo en el tramo reciente.** E0 ya usa toda la
   historia DESC (2006 a 2025); alargarla para atrás con las fuentes conectadas da poco y arriesga mezclar regímenes.
5. **E-proceso mirando cada mes (S6, S12, S24): cero falsos, pero pierde dos tercios de la detección.** Con 24 meses llega a 0,118
   contra 0,338. Es la herramienta para vigilar en vivo (PR 207), no para confirmar.

## Por qué la regla no deja pasar F12
F12 baja los falsos en los dos nulos y sólo falla porque la cota superior del IC en neto_cero es +0,014 y la regla pedía +0,01. Con
800 mundos nulos por alternativa el IC de una diferencia de falsos mide unos ±0,017; con esa resolución, una alternativa que no cambia
los falsos nunca puede mostrar una cota ≤ +0,01. La regla se aplica como se fijó: F12 no se adopta. Queda anotado que, para medir
«no sube falsos» con ese margen, hacen falta unos 4.000 mundos nulos por alternativa (1.000 por familia).

Potencia a 0,10 R por familia (base / alternativa): P12 externas 0,30 / 0,47, orb_v2 0,46 / 0,58, orb_v3 0,44 / 0,60, reversión 0,31 /
0,45; F24 0,26 / 0,41, 0,38 / 0,63, 0,43 / 0,56, 0,28 / 0,42. Todas las familias en `resumen.csv`.

Frecuencia: no aplica — no es una estrategia que opere. Las celdas del banco van de 60 a miles de operaciones; la potencia por familia
y escenario está en `resumen.csv`.

Lectura en dos preguntas: no aplica a operaciones; aplicada a la confirmación → pregunta 1 (¿detecta más sin subir falsos?) no se pudo
mostrar para ninguna; pregunta 2 (¿de dónde viene la ganancia?) más meses en la réplica, sean del forward o de la exploración; los
mercados nuevos sólo aportan si la idea transfiere.

Diagnóstico de grilla: no aplica — la grilla es la del banco (celdas corte × definición × ejecución × filtro), igual para todas las
alternativas; no se eligió ninguna perilla después de ver resultados.

Episodios: no aplica — no hay serie de operaciones de una estrategia; cada mundo es una réplica con el signo de cada día sorteado.

## Recomendación
- La confirmación sigue siendo E0 con la partición 7:2 de A5.
- La fuente de muestra que vale perseguir es el forward de una sola mirada: el forward congelado del PR 207 ya acumula meses, y con
  12 a 24 meses la detección sube 10 a 17 puntos sin señales de más falsos en el nulo realista.
- Antes de proponer una enmienda a A5 por P12, medir sus falsos con unos 1.000 mundos nulos por familia, 4.000 en total (en Kaggle, en las 3 cuentas),
  junto con F12 y F24, con su propio pre-registro.
- Los mercados nuevos del PR 214 sirven para confirmar sólo ideas con una razón previa de transferencia, declarada antes de mirar.
- El e-proceso queda para vigilar en vivo, no para confirmar.

Aporte al referente: el motor sólo produce ventajas si la confirmación tiene muestra para verlas. Esta medición dice de dónde puede
salir esa muestra (más meses en la réplica, sobre todo del forward) y qué no sirve (mercados sin razón de transferencia, e-proceso
para confirmar), y evita adoptar P12, que parecía gratis pero sube los falsos en neto_cero.

## Archivos
- `RESULTADO.json`: la regla aplicada, todas las diferencias pareadas con su IC, potencia por familia, FDR y metadatos de la corrida.
- `resumen.csv`: potencia, P(algún falso) y FDR por familia, mundo, escenario, efecto y alternativa.
- `filas.csv.gz`: una fila por mundo y alternativa.
- `MEDIDO_Y_NO_MEDIDO.md`.
