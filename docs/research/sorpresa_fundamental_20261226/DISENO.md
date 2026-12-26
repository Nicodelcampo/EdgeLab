# Fundamental estandarizado por sorpresas: diseño del tanteo

Estado: DISEÑO fijado el 2026-12-26 antes de ver resultados. Carril EXPLORAR, sólo DESC.
Pregunta de Nico: ¿conviene un enfoque fundamental pero estandarizado? Quién está obligado: fondos que ajustan de a poco su cartera cuando cambia el panorama; si tardan, el precio sigue.

**Dato:** calendario de ForexFactory 2007 a abril de 2025 (Hugging Face `Ehsanrs2/Forex_Factory_Calendar`, licencia MIT): dato real, esperado y si «más alto» favorece a la moneda.
**Sorpresa:** (real − esperado) × signo, dividido el desvío de las sorpresas **anteriores** del mismo dato (12 o más), tope ±4. Sólo impacto alto y medio.
**Hora:** el archivo perdió la hora de muchas filas (quedó medianoche). Se repone con el horario habitual del dato (95 % o más de coincidencia); si no es estable, la fila no entra a lo intradía. Empleo, inflación, ventas y PIB toman la hora oficial de `config/noticias/`.
**Qué se compra si la sorpresa de EE. UU. es buena:** se venden 6E, 6B, 6J, ZN, ZB, GC y SI. ES, NQ, YM, RTY, EMD y NKD: a favor del crecimiento y en contra de la inflación. CL y HG: a favor del crecimiento. En CL y NG, además, más inventario que lo esperado es venta.

1. **Intradía:** se entra 5 minutos después del dato, a favor. Salida a 30, 60 y 180 minutos y a las 15:55. Todas las sorpresas y sólo las de 1 desvío o más; y según el precio ya haya reaccionado a favor o en contra. 15 mercados.
2. **De varios días:** suma de sorpresas que se olvida a la mitad en 10 o 40 ruedas; en divisas, la moneda menos EE. UU. Posición decidida a las 16:00 y sostenida hasta las 16:00 siguientes.

**Controles:** la reacción de los primeros 5 minutos tiene que ser fuerte y del signo esperado (si no, hora o signo mal). Placebo: la misma señal corrida entre 60 y 1.500 ruedas o eventos.
**Pista:** neto positivo, t de 2 o más, arriba del 95 % de los placebos y en más de la mitad de su grupo de mercados. **Refuta:** bruto menor que el costo.

K68: excluye — ningún retorno cruza un cambio de contrato.
