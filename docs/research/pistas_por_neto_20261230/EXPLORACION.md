# Pistas intradía sin leer, ordenadas por neto: ninguna lista para confirmar

Estado: EXPLORACION (sólo DESC; REP y HOLDOUT sin abrir). 2026-12-30. Criterio escrito antes en `IDEAS.md`.
Frecuencia: miedo con precio bajo la mitad de ayer, 5 días por mes activo (415 noches en 14 años).
Lectura en dos preguntas: Pregunta 1, ¿gana neto? La única que cumple lo escrito, `MIEDO_UNICO`, +0,120 rangos (t 3,2), pero desde 2022 +0,029. Pregunta 2, ¿de dónde sale? De 2020-2021 (+0,398 en 60 noches) y de noches de reglas que ya se leyeron afuera.
Variantes: 2 agregados más 203 fichas (545 series por mercado) de 19 ideas.

## 1. Lo que agregan las dos primeras (`AGREGADOS.csv`)
| Agregado | Todo | Desde 2020 | Desde 2022 |
|---|---|---|---|
| Aviso de miedo: precio bajo la mitad de ayer menos arriba | +0,094 (p 0,012) | +0,131 (p 0,043) | +0,014 (p 0,38) |
| IBS: límite 0,25 abajo menos entrar a mercado | +0,006 (p 0,38) | +0,010 | +0,018 |

- **La límite no agrega nada:** ganan las llenadas (+0,064), pero contando los días que no se llenan queda en +0,022, y desde 2020 en cero. El +0,219 publicado contaba sólo las llenadas y medía en desvíos.
- **La mitad del rango cumple la letra del criterio,** pero no conviene gastar otra lectura: elige entre noches que ya se leyeron (PÁNICO, PRIMA_QQQ, SKEW25). El corte más parecido, dos avisos o más, daba +0,139 en DESC y −0,006 afuera. Pasa a seguimiento.

## 2. Todas las reglas con ficha (`ORDEN.csv`)
Tope de la mejor de 19 ideas por azar: 0,191 rangos. Lo pasa una, **comprar la sesión siguiente a una caída fuerte de acciones contra bonos, sin IBS** (+0,239). No es nueva: es `CAIDA_FUERTE` con otro nombre, que en REP perdió (−0,057 R), también sin los días de IBS. Las tres que siguen (+0,177, +0,089 y +0,080) son la misma compra tras una caída y no pasan el tope. El resto va de +0,058 a negativo.
El filtro de «ya leídas» de `medir.py` va por nombre de señal y por eso la dejó entrar; lo encontró el buscador nuevo.

## Qué sigue
No queda ninguna pista intradía sin leer que merezca REP. Hacen falta motivos nuevos, no reordenar lo que hay.
