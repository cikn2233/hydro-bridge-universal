from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as pm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.units import mm
import ezdxf as e, numpy as np,pymupdf as fitz
from ezdxf.enums import TextEntityAlignment as TA
from pathlib import Path
from math import ceil
import os
fonts=Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'
cn=os.getenv('BRIDGE_FONT',str(fonts/'msyh.ttc'))
pm.registerFont(TTFont("cn",cn))
c=Canvas(str(out/"工作桥设计图_A3.pdf"),pagesize=(420*mm,297*mm))
def line(x,y,u,v,k=0):
 c.setLineWidth([.32,.15,.55,.16][k]);c.setStrokeGray(0);c.setDash([3,1,.6,1] if k==3 else [])
 c.line(x,297-y,u,297-v);m.add_line((x,297-y),(u,297-v),dxfattribs={'layer':['EDGE','DIM','BAR','AXIS'][k]})
def poly(p,k=0):
 for a,b in zip(p,p[1:]):line(*a,*b,k)
def box(x,y,w,h,k=0):poly([(x,y),(x+w,y),(x+w,y+h),(x,y+h),(x,y)],k)
def txt(x,y,s,h=3,l=False):
 s=str(s); c.setFillGray(0);c.setFont("cn",h)
 (c.drawString if l else c.drawCentredString)(x,297-y-h*.35,s)
 m.add_text(s,dxfattribs={'style':'CN','height':h*.77,'layer':'NOTE'}).set_placement((x,297-y),align=TA.MIDDLE_LEFT if l else TA.MIDDLE_CENTER)
def notes(x,y,s,h=3):
 for i,t in enumerate(s.split('/')):txt(x,y+i*(4.6 if x==294 else 4.75),t,h,True)
def dot(x,y,r=.8):
 c.circle(x,297-y,r,stroke=0,fill=1);m.add_lwpolyline([(x-r/2,297-y,r,r,1),(x+r/2,297-y,r,r,1)],close=True,dxfattribs={'layer':'BAR'})
def dim(x,y,w,s):
 line(x,y,x+w,y,1)
 for u in [x,x+w]:line(u,y-2,u,y+2,1);line(u-1,y+1,u+1,y-1)
 txt(x+w/2,y-2.5,s,2.7)
def chain(x,y,ls,s):
 for a in ls:dim(x,y,a/s,a);x+=a/s
def vd(x,y,h,t):
 line(x,y,x,y+h,1)
 for v in [y,y+h]:line(x-2,v,x+2,v,1)
 txt(x+2,y+h/2,t,2.7,1)
def title(x,y,t):
 txt(x,y,t,4);line(x-24,y+4,x+24,y+4)
pm.registerFont(TTFont('fang',str(fonts/'simfang.ttf') if (fonts/'simfang.ttf').exists() else cn))
def titleblock():
 d.styles.add('STAMP',font='simfang.ttf').set_extended_font_data('FangSong')
 for a,b,w in [('FRAME',3,35),('GRID',1,15),('TEXT',7,18)]:d.layers.add('STAMP_'+a,color=b,lineweight=w)
 def rule(x,y,u,v,outer=False):
  c.setStrokeGray(0);c.setDash([]);c.setLineWidth(.35 if outer else .16);c.line(x,297-y,u,297-v)
  m.add_line((x,297-y),(u,297-v),dxfattribs={'layer':'STAMP_FRAME' if outer else 'STAMP_GRID'})
 def label(x,y,t,h=5,w=.78):
  c.saveState();c.translate(x,297-y);c.scale(w,1);c.setFillGray(0);c.setFont('fang',h);c.drawCentredString(0,-h*.33,t);c.restoreState()
  m.add_text(t,dxfattribs={'style':'STAMP','height':h*.79,'width':w,'layer':'STAMP_TEXT'}).set_placement((x,297-y),align=TA.MIDDLE_CENTER)
 top=250-40/3
 for x in [293,413]:rule(x,top,x,290,True)
 for y in [top,290]:rule(293,y,413,y,True)
 for x in [308,333]:rule(x,250,x,290)
 for x in [348,373,388]:rule(x,282,x,290)
 for y in range(250,290,8):rule(293,y,333 if y in [258,274] else 413,y)
 label(353,(top+250)/2,'扬州大学水利科学与工程学院',8.7,.71)
 label(373,274,'水闸工作桥设计图',8.5,.68)
 for j,(a,b) in enumerate(zip(['专业','班级','学生','指导老师','评阅人'],['水利水电工程',classlabel,student,teacher,''])):
  label(300.5,254+j*8,a,4.9,.67)
  if b:label(320.5,254+j*8,b,4.85,.76)
 for x,t in [(340.5,'图号'),(360.5,'A3'),(380.5,'日期'),(400.5,date)]:label(x,286,t,4.9,.9)
