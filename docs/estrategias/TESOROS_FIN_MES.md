# TESOROS_FIN_MES — Comprar bonos los últimos dos días del mes

Estado: SANA · evidencia: pista de DESC; REP y HOLDOUT gastados en la canasta de 15, que no concluye (GENERADO por `python -m edgelab estrategias TESOROS_FIN_MES --write`; se edita `config/estrategias.json`)

Los fondos alargan plazo a fin de mes: compra al cierre del antepenúltimo hábil y vende al del último.

## La regla

- **Mercados:** ZN, ZB, con el costo de ZN, ZB.
- **Señal `HABIL_DEL_MES`:** Sólo el hábil número `desde_el_final` contando desde el último del mes (1 = último). Parámetros: desde_el_final = 3.
- **Unidad (U):** media de las 20 sesiones previas del rango verdadero de la sesión completa (18:00 a 16:59, contando el cierre anterior). Se reinicia después de un hueco de más de 5 días.
- **Entrada:** a mercado a las 15:55 NY del mismo día de la señal.
- **Salida:** a mercado a las 15:55 NY, al cumplir 2 sesiones desde la señal. No abre otra mientras está adentro.
- **Stop:** no lleva.
- **No se opera** si dentro de las 2 sesiones que puede durar cae un cambio de contrato o un hueco de datos, aunque hubiera salido antes.

## Lo que da en DESC (R por operación; 1 R = una U)

| Ops | Ops por mes | Bruto | Costo | Neto | Publicado | t | Años pares / impares | Desde 2019 | Sin 10 mejores días | Un minuto tarde | Costo adverso | p contra otras fechas |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 127 | 0.9 | +0.233 | 0.080 | +0.154 | — | 1.6 | +0.149 / +0.157 | +0.252 | -0.067 | +0.157 | +0.103 | 0.025 |

## Fallas y cuidados

- Punto flojo: t menor que 2.
- Punto flojo: vive de sus 10 mejores días.

## Para pasarla a NT8

- La vela de estos datos se nombra por su **inicio** y la de NT8 por su **final**: el cierre de la vela 09:44 de acá es la vela 09:45 de NT8.
- Horario de Nueva York, sesión de 18:00 a 17:00, contrato sin ajustar: en NT8 usar `MergeNonBackAdjusted` y no operar los días de cambio.
- Operaciones de referencia: `TESOROS_FIN_MES.csv.gz`. Exportar las de NT8 con las mismas columnas y correr `python -m edgelab paridad TESOROS_FIN_MES archivo.csv`.
