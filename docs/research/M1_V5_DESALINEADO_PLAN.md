# M1 V5: cuarta comparación, ventaja con horario distinto al de las plantillas (plan previo a medir)

Estado: PLAN (2026-12-18), guardado antes de correr. Sólo mundos sintéticos del banco DR; sin REP, HOLDOUT ni resultados reales.
Frecuencia: diaria (958 sesiones por mundo, ES y NQ).
Lectura en dos preguntas: se completa en el resultado.

## Pregunta

En las comparaciones anteriores, cada ventaja se plantó con el mismo horario que tiene alguna de las 10 plantillas. Eso puede inflar la recuperación: en el mercado real nadie avisa el horario. ¿Cuánto cae la recuperación cuando el horario plantado no coincide?

## Mundos

`recuperacion_dr2`, diseño `desalineado`, semilla 20261222, 900 plantados:
- tres mecanismos × 300 mundos, intensidad fuerte (0,55);
- el plantado rota entre ambos índices, sólo ES y sólo NQ;
- `desalinear`:
  - corre el corte un número entero de minutos, uniforme en ±60 (y el inicio de la ventana del choque, salvo que sea la apertura);
  - multiplica retraso y duración por factores log-uniformes entre 0,5 y 2.

Los nulos no cambian: se usan los 300 de la tercera comparación.

## Referencia

Tercera comparación, mismos mecanismos e intensidad con horario alineado: `completo_ambos` recuperó 222 de 900 y `base_es` 31 de 900.

## Regla de decisión, fijada antes de medir

1. La ganancia es **robusta al horario** si `completo_ambos` recupera al menos 111 de 900 (la mitad de lo alineado) y le gana a `base_es` con McNemar unilateral exacto a 0,05.
2. Si recupera menos de 111, las tasas sintéticas se declaran optimistas por alineación. Antes de llevar el buscador al embudo, se propone ampliar la grilla de horarios de las plantillas.
3. Se informa la recuperación por mecanismo y por forma de plantado.

No se cambian semilla, umbrales ni variantes después de ver resultados.
