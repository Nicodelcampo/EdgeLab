import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): from pruebas2 import *
for n,g in(('noche/dia',ev(B0(.3,.3),5,.7)),('ibs miedo',ev(A))): m=mes(np.nansum(g,0)); print(n,'t',round(t(m),2),'meses DESC',len(m),'desde',U[0])
