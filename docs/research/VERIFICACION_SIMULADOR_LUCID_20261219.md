# Verificación del simulador de cuentas LucidFlex (`tools/cartera_lucid._sim_cuenta`) contra las reglas publicadas

Estado: DIAGNÓSTICO (no cambia el simulador ni resultados; lista lo que hay que corregir antes de usar los números para decidir dinero)
Fecha: 2026-12-19
Motivo: en `ibs_retroceso_cuentas_20261219`, con media cero el simulador da cobro esperado positivo (hasta +527 USD en 50K con 3 micros por pata, contra 95,2 de evaluación). Si fuera exacto, Lucid perdería dinero con traders sin ventaja: hay que revisar si falta alguna regla.

Fuentes (consultadas el 2026-12-19): lucidtrading.com (planes y FAQ general), support.lucidtrading.com «LucidFlex Funded Account» (2026-10-13), proea.app «LucidFlex Rules» (resume las páginas de Lucid; consistencia 40 % estándar desde el 2026-10-19).

## Lo que coincide

| Regla | Publicada | Simulador |
|---|---|---|
| Pérdida máxima | móvil al cierre del día, se bloquea en saldo inicial + 100 | `piso = maxc − mll`, bloqueo en 100 |
| Consistencia | 40 % en la evaluación; sin consistencia en la fondeada | `cons = 0,4` sólo en la evaluación |
| Retiros fondeada | 5 días con ganancia ≥ mínimo diario y ciclo positivo | `dok ≥ 5` con `p ≥ dmin` y `bal > c0` |
| División | 90/10 | `0,9 × monto` |
| Activación | sin cargo | sin cargo |
| Pedido de retiro | lleva el piso al nivel bloqueado | `piso = 100` tras cobrar |

## Lo que no coincide o falta

1. **Precio de la evaluación.** El simulador usa 95,2 USD para 50K. La web muestra hoy 181,43 USD (127 con cupón) para el plan PRO de 50K. El de LucidFlex no se pudo leer (precio dinámico). El «cobro por dólar» depende directamente del precio: con 127 en vez de 95,2, el de 50K cae un 25 %. Lo tiene que cargar Nico con el precio real que paga (cupones incluidos).
2. **Límite diario intradía.** En LucidFlex es opcional y blando: al tocarlo se cierra el día, pero la cuenta no se pierde. Se aplica a la pérdida *durante* el día. Las corridas del 2026-12-19 no pasaron `xmin` (mínimo intradía) al simulador, así que lo aplicaron sólo al cierre: es optimista para los planes volátiles (UNOx3). Hay que pasar el MAE diario de cada pata, incluida la RET (hoy `lente_direccional.medir` no lo calcula).
3. **Plan de escalado de la fondeada** (máximo de contratos según la ganancia acumulada): no está modelado. Puede impedir los planes de 2–3 micros por pata al inicio de la cuenta fondeada.
4. **Cobertura entre cuentas prohibida** («hedging is prohibited, including across multiple accounts»): no afecta a varias cuentas con la misma cartera en la misma dirección, pero sí a operar patas opuestas en cuentas distintas.

## Lectura

- La estructura de la cuenta (pérdida acotada a la evaluación, ganancia acotada por retiros) da valor positivo a la volatilidad aun sin ventaja. Eso es real, pero su tamaño está inflado por los puntos 1 y 2.
- Mientras no se corrijan, la medida para decidir es el **valor de la ventaja** (cobro con media contraída − cobro con media cero) y el orden entre cuentas, no el cobro absoluto.
- El orden «25K y 50K rinden más por dólar que 150K» es robusto al precio sólo si la diferencia de precio entre tamaños se mantiene. Con el precio real hay que recalcularlo.

## Pendiente

1. Nico: precio real de LucidFlex 25K, 50K y 150K que paga (con cupón), y si usa el límite diario opcional.
2. Calcular el MAE diario de la pata RET y pasar `xmin` en las simulaciones de cuenta.
3. Re-correr `tools/ibs_retroceso_cuentas_20261219.py` con precio y `xmin` corregidos (una prueba nueva, pre-registrada).
