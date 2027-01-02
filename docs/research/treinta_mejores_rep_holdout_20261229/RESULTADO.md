# Las treinta mejores nunca abiertas no sobreviven: afuera ganan cero neto (resultado, 2026-12-29)

Estado: RESULTADO de [PREREGISTRO.md](PREREGISTRO.md) (`TREINTA_MEJORES_REP_HOLDOUT_20261229`). Generado por `python -m edgelab cerrar` desde `LECTURA.json` y los JSON de la corrida; no editar a mano.
Herramientas: `docs/research/treinta_mejores_rep_holdout_20261229/universo.py`, `docs/research/treinta_mejores_rep_holdout_20261229/medir_todo.py`, `docs/research/treinta_mejores_rep_holdout_20261229/elegir.py`, `docs/research/treinta_mejores_rep_holdout_20261229/propias.py`, `docs/research/treinta_mejores_rep_holdout_20261229/leer.py`, `docs/research/treinta_mejores_rep_holdout_20261229/verificar.py`.

**Veredicto: NO_SOBREVIVEN: juntas dejan −0,0028 desvíos netos por operación en REP y HOLDOUT contra 0,1154 en DESC (p 0,5671). Con 11.746 operaciones la prueba tenía fuerza: si conservaban la mitad se veía en 96 de cada 100 casos. La vara que las había descartado acertó.**

Lectura en dos preguntas: ¿gana? No: neto −0,0028, t −0,13; 15 de 30 en positivo, lo mismo que tirando una moneda. ¿De dónde? El bruto sí es distinto de cero (0,0603, t 2,99): queda 34 % del de DESC y alcanza justo para pagar el costo. Los mismos lados en otras fechas dan −0,0423 neto (p 0,0673).

## Las treinta juntas, en desvíos por operación
| Corte | Reglas | Operaciones | Bruto | Neto | t | p | Placebo | Conserva |
|---|---|---|---|---|---|---|---|---|
| REP y HOLDOUT (decide) | 30 | 11.746 | 0,0603 | −0,0028 | −0,13 | 0,5671 | −0,0423 | −0,024 |
| Sólo REP | 30 | 4.640 | 0,0626 | 0,0007 | 0,02 | 0,5114 | −0,0502 | 0,006 |
| Sólo HOLDOUT | 30 | 7.106 | 0,0589 | −0,005 | −0,23 | 0,5921 | −0,0369 | −0,043 |
| Desde 2020 | 30 | 5.245 | 0,0449 | 0,0052 | 0,15 | 0,4466 | −0,0055 | 0,047 |
| 13 de familias nunca leídas | 13 | 5.054 | 0,0517 | −0,0159 | −0,59 | 0,7236 | −0,0498 | −0,115 |
| 17 de familias ya leídas con otra ficha | 17 | 6.692 | 0,067 | 0,0074 | 0,31 | 0,3842 | −0,0405 | 0,075 |
| Las 15 mejores | 15 | 7.970 | 0,0723 | 0,0042 | 0,17 | 0,4379 | −0,0502 | 0,033 |
| Las 15 siguientes | 15 | 3.776 | 0,0432 | −0,0127 | −0,56 | 0,7071 | −0,0312 | −0,126 |
| Sin fin de mes en divisas | 29 | 11.609 | 0,0566 | −0,0066 | −0,31 | 0,6338 | −0,0436 | −0,062 |
| Índices | 21 | 9.303 | 0,0628 | 0,0013 | 0,05 | 0,4751 | −0,0384 | 0,013 |
| Lo demás | 10 | 2.443 | 0,0534 | −0,0139 | −0,46 | 0,6816 | −0,0534 | −0,085 |
| DESC (donde se eligieron) | 30 | 16.132 | 0,1759 | 0,1117 | 8,3 | 0,0002 | −0,0382 | 1,0 |

