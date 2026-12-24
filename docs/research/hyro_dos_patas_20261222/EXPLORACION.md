# HyroTrader un paso con FC84 y la ruptura alcista de Nueva York juntas

Estado: EXPLORACION (sólo DESC; nada está confirmado)
Fecha: 2026-12-22

Son las dos reglas congeladas de `../opus_cripto_20261222/` y `../opus_nuevo_cripto_20261222/`; no se eligió ningún parámetro nuevo de mercado. 669 días DESC desde 2022, correlación diaria -0,10.
Cuenta: 60 combinaciones (4 repartos de riesgo, 3 volatilidades, 5 supuestos de ventaja), cada una con dos mínimos del día: velas de 1 hora y el peor caso simultáneo. Los mínimos de las dos patas se suman aunque no coincidan.

## Un paso de USD 100.000, volatilidad 15 %
| Supuesto | FC84 sola: P cobrar en 12 m / neto | Dos patas 2 a 1: P / neto |
|---|---|---|
| Ventaja medida a la mitad | 0,66 / 4.880 | 0,72 / 6.377 |
| Media de los vecinos, a la mitad | 0,57 / 3.474 | 0,63 / 4.530 |
| FC84 sólo en monedas líquidas, a la mitad | 0,47 / 2.038 | 0,54 / 3.051 |
| La ruptura no tiene ventaja | 0,66 / 4.880 | 0,62 / 4.260 |
| Ninguna tiene ventaja | 0,31 / -36 | 0,30 / -135 |

- Sumar la ruptura mejora poco: unos 6 puntos de probabilidad si su ventaja es real, y resta unos 4 si no lo es.
- La ruptura sola no alcanza: 0,27 como máximo a esta volatilidad.
- **Riesgo principal:** en el peor caso simultáneo dentro de la hora, el neto de las dos patas pasa a -2.978 aun con ventaja. El resultado depende de cuánto cae la cuenta dentro de la hora, y eso no está medido con minutos en las altcoins.
- Bajar la volatilidad a 12 % deja 0,65 / 5.216 y +561 en el peor caso: es el único reparto 2 a 1 que no pierde ahí.

## Qué sigue
- FC84 mantiene posiciones 24 horas y HyroTrader lo permite: no hace falta volverla intradía.
- Papel de las dos con volatilidad 12 %, reparto 2 a 1, registrando el mínimo real del día. No comprar la evaluación por este resultado.
- No pedir REP todavía: un pariente (CFC3) falló ahí y las últimas cuatro lecturas de REP no confirmaron.

Reproducir: `../opus_cripto_20261222/panel.py` (arma `_cache`, luego se borra) y `medir.py`.
