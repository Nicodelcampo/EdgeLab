# Qué motivo anticipa, si los datos están sanos y qué pasa en las noticias

Estado: EXPLORACION
Frecuencia: no aplica (son controles de método)
Lectura en dos preguntas:
- Pregunta 1 (¿gana neto?): no mide reglas nuevas. Mide qué rasgo de una regla anticipa su ganancia neta en los años que no se miraron.
- Pregunta 2 (¿de dónde sale?): lo que más anticipa es cuánto gana neto (orden 0,56). Los rasgos del motivo acompañan, no reemplazan.

Variantes miradas: 6 rasgos sobre 42 señales (398 fichas; los dos que comparan con días sin señal, hasta tres fichas por señal) y 2 tipos de motivo.

## Motivos (media de los años contra la otra media)
| Rasgo | Orden | p | Tercio alto | Resto |
|---|---:|---:|---:|---:|
| Cuánto gana neto | 0,56 | 0,000 | +0,119 | +0,003 |
| Le gana al mismo horario sin señal | 0,37 | 0,001 | +0,110 | +0,031 |
| Costo chico contra lo que se mueve | 0,30 | 0,004 | +0,082 | +0,021 |
| A favor en todos los mercados que nombra | 0,30 | 0,007 | +0,080 | +0,013 |
| Ese día el mercado se mueve más | 0,16 | 0,08 | +0,066 | +0,053 |

Son años de DESC, donde esas fichas ya se habían mirado: el orden está algo inflado.

**Por tipo, en las 31 lecturas de REP y HOLDOUT:** las que cobran por quedarse con un riesgo ajeno (opciones caras, espera de la Fed) conservaron 65 % y quedaron a favor seis de seis; el resto, 23 % y 13 de 25 (p 0,022). La agrupación se armó después de ver esos números y son seis casos: es una guía para proponer, no una prueba. Rupturas también conservaron 65 % (tres casos); calendario y metales, cero.

## Datos
- `python -m edgelab datos` da la lista con su lector; `datos --revisar` controla todo en un minuto.
- Cambio de contrato: ninguno escondido adentro de la sesión en los 16 futuros. El detector se probó con los archivos sin coser de 6J y NKD y los encuentra.
- Hay cambios sin marca (GC 11 de 72, NKD 10, ZN 4, ZB 2 y otros cinco mercados con uno). Se miraron GC, ZN, ZB y NKD: el salto más grande posible es 0,12 rangos, salvo uno de NKD en 2014 (0,21).
- **Error encontrado (K84):** 6J y NKD traían unas 350 sesiones de sábado y domingo cada uno, casi todas de una vela. Corregido en el lector. De 18 fichas rehechas ninguna cambia de signo; YEN_PAGO baja de +0,184 a +0,161 en DESC. Sus lecturas de REP y HOLDOUT se hicieron con el dato viejo y no se releen.

## Noticias (DESC 2025-07 a 2026-07, sin mirar ganancias)
- El libro está fino de un minuto antes a cinco después. En el minuto del dato de 08:30 el Nasdaq pasa de 4,1 a 10 ticks de spread, y medio segundo de demora cuesta el triple (6,9 contra 2,3 ticks).
- En oro, Dow, Russell y divisas lo peor es el minuto anterior; en bonos no cambia nada.
- Después de la Fed el spread sigue 25 % más ancho a los 30 minutos.
- Sin medir: CL, SI, HG, NG, ZN, EMD, NKD. El calendario trae datos de EE. UU. de primera línea; faltan inventarios de petróleo (10:30) y el BCE.
- **Nuestras reglas:** ORB_NQ entra o sale con el libro fino 3,1 % de los días y RUPTURA_PREVIA 2,3 %; por el spread cuesta un centavo de dólar por operación. No hace falta tocarlas. Sí quedan abiertas durante un dato 8 % y 10,5 %: importa en cuentas que obligan a estar afuera (`quien_pisa.json`).
