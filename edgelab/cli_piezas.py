"""Los botones para trabajar con piezas: ver cuáles hay, armar una corrida, revisar que estén sanas, auditar estrategias y comparar con NT8. Todo por `python -m edgelab`."""
from __future__ import annotations

import argparse
import json
from itertools import product
from pathlib import Path
from typing import Any

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
COMANDOS = ("piezas", "armar", "revisar", "estrategias", "paridad", "filtros", "filtro-indice", "aporte", "exige", "donde", "en-cuenta", "trasladar", "vecinas", "competir", "nota", "pistas", "codigo", "leer")


def registrar(sub: Any) -> None:
    p = sub.add_parser("piezas", help="Señales, disparadores y sus parámetros de fábrica: lo que ya existe para armar una corrida."); p.add_argument("texto", nargs="*", help="palabras para filtrar")
    p = sub.add_parser("armar", help="Arma una corrida eligiendo piezas, sin escribir código: deja docs/research/<lote>/FICHAS.json y con --correr la mide en DESC.")
    p.add_argument("lote"); p.add_argument("--senal", nargs="+", required=True, metavar="NOMBRE[:param=valor,…]"); p.add_argument("--ventana", nargs="+", required=True, metavar="HH:MM-HH:MM")
    p.add_argument("--mercados", nargs="+"); p.add_argument("--entrada", nargs="+", default=["mercado"], metavar="mercado|DISPARADOR[:param=valor,…]|limite:0.25"); p.add_argument("--disparos", type=int, default=1)
    p.add_argument("--stop", nargs="+", default=["no"], help="en unidades, `no` o `estructura`"); p.add_argument("--objetivo", nargs="+", default=["no"], help="en R, o `no`"); p.add_argument("--unidad", default="atr20")
    p.add_argument("--salida-dias", metavar="tope=5,ibs=0.5,rango=dia", help="cruza días"); p.add_argument("--contrato", choices=("micro", "mini"), default="micro"); p.add_argument("--costo", choices=("fijo", "hora"), default="fijo"); p.add_argument("--invertir", action="store_true")
    p.add_argument("--filtro", nargs="+", default=["no"], metavar="[!]NOMBRE[:param=valor,…]", help="otra señal que prende o apaga la regla, p. ej. MIEDO o MIEDO:desde=25; con ! adelante opera cuando no está; `no` = sin filtro")
    p.add_argument("--pregunta", default=""); p.add_argument("--motivo", default="", help="quién está obligado a operar a esa hora y por qué, escrito antes de medir; sin esto la cuenta supone que afuera queda 5 %%, no 30 %%"); p.add_argument("--competir", action="store_true", help="antes de medir, deja sólo las mejores ideas en su mejor versión"); p.add_argument("--correr", action="store_true")
    p = sub.add_parser("competir", help="ANTES de medir: hace competir las ideas de un lote y deja la mejor versión de las que ganan, sin mirar ganancias. Después se corre `explorar`."); p.add_argument("lote"); p.add_argument("--quedan", type=int, default=None, help="cuántas pasan; sin esto, un tercio (de una a cinco)")
    p = sub.add_parser("revisar", help="Prueba todas las piezas y los datos: que nada mire el futuro, que dos corridas den lo mismo y que las velas estén sanas."); p.add_argument("--mercados", nargs="+", default=["NQ", "GC", "ZN"]); p.add_argument("--senal", nargs="+")
    p = sub.add_parser("estrategias", help="Audita las estrategias con alguna ventaja (config/estrategias.json); con --write deja la hoja y las operaciones de referencia para NT8."); p.add_argument("ids", nargs="*"); p.add_argument("--write", action="store_true"); p.add_argument("--lista", action="store_true", help="sólo muestra la última auditoría guardada")
    p = sub.add_parser("paridad", help="Compara las operaciones que hizo NT8 con las de referencia de una estrategia."); p.add_argument("id"); p.add_argument("archivo"); p.add_argument("--ticks", type=float, default=2.0); p.add_argument("--minutos", type=int, default=1)
    p = sub.add_parser("filtros", help="Prueba los indicadores (zonas, perfil, volumen, delta) como filtro de una estrategia ya auditada, contra el azar y contra zonas falsas. Sólo DESC."); p.add_argument("ids", nargs="+"); p.add_argument("--filas", type=int, default=10)
    p = sub.add_parser("filtro-indice", help="Pasa el filtro INDICE_DEBIL (no operar con el índice fuerte) por todas las estrategias de índices del repo: a cuáles les sirve, cuáles rescata y qué cambia en las ganadoras. Sólo DESC, 4 minutos."); p.add_argument("--destino", required=True)
    p = sub.add_parser("aporte", help="¿Una idea suma una apuesta o es más de lo mismo? Junta todas las variantes de un lote (o una estrategia) y las compara con las familias que ya hay (config/familias_razon.json). Sólo DESC."); p.add_argument("que", nargs="+", help="lote explorado o estrategia")
    p = sub.add_parser("nota", help="Una nota entera de la memoria (FACTORES.jsonl) por su id o un pedazo, sin abrir el archivo de 830 KB."); p.add_argument("ids", nargs="+")
    p = sub.add_parser("pistas", help="Las pistas que siguen abiertas, un renglón cada una, y las que otra nota ya cerró sin marcarlo."); p.add_argument("palabras", nargs="*"); p.add_argument("-k", type=int, default=20)
    p = sub.add_parser("codigo", help="El código de una función (`senales.miedo_unico`) o las firmas de un módulo (`sdk.tanda`), sin leer el archivo entero."); p.add_argument("nombres", nargs="+"); p.add_argument("--lineas", type=int, default=70)
    p = sub.add_parser("leer", help="Lee el resultado de una corrida, siempre igual: cuánto gana, de dónde sale, cuánto puede ser azar, qué esperar afuera. Sólo DESC."); p.add_argument("que", nargs="?", default="", help="CSV o parquet con fecha y R por operación, un lote explorado de docs/research o el ID de una estrategia auditada"); p.add_argument("--col", default="R"); p.add_argument("--ficha", help="si el archivo trae varias"); p.add_argument("--rehacer-leidas", action="store_true", help="rehace la lista de reglas que ya gastaron REP u HOLDOUT (después de cada lectura nueva, 90 segundos)")
    p = sub.add_parser("vecinas", help="¿Cuánto prueban las variantes vecinas de una regla? Las arma solas (un número por vez), dice a cuántas pruebas distintas equivalen y qué tan seguido el azar da lo mismo. Sólo DESC."); p.add_argument("que", help="estrategia de config/estrategias.json, o lote de docs/research con FICHAS.json"); p.add_argument("--ficha", help="si es un lote: el id de la ficha")
    p = sub.add_parser("exige", help="ANTES de correr: cuánto tendría que ganar la idea para servir en una cuenta prop, sola o al lado de ORB_NQ, con el costo de hoy. Si dice EN VANO, no se corre."); p.add_argument("--dias-mes", type=float, required=True); p.add_argument("--mercado", nargs="+", default=[]); p.add_argument("--ventana", help="hora NY de entrada y salida de la regla, 13:32-14:28; obligatoria salvo con --desvio"); p.add_argument("--desvio", type=float, help="desvío en dólares de un contrato por día operado; si falta, sale de mercado y ventana"); p.add_argument("--familia", default="sin_motivo", help="sin_motivo (lo normal si no se dice nada: conserva 5 %%), rupturas, caida_en_indices, opciones, fed, calendario, metales_y_oro, energia, yen, zonas_y_niveles u otra (hay alguien obligado a operar, pero no es ninguna de esas): cuánto conservó afuera (config/conservacion.json)")
    p = sub.add_parser("donde", help="ANTES de pensar una idea: en qué mercado, horario y frecuencia una regla puede servir al lado de ORB_NQ, y cuánto tendría que acertar. No mira ganancias."); p.add_argument("--mercado", nargs="+", default=None); p.add_argument("--dias-mes", nargs="+", type=float, default=[8]); p.add_argument("--familia", default="otra", help="como en exige"); p.add_argument("--csv", help="deja la tabla entera acá")
    p = sub.add_parser("trasladar", help="Lleva las fichas de un lote a otros mercados adaptando reloj, umbrales, tamaño, lado, contrato y costo, y avisa si alguna quedó mal trasladada. Sólo DESC."); p.add_argument("lote", help="carpeta de docs/research con FICHAS.json"); p.add_argument("--mercados", nargs="+", default=None); p.add_argument("--origen", default="NQ"); p.add_argument("--ids", nargs="+", default=None)
    p = sub.add_parser("en-cuenta", help="Repasa todas las fichas intradía ya medidas con el costo de hoy y la cuenta prop: qué sirve sola, qué acompaña a ORB_NQ. Sólo DESC."); p.add_argument("destino", help="CSV donde dejar la tabla"); p.add_argument("--referencia", action="store_true", help="rehace antes los días de ORB_NQ"); p.add_argument("--ops", metavar="CARPETA", help="deja también las operaciones, fuera del repo")


