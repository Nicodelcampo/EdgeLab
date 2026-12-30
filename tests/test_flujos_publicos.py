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
