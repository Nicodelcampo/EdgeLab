# Sorpresas del día: el golpe sin aviso ya viene cobrado (2026-12-29)

Estado: EXPLORACION, sólo DESC. Plan escrito y subido antes de medir: [IDEAS.md](IDEAS.md). Números: `TABLA.csv`, `INDAGAR.csv`. Código: `golpes.py`, `medir.py`, `indagar.py`, `control.py`.
Frecuencia: de 0,4 a 13 días por mes según la regla.
Lectura en dos preguntas: ¿gana? No: once de doce pierden y la otra da +0,014 rangos netos (t 0,4). ¿De dónde sale lo que hay? De unos pocos días de noticia enorme.

**Variantes miradas:** 12 reglas y 54 cortes posteriores de una sola.

| Regla | Días por mes | Bruto | Costo | Neto | t neto | Control (bruto) |
|---|---|---|---|---|---|---|
| SIN_AVISO: seguir el golpe | 13,2 | −0,004 | 0,045 | −0,050 | −6,4 | +0,025 |
| BONOS_A_BOLSA | 1,6 | +0,014 | 0,035 | −0,022 | −1,0 | +0,134 |
| CRUDO_A_BONOS | 2,5 | +0,020 | 0,082 | −0,062 | −4,1 | +0,021 |
| HUIDA | 0,4 | +0,024 | 0,036 | −0,012 | −0,3 | +0,033 |
| SOLO_BOLSA (en contra) | 0,9 | −0,015 | 0,035 | −0,050 | −1,6 | −0,080 |
| SALTA_EL_YEN | 2,0 | +0,026 | 0,036 | −0,010 | −0,5 | +0,019 |
| ORO_A_PLATA | 0,6 | +0,008 | 0,047 | −0,039 | −1,5 | +0,038 |
| GOLPE_DE_NOCHE | 1,8 | −0,009 | 0,034 | −0,043 | −1,0 | +0,017 |
| SIGUEN_OPERANDO | 6,2 | 0,000 | 0,045 | −0,045 | −2,9 | −0,025 |
| SEGUNDO_GOLPE | 3,2 | −0,009 | 0,046 | −0,055 | −2,3 | +0,006 |
| FALSA_ALARMA | 2,7 | −0,010 | 0,046 | −0,056 | −2,2 | −0,008 |
| **TODOS_A_LA_VEZ** | 1,0 | **+0,063** | 0,049 | +0,014 | +0,4 | −0,016 |

En rangos diarios medios. El mejor de doce al azar llega a t 2,61 de bruto; el mejor de acá tuvo 1,85.

## Qué se aprende
- **Un golpe aislado, avisado o no, no dice hacia dónde va lo que sigue.** El bruto de SIN_AVISO es cero en 5.426 operaciones: ni seguirlo ni ir en contra paga.
- **El arrastre a otro mercado ya ocurrió dentro de los 5 minutos.** Cuando el otro mercado no se movió, tampoco se mueve después.
- **Sólo cuando saltan tres clases de activos juntas queda algo:** le gana a su control (t 2,3) y crece al sostener más (60 minutos +0,009, 3 horas +0,014, hasta el cierre +0,044 neto). Desde 2020, +0,057 a +0,129.
- **Pero no alcanza:** 145 días en 19 años, t 0,9 como mucho, y sin los cinco mejores días la suma pasa de +9,8 a −21,9. Con cuatro clases, o admitiendo golpes en horario, no mejora con claridad. Es una apuesta a la próxima noticia enorme, no una pata para una cuenta.

## Control de errores
- Alterando todo desde las 10:00 en sesiones sueltas, las operaciones con entrada hasta esa hora quedan idénticas: 0 distintas de 642.
- **Error mío en la prueba:** la primera versión alteraba sesiones cercanas entre sí, contaminaba los umbrales de las siguientes (310 sesiones de historia) y marcó 190 diferencias falsas. Ahora las separa 330.

## Qué queda
Cerrado como fuente de reglas. No se midieron noticias de una acción sola: los datos por acción se borraron al reiniciar la máquina, y las familias parecidas (balances, saltos, 8-K) ya fallaron fuera de DESC.