## Una por una, en rangos medios (descriptivo)
| Regla | Mercado | Operaciones | t en DESC | DESC neto | Afuera bruto | Afuera neto | t |
|---|---|---|---|---|---|---|---|
| FIN_DE_MES_DIVISAS | 6E+6B | 137 | 4,58 | 0,2211 | 0,0984 | 0,0698 | 1,03 |
| P80_NOCHE | ES+NQ+YM+RTY | 617 | 2,44 | 0,0653 | 0,0805 | 0,0445 | 0,85 |
| UNA_DE_4__NOCHE__SIN_STOP | ES+NQ+YM+RTY | 2.590 | 2,3 | 0,0263 | 0,038 | 0,0025 | 0,14 |
| BCE_SIGUE | 6E+6B | 85 | 2,29 | 0,25 | 0,1756 | 0,1161 | 0,89 |
| CIERRE_CONFIRMADO | ES+NQ+YM+RTY | 922 | 2,09 | 0,0308 | 0,0311 | 0,0049 | 0,25 |
| 77c2e2_IBS__DIA__GIRO_ST05@CL | CL | 177 | 2,06 | 0,174 | 0,0301 | −0,0757 | −0,75 |
| ID15_16FUT_1815_SIN | 16 futuros | 1.672 | 2,01 | 0,08 | −0,0353 | −0,1018 | −2,26 |
| a04fff_CTRL_R5__DIA__ST15@RTY | RTY | 334 | 1,92 | 0,0382 | 0,0066 | −0,0062 | −0,37 |
| 4b1bd5_IBS_O_ESTRES__SESION__SIN_STOP@NKD | NKD | 199 | 1,85 | 0,1368 | 0,1137 | −0,0005 | −0,0 |
| 25e998_DOS_DE_4__DIA__STOP15@CL | CL | 105 | 1,85 | 0,0708 | 0,0184 | −0,0077 | −0,17 |
| fbd2e3_PREDATO_EMPLEO_VIX_BAJA@NKD | NKD | 38 | 1,84 | 0,3058 | −0,0074 | −0,1233 | −0,81 |
| 537efd_CONTEXTO_RUPTURA__09:30-15:55__ruptura_rango:rangos=15,vela=@RTY | RTY | 436 | 1,79 | 0,0953 | 0,1093 | 0,0555 | 0,9 |
| SIG_FOMC_a0930 | GC+SI+HG+6E+6B+6J | 371 | 1,78 | 0,1202 | 0,0318 | −0,0057 | −0,1 |
| PREDATO_EMPLEO_VIX_BAJA | ES+NQ+YM+RTY | 186 | 1,78 | 0,0626 | 0,0697 | 0,0317 | 0,83 |
| 46dc65_DOS_DE_4__NOCHE__SIN_STOP@NKD | NKD | 101 | 1,77 | 0,2092 | 0,0045 | −0,0989 | −0,58 |
| 8837f5_ID57_C2VZ_LIM_PURO_1635_S1@ES | ES | 272 | 1,74 | 0,0554 | −0,0148 | −0,03 | −0,82 |
| 7e8b56_ESTRES_VIX__ASIA@YM | YM | 163 | 1,67 | 0,0315 | 0,0539 | 0,0162 | 0,51 |
| f00d8f_PREDATO_CPI_VIX_BAJA@6J | 6J | 50 | 1,66 | 0,1987 | −0,1616 | −0,2108 | −2,05 |
| B2_FOMC_MIN_PRE_0930_1355 | ES+NQ+YM+RTY | 225 | 1,65 | 0,1042 | 0,0444 | 0,0031 | 0,08 |
| 6e6cf1_CTRL_CAIDA__SESION@RTY | RTY | 137 | 1,61 | 0,1031 | 0,1135 | 0,095 | 1,06 |
| 817d7c_IBS__DIA__BARRIDA_LARGA_ST10@EMD | EMD | 107 | 1,6 | 0,0682 | 0,0786 | 0,041 | 0,89 |
| 02fceb_C2VZ__SESION__FIJA@EMD | EMD | 231 | 1,58 | 0,1003 | 0,1208 | 0,0698 | 0,92 |
| 947e6d_ID50_LIM025_PURO_S1@6E | 6E | 139 | 1,57 | 0,0519 | −0,0162 | −0,0232 | −0,44 |
| c96648_IND_TODOS__DIA__SIN@RTY | RTY | 930 | 1,54 | 0,032 | 0,0356 | 0,0147 | 0,66 |
| e2a833_IBS10__COLA@NG | NG | 168 | 1,54 | 0,0213 | 0,0539 | 0,0165 | 1,24 |
| ACUERDO_FRESCO | ES+NQ+YM+RTY | 792 | 1,54 | 0,0402 | −0,0002 | −0,0379 | −1,5 |
| 29abd2_ID14_COMPUESTO_SIN@EMD | EMD | 454 | 1,51 | 0,0423 | 0,0092 | −0,0202 | −0,61 |
| e189e3_TESTIMONIO@NKD | NKD | 19 | 1,5 | 0,2259 | −0,2015 | −0,2871 | −1,48 |
| fbd2e3_PREDATO_EMPLEO_VIX_BAJA@CL | CL | 47 | 1,49 | 0,0976 | −0,0401 | −0,076 | −1,07 |
| 9a7747_ACCIONES_SIN_REFUGIO__SESION__ST15@ES | ES | 42 | 1,47 | 0,1136 | 0,1098 | 0,0802 | 0,87 |

## Qué se aprendió
- **La forma de medir no hay que reemplazarla.** Lo que la vara tira, tomado en grupo, no paga. La lectura de las diez (34 % conservado, sin concluir) no se repitió con el triple de reglas.
- **Del bruto queda un tercio (0,343) y el costo no se achica: por eso el neto se va a cero.** Pero pedir más bruto por costo en DESC no alcanza para elegir: las 13 reglas que ahí tenían más de 3,5 veces su costo dejan afuera −0,0065, igual que las demás (corte mirado después de leer).
- El orden de la lista casi no predice: la correlación entre el puesto en DESC y el de afuera es 0,112. La mejor t de afuera es 1,24: ninguna llega a 2.
- Ni REP, ni HOLDOUT, ni desde 2020, ni las familias nunca leídas dan un grupo que gane.
- Verificado desde velas crudas en 14 reglas: mismo signo en todas las operaciones salvo una de cada mil en una.

## Límites
- El placebo, que descuenta estar comprado en índices que subieron, deja la diferencia sin probar (p 0,0673).
- 122 fichas no se pudieron rehacer porque faltan datos en esta copia.
- Las tandas con programa propio (acciones, cripto, picos, metales de noche) no guardaron su regla como ficha y no entraron.

## Sin medir
- Último holdout (desde el 2026-10-01): sellado.
- Tandas con programa propio que no guardaron ficha.

Frecuencia: 11.746 operaciones en 105 meses de REP y HOLDOUT: 112 por mes entre las treinta.
Diagnóstico de grilla: treinta reglas fijas; sin elección de parámetros en esta campaña.
K68: excluye — la sesión de un empalme y la siguiente.
