# Pre-registro: ibs_retroceso_ejecucion_20261219 (`IBS_RETROCESO_EJECUCION`, `2` pruebas)

Estado: PRE-REGISTRO
Fecha: 2026-12-19
Etapa del embudo: EF3 (auditoría de ejecución de una regla congelada; `DESC` y `REP` de A5; `HOLDOUT` y `TERMINAL >= 2026-10-01` sellados).
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar TERMINAL; §3 costos canónicos `edgelab.costos`; §4/#11 lectura en dos preguntas y causalidad K61/K68).
Antecedentes: `ibs_lente_direccional_20261217`: RETROCESO_025U (comprar con límite 0,25 U debajo de la apertura de 09:30, hasta las 12:00, en la sesión siguiente a un IBS < 0,10; salida 15:55) es la única entrada que replica sola en REP (neto 0,2109 R, p 0,0552, t 1,46 contra 1,67 esperado). Su resultado declara el límite: «el límite se cobra como orden a mercado; sin auditoría de penetración de 1 tick». `F-SELECCION-ADVERSA-PASIVA`: con fill conservador, una entrada límite paga ≈ 0,07 R en bruto en una caminata al azar. `edgelab/research/fill_pasivo.py`: los fills límite se juzgan con el modelo «atraviesa». En el libro de evidencia con tasa base condicional (`docs/research/ESPIRAL_1_TASA_BASE_Y_RELECTURA.md`), la reversión tiene la tasa más alta (0,38): es la pata intradía apta para props más cercana a usable.
Cambio respecto a falla previa: no hay regla nueva ni elección. Es la misma regla congelada con el fill realista. El simulador de la lente llena cuando el mínimo M1 queda por debajo del nivel sin redondear («toca»).
Puerta previa (sin mirar ganancias): la de la base (índices 09:35–15:55, bruto necesario 0,03–0,06 desvíos, HAY_LUGAR).
Potencia previa: (conteo de la lente, sin resultados nuevos) RETROCESO_025U: 631 operaciones en DESC (4,48/mes), 177 en REP. El fill «atraviesa» sólo puede sacar operaciones y empeorar el precio: si con «toca» REP tenía t 1,46, con «atraviesa» la lectura es a lo sumo igual de potente. La pregunta no es confirmar sino si el neto sobrevive a la ejecución real.
Encaje: cuenta=intradia_prop; ops_mes=4.5; ops_rep=177; bruto_sd=0.06

## Regla (fija)

1. Señal, lado, mercados, unidad y salida: los de `tools/ibs_lente_direccional_20261217.py` sin cambios (IBS < 0,10 de la víspera → compra; ES, NQ, YM, RTY con costo de micros; 1 R = desvío de 120 sesiones 09:30 → 15:55; salida a la apertura de las 15:55; sin stop).
2. `RETROCESO_025U_TOCA`: la entrada de la lente tal cual (referencia).
3. `RETROCESO_025U_ATRAVIESA`: límite = nivel (apertura 09:30 − 0,25 U) redondeado hacia abajo al tick del contrato (ES, NQ 0,25; YM 1; RTY 0,10). Se llena en la primera vela M1 hasta las 12:00 cuyo mínimo quede al menos un tick por debajo del límite; precio = mín(límite, apertura de esa vela).
4. Costos: `costos.friccion_rt_puntos` de los micros, base y adverso, igual que la lente.

## Decisión (`edgelab.sdk.regla_fija`)

- DESC: la de `regla_fija` (BH q 0,10 sobre 2, bruto ≥ 2 costos, neto adverso > 0, placebo p ≤ 0,10). REP: una lectura de las nominadas.
- **La que decide es `RETROCESO_025U_ATRAVIESA`.** Si queda nominada en DESC y su REP es > 0, la pata sigue a forward y al plan de cuenta prop con el fill realista. Si no, la ventaja de la lente era del fill optimista y la pata vuelve a la base de 09:30.
- `RETROCESO_025U_TOCA` es sólo referencia, para medir cuánto se llevaba el fill optimista.
- Descriptivo: operaciones que «tocan» pero no «atraviesan» y su R; neto por época.

## Justificación económica y cómo podría refutarse

- **Justificación económica:** comprar el retroceso del día siguiente a un cierre en el mínimo mejora el precio de entrada de una reversión que se cobra durante la sesión. Pero una orden límite se llena con preferencia en los días en que el precio sigue bajando (selección adversa): sólo la ejecución realista dice si la mejora sobrevive.
- **Cómo podría refutarse:** con «atraviesa», el neto en DESC o REP es ≤ 0, o la ganancia sobre la base de 09:30 desaparece.

K68: excluye — sesión con empalme o par de sesiones no contiguas afuera (como la lente).
Diagnóstico de mecanismo: no aplica — una regla congelada en dos ejecuciones, sin grilla.
Pregunta 1: serie neta mensual de RETROCESO_025U_ATRAVIESA en DESC y REP con BH (q = 0,10) sobre 2.
Pregunta 2: exceso frente al placebo `NADA` (la misma entrada en días sin señal, 400 sorteos).
Frecuencia: ≈ 4 operaciones por mes en cuatro índices (menos que con «toca»), una sesión cada una, plana de noche.