def _valor(x: str) -> Any:
    try: return json.loads(x)
    except json.JSONDecodeError: return x


def _nombre_y_parametros(x: str) -> tuple[str, dict[str, Any]]:
    n, _, r = x.partition(":"); return n, {k: _valor(v) for k, v in (y.split("=", 1) for y in r.split(",") if y)} if "=" in r else {}


def armar(args: argparse.Namespace) -> list[dict[str, Any]]:
    """Todas las combinaciones de lo elegido. Una combinación que las piezas no admiten es un error que dice por qué."""
    from edgelab.sdk import disparadores as DI
    from edgelab.sdk import fichas as F
    from edgelab.sdk import senales as Q
    out = []; num = lambda x: None if x == "no" else x if x == "estructura" else float(x)
    for s, v, e, st, ob, fi in product(args.senal, args.ventana, args.entrada, args.stop, args.objetivo, args.filtro):
        ns, ps = _nombre_y_parametros(s); ne, pe = _nombre_y_parametros(e); nf, pf = _nombre_y_parametros(fi.lstrip("!"))
        if ns not in Q.SENALES: raise ValueError(f"no existe la señal {ns}: `python -m edgelab piezas` las lista")
        if fi != "no" and nf not in Q.SENALES: raise ValueError(f"no existe el filtro {nf}: es una señal de `python -m edgelab piezas`")
        if ne == "limite": en = dict(limite_atr=float(e.split(":")[1]))
        elif ne == "mercado": en = None
        elif ne in {**DI.DISPARADORES, **DI.DOS_LADOS}: en = dict(disparador=ne, disparos=args.disparos, **({"parametros": pe} if pe else {}))
        else: raise ValueError(f"no existe el disparador {ne}: `python -m edgelab piezas disparador` los lista")
        a, _, b = v.partition("-"); f: dict[str, Any] = dict(id="__".join([s, v, *([e] if en else []), *([f"stop{st}"] if st != "no" else []), *([f"obj{ob}"] if ob != "no" else []), *([f"si_{fi}"] if fi != "no" else [])]), senal=ns, ventana=[a, b], unidad=args.unidad)
        f.update({k: x for k, x in dict(parametros=ps, mercados=args.mercados, entrada=en, stop_atr=num(st), objetivo_r=num(ob)).items() if x}); f.update({k: getattr(args, k) for k, d in (("contrato", "micro"), ("costo", "fijo"), ("invertir", False)) if getattr(args, k) != d})
        if args.salida_dias: f["salida_dias"] = _nombre_y_parametros("x:" + args.salida_dias)[1]
        if fi != "no": f["filtro"] = dict(senal=nf, **({"parametros": pf} if pf else {}), **({"no": True} if fi.startswith("!") else {}))
        if args.motivo.strip(): f["motivo"] = args.motivo.strip()
        F.completar(f); out.append(f)
    return out


