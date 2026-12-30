# Corrección de la lectura de HOLDOUT de PRIMAS_CANASTA con los seis fondos (K77)

Estado: PLAN — autorizado por Nico el 2026-12-30 («Si» a recalcular la cifra con los seis fondos). Escrito y subido antes de calcular.

**Qué es:** la misma lectura del 9 de diciembre (`primas_holdout_a6_20261209`), con la regla completa. A la familia de bonos y metales le faltaba DBC por un lector mal unido. No es una prueba nueva ni una apertura nueva: 0 pruebas, 0 variantes.

**Qué no cambia:** las cinco reglas, los 48 meses, los costos, el ajuste de roll, los pesos iguales y la forma de juzgar.

**Cómo se controla:** `python tools/primas_holdout_a6.py corregir` calcula las dos versiones. La de cinco fondos tiene que repetir la publicada mes por mes (diferencia menor a 0,00001). Las otras cuatro familias tienen que dar lo mismo en las dos. Si no, corta y no se informa nada.

**Qué se hace con el número, salga como salga:**
- La cifra con seis fondos reemplaza a la vieja en el libro de evidencia, y la vieja queda anotada al lado.
- Se recalculan la expectativa y el nivel de la canasta con la misma cuenta de siempre.
- No se cambia ninguna regla, familia ni peso por lo que se vea.
- La premuestra de 2006 a 2010 tiene el mismo defecto y no entra en este permiso: queda anotada.

## Agregado antes de ver ningún resultado
La primera corrida cortó en el control: con cinco fondos la diferencia máxima fue 0,000033 y el tope es 0,00001. No mostró ninguna otra cifra. Los datos son los mismos archivos y el único cambio que toca a estos contratos es la corrección de spreads del 17/12. Con los costos del 9/12 se repiten las 12 cifras publicadas de DESC+REP. Se usan entonces esos costos en las dos versiones (`costos.costos_al`), como dice «Qué no cambia». El tope no se afloja: si vuelve a cortar, no se informa.