def page(i,n):
 global d,m,file
 file=str(out/('S0'+str(i)+'_'+n+'.dxf'))
 d=e.new('R2013',setup=['linetypes']);d.units=4;m=d.modelspace();d.styles.add('CN',font='simhei.ttf')
 for a,b in zip(['EDGE','DIM','BAR','AXIS','NOTE'],[35,15,53,18,20]):d.layers.add(a,lineweight=b,linetype='CENTER' if a=='AXIS' else 'Continuous')

 d.styles.get('CN').set_extended_font_data('SimHei')
 c.scale(mm,mm);box(0,0,420,297,1);box(18,7,395,283)
 titleblock()
 txt(280,280,"待复核" if failed else "课设",3.2)
 box(22,273,245,13,1);txt(26,277,f'{tag}   课程试算     2 级建筑物    三类环境    纵梁及整浇板 C40，余 C30    钢筋 HRB400    尺寸单位 mm    高程单位 m',3.2,True)
 txt(26,282.5,[f'各孔简支，墩轴分缝。墙高 2500，墙顶 {crest:.3f}，墙缝同梁端缝，螺栓按定位预留。','板、梁纵向受力钢筋保护层分别取 30、45。板面筋施工时设定位支撑，预埋件不得切断主筋。','柱纵筋中心距边 60，梁主筋保护层 45。柱箍穿节点连续设置，柱脚纵筋伸入闸墩 875。'][i-1],3,True)
def end():
 d.header['$LTSCALE']=.3;d.header['$LWDISPLAY']=1;d.header['$PDMODE']=0;d.set_modelspace_vport(315,center=(210,148.5));d.saveas(file);assert not e.readfile(file).audit().errors;c.showPage()
def table(x,y,ws,rows,h=7):
 for i,row in enumerate(rows.split('/')):
  a=x
  for w,t in zip(ws,row.split('|')):box(a,y,w,h,1);txt(a+w/2,y+h/2,t,2.8);a+=w
  y+=h
def hatch(x,y,w,h,p=2):
 for t in np.arange(p,w+h,p):
  a=max(0,t-h);b=min(w,t)
  line(x+a,y+t-a,x+b,y+t-b,1)
def ring(x,y,r):
 c.setLineWidth(.2);c.setDash([]);c.circle(x,297-y,r,fill=0,stroke=1);m.add_circle((x,297-y),r,dxfattribs={'layer':'DIM'})
def cage(x,y,b,h,n,r,side=0,tw=False):
 box(x,y,b,h);box(x+3,y+3,b-6,h-6,2);gap=6 if n==4 and not tw else 4.90 if tw else 6
 poly([(x+3,y+8),(x+3,y+3),(x+8,y+8)],2)
 poly([(x+b-3,y+h-8),(x+b-3,y+h-3),(x+b-8,y+h-8)],2)
 for u in np.linspace(x+gap,x+b-gap,n):
  for v in [y+gap,y+h-gap]+([y+h-8.90] if tw else []):dot(u,v,r)
 for u in [x+gap,x+b-gap]:
  for v in np.linspace(y+gap,y+h-(8.90 if tw else gap),side+2)[1:-1]:dot(u,v,r*.8)
def leader(x,y,u,v,s):
 poly([(x,y),(u,v),(u+4,v)],1);txt(u+5,v,s,3,1)

def move(dx,dy,r=1):
 global line,txt,dot,ring
 L,T,D,R=orig
 line=lambda x,y,u,v,k=0:L(dx+r*x,dy+r*y,dx+r*u,dy+r*v,k)
 txt=lambda x,y,t,h=3,l=False:T(dx+r*x,dy+r*y,t,h*(1 if r>=.95 else .92),l) if str(t) else None
 dot=lambda x,y,a=.8:D(dx+r*x,dy+r*y,a*r)
 ring=lambda x,y,a:R(dx+r*x,dy+r*y,a*r)
