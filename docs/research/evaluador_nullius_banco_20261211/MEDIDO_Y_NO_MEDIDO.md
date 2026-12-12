# EVALUADOR_NULLIUS: qué se midió y qué no (2026-12-11)

## Medido
- Seis reglas de confirmación sobre los mismos 3.600 mundos del banco de PR 210 (4 familias de tablas reales, sólo filas DESC, signo de
  cada día sorteado): potencia para encontrar la celda plantada a 0,05–0,25 R, P(algún falso) en dos nulos y FDR.
- Control de Nullius como pidió el coordinador: 10.000 corridas al azar por celda con la misma ejecución (stops y objetivos) y el mismo
  corte; concentración del 5 % mejor; slippage doble (una fricción más por operación).
- Diferencias pareadas por mundo con IC 95 % por bootstrap.
- Reproducción exacta de E y E0 contra los números publicados del banco.

## No medido
- El control con velas: con tablas de eventos no hay entradas a cualquier hora; el universo de entradas al azar es el de la tabla
  (todas las definiciones y filtros de la misma forma de operación).
- Control centrado en cero y sorteo por bloques de días: es la variante que podría conservar la potencia sin los falsos. Necesita otro
  pre-registro.
- Ninguna fila de REP, HOLDOUT, EMBARGO o TERMINAL: el cargador no las parsea.
- Familias fuera de las 4 del banco y mundos con más de una celda verdadera.
- Kaggle: no se usó (cuenta principal con 5 sesiones ocupadas; la segunda sin internet). Corrió en la nube de Duet con el mismo código fijo.