def _piezas(texto: list[str]) -> int:
    from edgelab.sdk import piezas as P
    from edgelab.sdk.senales import M0
    L = P.listar(" ".join(texto))
    if not texto: print("\n".join(f"{t}: " + ", ".join(x["nombre"] for x in L if x["tipo"] == t) for t in dict.fromkeys(x["tipo"] for x in L)) + f"\n\n{len(L)} piezas. Qué hace cada una y sus parámetros: python -m edgelab piezas <palabra o nombre> (`piezas .` las muestra todas)"); return 0
    L = P.listar("" if texto == ["."] else " ".join(texto)); hora = lambda m: "siempre" if m is None or m <= M0 else f"{m % 1440 // 60:02d}:{m % 60:02d}"
    for x in L:
        print(f"{x['tipo']:10s} {x['nombre']}  " + (f"[se conoce: {'antes de abrir' if hora(x['desde']) == 'siempre' else hora(x['desde'])} | {' '.join(x['mercados'][:6])}{'…' if len(x['mercados']) > 6 else ''}]" if x["tipo"] == "senal" else ""))
        print(f"           {x['que_es'][:230]}\n           parámetros: " + (", ".join(f"{k}={v}" for k, v in x["parametros"].items()) or "ninguno"))
    print(f"\n{len(L)} piezas. Armar: python -m edgelab armar <lote> --senal IBS10 --ventana 18:05-15:55 --stop no 1.5 --correr"); return 0 if L else 1


