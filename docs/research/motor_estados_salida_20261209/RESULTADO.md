# MOTOR_ESTADOS_SALIDA: resultado (2026-12-09)

Estado: RESULTADO — SIN NOMINADOS EN DESC (refutada en descubrimiento según el pre-registro; REP sigue sin leer).

## DESC (ES, NQ, YM, RTY; cada estado simulado por separado, salida por señal de Carril 2, stop 1,5 ATR, tope 10)
Mejores estados × lado por z (R neto por operación, bootstrap por sesión, una cola):

| H9 | n | R | z |   | H18 | n | R | z |
|---|---|---|---|---|---|---|---|---|
| ba largo | 672 | +0,065 | 1,61 |   | baX largo | 303 | +0,147 | 2,32 |
| bc largo | 1.032 | +0,043 | 1,35 |   | aaX largo | 294 | +0,104 | 1,47 |
| bb largo | 469 | +0,056 | 1,19 |   | bcX largo | 274 | +0,093 | 1,36 |
| aa largo | 585 | +0,021 | 0,44 |   | bbX largo | 133 | +0,095 | 1,10 |

Ningún corto con z > 1,02. Tabla completa (18 y 36 celdas) en `DESC.json`.

Lectura en dos preguntas: P1 no se llega a leer — BH q 0,10 no nomina ninguna celda (18 en H9, 36 en H18; el mínimo p es 0,010 en baX,
que con 36 pruebas necesita ≤ 0,003). P2 no aplica.

## Qué dice
- La salida por señal no rescató la idea: los mejores estados quedan en +0,04 a +0,07 R en H9.
- Lo que sí se ve: los días de **expansión** seguidos de un cierre que no es el mínimo (baX, aaX, bcX) dan los largos más fuertes, +0,09 a
  +0,15 R. Es una pista débil (z 1,4–2,3, n ≈ 300), no un resultado.
- Contexto: en DESC (2008–2025, 7 de 12 meses de cada año) el IBS de Carril 2 también da poco (+0,01 a +0,02 R); su fuerza estuvo en REP.
  El mecanismo de reversión de un día en índices existe, pero es chico frente al ruido de 17 años en esta partición.

Diagnóstico de grilla: 18 + 36 celdas estado × lado, sin barrido de perillas; todas publicadas.
Episodios: ≈ 1.200 sesiones por índice; celdas con n ≥ 133.
Frecuencia: 0 operaciones por mes (sin nominados).
