# Qué tienen los días en que ganan T y ORB_NQ, y si se cobra en otro mercado (2026-12-29)

Estado: PLAN, escrito y subido antes de medir. Sólo DESC.

**De dónde sale:** la [tanda anterior](../ruptura_pareja_20261229/EXPLORACION.md) mostró que en el Nasdaq paga el tipo de día y no el nivel que se rompe. No se repite lo ya cerrado: llevar T u ORB a otro mercado, predecir el día de tendencia con datos de la víspera, las siete causas y el arrastre de un golpe de cinco minutos.
**Quién está obligado:** los fondos que siguen tendencia y los que apuntan a un riesgo fijo tienen índices, bonos, monedas, petróleo y metales en la misma cartera. Si un día obliga a mover el riesgo, venden o compran todo durante horas.

## Parte A: descripción (usa el resto del día, no se opera)
Por operación de T y ORB_NQ, resultado neto contra lo que pasó después de entrar: avance sobre recorrido del Nasdaq, rango del día sobre el habitual y cuánto se movió cada uno de los otros mercados. Dice si los días buenos son del Nasdaq o de todos.

## Parte B: qué se sabe al entrar (seis medidas; mitad alta contra mitad baja, cada una contra sus 250 sesiones previas)
1. DESPIERTOS: cuántos de los 11 mercados que no son acciones ya se movieron más que su mediana de esa hora.
2. PAREJOS: cuántos de esos 11 vienen parejos.
3. LIDERA: movimiento del Nasdaq menos el del S&P, a favor de la operación.
4. BONO_QUIETO: movimiento del bono a 10 años desde las 08:30, chico.
5. DOLAR: movimiento del euro contra el lado de la operación, desde las 08:30.
6. JUNTOS: los cuatro índices van para el mismo lado que la operación.

## Parte C: ocho reglas en los 11 mercados que no son acciones de Estados Unidos
GC, SI, HG, CL, NG, ZN, ZB, 6E, 6B, 6J y NKD. «Aviso» = primera entrada del día de T u ORB_NQ. Se entra un minuto después del aviso, stop 0,4 rangos propios, salida 15:55.

| # | Regla | Lado | Condición |
|---|---|---|---|
| 1 | MISMO_RATO | el que trae ese mercado desde las 09:30 | hay aviso |
| 2 | MISMO_RATO_PAREJO | igual | además viene grande y parejo para su historia |
| 3 | RELACION | el del aviso por el signo de su correlación de 60 sesiones con el Nasdaq | correlación mayor que 0,2 |
| 4 | REZAGADO | igual que 3 | además todavía no se movió para ese lado |
| 5 | TODOS_DESPIERTOS | igual que 1 | seis o más de los 11 se movieron más que su mediana |
| 6 | DOS_AVISOS | igual que 1 | T y ORB_NQ abiertas para el mismo lado; se entra con la segunda |
| 7 | DIA_RECONOCIDO | el que trae desde las 09:30, a las 12:00 | la operación del Nasdaq gana 0,25 rangos o más a las 12:00 |
| 8 | NOCHE_SIGUIENTE | el del día anterior; de 18:00 a 09:30 | T u ORB_NQ cerraron ganando 0,25 rangos o más |

**Control:** la misma regla los días en que la condición no se cumple (sin aviso: a las 10:15).
**Qué tiene que pasar:** bruto mayor que el costo; neto t 2,5 o más; antes y desde 2018 a favor; más que su control; bruto sobre el 95 % del mejor de ocho al azar; más de la mitad de los mercados a favor.
