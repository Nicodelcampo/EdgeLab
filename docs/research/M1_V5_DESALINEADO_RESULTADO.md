# M1 V5: cuarta comparación (horario desalineado) · resultado

Estado: CERRADO (2026-12-18). Plan previo: [M1_V5_DESALINEADO_PLAN.md](M1_V5_DESALINEADO_PLAN.md), commit bba8d4cc9. Sólo mundos sintéticos. La primera corrida falló al cargar por el cambio de `HUELLAS`; se corrigió en ff61d9975 y se volvió a correr igual.
Frecuencia: diaria (958 sesiones por mundo, ES y NQ; 900 mundos plantados).
Lectura en dos preguntas: Pregunta 1 (¿la ganancia depende de que el horario coincida con las plantillas?): poco; `completo_ambos` recupera 168 de 900, contra 222 alineado (−24 %), por encima del piso de 111. Pregunta 2 (¿sigue ganándole al buscador actual?): sí; gana 145 y pierde 0 contra `base_es`, que recupera 23. **Robusta al horario**, según la regla del plan.

| Por mecanismo (300 cada uno) | base_es | completo_es | completo_ambos | agrupado | mixto |
|---|---|---|---|---|---|
| inventario | 14 | 73 | **91** | 54 | 89 |
| asia | 9 | 41 | **65** | 39 | 64 |
| londres | 0 | 6 | 12 | 7 | 13 |
| **Total** | 23 | 120 | **168** | 100 | 166 |

| Por forma de plantado | base_es | completo_es | completo_ambos | agrupado | mixto |
|---|---|---|---|---|---|
| ambos (306) | 15 | 71 | 83 | 80 | 84 |
| sólo ES (297) | 8 | 49 | 39 | 11 | 36 |
| sólo NQ (297) | 0 | 0 | 46 | 9 | 46 |

Confirmaciones de un mecanismo equivocado: 0 / 4 / 11 / 6 / 11.

## Lectura

- La caída viene casi toda de **londres**: 12 de 300, contra 34 de 300 alineado. Su ventana es corta (30–80 minutos), así que correrla una hora la saca de la plantilla. Inventario y asia casi no cambian.
- Hay una lección para el motor: las ventajas de ventana corta necesitan una grilla de horarios más fina en las plantillas. Las largas, no.
- Las confirmaciones equivocadas suben (11 de 900): cuando el horario no coincide, a veces gana una plantilla vecina de otro mecanismo.

Fuente: `runs/kreg4local/recuperacion_dr4.json`, ignorado por git.
