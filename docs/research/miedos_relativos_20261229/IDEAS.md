# Un miedo contra otro: once índices de volatilidad (2026-12-29)

Estado: PLAN, escrito y subido antes de medir. Sólo DESC.

**Dato:** `nicolasbuttaro/edgelab-cboe-vol-11-diario-20261228` (privado): VIX, VXN, RVX, VXD, GVZ, OVX, VIX9D, VIX3M, VIX6M, VIX1Y y SKEW, diarios desde 2006 a 2011 según la serie, hasta 2026-09-30. Se usan los archivos largos (`ext2006`).
**Qué ya se midió y no se repite:** nivel, formas y saltos del VIX; VIX9D contra VIX; prima contra lo realizado; sorpresa de miedo en índices; SKEW extremo; el VIX por minuto. Lo nuevo es comparar **qué mercado está más asustado que los demás**.
**Cuidado:** sólo cierres de una fecha estrictamente anterior a la sesión. Las aperturas de estas series no se usan: las de VIX9D ya fabricaron una ventaja falsa.

z = cambio de un día del logaritmo, en desvíos de los 60 días previos. Percentil = contra los 250 cierres previos.

## A. Reglas nuevas (entrada 09:31, salida 15:55, stop 1 rango; crudo 09:01 a 14:28; oro 08:21 a 13:28)
| # | Regla | Por qué alguien está obligado | Qué se hace | Control |
|---|---|---|---|---|
| 1 | MIEDO_PROPIO | El que vendió protección de ese índice quedó vendido en el futuro; cuando el miedo propio se pasa, recompra | VXN/VIX, RVX/VIX o VXD/VIX: si su suba de 5 días está en el 20 % más alto, comprar ese índice y vender ES | percentil 40 a 60 |
| 2 | PROTECCION_SIN_CAIDA | Un productor o quien sabe algo paga seguro antes de que el precio se mueva | Crudo y oro: su índice sube más de 1 desvío y el precio se movió menos de medio rango: vender al día siguiente | índice baja más de 1 desvío, precio quieto |
| 3 | SOLO_PETROLEO | Noticia propia del crudo: los que cubren tienen que seguir | OVX z > 1 y VIX z < 0,5: seguir en crudo el signo del día anterior | los dos con z > 1 |
| 4 | TODOS_SUBEN | Fondos que bajan todas sus posiciones cuando sube la volatilidad de todo | VIX, VXN, RVX, OVX y GVZ suben a la vez, promedio z > 1: vender los cuatro índices | VIX z > 1 y ni OVX ni GVZ con z > 0,5 |
| 5 | SOLO_BOLSA | Sin contagio, nadie está obligado a seguir vendiendo | VIX z > 1 y ni OVX ni GVZ con z > 0,5: comprar los cuatro índices | TODOS_SUBEN |
| 6 | CEDE_LA_CURVA | Al bajar el miedo cercano, quien vendió opciones recompra cobertura varios días | VIX/VIX3M baja de 1 después de haber estado arriba: comprar índices 3 sesiones | sesiones 4 a 6 |
| 7 | SIN_SEGURO | Nadie tiene protección contra una caída fuerte: si empieza, hay que vender | SKEW en el 20 % más bajo y VIX bajo su mediana: a las 10:30, si el índice baja en el día, vender | SKEW en el 20 % más alto |
| 8 | ORO_REFUGIO | Compra de refugio repartida en varios días | GVZ y VIX con z > 1: comprar oro al día siguiente | GVZ z > 1 sin VIX |

## B. Filtros sobre las reglas que ya existen (T, R, Z, ORB_NQ, RUPTURA, N, E, V y las demás de FundedSync)
Ocho medidas del cierre previo, en percentil: VXN/VIX, RVX/VIX, OVX/VIX, GVZ/VIX, VIX/VIX3M, VIX3M/VIX1Y, SKEW, y promedio z de los cinco miedos.
**Qué se espera:** las seguidoras ganan más cuando el miedo es propio del Nasdaq (VXN/VIX alto) y cuando suben todos; las contrarias al revés.
Se compara el tercio alto contra el bajo. El azar se mide corriendo la medida en el calendario 300 veces, entera, así conserva sus rachas.

## Qué tiene que pasar (fijado ahora)
- **A:** bruto mayor que el costo; neto t 2,5 o más; a favor antes y desde 2018; más que su control; t sobre el 95 % del mejor de las ocho al azar.
- **B:** p menor a la corrección Benjamini-Hochberg al 10 % sobre todos los cruces; mismo signo antes y desde 2018. Y como grupo: la medida tiene que ir para el mismo lado en las seguidoras juntas.
- Lo que no pasa se cierra. No se cruzan entre sí.