orig=line,txt,dot,ring
def hidden(a,b,u,v):
 c.setLineWidth(.205);c.setStrokeGray(0);c.setDash([1.25,.65]);c.line(a,297-b,u,297-v)
 m.add_line((a,297-b),(u,297-v),dxfattribs={'layer':'HOIST_HIDDEN','ltscale':.33})
def outline(a,b,u,v):
 hidden(a,b,u,b);hidden(u,b,u,v);hidden(u,v,a,v);hidden(a,v,a,b)
def scale(req):
 return next(v for v in (10,15,20,25,30,35,40,45,50,55,60,70,75,80,90,100,120,125,150,175,200,225,250,300,350,400,450,500,550,600) if v>=req)
def frame(xx,yy,r,steel=False):
 bottom=yy+H*1000/r
 for k in [-1,1]:
  a=xx+k*D/2/r
  box(a-225/r,yy,450/r,bottom-yy)
  poly([(a-350/r,yy),(a+350/r,yy),(a+350/r,yy+300/r),(a+225/r,yy+500/r),(a-225/r,yy+500/r),(a-350/r,yy+300/r),(a-350/r,yy)])
  if steel:
   for j in [-165,-55,55,165]:line(a+j/r,yy+60/r,a+j/r,bottom+875/r,2 if abs(j)==165 else 1)
   for v in range(50,int(H*1000),100):line(a-185/r,yy+v/r,a+185/r,yy+v/r,1)
   hatch(a-370/r,bottom,740/r,875/r)
  else:line(a,yy-10,a,bottom+3,3)
 for j,v in enumerate(levels[1:][::-1]):
  h=(500 if not j else 450)/r
  y=bottom-v*1000/r-h/2;w=(D-(700 if not j else 450))/r
  box(xx-w/2,y,w,h)
  for k in [-1,1]:
   a=xx+k*(D-450)/2/r
   for dr in ([-1,1] if j else [1]):
    b=y+(h if dr>0 else 0)
    line(a,b+dr*200/r,a-k*200/r,b)
    if steel:line(a+k*45/r,b+dr*170/r,a-k*170/r,b-dr*45/r,2)
  if steel:
   for b in [y+60/r,y+h-60/r]:line(xx-(D/2+165)/r,b,xx+(D/2+165)/r,b,2)
   for u in np.arange(-w/2+40/r,w/2,100/r):line(xx+u,y+30/r,xx+u,y+h-30/r,1)
  leader(xx+w/2,y+h/2,xx+25,y+h/2,f'PL{j+1}  {16.5+v:.3f}')
 line(xx-28,bottom,xx+28,bottom);dim(xx-D/2/r,bottom+(875/r if steel else 0)+8,D/r,D)
 vd(xx-39,yy,H*1000/r,round(1000*H))
 txt(xx+45,bottom-2,'墩顶 16.500',2.8)
def section(xx,y,r,wall):
 for k,a in [(-1,U),(1,V)]:
  u=xx+k*D/2/r
  pts=[(-175,0),(175+a,0),(175+a,120),(175,160),(175,900),(-175,900),(-175,250),(-285,250),(-285,100),(-175,100),(-175,0)]
  poly([(u+k*l/r,y+b/r) for l,b in pts]);hatch(u-175/r,y,350/r,900/r)
  tip=u+k*(175+a)/r
  box(min(tip,tip-k*180/r),y-wall/r,180/r,wall/r)
 box(xx-(gap-20)/2/r,y,(gap-20)/r,100/r)
def wedge(x,y,w,h):
 pts=[(0,0),(w,0),(.26*w,.24*h),(0,h),(0,0)]
 poly([(x+a,y+b) for a,b in pts])
 for u in np.arange(1.45,max(w,h),1.45):
  q=[]
  for (a,b),(v,t) in zip(pts,pts[1:]):
   if min(a+b,v+t)<=u<max(a+b,v+t):q.append(a+(v-a)*(u-a-b)/(v+t-a-b))
  q.sort()
  for l,r in zip(q[::2],q[1::2]):line(x+l,y+u-l,x+r,y+u-r,1)
