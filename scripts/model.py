"""SI for loads and statics. Drawing geometry in mm, levels in m."""
from pathlib import Path
from math import pi,ceil,sqrt
import csv,numpy as np
import sys
root=Path(getattr(sys,'_MEIPASS',Path(__file__).resolve().parents[1]))
def table(name):
 with (root/'references'/name).open(encoding='utf-8-sig') as fp:
  rows=list(csv.reader(fp))[1:]
 data={int(a):list(map(float,b)) for a,*b in rows}
 assert len(data)==len(rows)
 return data
tasks=table('tasks.csv')
hoists=table('hoists.csv')
assert set(tasks)==set(range(1,71))
def calc(cls,num):
 if cls not in (1,2,3,4) or num not in tasks:raise ValueError('班级 1～4，序号 1～70')
 n=cls+2
 H,B,w,L,model=tasks[num];model=int(model)
 A1,B1,C1,E,F,G,I,J,M1,N1=map(int,hoists[model][:10])
 q1,q2,q3,q4,mg=hoists[model][10:]
 X=round(500*L);xo=X+B1-C1;xi=xo-E
 D=G+200;gap=D-350;Y=I-F-G//2;op=620 if model==160 else 800
 W=J+2*op+360
 U=G//2+F+op+180-D//2-175;V=W-D-350-U
 # Centre the opening close to the lift axis, with the original 50 mm offset for 160
 off=50 if model==160 else 0
 hole={30:700,60:920,100:960,160:1060}[model]
 hi=X+off+hole//2+120;lo=hi-hole-240
 S=round(B*1000)+1000;mid=S-20;edge=mid+200
 length=n*S+380;net=2*edge+(n-2)*mid
 axes=[0]+[S*i-100 for i in range(1,n)]+[n*S-200]
 centers=[S//2-100+i*S for i in range(n)]
 top=16.5+H;deck=top+.9;crest=deck+2.5
 step=round((H-.25)*1000/30)*10
 levels=[0,step/1000,H-.25-step/1000,H-.25]
 assert hi-lo-240==hole>M1 and gap>N1 and xo-xi==E
 assert abs(off)+M1/2<hole/2 and Y+N1/2<gap/2
 assert min(U,V)>=580 and length==net+(n-1)*20
 panels=[]
 for label,width,total in [('B1',lo*2-240,n),('B2',mid//2-hi-120,2*n-2),('B3',edge-mid//2-hi-120,2)]:
  count=max(1,round(width/750)) if label=='B1' else max(1,ceil(width/1010))
  a,rem=divmod(width//10-1,count)
  for j,(wi,ct) in enumerate([((a-1)*10,count-rem),(a*10,rem)]):
   if ct:
    k=max(4,ceil((wi-80)/150)+1)
    if model==160 and wi==800:k=7
    panels.append([label+('ab'[j] if rem else ''),wi,ct,ct*total,k])
  assert sum((x[1]+10)*x[2] for x in panels if x[0].startswith(label))+10==width
 bspan=(gap-120)/1000
 dist=ceil((gap-100)/150)+1
 pw=1.2*1.67*1.30*w
 def slab(mm):
  a=mm/1000;c=a-.38
  m=3.55*a*a+11.8125*(a-.09)+pw*3.125
  return [m,m+7.7*c/(.4+c),7.275*a+11.8125+7.7/(.4+c)]
 slabs=[slab(a) for a in [U,V]]
 def forces(up=False,live=1.2,g=1.05,run=1.1):
  a=(U if up else V)/1000
  gk=25*(.35*.9+.11*.15+gap/20000+.14*a)+11.25
  qk=3*(D/2000+.175+a)
  p=g*gk+live*qk
  fo,fi=[v*run if run else mg*g/8 for v in ((q2,q1) if up else (q3,q4))]
  cross=.24*.60*gap/1000*25/2*g
  loads=sorted([(val/1000*j,P) for j in [-1,1] for val,P in [(hi,cross),(lo,cross),(xo,fo),(xi,fi)]])
  def stat(l,r,a,b):
   rb=(p*(r-l)*((r+l)/2-a)+sum((x-a)*v for x,v in loads))/(b-a)
   ra=p*(r-l)+sum(v for x,v in loads)-rb
   return (ra,rb,ra-p*(a-l),rb-p*(r-b))
  h=S/2000
  re=stat(-h-.19,h-.01,-h+.10,h-.255);rm=stat(-h+.01,h-.01,-h+.255,h-.255)
  moment=p*h*h/2+sum((h-x)*v for x,v in loads if x>0)
  return dict(g=gk,q=qk,p=p,loads=loads,edge=re,mid=rm,press=re[1]+rm[0],moment=moment)
 beams=[forces(True),forces()];free=[forces(True,0),forces(False,0)]
 closed=[forces(True,0,.95,0),forces(False,0,.95,0)]
 z=beams[1];mk=forces(False,1,1,1);span=S/1000
 shear=max(abs(t) for k in beams for typ in ('edge','mid') for t in k[typ][2:])
 arm=V/1000+.175
 torque=(span/2+.19)*(1.05*3.5*V/1000*(.175+V/1000*10/21)+1.8*arm**2+11.8125*(arm-.09)+pw*3.4**2/2)+.11*(q3+q4)
 T=ceil(torque/5)*5;Vs=ceil(shear/10)*10+10
 stress=1.25*(Vs*1000/350/796.5+T*1e6/47979166.667)
 As=8*pi*12.5**2;h0=796.5
 mu=360*.75*As*(786.5-360*.75*As/(2*19.1*(350+min(U,V))))/1e6
 sig=mk['moment']*1e6/(.87*h0*As)
 crack=2.1*sig/200000*(91+.07*25/(As/(207*350)))
 stiff=.65*(.025+.28*200000/32500*As/350/h0)*(1+.55*min(U,V)*140/350/h0)*32500*350*h0**3
 fl=5*mk['p']*S**4/(384*stiff)
 for pos,force in mk['loads']:
  if pos>0:
   aa=S/2-pos*1000;fl+=force*1000*aa*(3*S*S-4*aa*aa)/(24*stiff)
 pitch=75 if T<=140 else 60
 zeta=min(1.7,5004.52*pitch/(2076*161))
 tu=1.2*sqrt(zeta)*360*161*244*794/pitch/1e6
 vu=1.25*360*80*h0/pitch/1000
 # Fixed bases, two columns and three rigidly connected beams
 ds=D/1000;u=pw*span
 nodes=np.array([[x,y] for y in levels for x in (0,ds)])
 K=np.zeros((24,24));P=np.zeros(24)
 bands=[(levels[1])/2,levels[2]/2,(levels[3]-levels[1])/2,levels[3]-levels[2]/2-levels[3]/2+.25+3.4]
 P[::6]=np.array(bands)*u;extra=u*3.4*1.95/ds;P[19]=extra;P[22]=-extra
 elems=[]
 for i,j in [(i,i+2) for i in range(6)]+[(2,3),(4,5),(6,7)]:
  dx,dy=nodes[j]-nodes[i];l=np.hypot(dx,dy);c=dx/l;s=dy/l
  b,h=(.6,.45) if dy else (.3,.5 if i==6 else .45)
  ia=b*h**3/12
  R=np.array([[-c,-s,0,c,s,0],[-s/l,c/l,1,s/l,-c/l,0],[-s/l,c/l,0,s/l,-c/l,1]])
  kk=R.T@(3e7/l*np.array([[b*h,0,0],[0,4*ia,2*ia],[0,2*ia,4*ia]]))@R
  ix=[3*r+v for r in [i,j] for v in range(3)]
  K[np.ix_(ix,ix)]+=kk;elems.append((ix,kk))
 dis=np.zeros(24);dis[6:]=np.linalg.solve(K[6:,6:],P[6:])
 base=K@dis-P
 assert abs(base[0]+base[3]+sum(P[::3]))<1e-6
 assert abs(base[2]+base[5]+base[4]*ds-sum(y*p for y,p in zip(levels,P[::6]))-extra*ds)<1e-6
 rows=[(kk@dis[ix]).tolist() for ix,kk in elems]
 volume=2*.27*(H-.5)+.607333+.15*(ds-.70)+.27*(ds-.45)+.06
 weight=volume*25*1.05/2
 Nmax=z['press']+weight+abs(base[4]);Nmin=closed[0]['edge'][0]+weight*.95/1.05-abs(base[4])
 moment0=max(abs(base[2]),abs(base[5]))
 def column(N,M,b,d,ratio):
  ecc=M*1000/N
  eta=1+d*ratio**2*min(1,1.15-.01*ratio)/1400/ecc if ratio>8 else 1
  e=eta*ecc+d/2-30
  left,right=0.,2*d
  for _ in range(65):
   x=(left+right)/2
   ss=max(-360,min(360,360*(x/d-.8)/(.8/(1+360/660)-.8)))
   nu=14.3*b*x+(360-ss)*1963.5
   if nu*e>14.3*b*x*(d-x/2)+360*1963.5*(d-60):right=x
   else:left=x
  return [N,M,eta,x,nu/1000]
 transverse=column(Nmax,moment0,600,390,max(np.diff(levels))/.45)
 r1=max(z['edge'][1],z['mid'][0]);r2=min(closed[1]['edge'][1],closed[1]['mid'][0]);rext=z['edge'][0]
 cases=[column(a+b+weight,max(.001,m),450,540,2.5*H) for a,b,m in [(z['edge'][1],z['mid'][0],abs(z['edge'][1]-z['mid'][0])*.337),(r1,r2,(r1-r2)*.337),(rext,0,rext*.58/6),(rext,0,rext*.30)]]
 checks=[]
 def ck(name,need,cap):
  checks.append([name,float(need),float(cap),bool(need<=cap)])
 ck('悬臂板受弯 kN·m/m',1.25*max(t[1] for t in slabs),37.61)
 ck('悬臂板受剪 kN/m',1.25*max(t[2] for t in slabs),148.43)
 ck('墙脚弯矩 kN·m/m',1.25*pw*3.125,26.09)
 ck('受弯 kN·m',1.25*z['moment'],mu);ck('剪扭截面 MPa',stress,4.775)
 ck('抗扭 kN·m',1.25*T,tu);ck('抗剪 kN',1.25*Vs,vu)
 ck('裂缝 mm',crack,.25);ck('挠度 mm',fl,S/400)
 ck('横向柱 kN',1.25*Nmax,transverse[-1])
 for j,row in enumerate(cases):ck('纵向柱工况'+str(j+1)+' kN',1.25*row[0],row[-1])
 ck('边柱减压 kN',0,Nmin)
 clear=D/2-Y-600
 ck('下游柱帽与门叶投影 mm',0,clear)
 return {k:v for k,v in locals().items() if k in """cls num n H B w L model A1 B1 C1 E F G I J M1 N1 q1 q2 q3 q4 mg X xo xi D gap Y op W U V off hole hi lo S mid edge length net axes centers top deck crest step levels panels bspan dist pw slabs beams free closed z mk span shear torque T Vs stress As h0 mu sig crack stiff fl pitch zeta tu vu ds u bands extra rows volume weight Nmax Nmin moment0 transverse cases checks clear arm""".split()}
