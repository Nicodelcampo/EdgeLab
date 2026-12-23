# compila el motor tal cual esta en el .cs, le pasa los M1 y compara contra las operaciones de Python (sin tope diario)
import re,subprocess,pandas as pd,numpy as np
from edgelab.holdout import a5_bloque
s=open('E:/EdgeLab-sistema/nt8/strategies/EdgeLabBandaNQ.cs',encoding='utf-8').read(); m=re.search(r'//<motor>(.*?)//</motor>',s,re.S)[1]
open('arnes.cs','w',encoding='utf-8').write('using System;using System.Collections.Generic;using System.Linq;using System.IO;using System.Globalization;\n'+m+'''
class P{static void Main(string[] a){var I=CultureInfo.InvariantCulture;var M=new BandaNQMotor();var W=new StreamWriter("cs.csv");W.WriteLine("en,lado,stop,pnl");
bool pos=false,pend=false;int lado=0,pl=0;double atr=0,atrp=0,e=0,best=0,st=0;string en="";DateTime d0=new DateTime(1970,1,1);double lastc=0;
using(var r=new StreamReader("m1.csv")){string x;while((x=r.ReadLine())!=null){var q=x.Split(',');DateTime t=d0.AddMinutes(long.Parse(q[0]));double o=double.Parse(q[1],I),h=double.Parse(q[2],I),l=double.Parse(q[3],I),c=double.Parse(q[4],I);int ini=t.Hour*60+t.Minute;
if(pend){pend=false;pos=true;lado=pl;atr=atrp;e=best=o;st=e-lado*2*atr;en=q[5];}
if(pos&&ini>=955){if(q[6]=="1")W.WriteLine(en+","+lado+","+(2*atr).ToString("R",I)+","+((o-e)*lado).ToString("R",I));pos=false;}
if(pos){bool t1=lado>0?l<=st:h>=st;if(t1){double px=en==q[5]?st:(lado>0?Math.Min(o,st):Math.Max(o,st));if(q[6]=="1")W.WriteLine(en+","+lado+","+(2*atr).ToString("R",I)+","+((px-e)*lado).ToString("R",I));pos=false;}
else{best=lado>0?Math.Max(best,h):Math.Min(best,l);double n=best-lado*3.5*atr;if((n-st)*lado>0)st=n;}}
int s=M.Vela(t.AddMinutes(1),o,h,l,c);if(s!=0&&!pos){pend=true;if(q[6]!="1"){}pl=s;atrp=M.Atr;M.Entro();}}}W.Close();}}''')
r=subprocess.run(['C:/Windows/Microsoft.NET/Framework64/v4.0.30319/csc.exe','/nologo','/optimize+','/out:arnes.exe','arnes.cs'],capture_output=True,text=True,errors='replace'); print('compila motor',r.returncode,r.stdout[-900:])
b=pd.read_parquet('E:/EdgeLab-turnos/flujo_20261222/datos/m1nt8_v2/NQ_M1_nonadj_utc.parquet',columns=['open','high','low','close'],filters=[('datetime','>=',pd.Timestamp('2017-06-01')),('datetime','<',pd.Timestamp('2026-09-30 22:00'))])
ny=b.index.tz_localize('UTC').tz_convert('America/New_York').tz_localize(None); d=pd.DataFrame(dict(m=ny.as_unit('s').asi8//60,o=b.open.values,h=b.high.values,l=b.low.values,c=b.close.values,ns=b.index.as_unit('ns').asi8)); F=ny.strftime('%Y%m%d').astype(int); u={x:int(x>=20180101 and a5_bloque(int(x))=='DESC') for x in F.unique()}; d['desc']=F.map(u); d.to_csv('m1.csv',header=False,index=False)
subprocess.run(['./arnes.exe'],check=True); C=pd.read_csv('cs.csv')
Y=pd.read_pickle('E:/EdgeLab-turnos/flujo_20261222/iterar/a1v2/A2_NQ.pkl'); j=Y.merge(C,on='en',how='outer',suffixes=('','_cs'),indicator=True); print('python',len(Y),'motor C#',len(C),j._merge.value_counts().to_dict()); k=j[j._merge=='both']
print('lado distinto',int((k.lado!=k.lado_cs).sum()),'dif stop max',float((k.stop-k.stop_cs).abs().max()),'dif resultado max',float((k.pnl-k.pnl_cs).abs().max()),'con dif > 0,01:',int(((k.pnl-k.pnl_cs).abs()>.01).sum()))
x=j[j._merge!='both']; print(x.assign(h=pd.to_datetime(x.en,utc=True).dt.tz_convert('America/New_York').dt.strftime('%Y%m%d %H:%M'))[['h','_merge','lado','lado_cs','pnl','pnl_cs']].head(25).to_string())
