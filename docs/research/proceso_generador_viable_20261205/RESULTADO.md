# PROCESO_GENERADOR_VIABLE: resultado (2026-12-05)

Estado: RESULTADO — EF2. Sólo meses DESC de A5 (REP, HOLDOUT A5 y TERMINAL sin leer).
- Pre-registro: `PREREGISTRO.md`, 2 pruebas en el registro global.
- Módulo: `tools/proceso_generador.py`.
- Datos crudos: `RESULTADO_P1.json` y `RESULTADO_P2.json`.
- North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.

## Veredicto: el generador multiclase v3 no tiene ventaja como proceso (NO_LANZAR en las dos variantes)
La métrica es la cartera que elige el proceso en cada origen anual 2010–2025 (K = 10, topes 2/4, |ρ| ≤ 0,5, ventaja ≤ 0,07), operada el
año siguiente. Se compara contra el mismo proceso corrido sobre 20 placebos de dirección.

| Variante | Reglas | Ops/mes del universo | Ops/mes de lo elegido (2025) | Sharpe fuera de muestra | t | Orígenes positivos | Placebo medio | Percentil | p | BH | Compuerta |
|---|---|---|---|---|---|---|---|---|---|---|---|
| P1 v3 tal cual | 61 | 230 | 15,5 | −0,70 | −2,12 | 3/16 | −0,59 | 0,40 | 0,62 | no | NO_LANZAR |
| P2 v3 ampliado | 272 | 685 | 4,4 | −0,03 | −0,08 | 7/16 | −0,29 | 0,85 | 0,19 | no | NO_LANZAR |

- **Sin información de dirección.** El proceso real cae dentro de la distribución de sus placebos de dirección en las dos variantes.
  Lo que elige con lo pasado no acierta el lado el año siguiente.
- **La fricción se come el universo.** El placebo medio es negativo (−0,59 y −0,29 de Sharpe): operar al azar con estas reglas pierde
  el costo. Sólo 21 de 61 reglas (P1) y 114 de 272 (P2) pasan la ventaja requerida ≤ 0,07.
- **La amplitud ayuda, pero no alcanza.** Más instrumentos y umbrales (P2) suben el percentil de 0,40 a 0,85 y el Sharpe de −0,70 a
  −0,03. Diversificar mejora la cartera aunque la materia prima no tenga ventaja: es lo esperable, y no es evidencia de un edge (MDE
  0,82 de Sharpe con potencia 0,8).
- **El selector va contra «más operaciones».** Ordenar por el t de la muestra previa favorece reglas raras: en P2 lo elegido en 2025
  opera 4,4 veces por mes, de un universo de 685 por mes. Con poca materia prima buena, el t alto en pocas operaciones es ruido.
- **No decae con la antigüedad:** la curva por años desde el origen queda plana y negativa (P1 de −0,5 a −0,9). No hay una ventaja que
  se gaste; nunca la hubo.

Diagnóstico de grilla: sin grilla de proceso, con un juego de parámetros del selector. El universo de P1 tiene 61 reglas, con 28.487
operaciones reales en DESC; el de P2 tiene 272 reglas y 84.940 operaciones. Instrumentos distintos en lo elegido: 6,0 (P1) y 7,4 (P2).
Concentración máxima de riesgo por activo: 0,25.
Episodios: Sharpe por origen en `RESULTADO_P*.json` (`por_origen`). En P1 los orígenes positivos son 2013, 2014 y 2023. En P2 se alternan
años de −2,6 a +2,0, sin tendencia.

## Qué dice esto sobre cómo maximizar el generador
1. **La palanca es la materia prima, no la selección ni el volumen.** Es la tercera medición de proceso que lo muestra:
   - METASIMU_FUTUROS: reglas genéricas H1 pierden contra el costo.
   - MOTOR_MINI_BUILDER_MEJORAS: cambiar la selección no ayuda.
   - Este: ampliar el universo genérico sube el percentil, pero no da ventaja.
   
   Lo que sí funcionó como proceso, el motor V2 sobre ETF D1 (HOLDOUT A5 Sharpe 0,84), elegía entre reglas con prima conocida
   (reversión diaria de índices, tendencia, carry).
2. **El banco de generadores queda como la vara de cada cambio del generador.**
   - `tools/proceso_generador.py ops|validar` mide cualquier archivo de plantillas como proceso, contra placebo, en minutos.
   - El paso siguiente usa el mismo banco con materia prima de prima conocida: IBS (calibrado), el fin de mes en su ventana, SOM/Franklin
     y los demás mecanismos con señal de la auditoría (E).
3. **«Más operaciones» va en el selector, no sólo en el universo.** Una variante del selector que ordene por información por mes (t
   normalizado por frecuencia, o R/mes) en vez de por el t de pocas operaciones es una prueba aparte. Va una vez que exista materia prima
   con ventaja.

Aporte al referente: ahora cualquier generador se mide como proceso contra placebo en minutos. La primera medida descarta, con causa, el
generador v3 de reglas de sesión genéricas como fábrica y marca la palanca con más retorno esperado: la materia prima de prima conocida.
