"""Render the same page records to editable DOCX and fixed-layout PDF."""
import os,io,math,textwrap
from pathlib import Path
import pymupdf as fitz
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics as pm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader
from docx import Document
from docx.shared import Pt,Mm
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH
from model import root
font=os.getenv('BRIDGE_FONT',str(Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts/msyh.ttc'))
pm.registerFont(TTFont('book',font))
cad=fitz.open(out/'工作桥设计图_A3.pdf')
def detail(i,l,t,r,b):
 return cad[i-1].get_pixmap(matrix=fitz.Matrix(2.4,2.4),clip=fitz.Rect(*[v*mm for v in [l,t,r,b]]),colorspace=fitz.csGRAY).tobytes('png')
def diagram(kind):
 buf=io.BytesIO();cv=Canvas(buf,pagesize=(720,235))
 def text(x,y,t):cv.setFont('book',15);cv.drawCentredString(x,y,str(t))
 def seg(x,y,a,b,k=1):cv.setLineWidth(k);cv.line(x,y,a,b)
 def arrow(x,y,dx,dy):
  a=x+dx;b=y+dy;seg(x,y,a,b,1.5)
  u=math.hypot(dx,dy);p=dx/u;q=dy/u
  for j in [-4,4]:seg(a,b,a-p*8+j*q,b-q*8-j*p,1.5)
 def support(x):
  seg(x,65,x-10,49);seg(x,65,x+10,49);seg(x-12,49,x+12,49)
 if kind in ('wall','plate','hl','zl','service'):
  seg(67,65,653,65,3)
  if kind=='wall':
   seg(67,44,67,135,3)
   for v in range(46,135,9):seg(67,v,55,v-7)
  else:support(67);support(653)
  seg(67,100,653,100)
  for i in range(17):arrow(67+i*586/16,100,0,-33)
  qtext={'wall':'板自重按变厚分布，图示为平均值','plate':'施工均布荷载与板自重','hl':'梁自重与梁顶均布荷载','zl':f'p = {z["p"]:.3f} kN/m','service':f'pₖ = {mk["p"]:.3f} kN/m'}[kind]
  text(360,108,qtext)
  if kind in ('service','zl'):
   for a,b in (mk if kind=='service' else z)['loads']:
    pos=360+a/span*586;v=200 if round(abs(a)*1000) in [xo,xi] else 149
    arrow(pos,v,0,-23);text(pos,v+7,f'{b:.2f}')
  elif kind=='wall':
   for a,v,t in [(V-90,200,'墙重 11.81 kN/m'),(V-380,150,'绳鼓 7.70 kN')]:
    p=67+586*a/V;arrow(p,v,0,-23);text(p,v+7,t)
  elif kind=='plate':
   w=586*.4/bspan;seg(360-w/2,180,360+w/2,180)
   for j in range(7):arrow(360-w/2+j*w/6,180,0,-40)
   text(360,194,'绳鼓 7.70 kN，着地长 400 mm')
  else:text(360,171,'跨中与梁端分别按 ±0.7M0 估算')
  size={'wall':V,'plate':gap-120,'hl':D,'zl':S,'service':S}[kind]
  text(360,16,f'长度 {size} mm')
 elif kind=='wind':
  for a in [230,460]:seg(a,20,a,196,3);seg(a-20,20,a+20,20,3)
  for j,lev in enumerate(levels):
   b=20+176*lev/levels[-1]
   if j:seg(230,b,460,b,2)
   arrow(132,b,96,0);text(77,b-5,f'{bands[j]*u:.2f} kN')
   text(555,b-5,f'{16.5+lev:.3f} m')
  text(345,214,f'附加竖向力 ±{extra:.2f} kN')
 elif kind=='frame':
  for k in range(3):
   x=110+235*k;seg(x,38,x,218)
   peak=max(abs(r[t]) for r in rows[:6] for t in ([1],[0],[2,5])[k])
   for j in range(3):
    r=rows[2*j];y=38+60*j
    a,b=[(r[1],r[1]),(r[0],r[0]),(r[2],-r[5])][k]
    xx=x+a/peak*65;zz=x+b/peak*65
    seg(x,y,xx,y);seg(xx,y,zz,y+60,2);seg(zz,y+60,x,y+60)
    text(x+55,y+22,f'{a:.2f}')
   text(x,9,['N / kN','V / kN','M / kN·m'][k])
 elif kind=='pressure':
  for j in range(3):
   x=120+j*240;cv.rect(x-90,68,180,35);cv.rect(x-44,27,88,41)
   for sign in [-1,1]:
    if j==2 and sign<0:continue
    p=[(z['edge'][1],z['mid'][0]),(closed[1]['mid'][0],z['edge'][1]),(0,z['edge'][0])][j][int(sign>0)]
    a=x-52 if j==2 else x;b=x+52 if j==2 else x+sign*89
    seg(a,104,b,104+p*.29)
    for k in range(2,9):arrow(a+(b-a)*k/8,105+p*.29*k/8,0,-p*.29*k/8)
    text(x+sign*51,207,f'{p:.1f}')
   text(x,5,['中墩同开','一闭一开','边墩单开'][j])
 cv.save()
 with fitz.open(stream=buf.getvalue(),filetype='pdf') as f:return f[0].get_pixmap(matrix=fitz.Matrix(2,2)).tobytes()
def write(base,pages):
 word=Document();s=word.sections[0];s.page_width=Mm(210);s.page_height=Mm(297)
 s.left_margin=s.right_margin=Mm(22);s.top_margin=s.bottom_margin=Mm(22)
 normal=word.styles['Normal'];normal.font.name='Times New Roman';normal.font.size=Pt(11)
 normal.element.rPr.rFonts.set(qn('w:eastAsia'),'宋体')
 normal.paragraph_format.space_after=Pt(5);normal.paragraph_format.line_spacing=Pt(18)
 def para(t,size=11,center=False,bold=False):
  p=word.add_paragraph()
  if center:p.alignment=1
  r=p.add_run(t);r.font.size=Pt(size);r.bold=bold
  p.paragraph_format.line_spacing=Pt(max(18,size+8))
  return p
 s.header.paragraphs[0].text='扬州大学水利科学与工程学院　　　水工钢筋混凝土结构学课程设计'
 s.footer.paragraphs[0].text=tag+'　　工作桥设计　　课程试算稿'
 cv=Canvas(str(out/(base+'.pdf')),pagesize=A4);cv.setTitle(base)
 def center(y,t,size):
  cv.setFont('book',size);cv.drawCentredString(297.6,y,t)
 for index,(heading,body,fig,cap) in enumerate(pages):
  if index:word.add_page_break()
  cv.setFont('book',10);cv.drawString(62,804,'扬州大学水利科学与工程学院');cv.drawRightString(533,804,tag+'   /   水工钢筋混凝土结构学')
  cv.line(62,794,533,794);cv.line(62,52,533,52)
  center(32,f'课程试算稿     ·     {index+1} / {len(pages)}',9)
  cover=index==0 and len(pages)>1
  if cover:para('').paragraph_format.space_before=Pt(90)
  para(heading,22 if cover else 16,True,True)
  center(630 if cover else 752,heading,23 if cover else 16)
  y=563 if cover else 717
  for t in body.strip().splitlines():
   if not t.strip():continue
   mid=t.startswith('=') or cover
   big=t.startswith('#')
   if big or t.startswith('='):t=t[1:]
   size=14 if cover else 12 if big else 10.8
   para(t,size,mid,big)
   cv.setFont('book',size)
   parts=[];part=''
   for ch in t:
    if pm.stringWidth(part+ch,'book',size)>460:parts.append(part);part=''
    part+=ch
   for l in parts+[part]:
    if mid:center(y,l,size)
    else:cv.drawString(64,y,l)
    y-=19 if not cover else 38
   y-=6
  if fig:
   px=fitz.Pixmap(fig)
   ht=min(304,y-100,453*px.height/px.width)
   assert ht>80,(heading,y)
   wd=min(453,ht*px.width/px.height)
   p=word.add_paragraph();p.alignment=1;p.paragraph_format.line_spacing=1.;p.add_run().add_picture(io.BytesIO(fig),width=Pt(wd))
   para(cap,10,True)
   cv.drawImage(ImageReader(io.BytesIO(fig)),(595-wd)/2,y-ht-3,wd,ht);center(y-ht-23,cap,10)
  assert y>58,(heading,y)
  cv.showPage()
 cv.save();word.save(out/(base+'.docx'))
pages=[]
def add(title,body,fig=None,cap=''):
 if fig:cap='图'+str(1+sum(bool(p[2]) for p in pages))+'　'+cap
 pages.append((title,body,fig,cap))
status='、'.join(failed) or '所列初算项目未见超限，构造及组合仍须复核'
add('水闸工作桥设计计算说明书',f"""水工钢筋混凝土结构学课程设计
扬州大学水利科学与工程学院
水利水电工程　{classlabel}
班内序号　{num:02d} 号
学生　{student or '____________'}
学号　{sid or '____________'}
指导教师　{teacher}
{date}
{n} 跨方案　·　{'存在待复核项' if failed else '课程试算稿'}""")
add('一、设计任务与原始资料',f"""江苏沿海排涝闸采用装配式钢筋混凝土工作桥。按任务书表 2 第 {num} 行取值，按课堂修正的班级跨数布置。图中高程以 m 计，构件尺寸以 mm 计。
闸孔 {n} 孔，每孔净宽 {B:.2f} m。边墩宽 800，中墩宽 1000，墩顶高程 16.500 m。排架高 {H:.2f} m，柱顶及纵梁底高程 {top:.3f} m，桥面高程 {deck:.3f} m。
上、下游各设一道高 2500、厚 180 的实墙，墙顶高程 {crest:.3f} m。各孔简支，墙与纵梁同缝。启闭机被墙遮挡，立面以虚线表示。
#材料与荷载
原任务书取 C30、HRB400。本方案沿用侧墙样例，纵梁及整浇板、挑耳暂用 C40，其余 C30。课程变更需由指导教师确认。
重度 25 kN/m³，基本风压 {w:.2f} kN/m²。人群与施工荷载各 3 kN/m²，分阶段考虑。检修绳鼓重 7 kN，着地 400×400。不计装修、房顶和吊装，不另加栏杆重。
计算按课程指定的 SL 191—2008、SL 744—2016 和任务书方法试算。永久作用取 1.05 或有利时 0.95，风与人群取 1.2，工作反力和绳鼓取 1.1，截面试算取 K＝1.25。""",detail(1,19,8,291,136),'工作桥上游立面')
add('二、启闭设备与孔口定位',f"""启闭机型号 QPQ-2×{model}。每孔两机架，单机自重 {mg:.0f} kN。运行时按给定反力含机重和启门力处理。每个螺栓的闭门自重为 {mg/8:.3f} kN。
=A₁＝{A1}　B₁＝{B1}　C₁＝{C1}　E₁＝{E}　F₁＝{F}
=G₁＝{G}　I₁＝{I}　J₁＝{J}　M₁＝{M1}　N₁＝{N1}
=Q1～Q4 分别为 {q1}、{q2}、{q3}、{q4} kN，合计 {q1+q2+q3+q4:.2f} kN/架
吊点中心距 {L:.2f} m。孔中心为纵向原点，梁间中线为横向原点，顺水流为正。吊点坐标 (±{X}, {Y})。外列 |X|＝{X}＋{B1}－{C1}＝{xo}，内列 |X|＝{xo}－{E}＝{xi}。
两排螺栓 Y＝±{G//2}，全部落在纵梁肋内。梁轴距 {D}，两肋净距 {gap}；横梁中心 X＝±{lo}、±{hi}，宽 240。
=纵向净孔＝{hi}－{lo}－240＝{hole}＞{M1}，横向净孔＝{gap}＞{N1}
十字为地脚螺栓，圆点为吊点，折角阴影标示吊孔。""",detail(1,20,137,295,269),'中跨平面与螺栓定位')
add('三、纵横向尺寸与工程量',f"""中跨轴距 {S}，边跨轴距 {S-100}。端柱沿桥长宽 600，外端伸出轴线 290，中墩轴线两侧各退 10。
=中跨梁长 {mid}，边跨梁长 {edge}，伸缩缝 20
=全长 2×{edge}＋{n-2}×{mid}＋{n-1}×20＝{length} mm
=桥宽 {J}＋2×{op}＋2×180＝{W} mm
两侧操作净宽各 {op}，上游悬挑 {U}，下游悬挑 {V}。纵梁 350×900，横梁 240×600，顶面齐平。
全桥共 {n+1} 榀排架、{2*(n+1)} 根柱、{3*(n+1)} 道排架梁、{2*n} 根纵梁、{4*n} 道桥面横梁、{8*n} 个设备螺栓。
侧墙在伸缩缝处断开，单侧净长 {net/1000:.3f} m。墙重作为沿桥长的永久荷载，分别传给同侧纵梁。
=单侧线重 25×0.18×2.5＝11.25 kN/m，全桥墙重 {net*.0225:.2f} kN""",detail(2,20,9,200,116),'桥面横剖面及支承')
add('四、悬臂板及墙脚荷载',f"""悬臂板根厚 160，端厚 120，顶面水平。上、下游板底倾角分别为 {math.degrees(math.atan(40/U)):.2f}°、{math.degrees(math.atan(40/V)):.2f}°。沿桥长切取 1 m 板带，令悬挑长为 a（m）。
板自重设计值由 4.20 线性减至 3.15 kN/m。施工或人群荷载设计值 3.60 kN/m，按全宽计入。墙中心距板根 a－0.09。取不利方向风弯矩。
=M使＝3.55a²＋11.8125(a－0.09)＋{pw:.5f}×2.5²/2
绳鼓贴墙内边，中心距板根 c＝a－0.38。按板端单侧扩散，分布宽 0.40＋c，绳鼓设计重 7.70 kN。
=M检＝M使＋7.70c/(0.40＋c)
上游使用、检修弯矩 {slabs[0][0]:.3f}、{slabs[0][1]:.3f} kN·m/m。下游分别为 {slabs[1][0]:.3f}、{slabs[1][1]:.3f} kN·m/m。
=V检＝7.275a＋11.8125＋7.70/(0.40＋c)""",diagram('wall'),'下游悬臂板竖向荷载简图')
add('悬臂板与墙身配筋',f"""HRB400 钢筋强度设计值取 360 MPa。板根顶筋 Φ12@125，面积 904.78 mm²/m。d＝160－30－6＝124 mm。C40 取 fc＝19.1 MPa、ft＝1.71 MPa。
=x＝360×904.78/(19.1×1000)＝17.05 mm
=Mu＝360×904.78×(124－x/2)×10⁻⁶＝37.61 kN·m/m
板根 K M＝{checks[0][1]:.2f} kN·m/m，K V＝{checks[1][1]:.2f} kN/m。抗剪参考值为 0.7ft bd＝148.43 kN/m。板底 Φ10@150，双面分布 Φ8@200。顶筋入肋 300 后下弯 120。
墙厚 180，按竖向悬臂取双面双向 Φ10@150。单面 As＝523.60 mm²/m，d＝145 mm，x＝13.18 mm。
=墙脚 KM＝1.25×{pw:.5f}×2.50²/2＝{checks[2][1]:.3f} kN·m/m
=Mu＝26.09 kN·m/m，KV＝{1.25*pw*2.5:.2f} kN/m
墙脚向桥内弯锚 350。各项判别汇总见末页。""",detail(2,254,115,411,204),'悬臂板与墙脚局部')
add('活动铺板计算',f"""活动铺板厚 100，两端各搁置 100，板端与梁肋间留缝 10。挑耳宽 110、高 150。按支承中心距计算，铺板为单向简支板。
=板长 {gap-20}，净跨 {gap-220}，计算跨度 l＝{bspan:.3f} m
板宽 b 以 m 计。标准自重为 2.50 kN/m²。施工阶段绳鼓置于跨中，着地长度 0.40 m。
=q＝(1.05×2.50＋1.20×3)b＝6.225b
=M使＝ql²/8，M检＝M使＋7.70(2l－0.40)/8
板底主筋沿板长布置。下列各行依次给出板宽、检修弯矩及每块受弯承载力，单位为 mm、kN·m。取 d＝65，x＝360As/(14.3b×1000)。
"""+'\n'.join(f'{key}　{wi}　 M检＝{6.225*wi/1000*bspan**2/8+7.7*(2*bspan-.4)/8:.3f}　 Mu＝{360*k*78.54*(65-360*k*78.54/(2*14.3*wi))/1e6:.3f}　底筋 {k}Φ10' for key,wi,ct,total,k in panels),diagram('plate'),'活动铺板安装检修荷载')
add('铺板分块及挑耳',f"""中间板区净长 {2*lo-240}，普通端板区净长 {mid//2-hi-120}，外端板区净长 {mid//2-hi+80}。板间及端部均留 10。每组按净长分块，余量以 10 mm 调整。
"""+'\n'.join(f'{key}　{gap-20}×{wi}　每区 {ct} 块　全桥 {total} 块　主筋 {k}Φ10　分布 {dist}Φ8' for key,wi,ct,total,k in panels)+f"""
端部板筋中心距侧边 40。各区板数量共 {sum(row[3] for row in panels)} 块。挑耳在吊孔处断开。以最窄铺板将绳鼓反力全部传至一端，按每米挑耳计算。
=R＝6.225×{bspan:.3f}/2＋7.70/{min(x[1] for x in panels)/1000:.3f}＝{3.1125*bspan+7700/min(x[1] for x in panels):.2f} kN/m
=KM＝1.25×(0.11R＋0.055×0.433)＝{1.25*(.11*(3.1125*bspan+7700/min(x[1] for x in panels))+.055*.433):.2f} kN·m/m
挑耳 U 形筋 Φ10@150，按单肢计 523.60 mm²/m，估取内力臂 0.85×110 mm。""",detail(2,21,116,248,209),'活动铺板分组配筋')

g=1.05*.24*.60*25+1.2*.24*3
add('桥面横梁内力',f"""每跨四道横梁，断面 240×600。吊孔内无铺板和挑耳。设备工作反力直接传给纵梁，横梁仅计自重和梁顶均布人群或施工荷载。
=p＝1.05×0.24×0.60×25＋1.2×0.24×3＝{g:.3f} kN/m
梁轴距 {ds:.3f} m。按指导书取简支最大弯矩的 0.7 倍作为跨中及梁端弯矩的绝对值。
=M₀＝p l²/8＝{g*ds**2/8:.3f} kN·m
=M跨＝－M端＝{.7*g*ds**2/8:.3f} kN·m
=V端＝pl/2＝{g*ds/2:.3f} kN
施工阶段不在横梁另加绳鼓。作为短跨梁，截面计算后另核对节点传力与弯锚空间。""",diagram('hl'),'桥面横梁计算简图')
add('横梁正截面与斜截面',f"""C30、HRB400。计算有效高度 540 mm。以截面面积的 0.2% 作配筋下限，取 288 mm²。支座和跨中分别配置上、下受力筋 2Φ16，实配 402.12 mm²。
=x＝360×402.12/(14.3×240)＝42.18 mm
=Mu＝360×402.12×(540－42.18/2)×10⁻⁶＝75.12 kN·m
=KM＝{1.25*.7*g*ds**2/8:.3f} kN·m，KV＝{1.25*g*ds/2:.3f} kN
=0.7ft bd＝129.73 kN
按净跨的 1.1 倍计 λ＝{1.1*gap/600:.3f}，短跨估算 z＝(0.80＋0.04λ)×486 mm，受弯参考值 {360*402.12*(.8+.04*1.1*gap/600)*486/1e6:.2f} kN·m。腰筋每侧 2Φ12，双肢箍 Φ8@150。""",detail(2,199,9,409,115),'横梁配筋立面及截面')
add('纵梁荷载及支反力',f"""每孔两根纵梁。挑耳及半幅铺板按全长计，实墙线重 11.25 kN/m。取 a 为外挑长度，s 为肋间净距，单位 m。
=g＝25(0.35×0.90＋0.11×0.15＋0.05s＋0.14a)＋11.25
=q＝3(D/2000＋0.175＋a)，p＝1.05g＋1.20q
"""+'\n'.join(f'{side}　g＝{b["g"]:.4f}，q＝{b["q"]:.4f}，p＝{b["p"]:.4f} kN/m' for side,b in zip(['上游','下游'],beams))+f"""
横梁两端分别传递自重标准值 {gap*.0018:.3f} kN。下游两组工作力设计值为 {q3*1.1:.2f}、{q4*1.1:.2f} kN。取左边跨，孔中心为坐标原点，按竖向力和力矩平衡计算。
=RB＝[p(v－u)((v＋u)/2－a)＋ΣFi(xi－a)]/(b－a)
此处 u、v 是梁端坐标，a、b 是支点坐标。左边跨左、右支座反力 {z['edge'][0]:.2f}、{z['edge'][1]:.2f} kN。减去外伸段荷载，取内侧剪力绝对值 {z['edge'][2]:.2f}、{z['edge'][3]:.2f} kN。
中跨单端反力 {z['mid'][0]:.2f} kN。按轴距简支计算弯矩，上、下游分别为 {beams[0]['moment']:.2f}、{z['moment']:.2f} kN·m。""",diagram('zl'),'下游纵梁弯矩计算简图（集中力单位 kN）')
add('纵梁受弯及横梁交接处',f"""计算跨度 {span:.3f} m。各对称集中力取一侧作用值，力臂为半跨减去该力至孔中心的距离。
=M＝p l²/8＋ΣFi(l/2－xi)＝{z['moment']:.2f} kN·m
底筋 8Φ25，两排净距 35 mm。受弯时扣除两根下排抗扭角筋，按 6Φ25 和 d＝786.5 mm 计。取较窄一侧形成翼缘，翼缘厚度取端部 120。
=x＝360×2945.24/(19.1×{350+min(U,V)})＝{360*2945.24/(19.1*(350+min(U,V))):.2f} mm
=Mu＝360As(d－x/2)×10⁻⁶＝{mu:.2f} kN·m
横梁交接处附加箍筋，两侧各 2 道双肢 Φ10，距横梁轴线 140、190 mm，原箍连续。附加筋面积 628.32 mm²，按横梁支反力所需 {1.25*g*ds*500/360:.2f} mm²。
纵梁顶筋 4Φ25，侧面每侧 4Φ22。支座锚长暂取 300 mm。横梁坐标及中跨纵筋布置如下。""",detail(3,21,8,283,84),'中跨纵梁配筋及附加箍筋')
add('纵梁剪扭及正常使用验算',f"""墙重偏心距 {arm:.3f} m，螺栓偏心距 0.10 m。忽略内挑耳和铺板的抵消作用，风对梁底取矩。取 a＝{V/1000:.3f}，b＝a＋0.175。
=t＝1.05×3.5a(0.175＋10a/21)＋1.8b²＋11.8125(b－0.09)＋w×3.4²/2
=T＝(l/2＋0.19)t＋0.11(Q3＋Q4)＝{torque:.2f} kN·m，取 {T} kN·m
最大剪力 {shear:.2f} kN，包络取 {Vs} kN。两排合力点距底 103.5，d＝796.5。矩形肋 Wt＝4.798×10⁷ mm³。K(V/bd＋T/Wt)＝{stress:.3f} MPa。
双肢 Φ16@{pitch}，每肢受剪 40、受扭 161 mm²。箍芯 244×794，ζ＝{zeta:.3f}。仅计钢筋项 Vu＝{vu:.2f} kN，Tu＝{tu:.2f} kN·m。
标准组合 Mk＝{mk['moment']:.3f} kN·m。按 8Φ25 验算，As＝3926.99 mm²，ρte＝As/(207×350)。
=σs＝Mk/(0.87dAs)＝{sig:.2f} MPa
=wmax＝2.1σs(91＋0.07×25/ρte)/200000＝{crack:.3f} mm""",diagram('service'),'标准组合下游纵梁荷载')
add('纵梁挠度与截面',f"""弹性模量 Ec＝32500 MPa。受拉钢筋配筋率 ρ＝As/(350d)，翼缘参数 γ′＝{min(U,V)}×140/(350d)。不计墙体作为受力翼缘。
=B＝0.65(0.025＋0.28αEρ)(1＋0.55γ′)Ec bd³
=计算刚度 {stiff/1e14:.4f}×10¹⁴ N·mm²
均布标准荷载 p＝{mk['p']:.4f} N/mm，跨度 l＝{S} mm。对称集中力每对按一侧值代入，力臂 ai 自相邻支点量起，力为 N。
=f＝5pl⁴/(384B)＋ΣFi ai(3l²－4ai²)/(24B)
=f＝{fl:.3f} mm，限值 l/400＝{S/400:.3f} mm
纵梁腰筋拉结 Φ10@500。支座处两跨钢筋各自锚固。""",detail(3,279,9,412,105),'纵梁下游截面')
add('五、排架尺寸及自重',f"""排架柱脚固结于闸墩顶，柱截面沿桥长 600、顺水流 450。每榀两柱，三道横梁。柱顶牛腿顶面 1000×700，高 500。顶梁 300×500，另两道中梁均为 300×450。
按顶梁轴线至柱底的高度分为三段，第一、三段取整至 10 mm，中段吸收余量。计算节点从下至上为
={'　'.join(f'{16.5+h:.3f}' for h in levels)} m
单榀排架混凝土体积包括柱身、两柱帽、三道横梁及十个斜托。横梁按柱间净长计。
=V＝2×0.27(H－0.5)＋0.60733＋0.15(D－0.70)＋0.27(D－0.45)＋0.06
=V＝{volume:.4f} m³，单柱自重设计值 {weight:.2f} kN
此式 D 为柱轴距 {ds:.3f} m。两侧柱帽间净宽 {D-700} mm。""",detail(1,297,8,411,166),'顺水流排架立面')
add('迎风面积与节点作用',f"""按侧墙方案，设备暂估外露 1.38 m，低于实墙。按一个迎风投影计算，不重复计两侧墙和设备。地貌按 A 类、30 m 系数 1.67、净体型系数暂取 1.30。桥面不设屋盖。
=w＝1.20×1.67×1.30×{w:.2f}＝{pw:.5f} kN/m²
=u＝w×{span:.3f}＝{u:.4f} kN/m
顶梁以上风力按高 3.4 m 的投影计，至梁轴力臂 1.95 m，折成附加竖向力偶。下部按门叶和柱全幅受风估算。
=ΔP＝3.4u×1.95/{ds:.3f}＝{extra:.2f} kN
由下至上分担高度 {'、'.join(f'{t:.3f}' for t in bands)} m。无人启门上、下游中柱竖向反力分别为 {free[0]['press']:.2f}、{free[1]['press']:.2f} kN。对称风向互换两柱。""",diagram('wind'),'排架风荷载与节点高程')
add('横向刚架内力',f"""采用平面刚架直接刚度法，保留节点平移与转角。柱分六段、梁三根。杆件轴向刚度 EA/l，弯曲刚度项按 4EI/l 与 2EI/l 组装，柱底三自由度固定。
=ΣH＝{sum(bands)*u:.3f} kN，柱脚轴向力增量 ±{abs(rows[0][1]):.3f} kN
各段按从下到上、先上游后下游排列。以下给出近端水平力、竖向力、弯矩与远端弯矩，单位 kN、kN·m。
"""+'\n'.join(f'{a}　　 {r[0]:.2f}　　 {r[1]:.2f}　　 {r[2]:.2f}　　 {r[5]:.2f}' for a,r in zip(['上柱底段','下柱底段','上柱中段','下柱中段','上柱顶段','下柱顶段','横梁 PL3','横梁 PL2','横梁 PL1'],rows)),diagram('frame'),'上游柱各段风致内力（自下而上）')
add('排架柱偏心受压',f"""柱纵筋 12Φ25，每面 4 根，角筋共用。横向 b＝600，d＝390，单面钢筋面积 1963.50 mm²。压力上界由下游满布活荷载反力、排架自重和风致增量相加。
=N＝{z['press']:.2f}＋{weight:.2f}＋{abs(rows[0][1]):.2f}＝{Nmax:.2f} kN
=M＝{moment0:.3f} kN·m，初始偏心距 {1000*moment0/Nmax:.1f} mm
按应变协调迭代压区深度，钢筋应力截断于 ±360 MPa。Nu＝14.3bx＋(360－σs)As，Nu e＝14.3bx(d－x/2)＋360As(d－60)。
=η＝{transverse[2]:.3f}，x＝{transverse[3]:.2f} mm，Nu＝{transverse[4]:.1f} kN
上游边柱按有利自重和中墩全幅风作下界筛查，Nmin＝{Nmin:.2f} kN。负值意味着此包络不能排除受拉，须按边跨实际分担面积另算支座、锚固与抗拔，不能据此判定合格。""",detail(3,156,85,255,165),'立柱复合箍与纵筋')
add('排架梁与斜托',f"""按顶梁 PL1、中梁 PL2、中梁 PL3 的顺序列出风弯矩绝对值叠加自重简支弯矩后的估算结果。
=M＝max(|Mi|, |Mj|)＋gD²/8＋Pa，V＝|Vi|＋gD/2＋P
顶梁 g＝3.9375 kN/m，P＝0.1575 kN。中梁 g＝3.54375 kN/m，P＝0.315 kN。斜托按每端一个或两个三角形体计。
"""+'\n'.join(f'PL{j+1}　M＝{max(abs(rr[2]),abs(rr[5]))+gg*ds**2/8+pp*aa:.2f} kN·m　V＝{abs(rr[1])+gg*ds/2+pp:.2f} kN　轴力绝对值 {abs(rr[0]):.2f} kN' for j,(rr,gg,pp,aa) in enumerate(zip(rows[6:][::-1],[3.9375,3.54375,3.54375],[.1575,.315,.315],[.35,.425,.425])))+"""
上下各 3Φ20，腰筋每侧 2Φ10，箍 Φ10@100，拉筋 Φ8@250。按样例试配，短跨节点需按实际跨高比复核。每榀顶梁下两处、中间梁上下八处，斜托 300×200×200，斜筋 2Φ16，两端各锚 560。""",detail(3,269,106,403,196),'三道排架横梁截面')
add('纵向偏压与支承',f"""纵向按柱脚固结、柱顶受约束，计算长度暂取 1.5H＝{1.5*H:.2f} m。纵向 b＝450，d＝540。中墩每侧名义支承长 490，支承合力偏心按 10＋2×490/3≈337 mm。边墩支承长 580。
一开一闭时按较大运行反力和较小闭门反力组合。边墩另用半柱宽偏心包络。以下依次列出轴力、弯矩、偏心增大系数与截面承载力。
"""+'\n'.join(f'{t}　N＝{a:.2f}　M＝{b:.2f}　η＝{eta:.3f}　Nu＝{nu:.1f} kN' for t,(a,b,eta,x,nu) in zip(['中墩同开','一开一闭','边墩单开','边墩包络'],cases))+"""
柱帽顶面双向各 4Φ16，水平封闭箍 Φ10@80。柱脚纵筋伸入 875。偏压按两个方向分别估算，实际同向风与单孔偏载组合需复核双向偏压。""",diagram('pressure'),'柱顶支承反力示意（kN）')
add('六、计算结果与复核条件',f"""下列为课程模型筛查。各行列出需求值、可用值及判别。净距和减压行以零为下限。
"""+'\n'.join(f'{a}　　 {b:.3f}　 /　 {c:.3f}　　 {"通过" if ok else "待复核"}' for a,b,c,ok in checks)+f"""
下游柱帽与门叶按投影净距 {D//2}－{Y}－350－250＝{clear:.0f} mm。负值需按最高门位和吊耳、止水尺寸复核。实际门顶高程未给出。
材料调整、风压系数、墙脚传力、梁端抗扭约束及钢筋避让均为课设假定或待核条件。计算未覆盖所有规范工况，不能作为施工依据。""")
assert sum(bool(t[2]) for t in pages)==19
write('工作桥设计计算书',pages)
plan=f"""专业　水利水电工程　　　班级　{classlabel}　　　序号　{num:02d}　　　学生　{student or '________'}
设计期　2026 年 12 月 21 日至 2027 年 1 月 3 日　　　　指导教师　{teacher}
#一、设计条件
{n} 跨，净孔宽 {B:.2f} m，排架高 {H:.2f} m，基本风压 {w:.2f} kN/m²。吊点距 {L:.2f} m，QPQ-2×{model}。采用活动铺板、两道中梁、顶梁及两侧 180×2500 实墙。
#二、十个工作日安排
第 1 日　核对任务书表 1、表 2 与课程修正记录，绘制闸孔和墩轴线。
第 2 日　布置纵横梁、吊孔和地脚螺栓，复核桥宽 {W} mm 和全长 {length} mm。
第 3 日　计算悬臂板、墙脚和活动铺板，编制铺板分块表。
第 4 日　验算横梁，整理上、下游纵梁的永久荷载与工作反力。
第 5 日　计算纵梁内力、剪扭、裂缝及挠度，绘制配筋详图。
第 6 日　划分排架节点荷载，求解横向刚架并检查整体平衡。
第 7 日　复核柱、梁、柱帽及单孔偏载，核查门叶运行净空。
第 8 日　完成 S01 总体布置和 S02 上部结构配筋图。
第 9 日　完成 S03 纵梁排架配筋，核对尺寸、数量、支承与锚固。
第 10 日　复核计算书、图签、图号、打印比例及电子文件。
#三、交付前检查
{status}。检查图纸与计算书是否使用同一参数表，确认材料分区、风荷载和门位假设。
成果为计算说明书一份、A3 图三张及电子文件。"""
write('工作计划书',[('水闸工作桥课程设计工作计划书',plan,None,'')])
