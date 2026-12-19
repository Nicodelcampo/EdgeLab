# El rezago nocturno de los índices chicos no paga: EMD se pone al día apenas (bruto 0,11 R) y el costo es seis veces mayor; RTY casi no se rezaga (resultado, 2026-12-19)

Estado: RESULTADO de [PREREGISTRO.md](PREREGISTRO.md) (`REZAGO_NOCTURNO_CHICOS_20261219`). Generado por `python -m edgelab cerrar` desde `LECTURA.json` y los JSON de la corrida; no editar a mano.
Herramientas: `tools/rezago_nocturno_chicos_20261219.py`.

**Veredicto: NO_PASA_DESC: EMD deja −0,5759 R neto por operación (bruto 0,1097, costo 0,6856; t mensual −5,96) y RTY −0,5479 R. REP queda sin leer.**

Lectura en dos preguntas: ¿gana? No. Las dos pierden en DESC; ninguna nominada. ¿De dónde? El rezago existe en EMD (6,6 eventos por mes) y en 2008–2021 el chico se ponía al día algo (bruto 0,21–0,25 R), pero menos que el costo del contrato completo en 15 minutos; desde 2022 ni el bruto es positivo. No le gana a los impulsos donde el chico sí acompañó (p placebo 0,8953). RTY acompaña a ES casi siempre: 2,4 eventos por mes y bruto nulo.

## DESC (R por operación; 1 R = desvío de 5 min de ES llevado a 15 min)
| Regla | Ops | Ops/mes | Bruto | Costo | Neto | Neto adverso | t mensual | p placebo |
|---|---|---|---|---|---|---|---|---|
| EMD_REZAGO | 915 | 6,63 | 0,1097 | 0,6856 | −0,5759 | −0,7947 | −5,96 | 0,8953 |
| RTY_REZAGO | 148 | 2,39 | −0,0532 | 0,4947 | −0,5479 | −0,7709 | −1,51 | 0,8254 |

## Qué se aprendió
- El lead-lag por negociación fina existe en EMD de noche, pero el bruto de ponerse al día no cubre el costo de un contrato completo a 15 minutos.
- RTY moderno no se rezaga de noche: acompaña a ES en la gran mayoría de los impulsos.

## Límites
- Costo del contrato completo (no hay micro MidCap con costo canónico).
- Entrada y salida a la apertura de la primera vela real: en un mercado fino eso ya incluye parte del ajuste.
- Umbrales fijos (3σ, mitad de beta, 15 min) sin grilla.

## Sin medir
- Entrada pasiva (límite) en el chico.
- Rezago entre Europa y EE. UU. en la madrugada.

Frecuencia: EMD 6,63 operaciones por mes; RTY 2,39.
Diagnóstico de grilla: reglas congeladas sin grilla; conteo previo sin ganancias para fijar el encaje.
Episodios: No aplica: no nominada.
K68: excluye — sesiones con empalme en cualquiera de los dos mercados afuera.
