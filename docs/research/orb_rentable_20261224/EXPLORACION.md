# ORB de NQ con contexto: ¿se puede hacer más rentable?

Estado: EXPLORACION (sólo DESC 2018–2026, 60 meses; nada confirmado). 91 miradas: 84 variantes de gestión, 6 cortes y 1 regla de tamaño. Tres agentes: repositorio, literatura y medición. El control `verifica.py` rehízo la base aparte y dio igual.

**Conclusión: la regla congelada ya está cerca de su techo. Ninguna gestión la mejora de forma distinguible del azar de elegir entre 84 (p corregido 0,94).** No se cambia nada.

**Aviso:** el factor `F-ORB-CONTEXTO-NQ-REP-AL-BORDE` pide no cambiar stop ni salida sobre estos datos. Esta tanda se hizo por pedido de Nico y sólo en DESC. Por eso ninguna variante puede reemplazar a la regla en papel ni usar la lectura de REP ya gastada.

## Gestión
R netos; la base son 817 operaciones, 13,6 por mes, 0,127 R por operación.

| Familia (variantes) | La mejor, elegida a posteriori | R por mes | Sharpe | Caída en R |
|---|---|---:|---:|---:|
| Base | dos cierres del otro lado del VWAP, stop 0,4 ATR | 1,74 | 2,60 | −8,1 |
| Salida (35) | mitad en 2R | 1,73 | 2,72 | −8,2 |
| Stop (9) | extremo opuesto del rango | 2,25 | 2,70 | −9,2 |
| Reentrada (6) | al recuperar la entrada | 1,76 | 2,57 | −8,1 |
| Corte por tiempo (15) | a 120 minutos si no gana | 1,75 | 2,66 | −7,1 |
| Tamaño (6) | menos si el rango inicial es grande | 1,77 | 2,72 | −7,4 |
| Entrada (13) | límite a mitad de camino | 1,48 | 2,34 | −8,3 |

- La salida real es el VWAP: el stop actúa en 19 de 817. Un stop más corto da más R por mes, pero con más caída: es apalancamiento.
- Empeoran: hora fija, trailing sin VWAP, cortar temprano, orden stop en el borde (Sharpe 2,00) y las 12 entradas con límite.
- Elegir en años pares y medir en impares, y al revés: ninguna familia mejora en las dos direcciones.
- Tomar la mitad en 1,5–2R es la única pista débil: supera a su placebo (p < 0,002 en 2R, sin corregir) y suma en pares e impares. Baja algo la variación, no sube la ganancia y pide dos contratos.

## Cortes
| Corte | Operaciones | R por operación |
|---|---:|---:|
| 2 contextos / 3 contextos | 612 / 205 | 0,122 / 0,142 |
| Largos / cortos | 465 / 352 | 0,125 / 0,131 |
| Rango de 15 / de 60 minutos | 582 / 235 | 0,110 / 0,170 |

Poner más tamaño con 3 contextos no ayuda: Sharpe 2,53 contra 2,60, p de placebo 0,17. La ventaja está pareja entre lados, lo que habla bien de la regla.

## Afuera
Resumen de un agente que leyó extractos, sin reproducir números:
- No encontró un ORB de Nasdaq neto y comprobado fuera de muestra. Una réplica del trabajo de 5 minutos en QQQ baja de Sharpe 1,06 a 0,23 con deslizamiento (<https://github.com/giovannibrusco/zarattini-2023-orb-qqq>).
- El volumen relativo ayuda en acciones y da resultados opuestos en índices.
- Ideas no medidas acá: caja angosta de 09:00–09:29, viernes, y seguir el movimiento del día en la última media hora tras un día extremo. Las tres traen evidencia débil.

## Pronóstico honesto
El 0,127 de DESC eligió la regla. En REP quedó 0,057 R, con p 0,108. Ese segundo número es el que corresponde usar para planear.

## Sigue
1. No buscar más variantes de esta regla. Lo que falta es saber cuánto cuesta en vivo: papel en Sim101 con `EdgeLabOrbContexto`.
2. Simular la cuenta exacta con contratos enteros de MNQ y 0,057 R.
3. Aclarar si el HOLDOUT de la familia ORB sigue disponible: `orb_a5_20261118` lo da por gastado y las notas de contexto, por sin abrir. Hasta resolverlo, contarlo como gastado.
