"""Caja del Tesoro: signo, sin lo que renueva la Fed, sin subastas que no se conocían y sin TERMINAL."""
import numpy as np
import pandas as pd

from edgelab.sdk import flujos_publicos as P


def _f(tipo, sub, paga, vence, total, fed="0", hora="01:00 PM"): return dict(security_type=tipo, auction_date=sub, issue_date=paga, maturity_date=vence, closing_time_comp=hora, total_accepted=total, soma_accepted=fed)


T = pd.DataFrame([_f("Bill", "2020-01-06", "2020-01-09", "2020-02-06", "50000000000", "10000000000", "11:30 AM"), _f("Note", "2020-02-04", "2020-02-06", "2022-02-06", "30000000000"),
                  _f("Bill", "2020-02-06", "2020-02-06", "2020-03-05", "9000000000", hora="11:30 AM"), _f("Note", "2026-09-29", "2026-10-02", "2028-10-02", "7000000000", "null")])


def test_caja():
    c = P.caja(T); assert c[20200109] == 40 and c[20200206] == 30 - 40 and 20200305 not in c.index and c.index.max() < P.FIN


def test_subastas_largas(): assert P.subastas_largas(T).tolist() == [20200204, 20260929]


def test_cupones_cada_seis_meses_despues_de_emitido():
    t = pd.DataFrame([{**_f("Note", "2020-02-25", "2020-02-29", "2022-02-28", "11000000000", "1000000000"), "int_rate": "2.0"}, {**_f("Bill", "2020-02-25", "2020-02-27", "2020-08-27", "9000000000"), "int_rate": "null"}])
    c = P.cupones(t); assert c.index.tolist() == [20200831, 20210228, 20210831, 20220228] and np.allclose(c, 0.1)


def test_salidas_a_bolsa_no_guarda_el_futuro():
    h = "<tr>" + "".join(f"<td>{x}</td>" for x in ("Jan 17, 2020", "<a>VEL</a>", "Velocity", "$13.00", "$15.04", "15.69%")) + "</tr>"; T = P.leer_bolsa(h); assert T.to_dict("records") == [dict(fecha=20200117, simbolo="VEL", precio=13.0)]


def test_lista_de_florida(monkeypatch, tmp_path):
    """Las celdas vacías no se escriben en el archivo: se leen por letra de columna, no por posición."""
    import zipfile
    n = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"'; s = ["offer date", "Ticker", "ADR (2=ADR)", "VRC"]; c = lambda r, t, v: f'<c r="{r}"{t}><v>{v}</v></c>'; i = ' t="s"'
    h = c("A1", i, 0) + c("C1", i, 1) + c("E1", i, 2), c("A2", "", 20100105) + c("E2", "", 1), c("A3", "", 20120203) + c("C3", i, 3) + c("E3", "", 5), c("A4", "", 20261113) + c("E4", "", 1)
    with zipfile.ZipFile(tmp_path / "salidas_florida.xlsx", "w") as z: z.writestr("xl/sharedStrings.xml", f"<sst {n}>" + "".join(f"<si><t>{x}</t></si>" for x in s) + "</sst>"); z.writestr("xl/worksheets/sheet1.xml", f"<worksheet {n}><sheetData>" + "".join(f"<row>{x}</row>" for x in h) + "</sheetData></worksheet>")
    monkeypatch.setattr(P, "PUBLICO", tmp_path); P.salidas_florida.cache_clear(); T = P.salidas_florida(); P.salidas_florida.cache_clear(); assert T.to_dict("list") == dict(fecha=[20100105, 20120203], simbolo=["", "VRC"], tipo=[1, 5])


def test_tasas_con_atraso_e_indice_put_sin_terminal(monkeypatch, tmp_path):
    monkeypatch.setattr(P, "PUBLICO", tmp_path); (tmp_path / "tasas_cortas.csv").write_text("mes,USD\n2020-01,1.0\n2020-02,\n2020-03,3.0\n2026-08,9.0\n", encoding="utf-8")
    t = P.tasas_cortas().USD; assert t["2020-03-01"] == 1 and t["2020-04-01"] == 1 and t["2020-05-01"] == 3 and t.index.max() < P.pd.Timestamp("2026-10-01")       # enero se usa desde marzo
    (tmp_path / "indice_put.csv").write_text("DATE,PUT\n12/29/2006,1\n01/03/2007,2\n09/30/2026,3\n10/01/2026,4\n", encoding="utf-8"); assert P.indice_put().tolist() == [2, 3]
