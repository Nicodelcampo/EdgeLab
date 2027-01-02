"""Une cada partido de Kalshi con su cuota de football-data.co.uk. Uso: python cruzar.py <partidos.parquet> <carpeta de cuotas> <salida.parquet>. El resultado no se usa para unir: sirve de control. K68: sin futuros."""
import difflib
import re
import sys
import unicodedata
from pathlib import Path

import pandas as pd

from edgelab.holdout import a5_bloque

IGUAL = {"nottm forest": "nottingham forest", "man united": "manchester united", "man city": "manchester city", "wolves": "wolverhampton", "ath madrid": "atletico madrid", "ath bilbao": "athletic bilbao", "espanol": "espanyol", "sociedad": "real sociedad", "betis": "real betis", "vallecano": "rayo vallecano", "m'gladbach": "monchengladbach", "ein frankfurt": "eintracht frankfurt", "paris sg": "paris saint germain psg", "milan": "ac milan", "inter": "inter milan internazionale", "qpr": "queens park rangers", "sp lisbon": "sporting", "sp braga": "braga", "st. gilloise": "union saint gilloise", "fc koln": "cologne koln", "celta": "celta vigo", "psv eindhoven": "psv", "sheffield weds": "sheffield wednesday", "la coruna": "deportivo la coruna", "sp gijon": "sporting gijon", "oxford": "oxford united", "st etienne": "saint etienne"}


def limpio(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower().strip(); s = IGUAL.get(s, s); return " ".join(w for w in re.sub(r"[^a-z0-9 ]", " ", s).split() if w not in ("fc", "cf", "sc", "afc", "club", "de", "the", "cd", "ud", "ac", "as", "ss", "us"))


def parecido(a, b):
    a, b = limpio(a), limpio(b); x, y = set(a.split()), set(b.split()); junto = len(x & y) / max(1, min(len(x), len(y))); return max(junto * .95, difflib.SequenceMatcher(None, a, b).ratio())


def cuotas(d):
    """Sólo filas de días DESC. Devuelve previa y cierre de la mejor fuente disponible, sin margen."""
    L = []
    for f in sorted(Path(d).glob("*.csv")):
        x = pd.read_csv(f, encoding="utf-8-sig", encoding_errors="replace"); x = x.rename(columns={"Home": "HomeTeam", "Away": "AwayTeam", "Res": "FTR"}); x["liga"] = x["Div"] if "Div" in x else f.stem; x = x[x.Date.notna()]; x["fecha"] = pd.to_datetime(x.Date, dayfirst=True); x = x[(x.fecha >= "2025-04-01") & x.fecha.map(lambda t: a5_bloque(int(t.strftime("%Y%m%d"))) == "DESC")]
        if len(x): L.append(x.reindex(columns=["liga", "fecha", "Time", "HomeTeam", "AwayTeam", "FTR"] + [p + s + k for p in ("PS", "BFE", "Avg") for s in ("", "C") for k in "HDA"]))
    x = pd.concat(L, ignore_index=True); x["inicio"] = pd.to_datetime(x.fecha.dt.strftime("%Y-%m-%d ") + x.Time.fillna("12:00")).dt.tz_localize("Europe/London", ambiguous=True).dt.tz_convert("UTC")
    for s, n in (("", "pre"), ("C", "cie")):
        x["f" + n] = None
        for p in ("PS", "BFE", "Avg"):
            q = 1 / x[[p + s + k for k in "HDA"]].apply(pd.to_numeric, errors="coerce"); ok = q.notna().all(axis=1) & q.sum(axis=1).between(.97, 1.25) & x["f" + n].isna(); x.loc[ok, "f" + n] = p
            for i, k in enumerate("HDA"): x.loc[ok, n + k] = (q.iloc[:, i] / q.sum(axis=1))[ok]
    return x[["liga", "fecha", "inicio", "HomeTeam", "AwayTeam", "FTR", "fpre", "fcie"] + [n + k for n in ("pre", "cie") for k in "HDA"]]


def unir(m, x):
    R = []
    for ev, g in m.groupby("ev"):
        r = g.iloc[0]; f = pd.to_datetime(re.search(r"-(\d\d[A-Z]{3}\d\d)", ev)[1], format="%y%b%d"); c = x[(x.liga == r.liga) & ((x.fecha - f).abs() <= pd.Timedelta(days=1))]
        if not len(c): continue
        s = [min(parecido(r.a, h), parecido(r.b, a)) for h, a in zip(c.HomeTeam, c.AwayTeam)]; j = max(range(len(s)), key=s.__getitem__)
        if s[j] < .6: continue
        for t in g.itertuples():
            k = "D" if limpio(t.lado) in ("tie", "draw") or t.ticker.endswith("-TIE") else "H" if parecido(t.lado, r.a) >= parecido(t.lado, r.b) else "A"; R.append({"ticker": t.ticker, "ev": ev, "serie": t.serie, "si": t.si, "k": k, "cierre_k": t.cierre, "vol": t.vol, "punt": s[j], **c.iloc[j].to_dict()})
    return pd.DataFrame(R)


if __name__ == "__main__":
    m = pd.read_parquet(sys.argv[1]); m = m[m.cierre.str[:10].str.replace("-", "").astype(int).map(a5_bloque) == "DESC"]; u = unir(m, cuotas(sys.argv[2])); u = u[u.groupby("ev").k.transform("nunique") == 3]; u.to_parquet(sys.argv[3]); ok = (u.si == (u.k == u.FTR)); u["mes"] = u.fecha.dt.strftime("%y%m")
    print("eventos de Kalshi", m.ev.nunique(), "unidos", u.ev.nunique(), "resultado igual en las dos fuentes", round(ok.mean(), 4)); print("horas de comienzo a cierre", (pd.to_datetime(u.cierre_k, utc=True, format="ISO8601") - u.inicio).dt.total_seconds().div(3600).describe().round(2).to_dict()); print(u[~ok].drop_duplicates("ev")[["ev", "HomeTeam", "AwayTeam", "punt"]].head(12).to_string()); f = m[~m.ev.isin(u.ev)].drop_duplicates("ev"); print("sin unir", f.liga.value_counts().to_dict()); print(f[["ev", "a", "b"]].sample(min(12, len(f)), random_state=1).to_string()); print(u.groupby("mes")[["fpre", "fcie"]].agg(lambda s: s.value_counts(dropna=False).to_dict()).to_string())