page(1,f'{n}跨工作桥总体布置')
d.layers.add('HOIST_HIDDEN',lineweight=20,linetype='DASHED')
r=scale(max(length/247,(H*1000+3400)/88));left=147-length/r/2
xx=lambda a:left+(a+290)/r
title(147,13,f'工作桥上游立面   1:{r}')
dim(left,25,length/r,length)
y=30+2500/r;bottom=y+(900+1000*H)/r
for j,a in enumerate(axes):
 p=xx(a);wid=800 if j in (0,n) else 1000
 box(p-wid/2/r,bottom,wid/r,720/r)
 box(p-300/r,y+900/r,600/r,H*1000/r);box(p-500/r,y+900/r,1000/r,300/r)
 for lev in levels[1:3]:box(p-150/r,bottom-(lev*1000+225)/r,300/r,450/r,3)
 line(p,y+900/r,p,bottom+800/r,3)
 if j:dim(xx(axes[j-1]),bottom+13,(a-axes[j-1])/r,a-axes[j-1])
for j,a in enumerate(centers):
 p=xx(a);b=xx(axes[j]+10-(300 if j==0 else 0));wid=(edge if j in (0,n-1) else mid)/r
 box(b,30,wid,y-30);box(b,y,wid,900/r)
 for k in [-1,1]:
  v=p+k*X/r;w=A1*.40/r
  outline(v-w,y-1380/r,v+w,y-120/r)
  outline(v-w-60/r,y-120/r,v+w+60/r,y)
  for ai in [-.8,-.4,0,.4,.8]:hidden(v+w*ai,y-1330/r,v+w*ai,y-180/r)
  for t in [620,780]:hidden(v-k*w,y-t/r,p+k*460/r,y-t/r)
  line(v,y+900/r,v,bottom-900/r,1)
 outline(p-460/r,y-1100/r,p+460/r,y)
 w=B*500/r;box(p-w,bottom-900/r,2*w,900/r)
 line(p-w,bottom-900/r,p+w,bottom,1);line(p+w,bottom-900/r,p-w,bottom,1)
 dim(p-X/r,y+(900+H*450)/r,2*X/r,2*X)
for v,t in [(y,deck),(y+900/r,top),(bottom,16.5)]:line(xx(axes[-1]+290),v,274,v,1);txt(281,v-1.5,f'{t:.3f}',2.65)
r=scale((3400+H*1000)/125)
title(353,13,f'顺水流侧面   1:{r}')
section(342,24+2500/r,r,2500)
frame(342,24+3400/r,r)
txt(385,25,f'墙顶 {crest:.3f}',2.9)
txt(385,33,'墙厚 180',2.9)
txt(385,41,f'净宽 {W-360}',2.9)
r=scale(max(mid/250,W/96));cx=151;cy=204
title(cx,142,f'中跨平面及螺栓定位   1:{r}')
xp=lambda a:cx+a/r
yp=lambda a:cy+a/r
l=xp(-mid/2);v=yp(-D/2-175-U)
box(l,v,mid/r,W/r)
for b in [v+180/r,cy-gap/2/r,cy+gap/2/r,cy-(gap/2+350)/r,cy+(gap/2+350)/r,v+(W-180)/r]:line(l,b,l+mid/r,b)
for k in [-1,1]:
 for a in [lo,hi]:box(xp(k*a-120),yp(-gap/2),240/r,gap/r)
 wedge(xp(k*(X+off)-hole/2),yp(-gap/2),hole/r,gap/r)
 line(xp(k*X),v,xp(k*X),v+W/r,3);dot(xp(k*X),yp(Y),1)
 for a,j,h in [(xo,2,3),(xi,1,4)]:
  for b,no in [(-G/2,j),(G/2,h)]:
   p=xp(k*a);t=yp(b);line(p-1.45,t,p+1.45,t,2);line(p,t-1.45,p,t+1.45,2)
   txt(p,t+(-11 if b<0 else 11),'Q'+str(no),2.8)
for name0,pos in [('B1',-lo+120),('B2',-mid/2),('B2',hi+120)]:
 for key,wi,ct,_,_ in panels:
  if key.startswith(name0):
   for i in range(ct):
    pos+=10;box(xp(pos),yp(-gap/2+10),wi/r,(gap-20)/r,1);txt(xp(pos+wi/2),cy,key,2.6);pos+=wi
