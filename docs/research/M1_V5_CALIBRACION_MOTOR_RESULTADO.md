# M1 v5: calibración del motor (resultado)

Estado: CERRADO (2026-12-18). Plan: [M1_V5_CALIBRACION_MOTOR_PLAN.md](M1_V5_CALIBRACION_MOTOR_PLAN.md). Sólo sintético y DESC ya leído; no se abrió REP ni HOLDOUT.
Frecuencia: mundos de 958 sesiones, horario desalineado; mediana de 72 operaciones en la columna elegida.
Lectura en dos preguntas: Pregunta 1 (¿el motor distingue la ventaja mínima útil de la canasta, 0,074 R por operación?): no. Con el umbral que eligió el plan (p ≤ 0,05 y t > 1 en cada mitad), en los mundos de reporte confirma 3 de 89 ventajas de ese tamaño contra 16 de 1.000 nulos: razón 2,1, conservadora 0,38. Pregunta 2 (¿y contra el placebo?): con razón menor que 1, ninguna confirmación sobre dato real con este largo sube la probabilidad posterior; con el placebo real, que da más falsos que el sintético (V1), es peor todavía.

## Datos

- Tramos A, B y C: 1.000 nulos cada uno. Tramo D: 1.200 plantados con intensidad al azar y efecto verdadero medido.
- El umbral se eligió con A, B y los plantados pares de D, y se reporta con C y los impares, como dice el plan.
- Fuentes: `runs/kreg4local/calib_*.json` y `calib_resultado.json`, ignorados por git.

## Potencia según el tamaño de la ventaja (todos los nulos, 3.000; cotas al 95 %)

| Umbral | Falsos (cota alta) | Ventaja 0,05–0,1 R | Ventaja 0,1–0,2 R | Ventaja 0,2–0,4 R |
|---|---|---|---|---|
| p ≤ 0,05, t > 1 | 42 (1,8 %) | 11/284 (corregido; 12 contaba un mecanismo equivocado), razón ≈ 1,2 | 32/187 (corregido; antes 33), razón ≈ 7 | 19/42 (corregido; antes 20), razón ≈ 18 |
| p ≤ 0,02 | 14 (0,7 %) | 5/284, razón 1,0 | 25/187, razón 13 | 18/42, razón 41 |
| p ≤ 0,01 | 4 (0,3 %) | 5/284, razón 2,3 | 17/187, razón 19 | 15/42, razón 77 |
| p ≤ 0,005 | 1 (0,16 %) | 3/284, razón 1,8 | 11/187, razón 21 | 10/42, razón 86 |

Probabilidad de que sea real tras confirmar, con el mejor umbral (p ≤ 0,005):

| Prior | Ventaja 0,1–0,2 R | Ventaja 0,2–0,4 R |
|---|---|---|
| 0,9 % (cota del embudo) | 16 % | 44 % |
| 5 % | 53 % | 82 % |

- Estas cifras usan el nulo sintético. Con el placebo real (V1: 1,15 % de falsos con p ≤ 0,01 en IBS), las razones bajan del orden de 4 veces.

## Corrección por auditoría de Astra (ACTA_AUDITORIA_1, `runs/calib2/`)

- La tabla por banda contaba como recuperadas tres confirmaciones de un mecanismo distinto del plantado (asia → noche_vs_dia_reversion; inventario → dato_0830_indices y asia_a_europa).
- Exigiendo el mecanismo correcto quedan 11/284, 32/187 y 19/42 en la fila p ≤ 0,05, t > 1. Las otras filas no se recalcularon con esa exigencia: se leen como cotas altas.
- La conclusión no cambia. Astra agrega que no está probado que el límite sea sólo de n: puede ser también del detector. Eso se mide en [M1_V5_OPERACIONES_PLAN.md](M1_V5_OPERACIONES_PLAN.md).

## Lectura

1. **Con este n, la simulación no reemplaza al dato real para ventajas del tamaño que necesita la canasta (unos 0,07 R).** El motor no las ve: unas 70 operaciones en la columna elegida no alcanzan, se elija el umbral que se elija.
2. **Sí serviría para ventajas grandes (≥ 0,2 R por operación).** Una confirmación con p ≤ 0,005 llega a INCLUIR_FRACCIONAL con prior del 0,9 %. Para peso pleno hace falta un prior mayor que 5 % o más n.
3. **El método funcionó como tenía que funcionar:** dijo «no alcanza» en vez de confirmar. Eso también es un resultado: antes de gastar una réplica real, `confirmar-sintetico requisito` dice si con ese n se puede confirmar algo.
4. **Palancas, en orden de rendimiento:**
   - más operaciones por regla: más mercados en la misma columna, o un horizonte más corto;
   - familias más chicas: la corrección por máximo z sobre 20 columnas cuesta potencia;
   - más sorteos (9.999), para explorar p ≤ 0,002 sin el piso de 0,0025.
