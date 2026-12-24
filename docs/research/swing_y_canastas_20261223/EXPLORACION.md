# Swing y canastas: qué caídas conviene comprar

Estado: EXPLORACION (sólo DESC; REP y HOLDOUT sin abrir; unas 1.600 variantes y pares miradas; nada confirmado)

Datos: 32 mercados por sesión desde M1 (2007–2026), con el salto del cambio de contrato descontado. Entrada 18:05, salida 15:55, costos de `edgelab/costos.py`.
Resultados en ATR de 20 sesiones. Las reglas se eligieron mirando todo DESC: los Sharpe de abajo están inflados (ver «A ciegas»).

## Qué queda

| Pata (ES, NQ, YM, RTY, EMD) | Días/mes | Neto por op. | Sharpe | 2018+ | 2022+ |
|---|---:|---:|---:|---:|---:|
| IBS < 0,2 sin filtro, hasta IBS > 0,5 | 5,1 | +0,090 | 0,74 | 0,31 | −0,35 |
| **IBS < 0,3 con miedo** (VIX ≥ 1,1 veces su media de 10) | 1,6 | +0,248 | 1,28 | 1,09 | 0,69 |
| IBS < 0,3 sin miedo | – | +0,026 | 0,22 | −0,09 | – |
| **Noche arriba y día abajo** (noche > 0,3 y día < −0,3 ATR), hasta IBS > 0,7 | 1,9 | +0,275 | 1,16 | 1,19 | 1,75 |
| La misma caída sin noche arriba (2 sesiones) | 6,1 | +0,016 | 0,14 | −0,17 | −0,56 |

- Correlación mensual entre las dos: 0,09. Todos los vecinos probados son positivos. Filtro corrido a otras fechas (120 veces): Sharpe medio 0,34 y 0,23, ninguno llegó al real.
- Costo al doble: 1,15 y 1,03. Al triple: 1,01 y 0,90.
- En una sola sesión (18:05 a 15:55): IBS con miedo 1,20; noche/día 0,66.
- El rango del día es el único de 35 contextos que mejora IBS después de corregir por haber mirado los 35 (t 4,5, p < 0,01).
- Se superpone con PANICO: IBS con miedo es la misma apuesta, no una nueva. La pata nueva es noche/día.

## Lo que juega en contra

- **SPY, DIA y QQQ 1993–2005 (sólo DESC, no eligieron nada).** Noche/día +0,109 (185 op., t 1,4) contra +0,024 si la noche no subió, pero +0,086 si la noche bajó. IBS con miedo −0,007 (130 op.) contra +0,094 sin miedo: **el filtro de miedo no se repite**.
- Capitulación medida sólo con precio en índices 1990–2005: −0,073, t −2,6. Es una propiedad del período moderno.
- **A ciegas:** elegir solo los cinco mejores contextos en una parte y operar la otra da 1,42 contra 1,20 sin filtro (taller a examen), 0,91 contra 0,57 (examen a taller), 1,59 contra 1,16 (2017+ a antes) y 0,44 contra 0,57 (antes a 2017+). La ganancia honesta es cercana a +0,2, y hacia adelante no apareció.
- La mitad «taller» de noche/día es floja (t 1,7; en examen 3,6). Fuera de EE. UU. ambas son débiles (Sharpe 0,2 a 0,4).

## Canastas (peso por riesgo del pasado, 2012+)

| Canasta | Sharpe | Sin 3 mejores meses | Caída máx. (desvíos diarios) |
|---|---:|---:|---:|
| IBS sin filtro + 9 patas de calendario y macro | 1,18 | 1,00 | −28,9 |
| Cambiar IBS por IBS con miedo | 1,46 | 1,30 | −24,3 |
| + noche/día | 1,71 | 1,57 | −22,6 |
| + divisas rezagadas a 20 días | 1,80 | 1,65 | −24,0 |
| Con pesos contraídos (sin divisas rezagadas) | 1,97 | 1,88 | −21,1 |

- Volatilidad objetivo (1,55) y freno en caída (1,53) bajan el Sharpe; el freno achica la caída a −14,5. Doblar en caída no suma.
- T+R+Z + ORB desde 2018: 1,93; con las dos patas en una sesión, 2,29 (ORB descontado al efecto que quedó en REP).
- Molde prop, con la mitad de la ventaja y riesgo diario 0,5 %: T+R+Z pasa 59 % en 64 ruedas; con ORB y las dos patas, 59 % en 76. **No acelera el cobro**: sirve para cuenta swing o capital propio.

## Qué se descarta

- Capitulación en materias primas, bonos, divisas, Europa y Asia; vender euforia; mantener 5 sesiones.
- 176 familias por grupo de mercados (tendencia, retroceso, relativo entre mercados, compresión, día de la semana): netas ≤ 0 salvo bonos a fin de mes (0,85, ya conocida) y rezagadas en divisas (0,50, débil).
- Contexto para fin de mes, crédito, gas, compresión del VIX: nada pasa la corrección.

## Sigue

1. No pedir REP para noche/día todavía: potencia 77 % con el efecto de DESC, 40 % si queda la mitad (como pasó con el ORB). Primero papel o más mercados.
2. En el pilar IBS, seguir en papel las dos versiones (con y sin miedo) sin cambiar la regla operativa: el filtro no se repitió antes de 2006.

Reproducir: `datos.py 1 …` y `2 …` arman el panel; después cada script. Rutas de trabajo en `E:/EdgeLab-turnos/swing_20261223`.
