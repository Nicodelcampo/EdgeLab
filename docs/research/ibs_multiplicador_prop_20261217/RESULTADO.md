# El IBS bajo como multiplicador de las estrategias prop: no confirma (DESC ≈ 0, REP positivo sin significancia) (resultado, 2026-12-17)

Estado: RESULTADO de [PREREGISTRO.md](PREREGISTRO.md) (`IBS_MULTIPLICADOR_PROP_20261217`). Generado por `python -m edgelab cerrar` desde `LECTURA.json` y los JSON de la corrida; no editar a mano.
Herramientas: `tools/ibs_multiplicador_prop_20261217.py`, `tools/cartera_lucid.py`.

**Veredicto: NO CONFIRMA. REP: largos 0,1737 desvíos más en sesiones con IBS bajo (p 0,125), todas 0,0653 (p 0,2434); ninguna pasa BH sobre 2. DESC, con 4 veces más operaciones: −0,0182 y 0,0093.**

Lectura en dos preguntas: ¿gana? No como filtro general de la cartera: en DESC la diferencia es ≈ 0 con 759 operaciones en días con IBS bajo. ¿De dónde? El multiplicador del informe de Gemini no se reproduce con R medio en desvíos de cada estrategia (Gemini sumó resultados y usó el IBS del NQ para todas). Franklin es la única con diferencia grande en REP (0,4331, p 0,0405) con 19 operaciones; en DESC 0,0335.

## R medio (desvíos de cada estrategia): días con IBS previo < 0,20 menos el resto
| Prueba | DESC dif | DESC p | REP ops bajo | REP dif | REP p |
|---|---|---|---|---|---|
| TODAS | −0,0182 | 0,6136 | 234 | 0,0653 | 0,2434 |
| LARGOS | 0,0093 | 0,4361 | 147 | 0,1737 | 0,125 |

## Por estrategia (descriptivo)
| Estrategia | DESC dif | REP ops bajo | REP dif | REP p |
|---|---|---|---|---|
| Franklin_NQ | 0,0335 | 19 | 0,4331 | 0,0405 |
| T_NQ | 0,0328 | 49 | 0,1289 | 0,2027 |
| R_NQ | 0,1623 | 8 | 0,202 | 0,2792 |
| RQ5_NQ | −0,0352 | 43 | −0,1556 | 0,833 |
| RQ5_ES | −0,0731 | 44 | 0,1333 | 0,2119 |
| ES5N_ES | −0,232 | 16 | 0,1796 | 0,2242 |
| V_NQ | 0,0332 | 50 | −0,0026 | 0,5101 |
| Z_NQ | −0,1608 | 5 | −0,3189 | 0,8038 |

## Qué se aprendió
- El IBS no multiplica a la cartera prop en DESC: los días con IBS bajo rinden igual que el resto.
- En REP los largos rinden más esos días, sin significancia; Franklin es la que más se mueve, con pocas operaciones.
- Z (tendencial) rinde menos esos días en ambos bloques, en línea con F-LENTE-TENDENCIA-ROMPE-REVERSION, sin potencia.

## Límites
- Corrida con un error corregido: la primera versión usaba una etiqueta por día para NQ y ES juntos; la unidad declarada es la sesión de cada índice. Se corrigió y se volvió a correr; las conclusiones no cambian (REP largos p 0,23 → 0,125, sin BH).
- 16 meses REP; potencia baja para diferencias < 0,25 desvíos.

## Sin medir
- Franklin con IBS bajo con más muestra (forward).

Frecuencia: 234 operaciones en sesiones con IBS bajo en 16 meses REP (8 estrategias).
Diagnóstico de grilla: dos definiciones fijadas antes; permutación por sesión de cada índice.
K68: excluye — sesiones con empalme fuera de la tabla de IBS.