def _armar(args: argparse.Namespace) -> int:
    d = ROOT / "docs" / "research" / args.lote; f = d / "FICHAS.json"
    if f.exists(): print(f"ya existe {f.relative_to(ROOT).as_posix()}: usar otro nombre o borrarlo"); return 1
    try: L = armar(args)
    except (ValueError, KeyError) as x: print(f"No se puede armar: {x}"); return 1
    d.mkdir(parents=True, exist_ok=True); f.write_text(json.dumps(dict(pregunta=args.pregunta, fichas=L), indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n"); print(f"{len(L)} fichas en {f.relative_to(ROOT).as_posix()}")
    if args.competir and (r := _competir(args.lote, None)): return r
    if args.correr:
        from edgelab.cli_workflow import cmd_explorar
        return cmd_explorar(args.lote)
    print(f"Medir: python -m edgelab explorar {args.lote}"); return 0


def _competir(lote: str, quedan: int | None) -> int:
    from edgelab.sdk import competencia as C, fichas as F
    d = ROOT / "docs" / "research" / lote
    if not (d / "FICHAS.json").exists() and not (d / "PROPUESTAS.json").exists(): print(f"falta docs/research/{lote}/FICHAS.json: se arma con `armar {lote} …` o a mano (formato: edgelab/sdk/fichas.py)"); return 1
    try: T = C.correr(d, quedan, F.procesos_posibles())
    except ValueError as x: print(x); return 1
    print(C.tabla(T)); print(f"\n{int(T.pasa.sum())} de {len(T)} ideas quedan en FICHAS.json, ya mejoradas. " + (f"Subir los motivos y medir: python -m edgelab explorar {lote}" if T.pasa.any() else "Ninguna vale la corrida.")); return 0 if T.pasa.any() else 1


def _revisar(mercados: list[str], senales: list[str] | None) -> int:
    from edgelab.sdk import disparadores as DI
    from edgelab.sdk import piezas as P
    from edgelab.sdk import senales as Q
    mal, faltan, n, vistas = [], [], 0, set()
    for k in (*DI.DISPARADORES, *DI.DOS_LADOS): mal += P.revisar_disparador(k); n += 1
    for m in mercados:
        try: M = Q.cargar(m)
        except P.FALTA as x: faltan.append(f"{m}: {x}"); continue
        r = P.revisar_datos(M); print(f"{m}: {r['sesiones']} sesiones DESC, {r['tramos']} tramos, {r['empalmes']} cambios de contrato, {r['sesiones_cortas']} cortas" + (f". Saltos sin rebote: {r['saltos']}" if r["saltos"] else "")); mal += [f"{m}: {x}" for x in r["fallas"]]
        for k, s in Q.SENALES.items():
            if (senales and k not in senales) or k in vistas or m not in s.mercados: continue
            try: mal += P.revisar_senal(M, k, cortes=2); n += 1; vistas.add(k)
            except P.FALTA as x: faltan.append(f"{k}: {str(x.filename or x)[-90:]}"); vistas.add(k)
        del M
    print(f"\nPiezas probadas: {n}. Con falla: {len(mal)}. Sin datos en esta máquina: {len(faltan)}. Señales de otros mercados sin probar: {', '.join(k for k in Q.SENALES if k not in vistas and not senales) or 'ninguna'}")
    for t, L in (("FALLA", mal), ("FALTA DATO", faltan)):
        for x in L: print(f"  {t} {x}")
    return 1 if mal else 0


def _estrategias(args: argparse.Namespace) -> int:
    from edgelab.sdk import estrategias as E
    if not args.ids and not args.lista: print("Auditando todas: unos minutos. `--lista` muestra la última sin recalcular.", flush=True)
    if args.lista: print((E.SALIDA / "README.md").read_text(encoding="utf-8")); return 0
    try: A = (E.escribir if args.write else E.auditar_todas)(args.ids or None)
    except KeyError as x: print(f"no existe la estrategia {x}; están: {', '.join(E.catalogo())}"); return 1
    print("estrategia           construcción  ops/mes     neto  publicado     t  1 min tarde  puntos flojos"); v = lambda x, k, s, w: ("—" if x.get(k) is None else format(x[k], s)).rjust(w)
    for x in A: print(f"{x['id']:20s} {x['construccion']:12s} {v(x, 'ops_mes', '.1f', 7)} {v(x, 'neto', '+.3f', 8)} {v(x, 'publicado', '+.3f', 10)} {v(x, 't', '.1f', 5)} {v(x, 'un_minuto_tarde', '+.3f', 12)}  {'; '.join(x['fallas'][:2] + x['puntos_flojos'])}")
    return 1 if any(x["construccion"] == "CON FALLA" for x in A) else 0


def _paridad(args: argparse.Namespace) -> int:
    from edgelab.sdk import estrategias as E
    f = E.SALIDA / f"{args.id}.csv.gz"
    if not f.exists(): print(f"falta {f.relative_to(ROOT).as_posix()}: python -m edgelab estrategias {args.id} --write"); return 1
    r = E.comparar(pd.read_csv(f), pd.read_csv(args.archivo), args.ticks, args.minutos); print(json.dumps(r, indent=1, ensure_ascii=False, default=str)); print("COINCIDE" if r["coincide"] >= 0.98 else "NO COINCIDE: no usar esa versión hasta explicar las diferencias"); return 0 if r["coincide"] >= 0.98 else 1


def _filtros(ids: list[str], filas: int) -> int:
    from edgelab.sdk import estrategias as E, fichas as F, filtros as FI, senales as Q
    for r in ids:
        f = E.SALIDA / f"{r}.csv.gz"
        if not f.exists(): print(f"falta {f.relative_to(ROOT).as_posix()}: python -m edgelab estrategias {r} --write"); return 1
        d = pd.read_csv(f); T, X, Z = [], [], []
        for sym in d.mercado.unique():
            M = Q.cargar_con_pasado(sym); t = FI.operaciones(d, M, r)
            if t.empty: continue
            t["costo"] = float(F.costo_puntos(F._contrato(sym, {"contrato": "micro"}), "base")) / t.u; x, z = FI.rasgos(M, t); T.append(t); X.append(x); Z.append(z)
        t = pd.concat(T, ignore_index=True); R, _ = FI.comparar_filtros(t, pd.concat(X, ignore_index=True), [pd.concat(k, ignore_index=True) for k in zip(*Z)], {r: t.regla.eq(r).to_numpy()}); neto = (t.bruto - t.costo).mean(); lim = R.limite_azar.iloc[0]
        print(f"\n{r}: {len(t)} operaciones, neto {neto:+.3f} rangos de sesión. {len(R)} filtros mirados: por azar el mejor llega a t {lim:.1f}; {(R.t > lim).sum()} lo superan."); R["neto_esperable"] = neto + 0.24 * R.efecto      # en docs/research/filtros_indicadores_20261226 quedó fuera de muestra el 24 %
        print(R.sort_values("t", ascending=False).head(filas)[["rasgo", "conviene", "queda", "t", "t_mejor_falsa", "t_mitad1", "t_mitad2", "neto_filtrado", "neto_esperable"]].round(3).to_string(index=False))
    return 0


def _vecinas(que: str, ficha: str | None) -> int:
    from edgelab.sdk import estrategias as E, fichas as F, vecinas as V
    C = E.catalogo(); f = C[que]["ficha"] if que in C else None
    if f is None:
        g = ROOT / "docs" / "research" / que / "FICHAS.json"; L = {x["id"]: x for x in F.expandir(json.loads(g.read_text(encoding="utf-8")))} if g.exists() else {}
        if ficha not in L: print(f"no existe {que}{' / ' + ficha if ficha else ''}; {'fichas: ' + ', '.join(L) if L else 'estrategias: ' + ', '.join(C)}"); return 1
        f = L[ficha]
    try: r, T = V.medir(f, int(C.get(que, {}).get("desde", 0)), 3)
    except ValueError as x: print(x); return 1
    print(T.round(3).to_string()); print(f"\n{r['vecinas']} vecinas, ganan {r['ganan']:.0%}, y equivalen a {r['pruebas_distintas']:.1f} pruebas. Sin ventaja ganarían todas en {r['azar_todas_ganan']:.0%} de los casos.\nregla {r['neto']:+.3f}, promedio de vecinas {r['promedio_vecinas']:+.3f}; p de la familia {r['p_familia']:.3f} (no cuenta cómo se eligió la regla)"); return 0


def _aporte(ques: list[str]) -> int:
    from edgelab.sdk import aporte as A
    for q in ques:
        try: r, avisos = A.aporte(q)
        except FileNotFoundError as x: print(x); return 1
        print(f"\n{q}: {r['veredicto']}"); print(f"  ¿Paga?     bruto {r['bruto_sobre_costo']} veces el costo; ganan {r['variantes_que_ganan']:.0%} de {r['variantes']} variantes; neto {r['neto']:+.3f} por operación; {r['ops_mes']} operaciones por mes")
        print(f"  ¿Aguanta?  Sharpe {r['sharpe']}; " + ", ".join(f"{k} {v}" for k, v in r["cortes"].items())); print("  ¿Suma?     parecido por mes: " + ", ".join(f"{k} {v:+.2f}" for k, v in r["parecido"].items()))
        print(f"             Sharpe por fuera de lo que ya hay {r['sharpe_propio']}; apuestas {r['apuestas_antes']} → {r['apuestas_despues']}"); [print(f"  Ojo: {a}") for a in avisos]
    return 0


def _filtro_indice(destino: str) -> int:
    from pathlib import Path
    from edgelab.sdk import filtro_estado as FE
    print(FE.correr(Path(destino))); print("Una variante rescatada no es una apuesta nueva: mirar FAMILIAS.csv y pasar la familia por `aporte`. Es DESC: en ORB_NQ y RUPTURA_PREVIA este filtro salió en contra en REP y HOLDOUT."); return 0


def _donde(mercados: list[str] | None, dias: list[float], de: str, csv: str | None) -> int:
    from edgelab.sdk import en_cuenta as Q, traslado as T
    d = Q.lugar(mercados or list(T.FUTUROS_16), tuple(dias), de)
    if csv: d.to_csv(csv, index=False)
    p = d[d.veredicto == "POSIBLE"]; print(p.groupby("mercado", sort=False).head(3).to_string(index=False) if len(p) else "Ninguna combinación da lugar."); print("Sin lugar en ninguna ventana: " + (", ".join(sorted(set(d.mercado) - set(p.mercado))) or "ninguno")); print(f"\n{len(p)} de {len(d)} combinaciones con lugar (arriba, las tres mejores de cada mercado). `punteria`: bruto pedido sobre lo que se mueve esa ventana; más bajo es más fácil. ORB_NQ, la mejor que aguantó, tuvo {Q.punteria_orb():.3f} en DESC."); return 0


def _exige(dias: float, mercados: list[str], ventana: str | None, desvio: float | None, de: str) -> int:
    from edgelab.research.por_contenido import recordar
    from edgelab.sdk import en_cuenta as Q
    if not mercados and desvio is None: print("Falta --mercado o --desvio."); return 2
    if desvio is None and not ventana: print("Falta --ventana con las horas de la regla (13:32-14:28). Sin ella se suponía el día entero y daba POSIBLE a reglas de una hora que no tienen lugar."); return 2
    vano = 0; q = Q.conservacion()
    if de not in q: print(f"Familia desconocida. Hay: {', '.join(sorted(q))}"); return 2
    for m in mercados or ["desvío dado"]:
        s, c = (desvio, 5.0) if desvio is not None else recordar("movimiento", f"{m} {ventana}", lambda m=m: Q.movimiento(m, ventana), Q.depende_de(m)); r = Q.exigencia(dias, s, c, de); vano += all(r[k]["veredicto"] == "EN VANO" for k in ("sola", "al_lado")); print(f"{m}: se mueve {s:.0f} USD por día y contrato, cuesta {c:.2f}; {dias:g} días por mes")
        for k, t in (("sola", "Sola"), ("al_lado", "Al lado de ORB_NQ")): x = r[k]; print(f"  {t}: {x['veredicto']} · bruto en DESC {x['bruto_desc']} USD por operación (Sharpe {x['sharpe_desc']}), con {x['contratos']} contrato(s)")
    print(f"El bruto pedido ya descuenta que de «{de}» queda afuera el {q[de]:.0%}. La mejor regla intradía que aguantó tenía Sharpe {Q.TECHO} en DESC."); return int(vano == len(mercados or [1]))


def _trasladar(args: argparse.Namespace) -> int:
    from edgelab.sdk import fichas as F
    from edgelab.sdk import traslado as T
    ruta = Path(__file__).resolve().parents[1] / "docs" / "research" / args.lote / "FICHAS.json"; fs = [{**{k: v for k, v in f.items() if k != "motivo"}} for f in F.expandir(json.loads(ruta.read_text(encoding="utf-8"))) if not args.ids or f["id"] in args.ids]
    print("regla | mercado | ops | frecuencia contra el origen | bruto | neto | t | qué se adaptó")
    for r in T.medir(fs, args.mercados or list(T.FUTUROS_16), args.origen): print(" | ".join(str(r.get(k, "")) for k in ("id", "mercado", "ops", "frecuencia", "bruto", "neto", "t", "nota")))
    return 0


def _en_cuenta(destino: str, referencia: bool, ops: str | None) -> int:
    from edgelab.sdk import en_cuenta as Q
    for d in (Path(destino).parent, *([Path(ops)] if ops else [])): d.mkdir(parents=True, exist_ok=True)          # antes de los 6 minutos de medición, no después
    if referencia: Q.referencia()
    T, mal = Q.repasar(guardar=Path(ops) if ops else None); T.to_csv(destino, index=False, lineterminator="\n"); v = T[T.veredicto != "NO"].sort_values("con_orb_neto", ascending=False); print(v.drop(columns=["idea", "contratos"]).head(40).to_string(index=False)); print(f"{len(v)} de {len(T)} filas sirven, de {v.idea.nunique()} ideas sobre {T.idea.nunique()}. Es DESC y se miraron todas: pista, no prueba.")
    if mal: print(f"Sin medir {len(mal)}: " + "; ".join(f"{n} por {v}" for v, n in sorted(((v, list(mal.values()).count(v)) for v in set(mal.values())), key=lambda x: -x[1])[:6]))
    return 0


def _rehacer_leidas() -> int:
    from edgelab.sdk import ya_leidas as Y
    print(Y.guardar()); return 0


def _leer(que: str, col: str, ficha: str | None) -> int:
    import pandas as pd
    from edgelab.research.a5 import bloques
    from edgelab.sdk import lectura_ops as L, ya_leidas as Y
    p = next((x for x in (Path(que), ROOT / que, ROOT / "docs/estrategias" / f"{que}.csv.gz", ROOT / "docs/research" / que / "OPS_DESC.csv.gz") if x.is_file()), None)
    if p is None: d = ROOT / "docs/research" / que; print(f"no hay archivo ni lote explorado {que}" + (f"; esa carpeta no guardó operaciones, sólo {', '.join(sorted(x.name for x in d.iterdir()))}" if que and d.is_dir() else "")); return 1
    o = pd.read_parquet(p) if p.suffix == ".parquet" else pd.read_csv(p)
    if {"sesion", "R_bruto", "mercado"} <= set(o): o = L.de_estrategia(o)
    if "ficha" in o and (o.ficha.nunique() > 1 or ficha):
        if ficha not in set(o.ficha): print("trae varias fichas; elegir una con --ficha: " + ", ".join(map(str, o.ficha.unique()[:20]))); return 1
        o = o[o.ficha == ficha]
    if falta := {"fecha", col} - set(o): print(f"faltan las columnas {sorted(falta)}; trae: {', '.join(o)}"); return 1
    n = len(o); o = o[bloques(o.fecha) == "DESC"]; print(L.texto(L.leer(o, col)) + (f"\nSe dejaron afuera {n - len(o)} operaciones que no son de DESC." if n > len(o) else "")); t = Y.aviso(Y.por_dia(o, "bruto" if "bruto" in o else col)); print(t or "No se parece a ninguna de las reglas ya leídas que se pueden comparar."); return 0


def _memoria(cmd: str, args: argparse.Namespace) -> int:
    from edgelab.research import memoria_corta as MC
    print({"nota": lambda: "\n\n".join(MC.entera(i) for i in args.ids), "pistas": lambda: MC.pistas(" ".join(args.palabras), args.k), "codigo": lambda: "\n\n".join(MC.fuente(n, tope=args.lineas) for n in args.nombres)}[cmd]()); return 0


def despachar(args: argparse.Namespace) -> int:
    elegido = {"leer": lambda: _rehacer_leidas() if args.rehacer_leidas else _leer(args.que, args.col, args.ficha), **{c: (lambda c=c: _memoria(c, args)) for c in ("nota", "pistas", "codigo")}, "vecinas": lambda: _vecinas(args.que, args.ficha), "competir": lambda: _competir(args.lote, args.quedan), "piezas": lambda: _piezas(args.texto), "armar": lambda: _armar(args), "revisar": lambda: _revisar(args.mercados, args.senal), "estrategias": lambda: _estrategias(args), "paridad": lambda: _paridad(args), "filtros": lambda: _filtros(args.ids, args.filas), "filtro-indice": lambda: _filtro_indice(args.destino), "aporte": lambda: _aporte(args.que), "donde": lambda: _donde(args.mercado, args.dias_mes, args.familia, args.csv), "exige": lambda: _exige(args.dias_mes, args.mercado, args.ventana, args.desvio, args.familia), "trasladar": lambda: _trasladar(args), "en-cuenta": lambda: _en_cuenta(args.destino, args.referencia, args.ops)}[args.cmd]
    return elegido()          # aparte: en la misma línea, un error imprimía el diccionario entero (6 KB)
