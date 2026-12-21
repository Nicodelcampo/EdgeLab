# M1 v5: potencia del motor según la cantidad de operaciones (plan)

Estado: PREREGISTRADO (2026-12-18), antes de correr. Pedido de Astra, retransmitido por Nico: «comparar 70, 150, 300 y 600 operaciones manteniendo constante el resto y conservando la dependencia entre mercados». Sólo sintético; no se abre REP ni HOLDOUT.
Frecuencia: mundos de 958 sesiones × réplicas.

## Pregunta

En la calibración 1, el motor no distingue la ventaja mínima útil (unos 0,074 R por operación) con unas 70 operaciones. ¿Cuánto se pierde por falta de información (n) y cuánto por el detector?

## Diseño

- **Réplicas** (`escenarios_operaciones`, diseño `operaciones:1,2,4,8:0.15,1.0`):
  - el mismo mundo (generador, parámetros, dependencia ES–NQ, mecanismo, intensidad y horario desalineado) se repite 1, 2, 4 y 8 veces con ruido nuevo, y se une;
  - cada mitad del detector junta las mitades de todas las réplicas;
  - nada más cambia.
- **Intensidad:** log-uniforme en [0,15; 1,0]. El efecto verdadero se mide por mundo, sumando las réplicas. La relación entre intensidad y efecto cambia por mecanismo; el análisis es por banda de efecto, como en la calibración 1.
- **Cantidad:** por nivel de réplicas, 150 nulos y 80 plantados por mecanismo (240). Semilla 20261228. 399 sorteos, igual que en la calibración 1.
- **Detector:** sólo `completo_ambos`. Recuperar exige el mecanismo correcto (corrección de Astra en ACTA_AUDITORIA_1).

## Lectura fijada antes de ver los datos

- Por nivel y por banda de efecto ([0,05; 0,1), [0,1; 0,2), [0,2; 0,4)): recuperaciones / plantados, falsos / nulos y razón conservadora, en los umbrales (p ≤ 0,05, t > 1), p ≤ 0,02 y p ≤ 0,01.
- **Atribución:**
  - si la potencia en [0,05; 0,1) crece de forma parecida a √n (es decir, z ∝ √n), el límite es de información;
  - si se estanca por debajo de 30 % con 600 operaciones, el límite es del detector (familia, máximo z, exigencia por mitades).
- No se elige umbral nuevo con estos mundos: describen, no calibran.
