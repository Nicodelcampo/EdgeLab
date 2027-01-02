# La lógica de U1-CRUZADO adaptada a cada mercado

Estado: EXPLORACION, sólo DESC. No se abre familia nueva.

**Pregunta (Nico):** ¿conviene lanzar corridas con sus indicadores y una lógica parecida a U1-CRUZADO, adaptándola antes a cada activo?

**Qué se midió.** Área de 3 o 5 zonas LUX-IMB; el precio se aleja 4 u 8 veces su altura y vuelve el 75 %; se entra hacia el área, con objetivo en
el borde lejano y stop detrás del extremo (tope de 3 veces el objetivo). El ancho del área no es de 40 puntos sino 0,05, 0,10 o 0,20 del rango
medio de 20 sesiones de cada mercado. Sale a los 240 minutos o a las 16:55 NY.
- 14 futuros con sus propias zonas y 5 pares con la señal en el CFD (ES, RTY, 6E, 6B, CL): 19 combinaciones por 12 variantes = **228 celdas**, 2006-2026.
- Control: la misma área corrida 2 y 3 anchos hacia arriba y hacia abajo, con la misma entrada y salida.
- Zonas y disparos comparados con el código original en 40 sesiones de NQ: 1.943 zonas y 49 disparos iguales.

**Resultado** (en rangos medios de sesión)

| Señal | Bruto real | Bruto del control | Neto |
|---|---:|---:|---:|
| Zonas del futuro (14 mercados) | +0,0007 | −0,0009 | −0,038 |
| Zonas del CFD (5 pares) | +0,0006 | −0,0020 | −0,027 |

- **Sólo 1 de 228 celdas queda neta positiva** (NG, +0,002, t 0,15). El bruto es casi cero y no se separa del control: el área no agrega nada.
- Se gana cerca del 70 % de las veces, pero también con áreas falsas: sale de tener el objetivo más cerca que el stop.
- NQ con la celda más parecida a U1: 2006-2019 −0,040 neto (679 operaciones), 2020-2024 −0,014 (245), **2025-2026 +0,023 (66, t 1,2)**. Es el mismo
  período en que se encontró U1, así que no es una prueba aparte. Los otros índices no lo acompañan en 2025-2026 (cinco juntos, −0,012).

**Límites.** Falta el par original (USATECH a NQ), que no está en este equipo; su versión escalada ya se había medido (−0,030 y −0,016 R en
`rescate_tier1b_a5_20261208`). Cada sesión empieza de cero, sin áreas del día anterior. Las variantes comparten operaciones: no son 228 pruebas independientes.

**Error corregido en el camino.** Los CSV de `m1dk` de Russell y petróleo están en UTC; con otra hora la correlación caía a 0,33 y 0,10. Ahora `medir.py` se
detiene si el CFD no coincide con el futuro minuto a minuto (0,97 y 0,98).

**Qué sigue.** No lanzar más variantes de áreas con regreso. U1-CRUZADO queda congelado, a la espera de operaciones nuevas. El único uso de las zonas con pista viva es
como contexto de una ruptura (`F-CAMINO-LIBRE-ZONA-CONTRARIA`).
