# 水闸工作桥课设生成器

输入班级与序号，生成水工钢筋混凝土结构课程设计初稿。项目提供 Python 命令行、Windows 启动脚本，以及供具备本地执行能力的 AI Agent 使用的项目说明。计算与绘图无需调用大模型。

## 快速开始

完整下载仓库并解压，在项目根目录运行。建议 Python 3.12，最低版本 3.10。

```sh
python bridge.py --setup
python bridge.py 3 04 --out results --no-dwg
```

Windows 也可双击 `start.cmd` 输入 `3 04`。首次缺少依赖时会通过 pip 在项目的 `.bridge-venv` 内安装。macOS 和 Linux 可使用 `python3`。默认输出目录为当前工作目录，交互启动时写入“课设成果”。同名结果自动编号。

| 班级 | 跨数 | 排架榀数 |
| --- | --- | --- |
| 1 | 3 | 4 |
| 2 | 4 | 5 |
| 3 | 5 | 6 |
| 4 | 6 | 7 |

班内序号范围为 01 至 70。按 [任务参数](references/tasks.csv) 查排架高度、闸孔净宽、风压、吊点距和型号，按 [设备参数](references/hoists.csv) 查螺栓位置和反力。课程原件请自行保管，本仓库不含任务书扫描件。

## 生成结果

- 工作桥设计计算书、十个工作日的工作计划书，各含 DOCX 与 PDF。
- 三张 DXF 和一份三页黑线 A3 PDF。Windows 已安装 AutoCAD Core Console 时，去掉 `--no-dwg` 可自动尝试转换为 DWG。
- 参数与验算 JSON、复核清单及整套成果 ZIP。

姓名、学号和教师默认留空。可用 `--name`、`--student-id`、`--teacher`、`--date` 填写。图签日期默认 2027.1.3，工作计划沿用 2026 年 12 月 21 日至 2027 年 1 月 3 日。可用环境变量 `BRIDGE_FONT` 指定支持中文的 TrueType 字体。

## Agent 调用

让 Agent 先读 [SKILL.md](SKILL.md)，再按下例运行。仓库附带 AGENTS.md、CLAUDE.md、GEMINI.md 和 Cursor 规则。具体工具需能执行本地命令，未逐一验证所有客户端。

```sh
python bridge.py 4 49 --out results --no-dwg --json
```

退出码为零表示生成流程完成。读取 `archive` 获取结果包，检查 `review` 中的待复核项和 `warnings` 中的格式提示。运行 `python test_model.py` （使用已安装依赖的 Python 解释器）可检查四个班级共 280 种参数组合。

## 使用边界

这是独立的教学项目。样例截面和配筋没有按每组参数自动优化，风荷载、材料分区和门叶净距等需根据实际任务复核。不能直接用于工程施工。请勿提交学生信息、个人成果或未获授权的课程原件。

## 许可

项目源码采用 [GNU AGPL v3.0](LICENSE)（AGPL-3.0-only）。第三方依赖按各自许可证提供。
