import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): from pruebas2 import *
for f in(1,2,3):
    for m in IND: X[m].k=X[m].k*(f if f<3 else 1.5)
    print('costo x',{1:1,2:2,3:3}[f]); res('A',ev(A)); res('B',ev(B0(.3,.3),5,.7)); res('A 1s',ev(A,1,9)); res('B 1s',ev(B0(.3,.3),1,9))
