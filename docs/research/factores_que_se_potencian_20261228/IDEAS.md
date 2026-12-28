# Qué factores se potencian, y qué tiene en DESC una regla que después se repite

Escrito el 2026-12-28 antes de medir. Sólo DESC y en bruto (la plata, en neto). Pedidos de Nico: usar el cerebro o la matriz para cruzar factores y ver cuáles se potencian y cómo; y lograr que lo que sale de la exploración llegue a REP con más chance de repetirse.

**Antecedente inmediato:** `un_costo_varias_causas_20261228`. Sumar causas a partes iguales mueve poco el resultado. Falta separar dos cosas: sumar (cada factor aporta lo suyo) y **potenciar** (juntos dan más que la suma).

## 1. El cerebro, de a pares
Las estrategias de la memoria de `sinapsis` contra todos los pares de sus estados. Potencia = lo que gana con los dos, menos con uno, menos con el otro, más con ninguno. Se promedia por campaña dentro de índices y resto.
**Vale** si lo aprendido en unos años predice los otros mejor que el 95 % de 24 gemelos con el calendario corrido, en promedio y con signo positivo en los tres cortes.

## 2. La matriz de factores
16 futuros, cuatro horas (09:30, 10:00, 12:00, 14:00), salida 15:55. Cinco hechos con dirección: lo que hizo hoy, lo que hizo ayer, los 45 minutos previos, la tendencia de 20 días y estar fuera del rango de ayer. Cada hecho se cruza con 14 condiciones (a favor o en contra de los otros hechos, del grupo, de los bonos y del euro; volumen, VIX, salto del VIX, forma y rango de ayer, rango de hoy, aceptación del precio), cada una con su sí y su no.
Se mide cada condición sola, cada par y la potencia del par, por clase de mercado. Mismo examen: años no vistos contra gemelos (condiciones de otra fecha del mismo mercado y año).

## 3. Qué anticipa que una regla se repita
Todas las reglas de la parte 2 se miden en unos años con estos rasgos, y se mira qué pasó en los años que no se usaron:

| Rasgo | Por qué debería anticipar |
|---|---|
| bruto sobre costo; t | lo que ya se usa hoy |
| crece con el tamaño del hecho | un motivo real tiene dosis |
| la hora vecina da lo mismo | no depende de un minuto |
| gana en más de la mitad de los mercados de la clase | no es un mercado |
| en las otras clases el signo es el mismo | es una conducta general |
| cada condición sola ya ayuda | la combinación no nace de una casilla |
| gana en las dos mitades de los años usados | no es una época |
| no depende de sus 5 mejores días | no es un accidente |

Se comparan tres formas de elegir la misma cantidad de reglas: por t, por bruto sobre costo y por rasgos. Los pesos de los rasgos se aprenden en cuatro clases de mercado y se prueban en la quinta. **Vale** si lo elegido por rasgos conserva más en los años no vistos que lo elegido por t y por bruto, en los tres cortes.
Contraste con la realidad: las reglas que ya gastaron REP y HOLDOUT tienen número publicado; se mira si los mismos rasgos, medidos en sus operaciones DESC guardadas, ordenan lo que conservaron. Son unas veinte: sólo da un indicio y no sirve para volver a elegirlas.

## 4. Qué se construye
Si la parte 3 vale, el puntaje de repetición entra en `explorar` y en `exige` para que una regla floja no llegue a REP. Si la 1 o la 2 valen, los pares que se potencian quedan como lista de próximas pruebas, no como estrategias.
