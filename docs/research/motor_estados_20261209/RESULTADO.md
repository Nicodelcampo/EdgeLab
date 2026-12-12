# MOTOR_ESTADOS: resultado (2026-12-09)

Estado: RESULTADO — SIN NOMINADOS EN DESC (refutada en descubrimiento según el pre-registro; REP no se leyó y queda sin usar).

> **Revisión 2026-12-11 (potencia): «sin nominados en DESC» con z máx 1,67 y REP sin leer no refuta el estado de dos días; queda sin factor, no refutado (`F-MOTOR-ESTADOS-DOS-DIAS-SIN-NOMINADOS-REV`, SIN_FACTOR).** Motivo y fuentes en `docs/research/conclusiones_revisadas_20261211/REVISION.md`.

## DESC (ES, NQ, YM, RTY; 4.815 operaciones largas, ≈ 1.200 sesiones por índice)
R neto por operación del largo, apertura → cierre del día siguiente, stop 1 ATR (z de dos colas, bootstrap por sesión):

| H9 | n | R | z |   | H9 | n | R | z |
|---|---|---|---|---|---|---|---|---|
| aa | 426 | +0,090 | 1,51 |   | bb | 311 | +0,006 | 0,11 |
| ab | 373 | +0,004 | 0,07 |   | bc | 552 | +0,073 | 1,67 |
| ac | 615 | −0,013 | −0,31 |   | ca | 612 | −0,034 | −0,78 |
| ba | 413 | +0,023 | 0,41 |   | cb | 636 | −0,025 | −0,67 |
|    |     |        |      |   | cc | 877 | +0,026 | 0,77 |

H18 (con expansión): el máximo es bcX +0,146 (n 141, z 1,44) y aaX +0,135 (n 189, z 1,34). Detalle en `DESC.json`.

Lectura en dos preguntas: P1 no se llega a leer — ningún estado pasa BH q 0,10 en DESC (9 y 18 pruebas; z máximo 1,67). P2 no aplica.

## Qué dice
- Dirección coherente con el mecanismo, sin fuerza: después de dos cierres abajo (aa) y de un cierre arriba tras uno medio (bc) el largo
  del día siguiente gana ≈ +0,07 a +0,09 R, pero con ≈ 400–550 operaciones no se separa del ruido.
- El día siguiente completo, apertura a cierre, es una tenencia corta frente a la que usa Carril 2 (IBS y Double Seven salen por señal, varios
  días). La información de dos días no agrega, en esta forma, nada que se pueda nominar.
- No se ajustan umbrales ni la salida sobre estos datos (sería elegir con DESC mirado). Una variante (salida por señal como Carril 2) es una
  familia nueva con su propio pre-registro.

Diagnóstico de grilla: 9 + 18 estados × lado, sin barrido; todos publicados.
Episodios: ≈ 1.200 sesiones por índice en DESC; ningún estado concentrado en pocos meses (n ≥ 76 por celda).
Frecuencia: 84 operaciones posibles por mes; con 0 estados nominados, 0.