dim(xp(-X),152,L*1000/r,2*X)
vd(l+mid/r+4,v,W/r,W)
a=mid//2-hi-120
chain(l,264,[a,240,hole,240,2*lo-240,240,hole,240,a],r)
r=scale(length/112);title(352,172,f'全桥分跨平面   1:{r}')
left=352-length/r/2
for i,a in enumerate(centers):
 p=xx(a);b=xx(axes[i]+10-(300 if not i else 0));wid=(mid if 0<i<n-1 else edge)/r
 box(b,185,wid,W/r);dim(b,182,wid,round(wid*r))
 for k in [-1,1]:dot(p+k*X/r,185+W/r/2,.52)
notes(294,205,f'共 {n} 跨，{n+1} 榀排架。中墩梁缝 20，边跨外端加长 200。/十字示地脚螺栓，圆点示吊点，阴影示净孔 {hole}×{gap}。/原点为孔中心与梁间中线交点，Y 顺水流。/吊点 (±{X}, {Y})，Q2、Q3 的 X 为 ±{xo}，Q1、Q4 为 ±{xi}。/上排 Y＝−{G//2}，下排 Y＝{G//2}。桥宽 {W}，操作净宽各 {op}。/层间设两道横梁，顶横梁下及中梁上下均设斜托。/横梁中心 X＝±{lo}、±{hi}，纵梁中心 Y＝±{D//2}。',2.82)
end()
page(2,'工作桥结构与板梁配筋')
title(104,14,'桥面横剖面及支承投影   1:25')
section(101,42,25,390)
l=101-(D/2+175+U)/25
chain(l,29,[U,350,gap,350,V],25);dim(l,22,W/25,W)
for k in [-1,1]:
 a=101+k*D/50;box(a-14,78,28,12);poly([(a-14,90),(a-9,98),(a-9,106),(a+9,106),(a+9,98),(a+14,90)])
box(101-(D-700)/50,78,(D-700)/25,20)
dim(101-D/50,111,D/25,D)
vd(184,42,36,900)
txt(101,55,'铺板厚 100');txt(101,72,f'梁底 {top:.3f}')
txt(101,88,'PL1');txt(48,55,'上游');txt(158,55,'下游')
title(268,14,'横梁 HL 配筋立面   1:15')
w=gap/15;a=268-w/2;b=268+w/2
box(a,32,w,40);dim(a,26,w,gap)
for x in [a-350/15,b]:
 box(x,32,350/15,60);box(x+3.53,35.53,350/15-7.06,52.94,1)
 for v in [36.9,83.1,87.1]:
  for u0 in np.linspace(x+4.9,x+350/15-4.9,4):dot(u0,v,.8)
 for v in np.linspace(46.14,73.86,4):
  for z0 in [x+4.9,x+350/15-4.9]:dot(z0,v,.7)
for v,k in [(36,1),(68,-1)]:poly([(a-18,v+18*k),(a-18,v),(b+18,v),(b+18,v+18*k)],2)
for p in np.linspace(a+3,b-3,ceil((gap-90)/150)+1):line(p,35,p,69,1)
for v in [47,57]:line(a-18,v,b+18,v,1)
txt(268,99,'两端弯锚，与梁肋预埋筋连接。')
txt(268,106,f'轴距 {D}，肋间净宽 {gap}，横梁顶与桥面齐平。')
title(373,14,'HL 截面   1:10')
cage(362,32,24,60,2,.85,2);dim(362,26,24,240);vd(391,32,60,600)
txt(374,98,'上下各 2Φ16');txt(374,104,'腰筋每侧 2Φ12');txt(374,110,'双肢 Φ8@150')
title(135,121,'活动铺板平面与剖面   1:20')
for i,lbl in enumerate(['B1','B2','B3']):
 key,wi,ct,cnt,bars=next(p for p in panels if p[0].startswith(lbl))
 x=30+i*76;w=(gap-20)/20
 box(x,138,w,wi/20);dim(x,133,w,gap-20);vd(x+w+3,138,wi/20,wi)
 for v in np.linspace(140,136+wi/20,bars):line(x+1.5,v,x+w-1.5,v,2)
 for a in np.linspace(x+2,x+w-2,dist):line(a,139.5,a,136.5+wi/20,1);dot(a,196.8,.3)
 box(x,194,w,5);line(x+1.5,197.25,x+w-1.5,197.25,2)
 txt(x+w/2,205,f'{key}   {bars}Φ10 + {dist}Φ8')
