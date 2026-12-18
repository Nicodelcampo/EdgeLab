# M1 V5: calibración del motor para el método de confirmación (plan previo a medir)

Estado: PLAN (2026-12-18), guardado antes de correr. Sólo mundos sintéticos. Método: [METODO_CONFIRMACION_SINTETICA.md](METODO_CONFIRMACION_SINTETICA.md).
Frecuencia: diaria (958 sesiones por mundo, ES y NQ).
Lectura en dos preguntas: se completa en el resultado.

## Qué se mide

La curva de falsos y potencia de `completo_ambos` según dos umbrales:
- `alfa`: p familiar máximo, en {0,05; 0,02; 0,01; 0,005; 0,002; 0,001};
- `t_mitad`: t mínimo en cada mitad, en {0; 0,5; 1; 1,5}.

La potencia se mide con la ventaja mínima útil de la canasta: efecto verdadero entre 0,8 y 1,25 × `MU_REAL` (0,074 R netos por operación).

## Mundos

`recuperacion_dr2`, diseño `potencia::desalineado`. El horario se desalinea porque la cuarta comparación mostró que es lo realista. La intensidad se sortea log-uniforme entre 0,05 y 0,8, y el efecto se mide como plantado menos sin plantar.

| Tramo | Semilla | Nulos | Plantados |
|---|---|---|---|
| A | 20261224 | 1.000 | — |
| B | 20261225 | 1.000 | — |
| C | 20261226 | 1.000 | — |
| D | 20261227 | — | 1.200 (3 mecanismos × 400) |

## Contra el sesgo de elegir el umbral

- **Elección:** el umbral se elige con los tramos A y B, más los plantados D de índice par. Criterio: la mayor P(real) conservadora (`mejor_umbral`) con prior 5 % y fricción 0,045 R.
- **Informe:** las cifras que valen son las del tramo C y los plantados D de índice impar, con el umbral ya elegido.

## Qué se informa

- Para el umbral elegido: falsos y potencia con su cota, razón conservadora y P(real | confirma) para priors de 2 %, 5 % y 10 %.
- La decisión que daría (CONFIRMA, INCLUIR_FRACCIONAL o INSUFICIENTE) con los objetivos de la canasta.
- Comparación con el placebo real de IBS (V1), con el mismo umbral.

No se cambian grillas, semillas ni criterio después de ver resultados.
