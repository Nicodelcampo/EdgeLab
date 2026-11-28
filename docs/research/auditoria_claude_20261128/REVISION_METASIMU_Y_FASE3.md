# Auditoría de Claude: meta-simulador M0–M4, Espiral Fase 3, Pre-FOMC limpio, T con ETF y cartera operativa (2026-11-28)

Estado: AUDITORÍA — commits `24a50359` a `22e34bdc` de Antigravity. Incluye una contribución medida, el módulo M5
(`metasimu_beta_timing_20261128/`), y la corrección de mi auditoría anterior sobre pre-FOMC.

## 1. Meta-simulador (M0–M4): buena arquitectura; la conclusión central no se sostiene como está escrita
**Lo que está bien:**
- Arquitectura por módulos subida en cada paso; pre-registro y conteo antes de correr.
- La máscara A5 se verifica en el código (`exigir_sin_holdout_no_abierto`), los orígenes están cada 24 meses y el motor es causal (posición
  de t aplicada a t+1).
- La pregunta del prompt quedó bien traducida a cuatro ejes de N y cinco protocolos.

**Problemas, de mayor a menor:**
1. **El nulo mide exposición, no ventaja.**
   - `GEN_NULO` conserva las ventanas activas y sortea el signo. En 2012–2026, cualquier regla comprada en índices le gana a ese nulo
     sin acertar ningún momento.
   - El módulo M5 lo midió con un nulo que conserva dirección y exposición y sólo desplaza el momento. En CME, la Top-10 fuera de muestra
     da timing 0,19 (t 0,63) y exposición 0,52 (t 1,67); el promedio de las no validadas, timing 0,07 (t 0,24).
   - Las frases «el generador es el edge (+0,70 contra −0,31 del azar)» y «promediar no validadas rescata señal» describen exposición.
2. **El pre-registro se refutó y el resultado no lo dice.**
   - El criterio 1 de refutación era «si `GEN_EDGELAB_PRIOR` no supera a `GEN_NEUTRO`». En P5, el neutro da 0,728 y el prior 0,697; en P2,
     0,769 contra 0,776.
   - El RESULTADO igual concluye que el generador es el edge. Lo que funciona es el protocolo (P2/P5), no el prior.
3. **El prior no es ciego al futuro.**
   - `is_edgelab_prior` marca como sí los lados comprados de las reglas de reversión (RSI2_L, D7_L, Z3_MR_L) y como no los vendidos,
     sabiendo en 2026 que el mercado subió.
   - En M5, el prior tiene sesgo comprado +0,17 contra −0,10 del resto, y peor timing (+0,010 contra +0,031).
   - Contra lo que pide el prompt («todo ciego al precio»), el prior trae conocimiento del período.
4. **Inferencia sin error estándar.**
   - Con 7 orígenes, diferencias como K* = 10 (1,096) contra K = 25 (0,877), o «Frozen 2012 (0,703) mejor que regenerar cada 24 meses
     (0,668)», están dentro del ruido. Ninguna tabla publica el error ni el intervalo.
   - «Arch_Balanced» se eligió como el mejor de cuatro métodos, y su 1,096 pasó a M4 como «motor vNext calibrado»: es selección después de
     mirar.
5. **M4 calibra la confianza actual con los haircuts de este simulador.** Si el simulador mide exposición, el haircut de Carril 2 (0,65) o
   de CME intradía queda mal escalado. Es descriptivo; no debería usarse para tamaño hasta repetirlo con timing.

**Lo que sí deja el meta-simulador, y es valioso:**
- Más activos: 1 → 27 sube el Sharpe fuera de muestra de 0,31 a 0,83. Falta separarlo en timing y exposición, aunque la diversificación
  entre clases de activos baja el riesgo de cualquier modo.
- Los predictores de M3 son coherentes: la t en IS y la tasa de aprobación multi-activo predicen; la linealidad de la curva y la
  frecuencia alta predicen peor.
- La alta frecuencia (H1, más de 200 operaciones por año) predice peor fuera de muestra (IC −0,22). En M5, el H1 tiene timing parecido
  al D1 pero lo hunde la fricción (mediana −0,65). Es la respuesta, hoy, a «100 estrategias con muchas entradas al día»: la fricción se
  come el promedio.

## 2. Espiral Fase 3
- **Cripto OFI «confirmada» con 32 meses de spot 2018-05 → 2020-12:** la canasta es comprada y vendida entre monedas. En Binance spot no
  había margen para vender en corto hasta julio de 2019, así que la mitad de la muestra no era operable tal como se midió. Falta
  publicar la pata compradora sola. La confirmación (Stouffer z 2,05–2,26) queda condicionada a eso.
- **CM4** (descubierta en DESC+REP, 4 pruebas; t 2,85 pasa BH): la réplica en spot tiene la misma salvedad. Su correlación con XSMOM y
  OFI1 (≈ 0,42–0,44) la hace menos independiente de lo que sugiere «segundo motor».
