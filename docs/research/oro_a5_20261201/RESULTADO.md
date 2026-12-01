# ORO-A5: resultado DESC (2026-12-01)

Estado: RESULTADO — campaña pre-registrada en [PREREGISTRO.md](PREREGISTRO.md) (25 pruebas en el contador, familia `ORO_A5`).
- **Datos:** GC M1 de NT8 2008-01-02 → 2025-07-31, corrida en Kaggle; sólo DESC de A5. REP no se lee: ninguna nominada. HOLDOUT A5 ni
  calculado.
- **Calibración contra ticks:** 9/23 (`CALIBRACION.json`; correlación M1–ticks 0,96–1,00). Antes hubo dos enmiendas, ambas previas a leer:
  la salida por hora y la ventana de calibración entera.

## Veredicto: 0 nominadas de 19. Nulo CON potencia: el oro intradía, en estas 11 lógicas, no paga su costo
| Regla | n DESC | R bruto | p | MDE (80 %) | R neto | años + | calibra |
|---|---|---|---|---|---|---|---|
| FIXPM_POST_FADE | 2.531 | −0,005 | 0,82 | 0,015 | −0,045 | 0,50 | sí |
| FIXPM_SESION | 2.558 | +0,023 | 0,007 | 0,025 | −0,018 | 0,67 | no |
| FIXAM_SESION | 2.558 | +0,011 | 0,017 | 0,014 | −0,030 | 0,50 | no |
| MOM_ON_TARDE | 2.548 | +0,003 | 0,27 | 0,015 | −0,037 | 0,72 | sí |
| ON_REV_025 / ON_CONT_025 | 1.213 | +0,005 / +0,015 | 0,39 / 0,21 | 0,05 | −0,036 / −0,025 | 0,50 | sí / no |
| ON_REV_050 | 443 | −0,034 | 0,87 | 0,086 | −0,076 | 0,44 | sí |
| LUNCH_FADE / LUNCH_BREAK | 885 / 845 | +0,005 / +0,011 | 0,29 / 0,19 | 0,024 / 0,035 | −0,037 / −0,029 | 0,44 / 0,56 | sí / no |
| SPIKE0830 FADE / CONT | 325 | −0,022 / +0,018 | 0,86 / 0,20 | 0,06 | −0,064 / −0,024 | 0,39 / 0,61 | no |
| HORA_REV | 556 | −0,026 | 0,96 | 0,042 | −0,068 | 0,39 | no |
| GVZ_COMP | 595 | +0,010 | 0,32 | 0,062 | −0,029 | 0,56 | sí |
| RV_COMP | 166 | +0,011 | 0,42 | 0,156 | −0,023 | 0,61 | no |
| ASIA_REV | 403 | −0,007 | 0,72 | 0,036 | −0,048 | 0,28 | sí |
| LDN CONT / REV | 535 | −0,019 / +0,017 | 0,79 / 0,23 | 0,067 | −0,061 / −0,025 | 0,44 / 0,50 | no |
| VIERNES_REV | 225 | −0,043 | 0,95 | 0,071 | −0,084 | 0,28 | no |
| POST_COMEX_REV | 574 | +0,005 | 0,36 | 0,038 | −0,036 | 0,44 | no |

- **Potencia:** la fricción del oro con stop de 0,75·ATR es ≈ 0,04 R por operación. Para tener neto > 0 hace falta un bruto > 0,04 R. Las
  reglas de alta frecuencia tienen MDE de 0,014–0,05 R, así que ese bruto se habría visto. No está.
  - Las de baja frecuencia (RV_COMP, SPIKE, VIERNES, LDN) tienen MDE de 0,06–0,16: no descartan efectos chicos, pero ninguna muestra señal.
- **Dos canales:**
  - Los pares cont/rev del mismo evento (noche, 08:30, Londres) dan brutos opuestos chicos: no hay asimetría ni volatilidad aprovechable.
  - Las de lado fijo contra su control:
    - GVZ_COMP +0,019 (p 0,17) y RV_COMP +0,012 (p 0,42): no superan a estar comprado;
    - la venta antes de los fixings sí supera a la misma venta 3 h antes: PM +0,018 (p 0,043) y AM +0,013 (p 0,025). No sobreviven BH ni
      calibran, y el neto es negativo.
- **Lo único con forma:** la caída del oro durante la mañana de Londres hacia los fixings (FIXPM/AM_SESION, 67 % de años + en PM). Es un
  sesgo de horario como «oro, corto 04:15 CT» de VEREDICTO_M1: real en bruto, chico (+0,01–0,02 R) y NO operable solo.
- **Diagnóstico de grilla:** no hay grilla (reglas fijas, 11 mecanismos). **Episodios:** años positivos 28–72 %; ninguna regla tiene
  años consistentes.

## Alcance de la muerte
- **Muere:** «reglas intradía de una decisión por día en GC con stop de 0,75·ATR20 y salida por hora, en estas 11 lógicas».
- **No muere:**
  - el oro en marcos largos (Turtles/tendencia: otra escala);
  - el oro con ejecución de menor fricción (límites, ticks);
  - el sesgo de los fixings como información de horario para otras reglas.

Aporte al referente: con alta potencia se cerró el oro intradía de alta frecuencia como fuente de edge neto: su movimiento intradía no
paga ≈ 0,04 R de costo. La atención del oro vuelve a lo que ya mostraba algo (tendencia en escala larga).

## Revisión posterior (2026-12-01, a pedido de Nico)
- **El rango acotado sí venía del diseño.** La fase 0 aceptaba |movimiento de la tenencia| ≥ 3 × fricción (mediana 5,6 en estas reglas).
  Con eso, una regla necesitaba acertar ≈ 1/3 del movimiento típico sólo para cubrir el costo.
- **Qué no cambia:** el resultado está bien medido (neto y t no dependen de la unidad).
- **Qué sí cambia:** el diseño casi no podía dar un neto positivo, así que el alcance de la muerte se acota a «tenencias cortas en oro cuyo
  costo exige una ventaja implausible».
- **Generador:** la compuerta se corrigió en `generador_viable.py` (v2: ventaja requerida ≤ 0,07).
- **Oro en sesión entera:** sigue exigiendo una ventaja > 0,07 en 6 de 11 celdas (`../gen_sesion2_conoro/`).
- Ver `../AUDITORIA_SESION_20261130_20261201.md` §6–§7.
