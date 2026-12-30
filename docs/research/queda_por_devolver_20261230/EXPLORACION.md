# Mejorar diez reglas intradía poco trabajadas: seis cambios con motivo, ninguno cumple (2026-12-30)

Estado: EXPLORACION, sólo DESC; REP y HOLDOUT no se leyeron. Motivos y criterio escritos y subidos antes de cada vuelta en [IDEAS.md](IDEAS.md).
Frecuencia: 1 a 7 días por mes según la regla.
Lectura en dos preguntas: Pregunta 1, casi todas ganan poco en DESC (la mejor, CIERRE, +0,055 rangos netos con t 2,0) y ningún cambio cumple el criterio escrito. Pregunta 2, la ganancia no sale de lo que falta devolver ni de una orden grande, y llega tarde en el día.

**Cuánto se miró:** seis cambios en diez reglas; con cortes vecinos, salidas y las dos versiones de stop, unas 25 celdas de conjunto.

| Cambio | En qué reglas | Resultado | ¿Pasa? |
|---|---|---|---|
| Entrar sólo si queda por devolver más de la mitad | 4 que cobran un exceso | quedan +0,025 rangos netos, las sacadas +0,052 (p 0,91) | No |
| Entrar con límite 0,15 en contra | las mismas | diferencia por día 0,000 (t 0,0); se llena el 70 % | No |
| Cerrar cuando devolvió todo | las mismas | −0,010 por día (t −2,0) | No, empeora |
| Llegar con avance parejo | 6 que siguen el movimiento | con +0,021, sin +0,032 (t −0,5) | No |
| **Contexto, dos de tres** | las mismas 6, sólo en índices | con **+0,040 (t 2,5)**, sin +0,014; la diferencia, t 1,1 | No, pero es lo más cercano |
| Salir a los 60, 120 o 180 minutos | las diez | el Sharpe baja o queda igual en las diez | No, empeora |

## Lo que se aprendió
- **La ganancia llega tarde.** A los 60 minutos las diez pierden o casi no ganan neto; en CIERRE el bruto de las primeras tres horas no cubre el costo y el resto llega después. La nota de momentum que decía «la mayor parte llega en la primera hora» no vale para estas reglas netas. Entrar más tarde tampoco alcanza: en las que devuelven, lo que se gana después de las tres horas (0,018 por día) es menos que el costo.
- **Contexto** es la única palanca que va para el lado correcto en 5 de 6 reglas y en las dos épocas. En CIERRE_CONFIRMADO deja +0,047 (t 2,5) contra cero. En dólares desde 2020 las seis con contexto dan 6 a 28 USD netos por operación de un contrato chico, de un sexto a la mitad de lo que pide la cuenta.
- **Un stop corto les saca la ventaja a las que devuelven en índices.** CIERRE: +0,055 rangos netos sin stop, +0,054 con uno de 2 rangos, +0,037 con 1 y +0,003 con 0,5. SOBREVENTA y JAPON van igual. A ENERGIA no le cambia. O sea: un stop de 2 rangos protege de un desastre gratis; más cerca no (`TABLA_STOPS.csv`).
- **Avance parejo es de las rupturas del Nasdaq**, no una llave general: en noche atrapada va al revés (−0,124, t −2,7).
- Sin sus diez mejores días, CIERRE baja de +0,055 a +0,015 y ENERGIA de +0,043 a +0,007; SOBREVENTA y JAPON quedan en −0,005 y −0,023. Son inestables porque viven de pocos días violentos.

## Controles y errores
- 1.545 de las 1.546 operaciones de DEVUELVE coinciden con la ficha auditada, en precio salvo por el stop.
- La primera corrida llevaba un stop de 1 rango que agregué yo y que las reglas originales no tienen: bajaba el bruto de 0,090 a 0,072. Se repitió sin stop; la conclusión es la misma (`TABLA_STOP1.csv`).
- El p de CONTEXTO repartiendo la etiqueta (0,028) es optimista: varios índices avisan el mismo día. Manda el t agrupado por día.
- 386 de 40.158 operaciones de la prueba de salidas caen en medios horarios y se sacaron de todas las salidas por igual.

**Qué sigue:** no tocar más entradas, salidas ni stops de estas diez. Si se diseña otra regla de momentum en índices, pedirle el contexto desde el principio.

La continuación (las seis en un contrato por día) está en `docs/research/momentum_un_contrato_20261230/`.