- **Flujos institucionales:** los cuatro descartes son limpios y bien documentados.

## 3. Pre-FOMC limpio
- Bien hecho: calendario programado, salida 5 minutos antes del comunicado y plan de potencia que impide gastar la apertura (potencia
  0,12 con 41 eventos).
- **Corrige mi auditoría anterior:** desde 2015, t 0,68; sin los 5 mejores eventos, t 0,21. Mi «se sostiene después de publicarse» venía
  de la serie defectuosa. Queda anotado en `REVISION_ESPIRAL_ANTIGRAVITY.md` y en FACTORES.

## 4. T con ETF apalancados (#2 del plan)
- La predicción no se cumple:
  - entre índices, RTY tiene la mayor proporción de ETF 3x sobre el volumen del futuro (5,1 %) y T es débil ahí;
  - en el tiempo, la correlación mensual en NQ es −0,07.
- El mecanismo de los ETF apalancados no explica T con estos datos. Debería quedar como NO_REPETIR para esta forma de la hipótesis; hoy
  no tiene veredicto escrito.

## 5. Cartera operativa
- Usa creencias en vivo, no Sharpes de backtest (Carril 2 base 0,50, rango 0,35–0,65), coherente con CONFIANZA-SIN-FORWARD.
- Reconstrucción MTM y riesgo de gap bien medidos.
- Recordatorio: es una propuesta de asignación. Operar con dinero real lo decide Nico.
- **Rompe la guarda K28 (CI en rojo):** `tools/cartera_operativa_20261127.py` agrega seis simuladores de cuenta (`simular_ftmo`,
  `simular_propia`, `simular_lucid`, `simular_binance`, `simular_maestra_y_kelly`, `_simular_eproceso`) sin registrarlos con su test de
  calibración en `config/simuladores_baseline.json`. No lo agregué a la lista: hay que calibrarlos (por ejemplo, Lucid contra
  `cartera_lucid._sim_cuenta`, que ya aplica el DLL intradía, K57). Hasta entonces, sus números de cuenta no son evidencia.
- Corregido en esta auditoría: `edgelab/metasimu` no estaba en `config/modules.json`; lo registré como módulo experimental.

## 6. Cómo mejorar el meta-simulador para responder el prompt (propuesta de M6–M8)
1. **M6 — timing como medida principal.** Todas las tablas de M2–M4 se rehacen con el nulo de desplazamiento circular
   (`tools/metasimu_m5_beta_timing.py` ya lo implementa para estrategias de una serie).
   - Falta el nulo multi-activo: desplazar las filas de la matriz de pesos.
   - Se publican tres columnas: total, timing y exposición.
   - La exposición se reporta aparte como «prima de riesgo», con su beta.
2. **M7 — generador sin conocimiento del futuro:**
   - prior construido sólo con reglas mecánicas declaradas antes (costo/rango, horizonte), simétrico en dirección;
   - catálogo fechado por origen (`edgelab/metasimu/fechas_publicacion.py`).
3. **M8 — inferencia por origen:** error estándar agrupado por origen (o bootstrap de bloques de 24 meses) en cada comparación de K,
   protocolo, ventana y cadencia de regeneración, más una regla pre-registrada para elegir K*, no el máximo.
4. **Para la pregunta «¿cuántas estrategias?»:** separar dos curvas.
   - K contra timing: si el motor tiene ventaja, debería crecer como √K_eff.
   - K contra exposición: crece hasta saturar en la beta común.
   - Hoy la primera es plana: la ventaja del motor, si existe, todavía no se ve en timing.
5. **Para «alta frecuencia en conjunto»:** medir el timing bruto del H1. M5 sugiere que existe (+0,013 de mediana) pero es menor que la
   fricción. La palanca no es sumar estrategias, sino bajar la fricción por operación (micros, entradas límite, menos rotación).

Aporte al referente: evita que una ventaja de exposición alcista se tome como ventaja del motor, corrige mi error sobre pre-FOMC y deja el
camino (M6–M8) para que el meta-simulador responda lo que pide el prompt con la medida correcta.

## Revisión propia (2026-11-28)
- Partes de esta auditoría fueron demasiado estrictas; ver `REVISION_PROPIA_20261128.md`:
  - el timing del motor es NO_CONCLUYENTE (IC hasta 0,80), no «exposición»;
  - el sesgo comprado del prior es conocimiento ex ante, no retrospectivo;
  - la salvedad de vender en corto en spot antes de 2019 no descuenta la confirmación de OFI/CM4: pide la pata compradora sola.

- **M5 v3 (100 desplazamientos):** Top-10 timing 0,29 (t 0,95), exposición 0,38 (t 1,22). Reemplaza los números de §1 punto 1. Decisiones: `docs/research/DECISIONES_COMO_SEGUIR_20261128.md`.
