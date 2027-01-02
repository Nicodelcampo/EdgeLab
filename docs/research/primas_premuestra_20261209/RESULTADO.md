# PRIMAS_PREMUESTRA: la canasta de 5 primas da +0,73 en 2006–2010 (39 meses nunca medidos, no concluyente); el calendario, que falló en el holdout, acá gana (2026-12-09)

Estado: RESULTADO — EF4 informativa (pre-muestra), pre-registrado en [PREREGISTRO.md](PREREGISTRO.md) (familia `PRIMAS_PREMUESTRA`,
6 pruebas). Sólo meses DESC+REP de 2006-07 → 2010-12; HOLDOUT y EMBARGO de esos años siguen sellados. Datos: `RESULTADO.json`.
Herramienta: `python tools/primas_holdout_a6.py premuestra`.

## Resultado (exceso de caja, 1x costos, roll ajustado)
| Serie | Meses (desde) | Sharpe | t | p (1 cola) | IC 90 % | Estado | HOLDOUT A5 2011–26 | DESC+REP 2011–26 |
|---|---|---|---|---|---|---|---|---|
| **Canasta de pesos iguales (primaria)** | 39 (2006-09) | **0,73** | 1,32 | 0,094 | −0,15 a 2,07 | NO_CONCLUYENTE | 1,02 | 1,12 |
| FAM_CALENDARIO_FLUJOS | 39 (2006-09) | 1,30 | 2,34 | 0,010 | 0,70 a 1,98 | GANA | −0,44 | 1,22 |
| FAM_BONOS_METALES_MOM_ACTIVO | 39 (2006-09) | 0,97 | 1,75 | 0,040 | 0,13 a 2,07 | GANA | 0,18 | 0,80 |
| FAM_GLOBAL_DUAL_MOM | 39 (2006-09) | 0,96 | 1,73 | 0,042 | 0,06 a 2,02 | GANA | 1,29 | 0,66 |
| FAM_ESTAC_METALES_ENERGIA | 37 (2006-12) | 0,17 | 0,31 | 0,38 | −0,71 a 1,31 | NO_CONCLUYENTE | 0,90 | 0,75 |
| FAM_CREDITO_FTQ_ROTACION | 34 (2007-05) | 0,09 | 0,15 | 0,44 | −0,64 a 1,10 | NO_CONCLUYENTE | 0,29 | 0,62 |

- **La canasta es positiva en un tercer período independiente** (con la crisis de 2008 adentro), pero con 39 meses no alcanza: p 0,094
  contra α 0,05. Potencia previa 0,27 con la mitad del efecto: era informativa desde antes.
- **Las familias rotan:** en cada período ganan familias distintas (calendario gana acá y en desarrollo y pierde en el holdout; metales
  gana en el holdout y no acá). Cuatro de las cinco son positivas en los tres tramos (sólo calendario falla en uno), pero la que lidera
  cambia de un tramo a otro: el orden de desarrollo no predijo ni el holdout ni la pre-muestra. Es la razón medida para operar la canasta
  entera y no elegir familias. Momentum dual global es la más pareja (0,66 / 1,29 / 0,96).

Lectura en dos preguntas: Pregunta 1 NO_CONCLUYENTE (canasta Sharpe 0,73, t 1,32, p 0,094, IC 90 % −0,15 a 2,07, MDE 1,38; meses no usados
para elegir); Pregunta 2 no aplica (primas por exposición); `decidir` → `FORWARD_LO_MAS_SIMPLE` (NO_CONCLUYENTE con prior económico), que
acá no cambia nada: la lectura sólo entra a la posterior de la canasta, que ya está en forward.

Frecuencia: posiciones diarias casi siempre activas; 39 meses, 62 % de meses positivos, +0,41 % por mes en exceso de caja (sin R).
Diagnóstico de grilla: sin grilla; 5 reglas fijas y canasta de pesos iguales.
Episodios: años 2006 +0,4 %, 2007 +6,9 %, 2008 −1,5 %, 2009 +8,8 %, 2010 +1,5 % (4/5 positivos, sólo meses DESC+REP); peor mes 2008-10
(−5,0 %), mejor 2008-11 (+5,5 %): la crisis pasa sin una caída que la canasta no recupere en el mes siguiente.

## Cómo se usó (decidido antes)
- Libro de evidencia: `PRIMAS_CANASTA`, `pre_muestra`, 39 meses, Sharpe 0,73, h 0,25. Posterior: media 0,49 → 0,53, P(>0) 0,97 → 0,99,
  cuantil 20 % 0,27 → 0,33. Sigue PROBABLE; la vía de swing personal pasa de 0,77 a 0,79.
- Ninguna familia se elige ni se descarta por este número.

## Qué no dice
No es una confirmación: con contaminación parcial (las familias madre se midieron 2006–2026 sobre los mismos ETF) y sin significancia, sólo
dice que la canasta no depende de 2011–2026. La prueba que falta sigue siendo el forward.

Aporte al referente: la canasta de primas suma un tercer período no usado (2006–2010) con el mismo signo, sin abrir holdout ni esperar
forward, y queda medido que las familias rotan entre períodos, así que lo operable es la canasta y no la familia ganadora del momento.

> **Corrección 2026-12-30 (K77):** la familia de bonos y metales se midió con cinco fondos en vez de seis (faltaba DBC por un lector mal unido). En DESC eso mueve la canasta de 0,80 a 0,81. Esta cifra no se recalculó.
