# Propuesta: confirmar con forward de una sola mirada y BH q 0,08 (2026-12-12)

Estado: PROPUESTA — no cambia el código ni la gobernanza hasta que Nico la acepte. Sale de UMBRAL_MUESTRA_20261212
([RESULTADO.md](RESULTADO.md)), que cumplió las cuatro partes de su regla pre-registrada.

## Qué cambia
Hoy (E0): la idea congela sus 10 mejores celdas en DESC y se confirma una vez en la réplica de A5 (2/9 de los meses), con p por signo,
BH q 0,10, ≥ 4/5 bloques positivos, media > 0 y ≥ 30 sesiones.

Propuesta principal (F24 + q 0,08), para ideas que pueden esperar:
1. Al congelar la idea se fija también el horizonte de forward: 24 meses.
2. La confirmación se hace UNA sola vez al cerrar los 24 meses, juntando la réplica de A5 con esos meses de forward congelado (el que
   acumula el PR 207), con BH q 0,08. Las puertas no cambian.
3. No se mira antes. Si hace falta vigilar en el medio, se usa el e-proceso del PR 207, que no confirma.

Variante corta (F12 + q 0,08): igual, con 12 meses. Detecta menos (+8 puntos contra +14) pero tarda la mitad. El horizonte se elige
por idea antes de congelar, nunca después de mirar.

Variante sin espera (P12 + q 0,08): partir los meses DESC 1/2 para exploración y 1/2 para réplica en vez del 7:2 de A5, con BH q 0,08.
Detecta +12 puntos sin esperar, pero es una **enmienda a A5** (gobernanza) y obliga a re-partir los meses de las ideas que no se tocaron.

## Lo que se gana y lo que se paga (banco de PR 210, 4 familias, efecto plantado de 0,10 R)

| Opción | Detecta (opción / hoy) | Falsos neto cero (opción / hoy) | Falsos realista (opción / hoy) | Costo |
|---|---|---|---|---|
| F24 + q 0,08 | 0,482 / 0,340 | 0,064 / 0,074 | 0,020 / 0,019 | 24 meses de espera |
| F12 + q 0,08 | 0,424 / 0,340 | 0,063 / 0,074 | 0,017 / 0,019 | 12 meses de espera |
| P12 + q 0,08 | 0,511 / 0,389 | 0,067 / 0,073 | 0,018 / 0,020 | enmienda a A5 |

## Para adoptarla
- F24 o F12: agregar el horizonte al congelado de cada idea (PR 207) y una función de confirmación final con q 0,08; E0 queda para
  las ideas que no tienen forward.
- P12: enmienda escrita a A5 aprobada por Nico, antes de tocar el código.
