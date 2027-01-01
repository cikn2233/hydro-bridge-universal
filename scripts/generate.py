import argparse, os, json, re, runpy, shutil, subprocess, tempfile, zipfile
from pathlib import Path
from model import calc,root
import ezdxf, pymupdf as fitz, docx

def console():
    if os.name!='nt': return
    import winreg as reg
    for p in [os.getenv('ACCORECONSOLE'),shutil.which('accoreconsole.exe')]:
        if p and Path(p).is_file():return Path(p).resolve()
    try:
        with reg.OpenKey(reg.HKEY_LOCAL_MACHINE,r'SOFTWARE\Autodesk\AutoCAD') as base:
            for i in reversed(range(reg.QueryInfoKey(base)[0])):
                with reg.OpenKey(base,reg.EnumKey(base,i)) as ver:
                    for j in range(reg.QueryInfoKey(ver)[0]):
                        try:
                            with reg.OpenKey(ver,reg.EnumKey(ver,j)) as k:
                                path=Path(reg.QueryValueEx(k,'AcadLocation')[0])/'accoreconsole.exe'
                                if path.is_file():return path
                        except OSError:pass
    except OSError: pass

def convert(exe,source):
    with tempfile.TemporaryDirectory() as t:
        d=Path(t); shutil.copyfile(source,d/'bridge.dxf')
        scr=d/'run.scr'
        scr.write_text('_.ZOOM\n_E\n_.AUDIT\n_Y\n_.SAVEAS\n_2013\nbridge.dwg\n_.QUIT\n','ascii')
        subprocess.run([str(exe),'/i',str(d/'bridge.dxf'),'/s',str(scr),'/l','en-US'],cwd=t,stdout=subprocess.DEVNULL,stderr=subprocess.STDOUT,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0),timeout=140,check=True)
        f=d/'bridge.dwg'
        if f.read_bytes()[:6]!=b'AC1027':raise ValueError('DWG 版本检查失败')
        shutil.copyfile(f,source.with_suffix('.dwg'))

import sys
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader
from ezdxf.enums import TextEntityAlignment

def main():
    p=argparse.ArgumentParser(description='水闸工作桥课设，例 3 04 或 四班49号')
    p.add_argument('code',nargs='+')
    for k,v in [('name',''),('student-id',''),('teacher',''),('date','2027.1.3'),('out','.'),('cad','')]:p.add_argument('--'+k,default=v)
    p.add_argument('--no-dwg',action='store_true')
    p.add_argument('--json',action='store_true',help='输出机器可读的结果路径和复核项')
    a=p.parse_args()
    def log(*args):
        if not a.json:print(*args)

    s=' '.join(a.code).translate(str.maketrans('一二三四','1234'))
    m=re.fullmatch(r'\s*(?:水工)?(?:240)?([1-4])(?:\s*班\s*|\s+|[,，-])(?:序号)?\s*(\d{1,2})号?\s*',s)
    if not m or not 1<=int(m[2])<=70:p.error('请输入1至4班及01至70号，如 3班04号')
    cls,num=map(int,m.groups()); v=calc(cls,num)
    tag=f'{cls}班{num:02d}号'; failed=[x[0] for x in v['checks'] if not x[-1]]
    base=Path(a.out).resolve()/f'工作桥_{tag}_{cls+2}跨'
    out=base; i=1
    while out.exists() or out.with_suffix('.zip').exists():
        i+=1;out=base.with_name(base.name+f'_{i}')
    out.mkdir(parents=True)
    ctx=dict(v,student=a.name,sid=a.student_id,date=a.date,teacher=a.teacher,tag=tag,classlabel=f'水工24{cls:02d}',failed=failed,out=out)
    with tempfile.TemporaryDirectory() as temp:
        old=os.getenv('BRIDGE_FONT')
        try:
            if not old and not (Path(os.getenv('WINDIR','C:/Windows'))/'Fonts/msyh.ttc').is_file():
                f=Path(temp)/'fallback.ttf'
                f.write_bytes(fitz.Font('china-s').buffer)
                os.environ['BRIDGE_FONT']=str(f)
            for script in ['sheets','report']:
                runpy.run_path(str(root/'scripts'/(script+'.py')),init_globals=ctx)
        finally:
            if not old:os.environ.pop('BRIDGE_FONT',None)
    files=sorted(out.glob('*.dxf'))
    assert len(files)==3 and len(list(out.glob('*.docx')))==2
    for f in files: assert not ezdxf.readfile(f).audit().has_errors
    for f in out.glob('*.docx'):
        doc=docx.Document(f)
        if '计算' in f.name:assert len(doc.inline_shapes)==19
    for f in out.glob('*.pdf'):
        with fitz.open(f) as pdf:
            log(f.name,len(pdf))
            if 'A3' in f.name:
                assert len(pdf)==3 and all(abs(page.rect.width-420*72/25.4)<1 and abs(page.rect.height-297*72/25.4)<1 for page in pdf)
    exe=None if a.no_dwg else (Path(a.cad).resolve() if a.cad else console())
    msg=[]
    if exe:
        for f in files:
            try:convert(exe,f)
            except (OSError,ValueError,subprocess.SubprocessError) as e: msg.append(f.name+' 转换失败 '+str(e))
    else: msg.append('已跳过 DWG 转换，提供 DXF。')
    (out/'参数与验算.json').write_text(json.dumps(dict(v,failed=failed),ensure_ascii=False,indent=2,default=float,allow_nan=False),'utf8')
    status='待复核 '+'、'.join(failed) if failed else '已列初算项未超限，仍需复核构造和计算假设。'
    info=[tag+f'  {cls+2}跨  {cls+3}榀排架',status,'本成果为课程设计初稿。采用样例截面与配筋，未自动优化。',*msg]
    (out/'复核清单.txt').write_text('\n'.join(info),'utf-8-sig')
    dest=out.with_suffix('.zip')
    with zipfile.ZipFile(dest,'x',zipfile.ZIP_DEFLATED) as z:
        for f in out.iterdir():
            if f.is_file():z.write(f,f.name)
    with zipfile.ZipFile(dest) as z:assert z.testzip() is None
    if a.json:
        print(json.dumps(dict(group=cls,number=num,spans=v['n'],frames=len(v['axes']),review=failed,warnings=msg,directory=str(out),archive=str(dest),files=sorted(f.name for f in out.iterdir()))))
    else:print(*info,dest,sep='\n')
if __name__=='__main__':
    if len(sys.argv)>1:main()
    else:
        try:
            print('水闸工作桥课设  |  1～4 班，01～70 号')
            code=input('输入班级和序号（例如 3 04 或 三班04号）  ').strip()
            if code in ('1','2','3','4'):code+=' '+input('序号  ').strip()
            target=Path(sys.executable).parent if getattr(sys,'frozen',False) else Path.cwd()
            sys.argv.extend([code,'--out',str(target/'课设成果')])
            main()
        except Exception as e:
            print('生成失败',e)
            raise SystemExit(1)
        finally:
            if sys.stdin.isatty():input('按回车退出')
