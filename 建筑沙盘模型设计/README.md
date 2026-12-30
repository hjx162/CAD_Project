# 苏州华易航园区 · 建筑沙盘模型设计

**G3.7 外观复核待审**　[彩色 FreeCAD 模型](model_v1/03_build/site_exterior_g37.FCStd) · [原图与模型对照页](model_v1/04_review/G3_7/index.html) · [核图记录](doc/03_项目进度与核图记录.md)

本项目依据苏州华易航动力科技有限公司的 49 页规划设计方案，重建厂房、办公楼、开敞连廊、两座门卫和园区场地。模型按真实毫米 1:1 建立，支持逐层查看。1:200 是沙盘展示比例。

![从发达路一侧俯瞰园区，左侧为办公楼，中间为连廊，右侧为厂房](model_v1/04_review/G3_7/overview.png)

## 查看模型

**在 GitHub 上看图**　点击下方图片放大，或查看[场地总览](model_v1/04_review/G3_7/plan.png)、[开敞连廊](model_v1/04_review/G3_7/bridge.png)和[楼层显隐对比](model_v1/04_review/G3_7/layers.png)。

| 发达路 · 办公楼 | 兴旺路 · 厂房 |
| --- | --- |
| ![办公楼幕墙、四层退台和入口挑檐](model_v1/04_review/G3_7/office.png) | ![厂房横向条窗、端部竖窗和装卸门](model_v1/04_review/G3_7/factory.png) |
| 对照[原方案第 9 页](model_v1/04_review/G3_7/p9.jpg) | 对照[原方案第 11 页](model_v1/04_review/G3_7/p11.jpg) |

**用浏览器对照原图**　下载并解压仓库，保留目录结构，双击 `model_v1/04_review/G3_7/index.html`。页面提供32 项场景对照和示意图，其中鸟瞰、办公楼、厂房和场地可与原方案并排查看。

**在 FreeCAD 中逐层查看**　下载并打开 `model_v1/03_build/site_exterior_g37.FCStd`。展开模型树里的 `F01`（厂房）或 `O02`（办公楼），选中楼层组后按空格隐藏，再按一次恢复。例如选择 `O02_L04` 可隐藏办公楼四层。`LINK` 是独立的连廊组。

## 连廊两端的门

[十处出入口对照](model_v1/04_review/G3_7/bridge_doors.png) · [门表](model_v1/01_evidence/G3_7/doors.csv) · [复开检查](model_v1/01_evidence/G3_7/checked.json)

四道架空连廊共 8 处双扇门，另有连廊下方地面 2 处。展开楼层组查看 O02_Door0 至 O02_Door4 和 F01_Door0 至 F01_Door4。编号 0 为地面，其余编号对应通行板。关闭状态下显示门框、双扇门、拉手及图示上亮。门后采用局部进深，内部房间和开门动画不在本版范围内。

## 楼顶标识和入口厂牌

[49 页核对记录](model_v1/04_review/G3_7/audit.html) · [核对表](model_v1/01_evidence/G3_6/pages.csv) · [标识放样 SVG](model_v1/01_evidence/G3_6/huayihang.svg)

| 发达路 | 兴旺路 |
|---|---|
| ![塔楼标识](model_v1/04_review/G3_7/office_logo.png) | ![厂房标识](model_v1/04_review/G3_7/factory_logo.png) |
| ![主入口](model_v1/04_review/G3_7/gate3_name.png) | ![次入口](model_v1/04_review/G3_7/gate4_name.png) |

楼顶标识按原场景图描线，大小与厚度为建模估值。入口中英文小字采用近似字体。夜景灯光与渐变只在 PNG 中表达。

## 这一版需要核对什么

G3.7 已在 FreeCAD 26.3 中复开，检查了 149 个材质对象、4,622 个实体及保存后的颜色。当前重点是建筑外观和楼栋关系，内部采用简化体块，玻璃以不透明色面表达。

