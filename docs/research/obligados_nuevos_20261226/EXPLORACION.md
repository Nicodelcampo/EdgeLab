# Diecisiete reglas con alguien obligado a operar: queda una

> **Después:** la regla del BCE no se repitió en cuatro divisas nuevas (neto −0,006). Queda en seguimiento, no como pista. Ver `grupos_de_eventos_20261226/EXPLORACION.md`.

Estado: EXPLORACION, sólo DESC. No se leyó REP ni HOLDOUT; nada confirmado.
Frecuencia: la que queda opera 0,6 días por mes (82 días en 21 años de DESC).
Lectura en dos preguntas: ¿gana neto? Sí, +0,125 ATR por operación (+0,25 R). ¿De dónde sale? Del día del BCE: el mismo movimiento cualquier otro día no paga.

Ideas y criterio, escritos antes de medir, en `IDEAS.md`. Una sola versión por regla. ATR = rango medio de 20 sesiones completas.

## La que queda: seguir a la divisa después del BCE (`BCE_SIGUE`)
Día de conferencia del BCE: si el euro o la libra se movieron 0,25 ATR o más de 07:40 a 09:30, se sigue ese lado de 09:31 a 15:55, con stop de 0,5 ATR. **Quién está obligado:** fondos lentos que ajustan su cobertura después de escuchar la conferencia, durante horas.

| | Ops | Bruto (t) | Neto |
|---|---:|---:|---:|
| Días del BCE | 105 | **0,152 (2,8)** | **+0,125** |
| El mismo movimiento otros días | | −0,023 | |
| 6E / 6B (con la hora exacta de Fráncfort, 107 ops) | 73 / 34 | 0,151 / 0,177 | +0,126 / +0,144 |

A favor
- Las 26 vecinas de hora, golpe, duración, stop y arranque ganan neto. 16 de 21 años positivos; desde 2020, +0,19 neto.
- De 5.000 sorteos de fechas con el mismo golpe, ninguno la iguala. Aguanta el ajuste por 17 reglas miradas.
- Entrar 5 minutos tarde da lo mismo. Paga casi 6 veces el costo.
- El motor de fichas, escrito aparte, da las mismas 105 operaciones y el mismo bruto.
- `aporte`: suma. Correlación mensual de 0,11 o menos con todas las familias que tenemos.

En contra
- **La prueba afuera, congelada antes, no llegó al corte.** Conjunto: 0,073 contra 0,012 del control, t 1,27 (pedía 1,65).

| Afuera | Ops | Bruto | Control |
|---|---:|---:|---:|
| BCE 2001-2005, euro | 9 | 0,090 | 0,040 |
| Inglaterra 2001-2005 | 2 | −0,041 | 0,125 |
| Inglaterra, 6B | 41 | 0,003 | −0,001 |
| Australia | 30 | 0,073 | 0,021 |
| Suiza | 11 | 0,335 | 0,002 |

- Son 82 días. Sin los 5 mejores baja a +0,047 por día y sin las 10 mejores operaciones queda en cero.
- El euro y la libra se mueven juntos: es una apuesta, no dos.
- **No alcanza sola para una cuenta.** Sirve como pata de canasta.
- Potencia para confirmar, contando sólo fechas: REP y HOLDOUT juntos darían unos 60 días, 65 % si la ventaja es la medida y 26 % si es la mitad.

## Débil: el dato privado del petróleo (`API_MARTES`)
El martes a las 16:30 sale el dato privado de inventarios. Si CL se movió 0,1 ATR de 16:29 a 16:45, seguirlo de 18:05 a 10:25, antes del dato oficial. 149 ops, bruto 0,077 (t 2,4), neto +0,055 (t 1,7). Las 17 vecinas salvo una dan neto positivo. En contra: hay pocos días comparables sin dato, así que no se demuestra que sea el dato (p 0,13), y desde 2023 casi no aparece (10 ops). Se anota, no se arma.

## Las que no
| Regla | Bruto | Costo | Por qué se corta |
|---|---:|---:|---|
| ORO_LIQUIDADO | −0,157 | 0,041 | el metal que cae con la bolsa sigue cayendo (t −2,5) |
| OPCIONES_METAL | −0,046 | 0,040 | no hay freno por opciones |
| OPCIONES_PETROLEO | 0,052 | 0,018 | 39 casos; negativo en años pares |
| GAS_FIN_DE_MES | −0,011 | 0,029 | nada |
| VIERNES_CIERRA | −0,021 | 0,043 | el viernes no se devuelve la semana |
| ALIVIO_DEL_DATO | −0,045 | 0,032 | nada |
| VISPERA_DEL_DATO | 0,034 | 0,034 | pasó el tanteo y se cayó con todos los años |
| FERIADO_AL_DIA | −0,031 | 0,043 | nada |
| RECOMPRAS_ABIERTAS | 0,020 | 0,035 | le gana al control (t 2,1) pero no paga |
| LIQUIDACION_VIX | −0,017 | 0,036 | nada |
| EMISION_BONOS | −0,068 | 0,085 | al revés y caro |
| API_DESMENTIDO | 0,087 | 0,023 | 44 casos, t 1,3 |
| JAPON_SIGUE | 0,128 | 0,056 | mismo signo que el BCE; 47 días, t 1,4 |
| BALANCE_GRANDE | −0,023 | 0,045 | nada |
| AVISO_ENTREGA | 0,017 | 0,039 | nada |

ORO_LIQUIDADO al revés (vender) no se propone: el signo se vio después de medir.

## Qué se miró
17 reglas en su versión base, 35 celdas al profundizar las dos primeras, 34 en el BCE y 5 pruebas afuera.

## Qué queda
- Pieza `BCE_SIGUE`, calendario `config/calendarios/bce.json` y ficha `docs/estrategias/BCE_SIGUE.md`.
- `FECHAS.json`: reuniones de cinco bancos centrales y 697 días con balance de una grande después del cierre. Sirven para otras ideas.
- Siguiente: juntar los eventos raros que ya pagan en una sola canasta de eventos, antes de pedir lectura.
