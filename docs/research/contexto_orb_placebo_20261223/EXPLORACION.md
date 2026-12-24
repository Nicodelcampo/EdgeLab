# El contexto del ORB y de V supera al mismo contexto de otras fechas

Estado: EXPLORACION (sólo DESC; nada nominado, REP sin gastar). Continúa `docs/research/v_orb_panico_20261223/EXPLORACION.md`.

Motivo: en `docs/research/gamma_al_frente_20261223/EXPLORACION.md` un filtro sin valor subía el Sharpe. El contexto (2 de 3: ayer de ida y vuelta, VIX sin salto, noche a favor) no había pasado por ese control. Placebo: los tres contextos corridos juntos a otras fechas DESC de la misma época. Neto en ATR diario por operación, con costo de mini. ORB: 15 y 60 minutos, sale con dos cierres del otro lado del VWAP.

## NQ desde 2018 (donde se eligió)
| | Sharpe | Placebo, media | Placebo, percentil 95 | p |
|---|---:|---:|---:|---:|
| ORB, 2 de 3 | 2,04 | 0,22 | 0,70 | 0,005 |
| V, 2 de 3 | 1,68 | 0,54 | 1,00 | 0,005 |
| ORB, sólo ayer | 1,33 | 0,20 | 0,68 | 0,01 |
| ORB, sólo noche | 1,83 | 0,20 | 0,73 | 0,01 |
| ORB, sólo VIX | 0,73 | 0,26 | 0,71 | 0,06 |

Le ganó a las 196 versiones corridas. 0,005 y 0,01 son los mínimos posibles con 196 y 99 corridas. La noche y el día anterior hacen el trabajo; el VIX solo aporta poco.

## Donde no se eligió (ORB, 2 de 3)
| | Operaciones | Bruto con contexto | Sin contexto | Neto con contexto | p del bruto |
|---|---:|---:|---:|---:|---:|
| NQ 2008–2017 | 997 | +0,020 | +0,002 | −0,017 | 0,012 |
| ES 2008–2017 | 1.025 | +0,020 | −0,001 | −0,026 | 0,008 |
| ES 2018+ | 849 | +0,040 | +0,009 | +0,022 | 0,008 |
| YM 2008–2017 | 1.014 | +0,005 | −0,010 | −0,026 | 0,032 |
| YM 2018+ | 854 | +0,024 | +0,004 | +0,012 | 0,016 |
| RTY 2018+ | 813 | +0,019 | +0,006 | +0,007 | 0,065 |

RTY 2008–2017 tiene 10 operaciones: no dice nada.

## Lectura
- **El contexto agrega ventaja bruta en los seis casos con muestra**, también en años que no lo eligieron. No es suerte de NQ.
- **Alcanza para pagar el costo sólo desde 2018**, cuando el movimiento crece frente al costo. Antes de 2018 pierde en todos.
- **Corrige lo anterior:** «no viaja a ES ni YM» era por mirar todos los años juntos. Desde 2018 el neto es positivo en los cuatro, aunque chico en RTY.
- Los cuatro índices se mueven juntos: no son cuatro confirmaciones independientes. La evidencia más limpia es 2008–2017.
- El p no descuenta las unas 130 variantes de ORB, V y PÁNICO miradas antes. Los Sharpe siguen inflados por elección.

## Potencia (ORB NQ con contexto)
| | Si el efecto es el medido | Si es la mitad |
|---|---:|---:|
| REP, 18 meses | 89 % | 49 % |
| REP y HOLDOUT, 45 meses | 100 % | 76 % |

## Sigue
1. ORB NQ con contexto pasa a ser el primer candidato para REP, por delante de PÁNICO (66 %). La decisión es de Nico.
2. Si se pide: regla exacta, costo de mini y el contraste contra contexto corrido como segunda pregunta.

## El mismo contexto en 14 módulos que no lo eligieron
> **Corregida el 2026-12-24** por `docs/research/filtros_web_20261224/EXPLORACION.md`: el panel veía un minuto del futuro. Con la hora correcta el p de los 14 módulos es 0,24 (sin W, 0,039) y el Sharpe pasa de 0,75 a 0,90. Las secciones del ORB y de V se sostienen.

Sin tocar nada: 2 de 3, los mismos cortes. 15.037 operaciones DESC de NQ en 1.257 fechas, neto en desvíos de cada módulo, contra el contexto de otras fechas (dos colas). Script `ctx_mod.py`.

| | Con contexto | Sin contexto | t | p |
|---|---:|---:|---:|---:|
| Todos | +0,046 | −0,005 | 2,1 | 0,021 |
| Sin W | +0,074 | −0,013 | 2,9 | 0,003 |
| Sólo noche a favor | +0,056 | −0,006 | 2,4 | 0,016 |
| Sólo ayer | +0,042 | 0,000 | 1,9 | 0,077 |
| Sólo VIX | +0,012 | +0,031 | −0,9 | 0,34 |

- Mejora 12 de los 14 módulos. No mejora P ni W.
- La canasta con contexto hace la mitad de las operaciones (7.481) y gana más en total: 348 contra 306 desvíos. Sharpe 0,79 a 1,22.
- La noche hace casi todo. El VIX no aporta: candidato a salir, sin cambiarlo antes de una confirmación.
- **Cuidado:** son otras operaciones, pero los mismos días de NQ en los que se eligió el contexto. Los años de los módulos se pisan con su armado.
