# MUESTRA_CONFIRMACION: qué se midió y qué no (2026-12-12)

## Medido
- Diez formas de conseguir más muestra para la confirmación, contra la regla actual (E0), en las 4 familias del banco de PR 210
  (sólo filas DESC, signo de cada día sorteado, efecto plantado de 0,05 a 0,25 R):
  - otra partición entre exploración y réplica (P13 = 1/3 de los meses a réplica, P12 = 1/2, contra 2/9 de hoy);
  - mercados nuevos de la misma idea (M_comb suma la evidencia de los mercados nuevos a la réplica, M_solo confirma sólo con ellos),
    en tres escenarios: el efecto no pasa a los mercados nuevos, pasa a la mitad, pasa entero;
  - historia más larga (H_larga: todos los meses, contra E0_corta: sólo los 2/3 más recientes), con un escenario donde el efecto
    existe sólo en el tramo reciente;
  - forward: confirmar con 12 o 24 meses extra de una sola mirada (F12, F24) o con el e-proceso del PR 207 mirando cada mes
    (S6, S12, S24), contra la misma regla sin esos meses (E0_sinfwd).
- Falsos: dos nulos (realista y neto cero), 200 mundos por familia cada uno; potencia y FDR: 100 mundos por familia, efecto y escenario.
- Diferencias pareadas por mundo contra la base de cada alternativa, con IC 95 % por bootstrap.
- Se verificó que el marco nuevo reproduce E0 exacto (12/12 mundos) y que el e-valor coincide con `EProceso` de `edgelab/funnel/secuencial.py`.

## No medido
- Los mercados nuevos del PR 214 (Francia, Hong Kong, Australia, cruces del yen) con datos reales: todavía no tienen tablas de
  eventos. Se simularon apartando un tercio de los mercados existentes de cada idea. Lo que tarde en existir esa tabla y cuánto
  se parezcan esos mercados a los actuales no está medido.
- Forward real: el "forward" son los últimos 24 meses DESC de cada familia, no meses nuevos. Lo que cuesta esperarlos (meses de
  calendario) se informa, no se mide.
- Cambios de régimen distintos del escenario "sólo el tramo reciente".
- Ninguna fila de REP, HOLDOUT, EMBARGO o TERMINAL: el cargador estricto no las parsea.
- Kaggle: no se usó para esta corrida (al lanzarla la cuenta principal estaba llena y la segunda no tenía internet). Corrió en la
  nube de Duet con el código fijo del commit ecc2bea4. Las próximas corridas van a Kaggle repartidas en las 3 cuentas.