- **厂房与办公楼**　兴旺路侧首层退进 3 m，上三层窗下分缝折回后墙。见[无遮挡局部](model_v1/04_review/G3_7/factory_detail.png)和[正立面](model_v1/04_review/G3_7/factory_front.png)。办公楼左端塔楼相对中间玻璃面后退约 1.3 m。查看[斜视图](model_v1/04_review/G3_7/office_step.png)和[进深尺寸](model_v1/04_review/G3_7/office_plan.png)。屋面交线及其他朝向分格待核。
- **连廊**　两道通行板的两端高差均为 350 mm，坡向相反。顶板按水平表达，仍需核对办公楼端的交接构造。参见[剖面与标高对照](model_v1/04_review/G2/link.png)。
- **场地**　95 个机动车位和 40 个非机动车位按分区示意。P17 绿地与 P20 入口已对位，转角和门卫退距仍有量图误差。参见[总图轮廓叠合](model_v1/04_review/G3_7/overlay.png)。

反馈时请注明视角、位置和希望调整的内容。例如“发达路视角，办公楼主入口上方的挑檐需要再向外延伸”。外观确认后进入 G4，复核接缝、尺寸与交付文件。

## 目录与资料

| 目录 | 内容 |
| --- | --- |
| [material/](material/) | [原始规划设计方案 PDF](material/20250618苏州华易航动力科技有限公司规划设计方案.pdf) 和两份早期方案 |
| [doc/](doc/) | [数据流图](doc/01_图纸到外观模型_数据流图.html)、[执行手册](doc/02_外观模型执行手册.md)及阶段记录 |
| [skills/](skills/) | 四份项目自建 Skill 和第三方 architectural-concept-design，后者用于整理需求与待确认事项 |
| [code/](code/) | 图纸索引、白模生成、外观细化、FreeCAD 保存和预览脚本 |
| [env/](env/) | [Python 依赖版本](env/requirements.txt)，虚拟环境在本机创建 |
| [model_v1/](model_v1/) | [视图索引](model_v1/00_input/views.csv)、[尺寸复核表](model_v1/01_evidence/controls.csv)、[建模参数](model_v1/02_data/model.json)、[白模与外观版](model_v1/03_build/)及[审阅图](model_v1/04_review/) |

## 在 Windows 上重建

只查看现有成果可跳过本节。已验证环境为 Python 3.14.2、FreeCAD 26.3.0 和支持 OpenGL 3.3 的图形环境。以下命令在 PowerShell 中运行，工作目录为包含本文件的 `建筑沙盘模型设计`。重建会覆盖同名成果，请先另存手工修改的模型。

### 1. 准备环境

首次从仓库下载后运行以下命令。按实际安装位置修改 FreeCAD 自带的 Python 路径。

```powershell
py -3.14 -m venv env
$projectPython = '.\env\Scripts\python.exe'
$freecadPython = 'D:\FreeCAD\FreeCAD 26.3\bin\python.exe'
& $projectPython -m pip install -r .\env\requirements.txt
& $projectPython -m pip check
```

### 2. 生成图纸索引和白模

```powershell
& $projectPython code/survey.py
& $freecadPython code/build.py
& $projectPython code/review.py
```

`survey.py` 校验原 PDF 指纹并生成索引、裁图和控制尺寸表。`build.py` 读取已经核图整理的 `model_v1/02_data/model.json`，输出 [G2 白模](model_v1/03_build/site_white.FCStd)。更换图纸后需重新校准视图、复核尺寸并更新参数。

### 3. 生成彩色外观模型和审阅图

```powershell
& $projectPython code/verify_pdf.py
& $projectPython code/survey_g33.py
& $projectPython code/audit_g36.py
& $projectPython code/signage.py
& $projectPython code/bridge_doors.py
& $projectPython code/exterior.py
& $freecadPython code/save_exterior.py
& $projectPython code/render.py
& $projectPython code/check_g33.py --g37
& $projectPython code/review_g37.py
```

外观脚本将白模参数和立面规则写入 `exterior_g37.json`。FreeCAD 保存并复开彩色模型，渲染脚本再用复开后的网格生成审阅图。运行完成后，从本页顶部进入模型和对照页。
