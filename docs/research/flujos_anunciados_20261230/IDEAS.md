# Flujos que se conocen antes: salidas a bolsa, días de cobro y presión sumada (2026-12-30)

Estado: PLAN, escrito y subido antes de medir. Sólo DESC. No abre REP ni HOLDOUT.

**Por qué:** los flujos que se publican después del cierre llegan tarde (`caja_del_tesoro_y_etf_de_oro_20261230`). Éstos se conocen la noche anterior o por calendario. Datos en `edgelab.sdk.flujos_publicos`: primer día de cotización de cada empresa nueva (desde 2019, colocada a 12 dólares o más, para dejar afuera las cáscaras de 10), intereses del Tesoro, recompras y caja.

| # | Idea | Quién está obligado | Regla en el Russell |
|---|---|---|---|
| 1 | SALIDA_DEL_DIA | El fondo que recibió acciones nuevas tiene que pagarlas: vende algo parecido que ya tiene | Hoy cotiza por primera vez al menos una empresa → vender 09:32 a 15:55 |
| 2 | SEMANA_CARGADA | Igual, acumulado: la oferta nueva se paga durante varios días | Empresas nuevas en cinco sesiones, con la de hoy, en el tercio alto de las 120 previas → vender 09:32 a 15:55 |
| 3 | DIA_DE_COBRO | Los planes de retiro compran con la parte del sueldo, sin mirar precio | Día 15 (o hábil previo), último hábil del mes y la sesión siguiente a cada uno → comprar 09:32 a 15:55 |
| 4 | PRESION_SUMADA | Un flujo solo es chico; varios el mismo día y para el mismo lado, no tanto | Suma de avisos: +1 día de cobro, +1 pago de intereses mayor que la mediana de los 24 previos, +1 recompra del Tesoro, +1 o −1 caja que devuelve o saca el Tesoro (tercios de 120), −1 salida del día, −1 semana cargada. Con 2 o más, comprar; con −2 o menos, vender. 09:32 a 15:55 |
| 5 | PRESION_SUMADA a favor | Igual, cuando el precio ya lo muestra | Igual, sólo si a las 10:00 va más de 0,2 rangos hacia ese lado contra las 16:00 de ayer. 10:01 a 15:55 |

**Aviso:** la caja del Tesoro sola ya dio signo contrario en el Russell. Entra igual en la 4 con su motivo original; no se da vuelta.

**Definiciones.** Rango = rango medio de 20 sesiones; stop 0,5 rangos; una operación por día; costo en micros (M2K). La suma usa salidas a bolsa sólo desde 2019. Una versión de cada una. Recompras (1,7 días por mes) e intereses solos no se miden: son muy pocos días.

## Qué tiene que pasar (fijado ahora)
0. `--cuenta` antes de mirar ganancias: lo que dé EN VANO no se mide.
1. Bruto mayor que el costo y neto con t de 2 o más.
2. Neto positivo antes de 2020 y desde 2020; si sólo desde 2020, en 2020-2022 y en 2023-2026.
3. La causa separa: p ≤ 0,05 con `causa.p_corrida`.
4. t bruto mayor que el 95 % del mejor de las cinco con el lado sorteado.
5. El bruto en dólares por micro desde 2020 alcanza lo que pide la cuenta.

La que falla la 1 se cierra sin variantes. **Sólo informe:** S&P, Nasdaq y Dow.

**Lo que espero:** 1 y 2 con signo correcto y chicas, quizás confundidas con que las empresas salen a cotizar cuando el mercado sube. 3 parecida al cambio de mes, ya conocido.

## Anexo: la misma regla 1 en años que no la eligieron (escrito después de la primera medición y antes de ésta)
La primera medición dio, en la idea 1 desde 2019, bruto +0,049 en el Russell (t 1,5) y signo positivo en los cuatro índices. No pasa la vara y no se toca la regla. Se prueba **igual** en 2008-2018, con otra lista pública (Universidad de Florida, tipos 1 y 2: empresas y extranjeras), que en 2019-2026 da la misma fecha en 672 de 682 empresas comunes.

- **Regla:** día con al menos una empresa nueva → vender 09:32 a 15:55, stop 0,5 rangos. Sesiones de DESC anteriores a 2019.
- **Diferencia inevitable:** esa lista no trae precio de colocación, así que no se puede exigir 12 dólares.
- **Mercados:** ES, NQ, YM y EMD (medianas), promediados por día; el Russell sólo tiene velas desde 2017.
- **Pasa si:** promedio neto mayor que cero con t de 2 o más, y p ≤ 0,05 corriendo la serie de días. Si el bruto es cero o negativo, la idea se cierra.
- Es una lectura más: con ésta son seis.