title(326,121,'下游悬臂板与墙脚   1:15')
x=290;y=145;t=x+V/15
poly([(x-350/15,y),(t,y),(t,y+8),(x,y+160/15),(x,y+60),(x-350/15,y+60),(x-350/15,y+250/15),(x-460/15,y+250/15),(x-460/15,y+100/15),(x-350/15,y+100/15),(x-350/15,y)])
box(t-12,129,12,16);dim(t-12,127,12,180);dim(x-20,139,20,300);dim(x,139,(V-180)/15,V-180)
poly([(x-20,y+10.4),(x-20,y+2.4),(t-2.4,y+2.4)],2)
line(x-20,y+8,t-2.4,y+5.7,2)
for a in [t-9.67,t-2.33]:
 poly([(a,130),(a,150),(a-350/15,150)],2)
 for v in [132,142]:dot(a,v,.4)
for a in np.arange(x+4,t-2,200/15):dot(a,y+3,.4)
poly([(282,150),(282,154),(262,154),(262,159),(282,159),(282,164)],2)
leader(t-4,133,358,138,'墙 Φ10@150 双面双向')
leader(311,147.4,346,163,'板顶 Φ12@125')
leader(305,152.4,340,173,'板底 Φ10@150')
leader(262,157,296,187,'挑耳 U 形 Φ10@150')
txt(340,200,f'上游挑长 {U}，下游挑长 {V}，厚 160 至 120。')
table(25,212,[24,45,32,30,27,25,30],'编号|长×宽|主筋|分布筋|厚度|块数|搁置长'+''.join(f'/{key}|{gap-20}×{wi}|{bars}Φ10|{dist}Φ8|100|{cnt}|100' for key,wi,ct,cnt,bars in panels),7.4)
txt(133,268,'同组不同宽板共用详图，按表调整板宽及筋数。板边主筋中心距 40，板缝 10。',2.9)
notes(251,209,f'01  HL 240×600，每跨四道，共 {4*n} 道。螺栓均在纵梁上。/02  挑耳 110×150，仅在铺板下设置。板主筋沿 {gap-20} 方向。/03  悬臂板上筋入肋 300 后下弯 120，双面分布筋 Φ8@200。/04  墙高 2500，竖筋向桥内弯锚 350，墙缝与纵梁端缝对齐。/05  普通端铺 B2，边跨外端铺 B3，孔间铺 B1。/06  每侧净操作宽 {op}，不得以墙厚抵扣净宽。',3)
end()
page(3,'纵梁与三层排架配筋')
r=scale(max(mid/246,30))
title(146,14,f'纵梁 ZL-M 配筋   1:{r}')
x=30;y=32;w=mid/r
dim(x,26,w,f'中跨 {mid}    边跨 {edge}（外端延长 200）')
box(x,y,w,900/r)
for v in [73.5,766.5,826.5]:line(x+1.5,y+v/r,x+w-1.5,y+v/r,2)
for v in np.linspace(212,628,4):line(x+1.5,y+v/r,x+w-1.5,y+v/r,1)
for b in np.linspace(53,mid-53,ceil((mid-106)/pitch)+1):line(x+b/r,y+53/r,x+b/r,y+847/r,1)
for k in [-hi,-lo,lo,hi]:
 a=x+w/2+k/r;box(a-120/r,y,240/r,600/r)
 for j in [-190,-140,140,190]:line(a+j/r,y+53/r,a+j/r,y+847/r,2)
