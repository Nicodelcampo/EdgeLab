# ¿Los especuladores atrapados ayudan a elegir entre las rupturas del Nasdaq? (2026-12-29)

Estado: PLAN, escrito y subido antes de medir. Sólo DESC. No abre REP ni HOLDOUT.

**Motivo.** En diez mercados juntos, seguir el movimiento contra los fondos mal parados dio +0,040 rangos brutos (t 3,05) y se lo comió el costo (`F-ATRAPADOS-RUSSELL-DOW-ORO-NO-PAGA`). ORB_NQ ya paga su costo. Si una ruptura va contra la posición de los fondos apalancados, ellos tienen que cerrar durante horas y la empujan. Entonces esas rupturas deberían ganar más que las otras.

**Regla, una sola versión.** Posición neta de los fondos apalancados en el Nasdaq (CFTC, tabla por clase de operador), como lugar entre sus 156 informes, con el último ya público antes de la sesión.
- **Atrapa:** compra con los fondos en el tercio más vendido, o venta con los fondos en el tercio más comprado.
- **Acompaña** (control): compra con los fondos en el tercio más comprado, o venta en el tercio más vendido.
- El tercio del medio no entra en la comparación.

Se mide sobre las operaciones ya existentes de ORB_NQ. **Réplicas, con la misma vara:** RUPTURA_PREVIA y T.

## Qué tiene que pasar (fijado ahora)
1. En ORB_NQ, atrapa gana más que acompaña con p ≤ 0,05 (etiqueta repartida al azar dentro del mismo año).
2. El signo se repite en compras y ventas por separado, y antes y después de 2020.
3. El signo se repite en RUPTURA_PREVIA y en T.

Si pasa las tres, se propone subir el tamaño de esas operaciones, no sacar las otras. Si falla la 1, se cierra.

**Lo que espero:** la diferencia tiene que ser grande para verse con unas 500 operaciones por grupo: con un desvío de 0,3 rangos, hacen falta unos 0,05 rangos. Puede quedar sin concluir.
