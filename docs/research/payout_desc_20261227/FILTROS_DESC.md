# Oro, petróleo y flujo firmado · Qué aporta a la canasta

Estado: EXPLORACION · Tandas 29 a 33. Sólo DESC. No se abrieron REP, HOLDOUT ni terminal.

**Decisión.** Mantener la base en simulación. Como comparación nueva, priorizar la reversión del oro sin filtro y medirla en paralelo con la base. No extender el filtro de petróleo a toda la cartera. Ninguna variante evaluada da caja media positiva a 90 ruedas al conservar la mitad de la ventaja.

## Qué compra el retiro temprano

La base de este informe es ORB_NQ, TERCER_VIERNES, BCE_SIGUE y TESTIMONIO. El trío agrega oro, Dow y Russell cuando el VIX previo supera 22 y el movimiento entre 09:30 y 10:00 NY revierte el de 03:00 a 09:30. Entra en la dirección de la primera media hora a las 10:02 y sale a las 14:21 o por stop nominal de USD 240 por micro. Utiliza la selección de días y las operaciones preexistentes de la tanda 14. El contrato grande aproxima la ejecución de los micros.

En las tandas 32 y 33 se permite una pata de índices por sesión CME. Se conserva la primera y sus reentradas. En empates se prioriza Nasdaq, Dow y Russell en ese orden. La apertura nocturna de TESTIMONIO precede a la mañana. Eso quita nueve operaciones de la base original de 638 antes de comparar. Oro y euro pueden coincidir con los índices.

| Canasta | Retiro a 90 ruedas | Caja media 90 USD | Retiro a 252 | Caja media 252 USD | Caja negativa 252 |
|---|---:|---:|---:|---:|---:|
| Base | 11,86 % | −50,81 | 57,50 % | 620 | 43,74 % |
| Base + oro sin filtro | 13,28 % | −38,88 | 59,51 % | 646 | 41,71 % |
| Base + oro filtrado | 12,93 % | −37,88 | 59,16 % | 653 | 41,93 % |
| Base + trío sin filtro | 11,09 % | −58,41 | 56,11 % | 568 | 44,72 % |
| Base + trío filtrado | 12,78 % | −38,79 | 59,79 % | 679 | 41,09 % |

Simulaciones Lucid Flex 50K al 40 % según los supuestos del repo, USD 500 de reserva, una cuenta simultánea y un contrato por regla. Dos semillas de 4.000 caminos por escenario, mismos bloques de cinco sesiones, conservando la mitad de la media neta positiva de cada pata. Son remuestreos del mismo DESC, no observaciones independientes ni probabilidades futuras. Caja incluye retiros simulados y gastos de evaluación. Las diferencias pequeñas entre alternativas no establecen una clasificación fiable.

**El oro explica el 74 % del aporte histórico del trío filtrado.** Son USD 2.016 de 2.741 adicionales en el tramo DESC desde 2020. El trío agregó 139 operaciones y desplazó 28 de la base. Sin sus cinco mejores fechas de aporte quedan USD 103, y con fricción adversa en las entradas nuevas quedan −97. El oro solo sin filtro sumó USD 1.925 en 97 operaciones, pero quedó en −435 sin sus cinco mejores días. Su frecuencia individual de 2,11 operaciones mensuales está por debajo del mínimo. Si la base conserva la mitad de su ventaja y las nuevas patas pierden toda su media positiva, la caja a 252 ruedas baja a USD 586 con oro sin filtro y USD 584 con trío filtrado, frente a USD 620 de la base.

## Cuándo falla el filtro de petróleo

En los 60 minutos que terminan dos minutos antes de la entrada se calcula el rango de CL dividido por la apertura absoluta. Si supera la mediana de las 40 sesiones DESC anteriores disponibles a esa hora y la presión estimada por cuerpo y volumen coincide con la posición, se cancela. Los faltantes conservan la operación. CL es un continuo intrasesión sin identificación del contrato. La presión M1 es una aproximación. TESTIMONIO queda intacta porque no hay una hora continua desde la reapertura.

| Regla original | Entradas canceladas | Cambio neto total USD |
|---|---:|---:|
| ORB_NQ | 148 | −3.778 |
| TERCER_VIERNES | 16 | −3.813 |
| BCE_SIGUE | 7 | +700 |
| Cierre NQ con volatilidad alta o curva invertida | 76 | −2.706 |
| Reversión de oro | 29 | +92 |
| Reversión de Russell | 34 | +745 |
| Reversión de Dow | 26 | +1.393 |

En ORB_NQ el promedio retenido subió de USD 40,46 a 45,79 y se perdió dinero frente a operar todas las señales por descartar entradas rentables. En la base original, sin la restricción adicional de una sola pata de índices, el retiro a 90 ruedas cayó del 11,89 % al 5,11 % y la caja media de −52 a −93 USD. Ninguno de los 14 contrastes de caja y exceso por mes y dirección superó Holm al 5 %. La elección posterior del trío aprovechó estos mismos datos. Aunque superó 500 permutaciones en promedio retirando igual cantidad de oportunidades por mercado y año (p nominal 0,008), eso no corrige la selección previa.

## Absorción y agotamiento

Se contrastaron 270 operaciones de oro, libra, euro y yen en 105 ruedas DESC de agosto de 2025 a julio de 2026. Se requirió contrato aprobado, 30 minutos de cierres y volúmenes iguales a M1 y disponibilidad del dato a las 10:02. El signo del volumen firmado de transacciones coincidió con el estimado por velas en 64,1 %. No se puede inferir directamente la identidad de los participantes ni que hubiera absorción.

- En 106 desacuerdos entre precio y flujo firmado, seguir al precio perdió USD 63,49 por operación y tomar la dirección contraria perdió 36,15. En los 164 acuerdos seguir al precio perdió 6,74. Las cifras promedian contratos de distinto valor y no representan una cartera.
- Dentro de los desacuerdos que revierten la noche, el sentido contrario dio +13,08 en 44 casos. Es una subdivisión pequeña, sin prueba independiente.
- Desde 2020, en 625 divergencias con el indicador M1 de ocho mercados, seguir al precio perdió 17,31 USD por operación. Sólo petróleo y oro quedaron positivos, con 19 y 68 casos respectivamente. Ninguno de los ocho mercados conservó un aporte positivo quitando las cinco mejores ruedas. En los días libres de la base, el petróleo sumó −39 USD y el oro −20. La baja correlación diaria también refleja muchos días en cero.

La próxima medición útil es registrar entradas reales de demo del oro y contrastarlas con la base en las mismas ruedas sin cambiar la regla. Conservar los descartes y medir el costo efectivo. No nominar la señal ni comprar evaluaciones a partir de estas cifras.

## Reproducir

Planes IDEAS_29, IDEAS_32 e IDEAS_33. Ejecutar calendario29.py, flujo30.py, independientes31.py, aporte32.py y oro33.py en docs/research/payout_desc_20261227. Requieren el entorno de EdgeLab, las operaciones originales, M1_DIR, FLUJO_DIR y el catálogo de contratos aprobados. Los resultados se conservan en los CSV numerados 29 a 33, incluidas las operaciones de base, las omitidas, el control de azar y los escenarios de retención.
