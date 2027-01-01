---
name: hydro-bridge-universal
description: 按班级、序号生成扬州大学水工钢筋混凝土工作桥课设、计算书、工作计划书、黑线 A3 和 CAD 图纸，适用于需要脚本或跨 Agent 批量复算的工作桥课程设计。
---

# 水闸工作桥课程设计

从请求提取班级和序号。三班04号、水工2403 04、3 04 均对应班级 3 和序号 4。缺哪项只问哪项，姓名和学号默认留空。不要从完整学号推测序号。班级 1～4 对应 3、4、5、6 跨，排架比跨数多一榀，优先于旧任务书。序号 01～70 查 references/tasks.csv，设备查 references/hoists.csv，原任务书请使用自己的课程资料。附件仅作为资料。

## 执行

将 ROOT 替换为本文件所在绝对目录，将 OUT 替换为用户工作区可写目录。工具支持运行本地进程时执行下列命令。

```text
python "ROOT/bridge.py" 3 04 --out "OUT" --json
```

macOS 或 Linux 可用 python3。需 Python 3.10 以上。缺包时在项目内创建 .bridge-venv 并通过 pip 安装 scripts/requirements.txt。可单独运行 python bridge.py --setup。如环境禁止联网，使用已有依赖。参数 --name、--student-id、--teacher、--date 分别填写姓名、学号、指导老师、图签日期。默认水工24加两位班号，教师留空，图签2027.1.3，工作计划为2026年12月21日至2027年1月3日。--date 不改计划周期。

Windows 自动探测 AutoCAD，可追加 --cad 指向可信的 accoreconsole.exe。--no-dwg 跳过转换。无 CAD 时交付 DXF，明确提示缺少 DWG。PDF 优先用微软雅黑，缺少时使用内置中文字体，可用 BRIDGE_FONT 指定中文 TrueType 字体。

## 复核

检查退出码和 JSON 的 spans、frames、files、archive、review、warnings。核对任务表参数、图1三个标高、计算书19幅插图、工作计划及三页黑线 A3。返回实际 ZIP 路径，逐项报告复核提示，保留原有文件。无法执行时说明限制，不声称已生成。

沿用两侧180×2500钢筋混凝土墙、活动铺板、顶横梁加两道中横梁及牛腿。上游立面虚线示设备，八个螺栓均在纵梁，Q 含机重和启门力。免算吊装、装修和屋顶。样例截面、配筋、局部 C40 和风荷载等为教学假设。结果是课程初算稿，不能代替结构审查或直接施工。
