"""Arma la tabla diaria de series raras (una columna por serie, fecha de calendario) y su atraso de publicación. Uso: series.py carpeta_descargas pres.parquet salida.parquet

K68: excluye — acá no hay precios, sólo datos externos."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

X = Path(sys.argv[1]); DIAS = pd.date_range("2005-10-01", "2026-09-30"); S: dict[str, pd.Series] = {}; LAG: dict[str, int] = {}
TEMAS = ("recesion", "aranceles", "inflacion", "petroleo", "guerra", "quiebra", "tasas", "despidos", "caida_bolsa", "oro", "gas", "sanciones")
PALABRAS = {"arancel": r"tariff|trade war|reciprocal", "fed": r"powell|federal reserve|interest rate|\bfed\b", "china": r"china|chinese|\bxi\b", "petroleo": r"\boil\b|opec|gasoline|energy", "bolsa": r"stock market|\bdow\b|nasdaq|s&p|stocks", "guerra": r"iran|russia|ukraine|missile|bomb|war\b"}


def pon(k, s, lag, cero=False):
    s = pd.Series(np.asarray(s, float), index=pd.to_datetime(s.index)).groupby(level=0).mean(); a, b = s.index.min(), s.index.max(); s = s.reindex(DIAS)
    if cero: s[(s.index >= a) & (s.index <= b)] = s[(s.index >= a) & (s.index <= b)].fillna(0)
    if k.startswith("sec_"): s = s.where((s.index.dayofweek < 5) & (s > 0))                     # sin fines de semana ni feriados: si no, «bajo» sería «es lunes»
    elif k.startswith(("wiki", "trump", "epu", "gprd", "gdelt")): s = s - pd.concat([s.shift(7 * i) for i in range(1, 7)], axis=1).mean(axis=1)          # contra el mismo día de la semana
    S[k], LAG[k] = s, lag


def posteos():
    """Hora UTC de cada posteo de Trump: los tweets por el número de identificación, los de Truth Social por su sello."""
    t = pd.read_csv(X / "tw_office.csv", skipinitialspace=True, on_bad_lines="skip"); u = t["Tweet URL"].str.extract(r"/status/(\d+)")[0]; ok = u.notna()
    a = pd.DataFrame({"t": pd.to_datetime((u[ok].astype("int64").to_numpy() >> 22) + 1288834974657, unit="ms", utc=True), "x": t["Tweet Text"][ok].astype(str).to_numpy(), "red": "tw"})
    r = pd.read_csv(X / "truth.csv"); b = pd.DataFrame({"t": pd.to_datetime(r.created_at, utc=True), "x": r.content.fillna("").astype(str), "red": "ts"})
    d = pd.concat([a, b]).drop_duplicates(["t", "x"]).sort_values("t", ignore_index=True); d["ny"] = d.t.dt.tz_convert("America/New_York"); d["x"] = d.x.str.lower(); return d


def main(pres, sal):
    W = {}
    for c in ("nyc", "chi", "bos", "atl", "dal", "hou", "min", "phi", "dc", "la", "ldn", "tok"):
        j = json.loads((X / f"wx_{c}.json").read_text())["daily"]; W[c] = pd.DataFrame(j).set_index("time").astype(float)
    us = ("nyc", "chi", "bos", "atl", "dal", "hou", "min", "phi", "dc"); T = pd.concat([W[c].temperature_2m_mean for c in us], axis=1); este = T.iloc[:, [0, 1, 2, 6, 7]].mean(axis=1); sur = T.iloc[:, [3, 4, 5, 8]].mean(axis=1)
    pon("frio_norte", (18.3 - este).clip(lower=0), 1); pon("calor_sur", (sur - 18.3).clip(lower=0), 1)
    for k, s in (("frio_norte_anom", este), ("temp_sur_anom", sur)):
        q = s.copy(); q.index = pd.to_datetime(q.index); d = q.index.dayofyear; e = pd.concat([q.groupby(d).shift(i) for i in range(1, 4)], axis=1).mean(axis=1).rolling(15, min_periods=8).mean(); pon(k, q - e, 1)
    for c in ("nyc", "chi", "ldn", "tok"):
        for v, n in (("cloud_cover_mean", "nubes"), ("surface_pressure_mean", "presion"), ("temperature_2m_mean", "temp")): pon(f"{n}_{c}", W[c][v], 1)
        pon(f"lluvia_{c}", np.log1p(W[c].precipitation_sum), 1)
    pon("nieve_este", np.log1p(pd.concat([W[c].snowfall_sum for c in ("nyc", "bos", "phi", "dc")], axis=1).mean(axis=1)), 1)
    k = pd.DataFrame([x.split() for x in (X / "kp.txt").read_text().splitlines() if x and x[0] != "#"]); k.index = pd.to_datetime(k[0] + "-" + k[1] + "-" + k[2]); k = k[k.index >= "2005-10-01"]
    pon("kp_ap", np.log1p(k[23].astype(float)), 1); pon("manchas", k[24].astype(float).where(lambda x: x >= 0), 1)
    fase = 2 * np.pi * ((DIAS - pd.Timestamp("2000-01-06 18:14")) / pd.Timedelta(days=29.530588)); pon("luna_llena", pd.Series(-np.cos(fase), index=DIAS), 0); pon("luna_creciente", pd.Series(np.sin(fase), index=DIAS), 0)
    q = pd.read_csv(X / "quakes.csv"); f = pd.to_datetime(q.time, utc=True).dt.tz_localize(None).dt.normalize(); pon("sismos", (10 ** (q.mag - 6)).groupby(f).sum().pipe(np.log1p), 1, True)
    p = posteos(); f = p.ny.dt.tz_localize(None).dt.normalize(); h = p.ny.dt.hour
    for red, g in p.groupby("red"):
        i = g.index; pon(f"trump_{red}_n", np.log1p(g.groupby(f[i]).size()), 1, True); pon(f"trump_{red}_noche", np.log1p((h[i] < 6).groupby(f[i]).sum()), 1, True); pon(f"trump_{red}_mayus", g.x.str.count("!").groupby(f[i]).mean(), 1, True)
        for n, r in PALABRAS.items(): pon(f"trump_{red}_{n}", np.log1p(g.x.str.contains(r).groupby(f[i]).sum()), 1, True)
    for a in sorted(X.glob("wk_*.json")):
        t = a.read_text(); j = json.loads(t)["items"] if t.startswith('{"items"') else None          # las respuestas de error no son JSON
        if j: pon("wiki_" + a.stem[3:].lower(), np.log(pd.Series({x["timestamp"][:8]: x["views"] for x in j}).clip(lower=1)), 2)
    e = pd.read_csv(X / "epu.csv").dropna(); e.index = pd.to_datetime(e[["year", "month", "day"]].astype(int)); pon("epu", np.log(e.daily_policy_index.clip(lower=1)), 2)
    g = pd.read_excel(X / "gpr.xls"); g.index = pd.to_datetime(g.DAY.astype(int).astype(str))
    for c in ("GPRD", "GPRD_ACT", "GPRD_THREAT"): pon(c.lower(), np.log(g[c].astype(float).clip(lower=1)), 2)
    s = pd.read_excel(X / "sfsent.xlsx", sheet_name="Data").set_index("date"); pon("sentimiento_sf", s.iloc[:, 0], 8)
    r = {}
    for n in ("effr", "sofr"):
        q = pd.read_csv(X / f"{n}.csv"); q.index = pd.to_datetime(q["Effective Date"]); r[n] = q.sort_index()
        pon(f"{n}_cambio", r[n]["Rate (%)"].diff(), 2); pon(f"{n}_volumen", np.log(r[n]["Volume ($Billions)"].astype(float)), 2)
    a = r["sofr"]; pon("sofr_cola", a["99th Percentile (%)"] - a["Rate (%)"], 2); pon("sofr_menos_effr", a["Rate (%)"] - r["effr"]["Rate (%)"].reindex(a.index), 2)
    for a in sorted(X.glob("gd_*.json")):
        try: j = json.loads(a.read_text())["timeline"][0]["data"]
        except (ValueError, KeyError, IndexError): continue
        _, i, m = a.stem.split("_"); v = pd.Series({x["date"][:8]: x["value"] for x in j}); pon(f"gdelt_{TEMAS[int(i)]}_{'tono' if 'tone' in m else 'vol'}", v if "tone" in m else np.log(v.clip(lower=1e-6)), 2)
    d = pd.read_parquet(pres, columns=["form", "items", "acceptanceDateTime"]); t = pd.to_datetime(d.acceptanceDateTime, utc=True, format="ISO8601").dt.tz_convert("America/New_York"); f = t.dt.tz_localize(None).dt.normalize(); form = d.form.astype(str); it = d["items"].fillna("")
    for n, m in {"8k": form.eq("8-K"), "8k_noche": form.eq("8-K") & (t.dt.hour >= 17), "emision_deuda": form.str.startswith("424B"), "opa": form.str.contains("TO-T|425|13D"), "acciones_nuevas": form.str.contains(r"^S-1|424B4|424B5"), "acuerdo_nuevo": it.str.contains("1.01"), "gerente_se_va": it.str.contains("5.02"), "deuda_nueva": it.str.contains("2.03"), "baja_valor": it.str.contains("2.05|2.06|3.01|4.02"), "directo_inversores": it.str.contains("7.01")}.items(): pon(f"sec_{n}", np.log1p(m.groupby(f).sum()), 1, True)
    D = pd.DataFrame(S); D.attrs = {}; D.to_parquet(sal); Path(sal).with_suffix(".json").write_text(json.dumps(LAG)); print(D.shape); print(D.notna().sum().sort_values().to_string())


if __name__ == "__main__": main(sys.argv[2], sys.argv[3])
