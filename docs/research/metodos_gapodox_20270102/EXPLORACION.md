# Métodos del documento sobre @usegapodox: ninguno suma

Estado: NO. Sólo DESC desde 2010. Seis pruebas fijadas y subidas antes de medir; ninguna pasa.
Frecuencia: los días parecidos operan unas 16.000 veces en 16 futuros; no es problema de cantidad.
Lectura en dos preguntas:
- **Pregunta 1, ¿gana neto?** No: operar por días parecidos da bruto cero (−0,005 a +0,001 rangos) y neto −0,040 a −0,045.
- **Pregunta 2, ¿de dónde sale?** De ningún lado: elegir los 50 días más parecidos da lo mismo que elegir 50 al azar (p 0,38 a 0,88).

Variantes: 6.

| Prueba | Operaciones | Bruto | Neto | Contra el azar | Mercados a favor |
|---|---:|---:|---:|---:|---:|
| Días parecidos, 3 días | 15.828 | −0,005 | −0,045 | p 0,88 | 1 de 16 |
| Días parecidos, 10 días | 15.830 | −0,002 | −0,042 | p 0,68 | 0 de 16 |
| Con deformación de 2 días (DTW) | 16.047 | +0,001 | −0,040 | p 0,38 | 0 de 16 |

| ¿Conviene apagar las reglas cuando la distribución cambió? (Wasserstein) | Cambió mucho | Resto | p | p al descontar volatilidad |
|---|---:|---:|---:|---:|
| 19 reglas de índices (8.522 operaciones) | +0,087 | +0,111 | 0,31 | 0,09 |
| 8 reglas de otros mercados (2.693) | +0,088 | +0,071 | 0,87 | 0,79 |

- En los índices la diferencia va en el sentido esperado, pero no llega a la vara. Y aun en el estado malo las reglas ganan: apagarlas quita ganancia.
- **Un día que manda:** recortar el día más grande de la volatilidad de 42 días empeora el pronóstico (error −8,2931 contra −8,2964; mejora en 6 de 16 mercados). Ese día trae información: no hay que sacarlo.

## Lo demás del documento, sin medir porque ya hay respuesta
- **Optimización bayesiana:** busca más rápido lo que acá ya se vio que no conserva (F-OPTIMIZAR-INTRADIA-NO-PAGA).
- **Contar pruebas, dejar datos sin tocar y comparar contra una base:** ya es regla del proyecto.
- **Cuánto depende de pocos días:** ya se publica («sin las 10 mejores») y fue lo que avisó en la ruptura de Nueva York.
- **Fondos, políticos y directivos:** hasta 45 días de atraso; no sirve para intradía.

**No repetir** con otro largo, otra cantidad de vecinos ni otra ventana.
