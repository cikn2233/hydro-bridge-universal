"""Portable bootstrap. No dependencies required for this launcher."""
from pathlib import Path
import subprocess, sys, os, importlib.util
base=Path(__file__).resolve().parent
deps=('numpy','docx','reportlab','pymupdf','ezdxf')
env=base/'.bridge-venv'
py=env/('Scripts/python.exe' if os.name=='nt' else 'bin/python')
def run():
    if sys.version_info<(3,10):sys.exit('请使用 Python 3.10 或更新版本')
    args=sys.argv[1:]
    if args==['--setup']:
        if not py.exists():subprocess.run([sys.executable,'-m','venv',str(env)],check=True)
        subprocess.run([str(py),'-m','pip','install','-r',str(base/'scripts'/'requirements.txt')],check=True,stdout=sys.stderr)
        return 0
    if args==['--help'] or args==['-h']:
        print('python bridge.py 3 04 [--name 姓名] [--student-id 学号] [--teacher 教师] [--date 日期] [--out 目录] [--no-dwg] [--cad 路径] [--json]\npython bridge.py --setup')
        return 0
    if not py.exists() and any(importlib.util.find_spec(x) is None for x in deps):
        print('首次运行，正在准备项目独立环境。',file=sys.stderr)
        subprocess.run([sys.executable,str(base/'bridge.py'),'--setup'],check=True)
    return subprocess.call([str(py) if py.exists() else sys.executable,'-B',str(base/'scripts'/'generate.py'),*args])
if __name__=='__main__':sys.exit(run())
