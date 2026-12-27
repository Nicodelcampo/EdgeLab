# Tercera tanda de obligados: diez reglas nuevas, ninguna paga sola; una pista para las rupturas del Nasdaq

Estado: EXPLORACION (sólo DESC). No confirma nada.
Frecuencia: las diez reglas, de 0,7 a 8,7 días por mes; la pista, 0,65 días por mes.
Lectura en dos preguntas: (1) ¿gana neto? Ninguna de las diez lo hace con firmeza. (2) ¿De dónde sale la pista? De las rupturas con contexto el día después del balance de una gigante tecnológica.

Ideas escritas antes de medir: `IDEAS.md`. Se miraron 10 reglas, 25 vecinas, 7 cruces con rupturas y 15 cortes de control en dos rupturas. Números en ATR por operación, costo real.

## Las diez reglas (`TABLA.csv`)

| Regla | Ops | Bruto | Costo | Neto | Control bruto | Lectura |
|---|---|---|---|---|---|---|
| COBERTURA_PRODUCTOR (CL, NG) | 298 | +0,073 | 0,026 | +0,047 (t 1,2) | +0,015 | pasó el tanteo, cayó con las vecinas |
| GIGANTE_DIA (NQ, ES) | 435 | +0,040 | 0,039 | +0,001 | +0,007 | empata |
| GIGANTE_RUPTURA (sin contexto, desde 2018) | 194 | +0,052 | 0,010 | +0,042 (t 2,7) | +0,011 | todo sale de los días con contexto |
| GIGANTE_VISPERA | 685 | +0,036 | 0,043 | −0,008 | +0,040 | es la suba de siempre |
| YEN_REPATRIA | 110 | +0,031 | 0,027 | +0,004 | +0,072 | peor que los otros meses |
| COBERTURA_HIPOTECAS (ZN, ZB) | 701 | +0,020 | 0,083 | −0,063 | −0,008 | no paga el costo |
| VOL_SALE, VOL_ENTRA, CRUCE_LENTO, METAL_SIN_CHINA | 2.788 | −0,03 a +0,02 | 0,04 | negativo | cerca de 0 | nada |

**Energía tras una suba fuerte.** Vender CL y NG después de 5 sesiones de suba da p 0,026 contra días al azar. Pero con 10 sesiones queda en +0,004, con umbral 3 en +0,001 y desde 2020 deja 0,017 neto. Si la causa fuera la cobertura del productor, una suba mayor debería pagar más. No se sigue.

## La pista: rupturas el día después del balance de una gigante

Apareció al cruzar GIGANTE_RUPTURA con el contexto, o sea después de mirar. Neto en R por día operado (`BALANCE_Y_RUPTURA.csv`):

| Regla con contexto | Día posterior al balance | Los demás días | Azar p |
|---|---|---|---|
| ORB_NQ desde 2018 (donde se vio) | +0,420 (68 días) | +0,134 | 0,011 |
| RUPTURA_PREVIA en NQ desde 2018 | +1,103 (68) | +0,178 | 0,002 |
| ORB en ES desde 2018 | +0,354 (63) | +0,063 | 0,014 |
| ORB en RTY desde 2018 | +0,145 (76) | +0,028 | 0,145 |
| ORB en YM desde 2018 | −0,101 (75) | +0,031 | 0,887 |
| ORB_NQ antes de 2018 | −0,046 (109) | −0,031 | 0,555 |

- **A favor** (`BALANCE_CONTROLES.csv`): sin sus tres mejores días sigue arriba (+0,278 y +0,716). Los dos o tres días siguientes no lo muestran (+0,010 y +0,171). En ORB_NQ crece por época: +0,27, +0,33, +0,59.
- **En contra:** los casos comparten casi los mismos días, así que no son seis pruebas. En YM y antes de 2018 no está. Sin contexto tampoco (−0,10 R, igual que el resto). La lista de gigantes es la de hoy.
- **Antecedente:** el filtro de índice débil mostraba una diferencia parecida en DESC (0,32 R) y en REP y HOLDOUT fue en contra.
- **¿Se puede confirmar?** REP y HOLDOUT de las dos rupturas ya se leyeron. Fuera de DESC habría unos 60 días con contexto: alcanza para ver el efecto entero cerca de una vez cada dos, y la mitad del efecto, una de cada cinco (cuenta aproximada, con el desvío de DESC). No conviene gastar una excepción.

**Uso.** No filtra ni agrega días: dice en cuáles vale menos la pena saltearse la operación. No cambia el tamaño hasta tener datos nuevos.

## Verificación

Con código aparte sobre las velas crudas: 354 de 354 operaciones iguales (GIGANTE_DIA en NQ y COBERTURA_PRODUCTOR en CL). Las 226 fechas de evento caen en la sesión siguiente a un balance y ningún control lo hace.

## Qué sigue

Van 27 reglas de obligados en futuros y ninguna nueva paga sola con firmeza. No conviene una cuarta tanda igual.