chain(x,y+900/r+8,[mid//2-hi,hi-lo,2*lo,hi-lo,mid//2-hi],r)
txt(144,79,'Z5  横梁每侧增设 2 道双肢 Φ10，距轴 140、190，原箍连续。')
title(345,14,'纵梁下游截面   1:15')
cage(299,34,350/15,60,4,.83,4,True)
a=299+350/15;t=a+V/15
poly([(a,34),(t,34),(t,42),(a,44.67)]);box(t-12,21,12,13)
poly([(299,40.67),(291.67,40.67),(291.67,50.67),(299,50.67)])
poly([(a-20,44),(a-20,36.4),(t-2,36.4)],2);line(a-20,42,t-2,39.7,2)
for b in np.arange(a+4,t-2,200/15):dot(b,37,.38)
dim(a,28,(V-180)/15,V-180);dim(299,100,350/15,350);vd(284,34,60,900)
for aa,b,v,t in [(317.43,38.9,48,'Z2  顶 4Φ25'),(317.43,57.38,59,'Z3  每侧 4Φ22'),(319.33,70,70,f'Z4  Φ16@{pitch} 闭合'),(317.43,89.1,82,'Z1  底 8Φ25，4+4')]:leader(aa,b,332,v,t)
r=scale((1000*H+875)/153)
title(81,89,f'排架横向配筋   1:{r}')
frame(71,105,r,True);dim(71-D/2/r,99,D/r,D)
txt(71,270,'柱脚纵筋伸入闸墩 875',2.8)

title(202,88,'1－1  柱截面    1:10')
move(-9,72)
cage(181,36,60,45,4,1.22,2)
box(200,39,22,39,1);box(184,50,54,17,1);dim(181,30,60,600);vd(247,36,45,450)
txt(211,89,'12Φ25  周边均布，复合箍 Φ10@100')

move(0,0)
title(326,110,'排架横梁截面   1:10')
move(-5,89)
for x,h,t in [(289,50,'PL1 顶梁'),(353,45,'PL2、PL3 中梁')]:
 cage(x,35,30,h,3,1,2);dim(x,30,30,300);vd(x+34,35,h,h*10);txt(x+15,93,t)

move(0,0)
txt(330,193,'每侧腰筋 2Φ10，拉筋 Φ8@250。')
title(197,171,'中墩支承节点   1:20')
move(39,92,.75)
box(177,154,66.67,20);box(166,123,43.667,31);box(211,123,43.667,31)
poly([(177,174),(190.33,187.33),(190.33,197),(230.33,197),(230.33,187.33),(243.67,174)])
line(210.33,122,210.33,195,3)
for y in [158,163.33,168.67,174,179.33,184.67]:line(180+max(y-174,0),y,240.67-max(y-174,0),y,1)
poly([(194,195),(194,157.5),(227,157.5),(227,195)],2);line(181,157.5,239.67,157.5,2)
for x in np.linspace(181,239.67,4):dot(x,158,.54)
for x in [166,211]:
 for y in [154-133.5/15,154-73.5/15]:line(x+1.5,y,x+42.167,y,2)
 for u in np.arange(x+3,x+43,pitch/15):line(u,123,u,136,1);line(u,144,u,151,1)

for u in [166,211]:poly([(u,126),(u+18,126),(u+20,124),(u+23,128),(u+25,126),(u+43.667,126)],1)
dim(177,202.5,66.67,1000);txt(210,117,'梁端各退 10（局部）');txt(188,140,'490');txt(232,140,'490')
move(0,0)
table(114,246,[17,35,36,32,20,29],f'编号|截面|纵筋|箍筋|数量|备注/PZ|600×450|12Φ25|Φ10@100|{2*(n+1)} 根|复合箍/PL1～3|300×500、450|上下各 3Φ20|Φ10@100|各 {n+1} 根|双肢箍',6.7)
notes(257,199,f'01  ZL-E 四根，ZL-M {2*(n-2)} 根。底筋两排净距 35，支座锚长 ≥300。/02  腰筋拉结 Φ10@500，横梁交接处每侧另加 2 道双肢 Φ10。/03  柱帽 1000×700，高 500。顶部双向各 4Φ16，封闭箍 Φ10@80。/04  顶梁端下侧及中梁端上下侧设 200×200 斜托，每榀共 10 处。/05  斜托宽 300，斜筋 2Φ16，两端各锚 560，施工前复核弯折空间。/06  中梁纵筋锚 700，顶梁下筋弯锚 770，节点处保持柱箍连续。/07  PL1 高 500，PL2、PL3 高 450。柱截面沿桥长 600，顺水流 450。/08  支座局部承压、水平约束及闸门运行净空应按实际设备复核。',3.08)
end()
c.save()
