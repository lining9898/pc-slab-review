# 叠合板专项校审 · v2.2

适用于能读取本地文件、执行 Python 的 Agent，也可独立使用命令行。无需其他 Skill 或 AutoCAD。需要 Python 3.10+、venv 和 pip。DWG 通过 GNU LibreDWG 转换，DXF 可直接读取。分析和报告在本地完成。

## 安装

克隆本仓库，或把整个文件夹复制到 Agent 的技能目录，保留根目录 SKILL.md。以下命令均在仓库根目录运行。Windows x64 PowerShell：

~~~powershell
git clone https://github.com/lining9898/pc-slab-review.git
cd pc-slab-review
.\install.ps1
~~~

可传 -Python 指定解释器路径，或 -DxfOnly 跳过 DWG。Windows 找不到转换器时自动下载 [LibreDWG 0.15](https://github.com/LibreDWG/libredwg/releases/tag/0.15) 官方 win64 包，核对 SHA-256 后解压到 .tools。

macOS / Linux 使用 sh install.sh。有 Homebrew 时会尝试安装 libredwg；其他环境请先安装 [GNU LibreDWG](https://www.gnu.org/software/libredwg/) 并将 dwg2dxf 加入 PATH，或设置 DWG2DXF 为可执行文件绝对路径。仅 DXF 可运行 sh install.sh --dxf-only。以下示例在 Unix 将 .venv/Scripts/python.exe 替换为 .venv/bin/python。

## 两步核对

~~~powershell
.venv/Scripts/python.exe scripts/review.py "结构.dwg" "装配式.dwg" --out out1
~~~

1. 输出目录必须是新目录。检查转换日志、结构标注 notes.json、构件表和桁架轨迹 details.json、各板位 positions.json、结果 results.json 及 report.html。首次运行先核对几何和型号。图面有拆分图和装配图副本时，在 positions.json 的 windows 填入拆分图范围列表，例如 [[0,0,60000,40000]]，留空表示全部。报告统计图面位置，不乘楼层重复次数。
2. 由 Agent 结合结构图及梁墙边界核实各安装位置。保留 positions.json 生成的实际键名，按下例填写一个板位。每个位置独立填写，包括 F 镜像。示例为虚构数据。

~~~json
{
  "windows": null,
  "positions": {
    "DB-1@10100,100": {
      "source": "结构图号、轴线、标注原文及方向",
      "h": 130,
      "span": [-6000,-2480],
      "cross": {"diameter": 8, "effective": 7, "distance": 1050, "spacing": 150},
      "width": {"diameter": 8, "effective": 25, "count": 25}
    }
  }
}
~~~

h 为楼板总厚。span 为配筋详图坐标中的有效起止 X，按 details.json 的 tracks 核实。也可用 end_margin 指定已核实的对称端距，最左桁架起点需正好在该端距。未核实则留空。cross 沿桁架，width 垂直桁架。effective 是去重并核实贯通的普通底筋根数，不包含桁架。count 为结构明示根数，否则给出首末筋中心距 distance 和设计间距 spacing。所有长度为 mm。

~~~powershell
.venv/Scripts/python.exe scripts/review.py out1/structure.json out1/pc.json --config out1/positions.json --out out2
.venv/Scripts/python.exe scripts/preview.py "结构.dwg" out2/zone.png 0 0 60000 40000
~~~

第二步复用本次缓存。更换图纸后重新提取。预览按模型坐标 xmin ymin xmax ymax 生成，字体缺失时对照原图。安装时自动跑规则自测和合成 DXF 测试。

## 适用边界

- 当前识别模板面向毫米制、模型空间、PKPM 风格的 DB/WDB 料表。图层为 构件_图表文字、PC-编号-预制板、PC-板-预制叠合板-轮廓线、叠合板_桁架筋。料表需按 1 宽向、2 跨向、4 桁架编号，配筋详图桁架水平。表格邻域和剖面筛选见 scripts/slab_match.py 与 scripts/truss_check.py。其他模板需适配。
- 轮廓按外包框匹配，尺寸容差 2 mm 仅供筛查。图层变更、代理对象、外参、同名多表、切角、洞口及短筋须人工复核。对照图纸目录确认覆盖率。未识别的板号可能不进入统计。
- 本工具没有自动判定梁墙板跨、结构局部配筋覆盖范围和有效普通筋。不得把缺失数据当作通过。规则为用户经验，详见 references/rules.md，不构成结构安全结论。
- 图纸、坐标、日志和报告可能含项目资料，请勿提交。使用第三方软件时遵守其许可。

## DH-015 尺寸链复核

首轮输出 dimension_candidates.json，列出乘式文字候选。Agent 核实引线、连续范围和端距后，在对应板位的 width 或 cross 内增加 chain。示例为虚构的普通筋分布，起算边为零。centres 为实画钢筋中心距起算边的位置列表，双线仅计一个中心，不含桁架。gaps 中每个单值代表一个间隔，乘式按间距在前、间隔数在后填写。

~~~json
{"chain":{"length":650,"start":25,"gaps":["150x3",150],"end":25,"centres":[175,325,475,625]}}
~~~

此例应有 5 根，实画 4 根，首根疑缺。默认坐标容差 2 mm，可在 chain 内用 tolerance 修改。尺寸链与结构总根数分开检查。未输入 chain 时仅生成候选，不代表已复核。尺寸不闭合时回查图纸，不据此判定缺筋。

## v2.2 新增支持
支持 DB、WDB、DBS、楼层前缀和末尾 F。板位可位于 构件编号 或 PC-编号-预制板。DBS 表格向上搜索 10500 mm，按 构件_详图大标题 和 PKPM-主要轮廓线 选取唯一配筋平面，支持水平或竖向桁架。详图框距、图层和料表编号不同的项目需另行适配。轮廓比较允许直角旋转，F 回退原板时镜像；非正交或不唯一时须人工核查。模板图和内部洞口尚需另核。
位置配置可增填 floor、grid。DBS 的 span 为 details.json 中 axis 对应坐标范围。不要自动套用端距。HTML 分列显示轮廓结论与两向计数，普通筋加有效桁架达到要求即数量满足。结构分区、分段有效根数与折算资格仍由校审人核实。无 CAD 依赖时可运行缓存模式与 python -m unittest discover -s tests -p test_dbs.py。
