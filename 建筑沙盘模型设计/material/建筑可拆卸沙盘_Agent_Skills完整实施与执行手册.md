# 建筑可拆卸沙盘 Agent Skills 完整实施与执行手册（PDF-only 修订版）

> 项目：苏州华易航动力科技有限公司规划设计方案建筑沙盘
>
> 输入：**矢量 PDF 建筑设计图纸 + 设计规范/建模要求 Markdown 文件**。当前流程不接收 DXF 作为输入，不依赖独立 PNG 作为必需输入。
>
> 最终目标：依据 PDF 图纸重建完整场地与建筑外观，输出 1:200、楼层可独立拆卸、适合 FDM 3D 打印的建筑沙盘模型。
>
> 核心原则：**图纸证据优先、矢量数据可追溯、尺寸不臆造、数据单一可信源、楼层可拆装、打印前验证、阶段人工验收。**

---

# 目录

## 快速导航

- [0. 项目范围、输入与已确认条件](#0-项目范围输入与已确认条件)
- [1. 总体技术架构与职责分工](#1-总体技术架构与职责分工)
- [2. Skills 选型及 Architectural Concept Design 集成](#2-skills-选型及-architectural-concept-design-集成)
- [3. Windows 环境与安装](#3-windows-环境与安装)
- [4. 项目目录结构](#4-项目目录结构)
- [5. 自建主 Skill](#5-自建主-skill)
- [6. 子 Skills 设计](#6-子-skills-设计)
- [7. 项目配置文件](#7-项目配置文件)
- [8. 数据模型与单一可信源](#8-数据模型与单一可信源)
- [9. PDF 矢量解析与几何校验](#9-pdf-矢量解析与几何校验)
- [10. Architectural Concept Design Skill 的使用边界](#10-architectural-concept-design-skill-的使用边界)
- [11. 建筑外观与场地建模规则](#11-建筑外观与场地建模规则)
- [12. 楼层拆卸、装配与打印工程化](#12-楼层拆卸装配与打印工程化)
- [13. 交付文件与颜色策略](#13-交付文件与颜色策略)
- [14. 完整 Mermaid 泳道数据流图](#14-完整-mermaid-泳道数据流图)
- [15. G0～G4 阶段执行与验收](#15-g0g4-阶段执行与验收)
- [16. 冲突管理、自动测试与回归](#16-冲突管理自动测试与回归)
- [17. Agent 执行规范与分阶段启动指令](#17-agent-执行规范与分阶段启动指令)
- [18. 项目首次启动检查表](#18-项目首次启动检查表)
- [19. 官方仓库与软件文档](#19-官方仓库与软件文档)
- [20. 最终实施建议](#20-最终实施建议)

## 完整目录

### 项目范围
- [0.1 唯一输入范围](#01-唯一输入范围)
- [0.2 项目已确认参数](#02-项目已确认参数)
- [0.3 图纸判读优先级](#03-图纸判读优先级)
- [0.4 比例与单位](#04-比例与单位)

### 架构与 Skills
- [1.1 四层技术架构](#11-四层技术架构)
- [1.2 工具职责边界](#12-工具职责边界)
- [2.1 推荐 Skill 组合](#21-推荐-skill-组合)
- [2.2 Architectural Concept Design 的能力](#22-architectural-concept-design-的能力)
- [2.3 适用边界与适配策略](#23-适用边界与适配策略)
- [2.4 其他 Skills 的角色](#24-其他-skills-的角色)

### 工程实施
- [3.1 Python 环境](#31-python-环境)
- [3.2 安装 Architectural Concept Design](#32-安装-architectural-concept-design)
- [3.3 安装 FreeCAD / Blender 相关 Skills](#33-安装-freecad--blender-相关-skills)
- [4.1 工作区结构](#41-工作区结构)
- [5.1 主 Skill 规则](#51-主-skill-规则)
- [6.1 PDF 解析 Skill](#61-pdf-解析-skill)
- [6.2 建筑语义重建 Skill](#62-建筑语义重建-skill)
- [6.3 参数化建模 Skill](#63-参数化建模-skill)
- [6.4 FDM 验证 Skill](#64-fdm-验证-skill)
- [7.1 project_config.yaml](#71-project_configyaml)
- [8.1 数据文件定义](#81-数据文件定义)
- [8.2 构件数据结构](#82-构件数据结构)

### 数据处理与建模
- [9.1 PDF 页面盘点](#91-pdf-页面盘点)
- [9.2 矢量与文字提取](#92-矢量与文字提取)
- [9.3 坐标标定](#93-坐标标定)
- [9.4 二维校验](#94-二维校验)
- [10.1 ACD 工作流映射](#101-acd-工作流映射)
- [10.2 design.json 适配规则](#102-designjson-适配规则)
- [11.1 建筑范围](#111-建筑范围)
- [11.2 楼层模块表达](#112-楼层模块表达)
- [11.3 场地与颜色](#113-场地与颜色)
- [12.1 模块连接](#121-模块连接)
- [12.2 FDM 初始参数](#122-fdm-初始参数)

### 验收与交付
- [13.1 目录结构](#131-目录结构)
- [14.1 Mermaid 完整源码](#141-mermaid-完整源码)
- [15.1 G0 输入检查](#151-g0-输入检查)
- [15.2 G1 几何提取](#152-g1-几何提取)
- [15.3 G2 语义数据与白模](#153-g2-语义数据与白模)
- [15.4 G3 模块化与打印适配](#154-g3-模块化与打印适配)
- [15.5 G4 切片验证与交付](#155-g4-切片验证与交付)

---

## 推荐阅读顺序

1. 阅读第 0 章，确认输入类型、建模范围和最终比例。
2. 阅读第 1～3 章，明确各工具分工并安装 Skills 与软件。
3. 阅读第 4～8 章，建立项目目录、主 Skill、配置文件和数据契约。
4. 阅读第 9～10 章，理解 PDF-only 解析和 Architectural Concept Design 的适配边界。
5. 阅读第 11～12 章，确定建筑简化、楼层拆卸和打印工程规则。
6. 按第 14～17 章的 Mermaid 与 G0～G4 闸门执行。

## 本手册中特别重要的约束

- 当前**唯一建筑图纸输入是矢量 PDF**；不要求 DXF，不设置 DXF 输入解析流程。
- `ezdxf` 仅可能作为 Architectural Concept Design 引擎生成 DXF 输出时的内部依赖，不代表项目需要 DXF 输入。
- `architectural-concept-design` 负责需求矩阵、设计决策、概念设计数据、规则校验和概念预览；不能直接替代 PDF 几何提取，也不能保证复杂建筑图纸的精确还原。
- 项目主数据是 `building_model.json`；Skill 自带的 `design.json` 只能作为兼容适配数据，不得覆盖主数据。
- 所有几何中间数据统一使用真实尺寸 mm；只在最终输出打印模型时做一次 1:200 缩放。
- 不还原室内房间、家具和机电细节；保留建筑外观、楼层拆卸结构、场地道路与绿化。
- 未解决的图纸冲突必须显式列出，不能由 AI 静默猜测。
- 未实际运行检查和切片前，不得声称 STL 已可打印。

---

# 0. 项目范围、输入与已确认条件

## 0.1 唯一输入范围

### 必需输入

```text
inputs/
├─ pdf/
│  └─ 20250618苏州华易航动力科技有限公司规划设计方案(3).pdf
└─ specification/
   └─ 建筑沙盘设计规范.md
```

- 建筑图纸：一份矢量 PDF，约 30 页，页面中可能包含平面、立面、剖面、总平面、节点和效果图。
- 设计规范：Markdown 文件，记录比例、打印平台、建模取舍、颜色、交付要求及用户确认事项。

### 当前不作为输入的文件

- 不要求 `.dxf` 文件，不运行 `ezdxf` 做输入图纸解析。
- 不要求独立 PNG；如 PDF 内含嵌入图片或效果图，可从 PDF 页面提取作为参考素材，但不能作为几何尺寸依据。
- 若后续用户补充图片或其他格式，必须在文件清单中登记为新增参考资料，并说明它是否能作为几何证据。

## 0.2 项目已确认参数

| 项目 | 当前设定 | 说明 |
|---|---|---|
| 项目名称 | 苏州华易航动力科技有限公司建筑沙盘 | 依据提供的规划设计方案 |
| 输入类型 | 矢量 PDF + 设计规范 MD | PDF-only 图纸输入 |
| 最终比例 | **1:200** | 已由用户确认，不再自动切换 |
| 场地范围 | 完整场地 | 含道路、消防车道、停车位、绿化与建筑定位 |
| 打印方式 | FDM | 初始按 0.4 mm 喷嘴、PLA 设计 |
| 打印平台 | 220 × 220 × 250 mm | 单件超出时分件，不改变比例 |
| 建筑颜色 | 白色 | 建筑各楼层分件 |
| 道路颜色 | 与建筑区分 | 建议灰色系独立对象/分件 |
| 绿化颜色 | 与建筑、道路区分 | 建议绿色系独立对象/分件 |
| 楼层展示 | 每层可独立拆卸观察 | 不要求还原完整室内房间细节 |
| 内部细节 | 简化 | 不制作家具、机电管线、完整房间装饰 |

项目已知数据（只作交叉校验，不能覆盖图纸标注）：

- 用地面积：13,327.20 ㎡；
- 总建筑面积：31,445.23 ㎡；
- 占地面积：6,853.10 ㎡；
- 1#厂房及连廊：4F，占地 5,904.99 ㎡；
- 2#办公楼：5F / -1F，占地 861.33 ㎡；
- 3#、4#门卫：各 1F；
- 1#厂房与 2#办公楼由连廊连接；
- 办公楼外立面：玻璃幕墙 + 浅灰铝板；
- 厂房外立面：浅灰涂料 + 横向条窗。

地下室是否制作成可拆卸实体模块，仍需在 G0 阶段单独确认；在确认前默认只保留图纸数据，不自动加入实体沙盘。

关键页（仅作为重点检查入口，必须检查 PDF 全部页面）：

- p20：总平面连接节点；
- p21：1#厂房及连廊首层平面，图纸标注 1:200；
- p27：连廊及 1-1 剖面；
- p28：厂房立面；
- p30：2#办公楼地下一层及首层平面，图纸标注 1:200。

## 0.3 图纸判读优先级

1. 平面轮廓、轴网、柱网、墙厚、门窗定位：优先依据平面图和明确尺寸标注。
2. 层高、檐口标高、女儿墙高度、台阶和屋顶高度：优先依据立面图、剖面图及标高标注。
3. 总平面：确定建筑定位、道路、消防车道、停车位、绿地和场地边界。
4. 设计规范 MD：约束展示形式、简化规则、比例及打印适配，不得覆盖图纸中的真实建筑尺寸。
5. 效果图：只用于外观材质、颜色分区和体量辅助核对，严禁单独作为几何依据。
6. 项目已知面积和层数：用于宏观交叉校验，不允许据此反推无证据的局部几何。
7. 图纸冲突时按“明确标注尺寸 > 轴网/定位关系 > 同套图纸交叉印证 > 图形比例估算”处理，并形成冲突记录。不同类型的证据应按各自职责使用，例如立面标高不替代平面位置。

## 0.4 比例与单位

最终比例固定为 1:200：实际 1 m 对应模型 5 mm。

- 所有中间数据：真实建筑尺寸，单位 mm。
- 坐标：统一项目 XYZ，Z 轴向上。
- 原始 PDF 页面坐标通常是 PDF point 坐标，不是建筑 mm；必须通过标注尺寸或可靠控制点进行标定。
- 不得因为模型超出 220 × 220 × 250 mm 打印平台而擅自缩小比例；应先拆分场地底板与建筑模块。
- 只允许在最终打印几何导出时将真实尺寸统一乘以 `1/200`。不得在 PDF 提取、语义数据、FreeCAD 建模多个阶段重复缩放。

---

# 1. 总体技术架构与职责分工

## 1.1 四层技术架构

| 层级      | 核心组件                                                       | 主要职责                           | 不负责的事情               |
| ------- | ---------------------------------------------------------- | ------------------------------ | -------------------- |
| AI 决策层  | GPT-Astra + Architectural Concept Design Skill + 自建主 Skill | 图纸语义理解、需求结构化、异常提问、跨图纸校核、生成建模约束 | 不直接凭视觉猜尺寸，不单独保证几何可打印 |
| PDF 几何层 | PyMuPDF + Python + Shapely + NumPy                         | 页面盘点、矢量路径、文字提取、坐标标定、轮廓计算、几何校验  | 不独立决定某条线的建筑语义        |
| 三维建模层   | FreeCAD Python + Blender                                   | 参数化实体、楼层模块、装配、可视化、导出           | 不重新解释原始 PDF 作为尺寸来源   |
| 打印验证层   | freecad-3dprint Skill + Trimesh/几何检查 + PrusaSlicer         | 壁厚、网格、拆分、切片、耗材和打印时间估计          | 不自动启动实体打印，除非用户另行授权   |

## 1.2 工具职责边界

### GPT-Astra

负责：

- 结合页面预览与结构化矢量数据理解建筑图纸；
- 把图元分类为外墙、门窗、屋顶、柱网、道路、绿地等候选构件；
- 对平面、立面、剖面和总平面进行跨图纸关系分析；
- 识别缺失数据和冲突，生成只包含必要问题的用户确认清单；
- 输出符合 schema 的结构化数据或修订建议。

不允许：

- 仅凭视觉判断代替尺寸标注；
- 无证据补造层高、窗洞、屋顶或建筑定位；
- 直接声称完成 STL 检查、切片或实体打印。

### PyMuPDF

负责：

- `page.get_drawings()` 提取 PDF 矢量绘图对象；
- `page.get_text("dict")` / `page.get_text("words")` 提取 PDF 文本与坐标；
- 检查页面尺寸、旋转、MediaBox/CropBox 和嵌入图像；
- 将页面渲染成 PNG 以便标注叠加和人工对照。

### Architectural Concept Design Skill

 负责：

- 从现有图纸解析结果和用户规范中整理 requirement matrix；
- 生成 decision questions、specification 与概念设计数据；
- 在其支持的几何子集内运行确定性规则检查；
- 生成概念级 CAD/PDF/PNG、HTML 三维预览和面积清单；
- 为 Agent 提供结构化设计流程、检查结果和修正循环。

它不是 PDF 矢量提取器，也不是工程级 BIM 建模器。具体边界见第 10 章。

### FreeCAD

负责：

- 用真实 mm 的参数化数据生成实体；
- 创建外墙、必要楼板、窗洞/门洞、屋顶和场地模块；
- 创建楼层定位销、插槽、拼接接口；
- 输出 FCStd、STEP（如需 CAD 交换）以及 STL 等几何文件。

### Blender

负责：

- 导入 FreeCAD 导出的网格/中间几何文件；
- 场景装配、楼层爆炸图、视角预览、材质/颜色分区；
- 输出 PNG 评审图、BLEND 工程和可选 GLB/HTML 交互预览。

不得把 Blender 渲染结果当作尺寸准确性的证据。几何尺寸应回查 `building_model.json` 与 FreeCAD 主模型。

### PrusaSlicer

负责使用目标机器配置进行切片，提供切片是否成功、材料量、时间、支撑与警告。没有真实打印机 profile 时，只能输出“临时配置估算”。

---

# 2. Skills 选型及 Architectural Concept Design 集成

## 2.1 推荐 Skill 组合

| 优先级 | Skill / 工具 | 在本项目中的定位 | 是否使用 |
|---|---|---|---|
| P0 | `architectural-concept-design` | 建筑需求矩阵、决策问题、概念设计数据、规则检查和 HTML 预览 | 纳入工作流，但按限制使用 |
| P0 | `architectural-sandtable-workflow`（自建主 Skill） | 总调度、PDF-only 规则、数据版本、G0～G4 阶段闸门 | 必须 |
| P0 | 自建 `architectural-pdf-vector-analysis` | PDF 矢量路径和文字提取、页面坐标与几何标定 | 必须 |
| P0 | 自建 `architectural-semantic-reconstruction` | 将 PDF 图元解释为建筑外观构件，追溯图纸来源 | 必须 |
| P1 | `freecad-3dprint` 或自建 FreeCAD 建模规则 | 参数化实体、打印约束、网格和导出流程 | 强烈建议 |
| P1 | `blender-modeler` | Blender 组件装配、视图、爆炸图和模型迭代 | 建议 |
| P2 | DCC Buddy for Blender MCP | 让 Agent 交互式查看/操作运行中的 Blender 场景 | 可选 |

**当前不纳入主流程：** `cadcraft`、DXF 输入解析 Skill、独立 PDF 通用 Skill。原因是当前用户输入只有矢量 PDF 和规范 MD，不提供 DXF；PyMuPDF 是核心解析器。若未来收到 DXF，再单独增加 `ezdxf` 输入管线，不应现在保留无用分支。

## 2.2 Architectural Concept Design 的能力

指定仓库：

- GitHub：<https://github.com/Mhrnqaruni/ai-agent-skill-architectural-concept-design>
- Skill 目录：`skills/architectural-concept-design`

根据仓库 README，其工作流是：

`brief → requirement matrix → decision questions → specification → design.json → design rules → drawings / HTML 3D model / area schedule`。

README 描述的能力包括：

- 一份 `design.json` 作为其概念设计引擎的输入；
- 需求矩阵和决策问题；
- 设计规则检查，检查结果可机器读取；
- 生成 DXF、PDF、PNG 图纸；
- 生成基于 Three.js 的 HTML 三维模型；
- 输出面积清单与 JSON 检查报告；
- 提供 `concept.py init`、`check`、`build`、`schedule` 等命令。

项目要复用它的**结构化需求、决策问题、schema、规则检查和概念预览**，而不是把它当成现有建筑 PDF 的自动逆向工程器。

## 2.3 适用边界与适配策略

README 明确说明该 Skill 定位于 concept stage，并存在以下几何限制：

- 平面主要基于轴对齐矩形；
- 不支持曲线墙和斜墙；
- 楼梯支持直跑或 U 型；
- 屋顶主要支持平屋顶和人字坡屋顶；
- 场地按平地处理；
- 内置校验属于概念阶段规则，不等于建筑规范审查。

因此必须执行以下适配规则：

1. `building_model.json` 是项目唯一可信主模型，单位 mm，保存所有可追溯几何。
2. `design.json` 是给 Architectural Concept Design 引擎使用的兼容层/派生视图，不是主模型。
3. 只有能映射到它的轴对齐矩形和受支持字段，才写入 `design.json`；复杂边界、斜墙、圆弧、特殊屋面等留在 `building_model.json`，不得为了适配 Skill 而简化真实几何。
4. 数据适配时按明确规则将 mm 转换为该 Skill 示例/设计模型使用的 m；转换必须可逆并记录，不允许混用单位。
5. 当前项目不还原室内家具和完整房间，不应生成或保留无实际需求的家具、房间布置。若引擎默认生成 furnished model，应只把它作为概念预览，或调整输出配置/模板以隐藏室内装饰。
6. 内置规则中不适用于本项目的项目（如家具冲突、房间可达性）应标记 `not_applicable`，不能为了让检查全绿而伪造房间数据。
7. 它生成的 DXF 是输出能力，不意味着本项目有 DXF 输入，也不需要 CADCraft。
8. 它的概念级规则通过，不等于实体模型几何精度或 FDM 可打印性通过；后者仍需 FreeCAD/网格检查/PrusaSlicer。

## 2.4 其他 Skills 的角色

### freecad-3dprint

仓库：<https://github.com/nicholaslimck/freecad-3dprint>

用作 FreeCAD 可打印零件建模与验证流程参考。重点复用其参数化建模、打印约束检查、导出和切片工作模式。它不能识别建筑图纸语义，也不能替代本项目的楼层/场地数据结构。

安装前先核对仓库 README、依赖、FreeCAD 版本和实际目录结构；不能假定仓库内部路径永远不变。

### blender-modeler

仓库：<https://github.com/calebrisc/blender-modeler>

用于 Blender 建模脚本组织、场景检查、多角度渲染与模型迭代。它不负责生成精确建筑几何，不替代 FreeCAD。

### DCC Buddy for Blender MCP

仓库：<https://github.com/dcc-mcp/dcc-mcp-blender>

可选。只有在需要 Agent 直接读取和修改运行中的 Blender 场景时安装。若后台 Blender Python 已可完成批处理建模与渲染，不必增加 MCP 复杂度。

---

# 3. Windows 环境与安装

## 3.1 Python 环境

推荐 Windows 本地工作站，Python 3.11 独立虚拟环境。Architectural Concept Design README 要求 Python 3.10 或更高版本，并列出 `ezdxf`、`PyMuPDF`、`Pillow` 等依赖；其中 `ezdxf` 是该引擎生成/审计 DXF 输出时的依赖，不是本项目输入解析依赖。

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install pymupdf pillow shapely numpy scipy trimesh matplotlib pydantic pyyaml jsonschema networkx ezdxf
pip freeze > requirements.txt
```

依赖用途：

| 库 | 用途 |
|---|---|
| PyMuPDF | PDF 页面、矢量路径、文字、页面渲染 |
| Pillow | 图片处理和叠加图 |
| Shapely | 二维多边形、线段和拓扑处理 |
| NumPy / SciPy | 坐标变换、距离和数值计算 |
| Trimesh | STL 网格基础检查 |
| Pydantic / jsonschema | JSON 数据校验 |
| NetworkX | 可选的构件/空间关系图 |
| ezdxf | 仅供 Architectural Concept Design 引擎生成/读取其输出 DXF 时使用；不是输入解析所需 |

FreeCAD 与 Blender 各自使用自己的 Python 环境。优先通过 JSON、STEP、OBJ、STL、GLB 等中间文件交换数据，不要直接混用不同 Python 运行时中的依赖。

## 3.2 安装 Architectural Concept Design

仓库：<https://github.com/Mhrnqaruni/ai-agent-skill-architectural-concept-design>

### Codex

按仓库 README 提供的 Skill Installer 命令执行：

```text
$skill-installer install https://github.com/Mhrnqaruni/ai-agent-skill-architectural-concept-design/tree/main/skills/architectural-concept-design
```

也可以将仓库中的 `skills/architectural-concept-design` 目录复制到：

```text
~/.agents/skills/architectural-concept-design/
```

项目级目录可使用：

```text
<project>/.agents/skills/architectural-concept-design/
```

### Claude Code

按仓库 README 提供的插件市场方式安装：

```text
/plugin marketplace add Mhrnqaruni/ai-agent-skill-architectural-concept-design
/plugin install architectural-concept-design@architectural-concept-design
```

也可复制到 `~/.claude/skills/` 或项目级 `.claude/skills/`。

### 通用安装方式

```bash
npx skills add Mhrnqaruni/ai-agent-skill-architectural-concept-design
```

### 引擎依赖与命令

在 Skill 目录中先阅读其最新 README 和 `SKILL.md`。README 描述的命令形式如下，实际路径以安装版本为准：

```bash
uv run scripts/concept.py init <project-folder>
uv run scripts/concept.py check <project-folder>/design.json
uv run scripts/concept.py build <project-folder>/design.json --renders
uv run scripts/concept.py schedule <project-folder>/design.json --format csv
```

若不使用 `uv`，根据仓库当前文件结构安装其 `scripts/requirements.txt`。三维渲染需要 Chrome、Edge 或 Chromium 等浏览器环境。

## 3.3 安装 FreeCAD / Blender 相关 Skills

建议采用“先读取仓库，再按 Agent 的目录规范安装”的方式，不把固定复制路径写死为永久规则。

Codex 常见目录：

```text
项目根目录/.agents/skills/<skill-name>/SKILL.md
用户目录/.agents/skills/<skill-name>/SKILL.md
```

Claude Code 常见目录：

```text
项目根目录/.claude/skills/<skill-name>/SKILL.md
用户目录/.claude/skills/<skill-name>/SKILL.md
```

安装顺序：

1. 安装并验证 `architectural-concept-design`；
2. 建立自建 PDF 解析和建筑语义 Skill；
3. 安装/验证 `freecad-3dprint`；
4. 安装/验证 `blender-modeler`；
5. 需要交互式 Blender 控制时再配置 DCC Buddy MCP。

**安全与兼容要求：** 外部 Skill 是可执行工作流说明或代码资产。安装前应检查 `SKILL.md`、脚本、依赖、许可证和网络行为；不要直接运行未知仓库的安装脚本。升级 Skill 时先备份自定义修改并运行本项目测试。

---

# 4. 项目目录结构

建议目录如下（没有 DXF 输入目录）：

```text
architectural-sandtable/
├─ inputs/
│  ├─ pdf/
│  │  └─ 20250618苏州华易航动力科技有限公司规划设计方案(3).pdf
│  └─ specification/
│     └─ 建筑沙盘设计规范.md
│
├─ .agents/skills/
│  ├─ architectural-sandtable-workflow/
│  │  ├─ SKILL.md
│  │  └─ references/
│  ├─ architectural-pdf-vector-analysis/SKILL.md
│  ├─ architectural-semantic-reconstruction/SKILL.md
│  ├─ modular-building-cad/SKILL.md
│  └─ fdm-print-validation/SKILL.md
│
├─ external-skills/
│  └─ architectural-concept-design/   # 如果采用源码方式安装/跟踪
│
├─ config/
│  ├─ project_config.yaml
│  ├─ printer_profile.json
│  └─ material_profile.json
│
├─ scripts/
│  ├─ 00_inventory_inputs.py
│  ├─ 01_catalog_pdf_pages.py
│  ├─ 02_extract_pdf_vectors.py
│  ├─ 03_extract_pdf_text.py
│  ├─ 04_classify_pages.py
│  ├─ 05_calibrate_page_coordinates.py
│  ├─ 06_normalize_geometry.py
│  ├─ 07_validate_dimensions.py
│  ├─ 08_export_review_overlays.py
│  ├─ 09_build_acd_adapter.py
│  ├─ 10_validate_building_model.py
│  ├─ 11_generate_freecad.py
│  ├─ 12_assemble_blender.py
│  ├─ 13_split_print_modules.py
│  ├─ 14_validate_meshes.py
│  ├─ 15_run_slicer.py
│  └─ 16_build_delivery_report.py
│
├─ data/
│  ├─ raw/pdf/                 # PDF 原始提取结果，只读保留
│  ├─ normalized/              # 已标定、统一坐标的二维几何
│  ├─ semantic/                # AI 初步语义分类结果
│  ├─ verified/                # 用户确认的建筑主数据
│  ├─ acd_adapter/             # 派生给 ACD Skill 的 design.json 等
│  └─ manifests/               # 文件哈希、来源、版本和构件映射
│
├─ cad/
│  ├─ freecad/
│  └─ blender/
├─ output/
│  ├─ previews/
│  ├─ stl/
│  ├─ 3mf/
│  ├─ html/
│  ├─ reports/
│  └─ slicer/
├─ logs/
├─ tests/
├─ requirements.txt
├─ AGENTS.md
└─ README.md
```

目录中 `external-skills/` 可选；若 Skill 已安装到 Agent 全局目录，则无需重复复制，但必须记录版本/commit，以便复现。

---

# 5. 自建主 Skill

## 5.1 主 Skill 规则

名称：`architectural-sandtable-workflow`

路径：`.agents/skills/architectural-sandtable-workflow/SKILL.md`

建议内容：

```markdown
---
name: architectural-sandtable-workflow
description: 基于矢量建筑 PDF 和设计规范，执行图纸盘点、PDF 几何提取、跨图纸校核、Architectural Concept Design 适配、建筑外观重建、楼层模块化、FDM 打印验证及 STL/3MF 交付。用于现有建筑图纸转可拆卸建筑沙盘，不用于凭概念图臆造几何。
---

# 总目标
将矢量 PDF 中有图纸证据的建筑几何，转换为 1:200、完整场地、楼层可拆卸的 FDM 沙盘模型。

# 输入边界
- 主输入：建筑矢量 PDF。
- 约束输入：用户提供的设计规范 Markdown。
- 不假定存在 DXF 或独立 PNG。
- PDF 页面内嵌图像仅作为辅助参考，不覆盖尺寸标注。

# 硬性规则
1. 中间几何全部使用真实 mm，Z 轴向上；最终比例固定为 1:200。
2. PDF 页面坐标必须逐页标定，不能将 PDF point 直接当作建筑 mm。
3. 标注尺寸、轴网、平立剖交叉关系的证据必须分别记录。
4. 所有主要构件必须记录 PDF 文件、页码、页面区域、文字/标注引用和几何来源。
5. 未确认信息标记 unknown 或 needs_review，不得静默填数。
6. building_model.json 是项目唯一可信主模型。
7. Architectural Concept Design 的 design.json 只是派生适配数据，不得反向覆盖主模型。
8. ACD 不支持的斜墙、曲线、非矩形边界等必须保留在主模型并由 FreeCAD 处理。
9. 不制作无需求的室内房间、家具和机电细节。
10. 建筑楼层必须独立拆卸；道路、绿化与建筑通过独立对象/材料分区实现。
11. 只在最终打印几何输出时缩放 1:200。
12. 独立打印件分别检查水密、manifold、壁厚、尺寸和切片结果。
13. 未执行真实工具检查，不得报告通过或可打印。
14. 未经用户授权，不得启动实体打印机。

# 阶段闸门
G0：输入盘点、PDF 页面类型、文件哈希、图纸完整性和比例参数确认。
G1：PDF 矢量/文字提取、坐标标定、几何清洗、尺寸核对与二维叠加；等待确认。
G2：建筑语义理解、ACD 适配/规则检查、building_model.json 生成、白模逐栋确认。
G3：楼层拆卸、底座分块、颜色分区、公差和 FDM 打印适配；等待确认。
G4：STL/3MF 导出、网格验证、PrusaSlicer 切片和最终报告。

# 失败处理
保留失败对象、日志和原始来源；输出具体错误与影响；不得静默删构件、改变尺寸或跳过检查。
```

---

# 6. 子 Skills 设计

## 6.1 PDF 解析 Skill

名称：`architectural-pdf-vector-analysis`

核心任务：

- 逐页检查 PDF 的页面尺寸、旋转、MediaBox、CropBox、UserUnit；
- 提取 `get_drawings()` 返回的路径、曲线、矩形、填充、线宽、颜色和剪裁信息；
- 提取 `get_text("dict")` / `get_text("words")` 的文本、位置、方向和字体；
- 识别文本是否转曲线或无法提取；
- 检查嵌入图片，不把图片误判为矢量路径；
- 渲染页面生成校验底图；
- 保留每个几何对象的原始 page index、坐标和提取来源。

禁止：

- 将页面的 point 坐标直接解释成 mm；
- 将描边宽度直接认定为墙体厚度；
- 将 PDF 内所有路径自动认定为建筑墙体；
- 未经校验删除重叠线、短线或碎线。

输出：`pdf_geometry.json`、`pdf_text.json`、`page_inventory.csv`、页面预览和提取报告。

## 6.2 建筑语义重建 Skill

名称：`architectural-semantic-reconstruction`

负责：

- 将原始几何候选分类为建筑外轮廓、外墙、幕墙、门窗、屋顶、连廊、场地边界、道路、停车位、绿地等；
- 建立平面、立面、剖面、总平面间的对应关系；
- 记录构件来源和置信状态；
- 发现尺寸、标高、位置或图纸完整性冲突；
- 按用户要求屏蔽室内房间、家具、机电细节，不向模型范围外扩张。

每个构件必须有：`component_id`、`category`、`geometry`、`source`、`dimensions_mm`、`confidence`、`verification_status`、`assumptions`、`conflict_ids`。

## 6.3 参数化建模 Skill

名称：`modular-building-cad`

负责：

- 从已确认的 `building_model.json` 读取实体尺寸；
- 在 FreeCAD 中构建精确实体；
- 按建筑、楼层、屋顶、连廊、底座建立对象层级；
- 为每层创建可拆卸边界与参数化定位结构；
- 导出供 Blender 使用的通用网格格式；
- 保留 FCStd 主文件和构件 ID 映射。

## 6.4 FDM 验证 Skill

名称：`fdm-print-validation`

负责：

- 单件 manifold / watertight / 自交 / 法线 / 体积 / 尺寸检查；
- 最小壁厚与特征尺寸检测；
- 平台边界检查；
- 连接公差测试件设计；
- PrusaSlicer 实际切片和报告；
- 失败零件的错误定位与回归检查。

---

# 7. 项目配置文件

## 7.1 project_config.yaml

`project_config.yaml` 是本项目自行建立的配置文件，**不是 PDF 自带文件，也不是 Architectural Concept Design Skill 强制规定的文件**。它用于统一保存本项目决定的比例、坐标、打印机、材料、颜色和模块拆分配置。

```yaml
project:
  id: suzhou_huayihang_sandtable
  name: "苏州华易航动力科技有限公司建筑沙盘"
  revision: "v1.0"
  source_pdf: "inputs/pdf/20250618苏州华易航动力科技有限公司规划设计方案(3).pdf"
  specification: "inputs/specification/建筑沙盘设计规范.md"
  unit: "mm"
  coordinate_system: "project_xyz"
  z_axis: "up"

scale:
  denominator: 200
  apply_scale_only_at_final_export: true

site:
  include_full_site: true
  area_m2_reference: 13327.20
  include_roads: true
  include_fire_lane: true
  include_parking: true
  include_greenery: true
  terrain_assumption: "根据总平面和标高判断；未知时标记待确认"

building_scope:
  exterior_model_only: true
  interior_rooms: false
  furniture: false
  mep: false
  detachable_floors: true
  include_basement_module: "pending_user_confirmation"

colors:
  building: "white"
  road: "gray"
  parking: "dark_gray_or_marking"
  greenery: "green"
  color_strategy: "separate_objects_or_multicolor_3mf"

printer:
  process: "FDM"
  nozzle_diameter_mm: 0.4
  material: "PLA"
  build_volume_mm: [220, 220, 250]
  layer_height_mm: null
  extrusion_width_mm: null
  slicer_profile: null

printability:
  min_wall_mm_initial: 0.8
  recommended_wall_mm_initial: 1.2
  min_feature_mm_initial: 0.6
  min_opening_mm_initial: 1.2
  site_base_thickness_mm_initial: 2.5
  road_relief_mm_initial: 0.5
  fit_clearance_mm: null
  dowel_diameter_mm: null

workflow:
  current_gate: "G0"
  require_user_approval_after_each_gate: true
  require_per_building_white_model_approval: true
```

`null` 表示未确认值。不得用隐式默认值覆盖。

---

# 8. 数据模型与单一可信源

## 8.1 数据文件定义

这部分明确区分项目自己定义的文件与外部 Skill 的原生文件：

| 文件 | 来源 | 作用 | 地位 |
|---|---|---|---|
| `pdf_geometry.json` | 本项目 PyMuPDF 脚本生成 | PDF 页面原始矢量路径、坐标和样式 | 原始提取数据 |
| `pdf_text.json` | 本项目 PyMuPDF 脚本生成 | PDF 文字、尺寸标注、坐标和方向 | 原始提取数据 |
| `building_model.json` | GPT-Astra + Python 从已核验信息生成 | 建筑构件、场地、坐标、标高和来源的主模型 | **唯一可信主数据** |
| `project_config.yaml` | 本项目自行创建/维护 | 比例、单位、打印、颜色和范围参数 | 项目配置 |
| `specification.md` | 用户提供/确认 | 设计与展示约束 | 需求依据 |
| `modeling_plan.md` | Agent 按任务生成，可选 | 当前批次建模顺序、依赖和待办 | 执行计划，不是几何真值 |
| `drawing_analysis_report.md` | 本项目脚本/Agent 生成 | 页面分析、尺寸校验、冲突和结论 | 分析报告 |
| `dimension_table.csv` | 本项目脚本生成 | 尺寸、来源页码、标注值、计算值、差异 | 校验数据 |
| `conflicts.json` / `conflicts.md` | 本项目生成 | 需要人工处理的冲突 | 审查记录 |
| `design.json` | Architectural Concept Design 的数据格式 | 仅存可映射的概念设计子集，用于该引擎的规则检查/预览 | 派生适配数据，不是主模型 |

`modeling_plan.md` 是可选执行文件，不是外部 Skill 强制产生的文件。二维校验图、尺寸参数表和冲突报告属于本项目的分析产物，可由统一的 `drawing_analysis_report.md` 索引，也可拆分成 CSV/PNG/JSON 便于程序读取。

## 8.2 构件数据结构

示例仅用于说明字段，不代表真实图纸尺寸：

```json
{
  "schema_version": "1.0",
  "project_id": "suzhou_huayihang_sandtable",
  "unit": "mm",
  "scale_denominator": 200,
  "component_id": "factory_01_F01_facade_0001",
  "building_id": "factory_01",
  "level_id": "F01",
  "category": "external_wall",
  "geometry": {
    "type": "polyline_extrusion",
    "coordinate_system": "project_xyz",
    "base_z_mm": 0,
    "height_mm": null,
    "outline_xy_mm": []
  },
  "source": [
    {
      "file": "20250618苏州华易航动力科技有限公司规划设计方案(3).pdf",
      "page_number": 21,
      "page_region": null,
      "text_reference": null,
      "evidence_type": "dimension_or_vector_geometry"
    }
  ],
  "dimensions_mm": {},
  "confidence": null,
  "verification_status": "needs_review",
  "assumptions": [],
  "conflict_ids": []
}
```

状态：

- `unverified`：脚本提取或 AI 初判，未验证；
- `needs_review`：证据不足或存在冲突；
- `verified`：依据图纸并经用户确认；
- `rejected`：已确认错误，不得进入最终几何。

不得仅凭 AI 置信度将状态改为 `verified`。

---

# 9. PDF 矢量解析与几何校验

## 9.1 PDF 页面盘点

对 PDF 全部页面执行：

- 页面数量、页面大小、页面旋转；
- MediaBox、CropBox、UserUnit 检查；
- 每页矢量绘图对象数、文本对象数、嵌入图像数；
- 页面预览缩略图；
- 初步分类：总平面、楼层平面、立面、剖面、节点、效果图、其他。

不可仅凭 `get_images()` 判断整页是不是扫描件：一页中可能同时有矢量线条、文字和嵌入图片。

## 9.2 矢量与文字提取

推荐核心代码：

```python
import fitz

pdf = fitz.open(pdf_path)
for page_index, page in enumerate(pdf):
    page_info = {
        "page_number": page_index + 1,
        "rect": tuple(page.rect),
        "rotation": page.rotation,
        "drawings": page.get_drawings(),
        "text": page.get_text("dict"),
        "words": page.get_text("words"),
        "images": page.get_images(full=True),
    }
```

实际保存 JSON 时需要将 Rect、Point、Matrix、Path 等 PyMuPDF 对象转换成标准数值/列表；不能直接假定所有对象可 JSON 序列化。

必须保留：

- 原始 page index 和页码；
- 路径类型、起止点、曲线控制点、闭合状态；
- 线宽、颜色、填充、dash、clip 等可用样式；
- 文本内容、文字框、方向、字体、字号；
- 页面尺寸与变换矩阵；
- 提取脚本版本和源 PDF SHA256。

如果文字已经转曲线，或文本提取缺失，允许把对应页面裁切/渲染后交给视觉模型辅助识别，但识别结果必须标记为 `vision_derived` 或 `ocr_derived`，不得自动作为尺寸真值。

## 9.3 坐标标定

PDF 页面坐标通常是 point，并且可能经过旋转、裁切或打印缩放。每页应独立标定，不得假设同一 PDF 的所有页面具有相同有效比例。

建议流程：

1. 选取一条图纸中明确标注的控制尺寸；
2. 确定该尺寸两端在 PDF 矢量坐标中的位置；
3. 计算 PDF 坐标到真实建筑 mm 的比例；
4. 若页面存在旋转或方向变化，增加控制点估计二维相似变换/仿射变换；
5. 使用第二、第三条不共线或不同方向的标注尺寸复核；
6. 记录控制点、标注来源、转换矩阵、残差和校验状态。

不得仅凭图纸右下角的“1:200”字样就假设 PDF 页面坐标等于模型真实坐标。PDF 可能被打印或缩放过。

## 9.4 二维校验

没有 DXF 输入，因此校验基准改为 PDF 内部证据：

- 明确尺寸标注 vs 提取几何长度；
- 轴网间距 vs 建筑轮廓定位；
- 同一楼栋不同楼层平面图的共用轴线；
- 平面图 vs 立面图的门窗位置；
- 平面图 vs 剖面图的标高与楼层关系；
- 总平面图 vs 楼栋总体定位和场地边界；
- 项目已知建筑面积/占地面积 vs 图纸汇总数据（仅作宏观校验）。

必须生成二维校验叠加图：将提取的线条、标注和候选构件用不同颜色覆盖到 PDF 渲染图上。每个重要构件可以追溯至 PDF 页码和页面区域。

---

# 10. Architectural Concept Design Skill 的使用边界

## 10.1 ACD 工作流映射

外部 Skill 的原始流程：

`brief → requirement matrix → decision questions → specification → design.json → check → build/review → present`

本项目将其映射为：

| ACD 原生概念 | 本项目对应内容 | 说明 |
|---|---|---|
| Brief | PDF + 用户设计规范 | 已有设计，不是从空白场地重新设计 |
| Requirement Matrix | 建筑构件/层数/范围/展示需求矩阵 | 每条事实记录来源和状态 |
| Decision Questions | 图纸缺失、尺寸冲突、地下室是否建模等问题 | 只问会改变模型或交付的事项 |
| Specification | 建筑外观、场地、楼层拆分和打印约束规范 | 用户确认后冻结 |
| `design.json` | ACD 兼容子集 | 只表达 ACD 能表示的几何 |
| `check` | 概念规则检查 | 仅用于适用规则，其他标记 not_applicable |
| `build` | 概念级图纸/HTML 预览 | 作为辅助审查，不作为最终实体模型依据 |
| Review | 对照 PDF 复核 | 由主工作流负责尺寸真实性和可打印性 |

## 10.2 design.json 适配规则

- ACD 数据模型使用米作为几何单位的示例约定；项目 `building_model.json` 使用 mm。
- 编写 `build_acd_adapter.py`，只负责从 `building_model.json` 导出受支持的 ACD `design.json` 子集。
- 转换公式：`meters = millimeters / 1000`。比例 1:200 不在 ACD 设计数据中提前缩放；设计模型仍表示真实尺寸。
- 不能用 ACD `design.json` 反向覆盖主模型。
- ACD 的轴对齐矩形表达无法覆盖的轮廓，保留在主模型并交给 FreeCAD。
- 如果当前 ACD Skill 必须提供房间/家具字段才能运行，而项目明确不需要室内细节，则不得凭空生成家具或房间；可只运行适用的场地/面积/几何校验，或跳过不适用检查并写明原因。
- ACD 引擎生成的 DXF/PDF/PNG/HTML 是辅助输出；它们不能替代最终 FreeCAD 建模和 STL/3MF 打印文件。

建议执行：

```bash
# 在已安装的 Skill 目录中先查看命令和 schema
python scripts/concept.py check data/acd_adapter/design.json
python scripts/concept.py build data/acd_adapter/design.json --renders
```

实际命令需按已安装版本的 `SKILL.md` 和 README 确认。若 ACD 检查不适用或不支持某些几何，记录限制，不要扭曲原始建筑数据以追求“全通过”。

---

# 11. 建筑外观与场地建模规则

## 11.1 建筑范围

必须建立的对象：

- 1#厂房：按图纸确认的楼层；已知为 4F；
- 连廊：楼层/连接标高必须从图纸确认；
- 2#办公楼：地上 5F，地下 1F 是否作为实体模块需用户确认；
- 3#门卫和 4#门卫：各 1F；
- 完整场地底板；
- 道路、消防车道、停车位、绿化、场地边界和出入口。

## 11.2 楼层模块表达

用户要求每层可独立拆卸观察，但不要求还原建筑内部细节。因此每层模型建议包含：

- 该层建筑外墙轮廓和主要立面；
- 主要门窗洞口或浅浮雕分格；
- 楼层承托底板/结构连接面；
- 为保证外壳强度所需的最小连接肋/支撑（须标为打印结构，不伪装为图纸建筑构件）；
- 定位销、插槽或榫卯接口。

不制作：

- 完整室内房间隔墙；
- 办公家具、设备和装饰；
- 机电管线；
- 图纸没有明确表达的结构内部细节。

门窗：

- 可切穿的洞口优先按打印能力生成；
- 过小窗洞可用浅凹槽/浅浮雕表达；
- 不允许使用无支撑悬空贴片；
- 幕墙分格可以用浅浮雕或独立颜色分件，不得为了表现玻璃而制造不可打印薄片。

## 11.3 场地与颜色

完整场地应还原图纸明确表示的：

- 场地边界与出入口；
- 道路、消防车道和转弯区域；
- 停车位及可表达的交通标线；
- 绿化区域；
- 建筑定位及室外连接。

颜色策略：

- 建筑：白色；
- 道路：灰色或深灰；
- 绿化：绿色；
- 停车线/标识：可通过浅浮雕、独立细件或后处理表达。

颜色实现应采用独立对象/独立打印件或多色打印工作流。STL 本身不可靠地保存完整颜色/材质信息；3MF 是否保留颜色及打印机是否能按对象换色，需要在实际切片软件/打印机流程中验证。若设备不支持多色，考虑分色零件单独打印后装配或人工上色。

---

# 12. 楼层拆卸、装配与打印工程化

## 12.1 模块连接

独立模块：

- 每层独立成件；
- 每个部件单独满足封闭实体/网格要求；
- 楼层接触面不得非设计性穿插；
- 通过定位销、插槽、止口或榫卯定位；
- 装配间隙必须参数化，并通过试件确定；
- 不得为了“整体水密”把可拆卸楼层布尔融合。

永久合并件：

- 只有设计上永久结合的构件才允许布尔并集；
- 合并后单独执行几何与网格检查；
- 单纯共面接触不代表布尔并集一定成功。

## 12.2 FDM 初始参数

以下是设计起点，不是任何打印机的保证值：

| 项目 | 初始参考 | 最终依据 |
|---|---:|---|
| 喷嘴 | 0.4 mm | 实际设备 |
| 最小壁厚 | ≥0.8 mm | 实际线宽、方向、材料和试打印 |
| 推荐外墙厚度 | ≥1.2 mm | 强度和外观要求 |
| 最小凸出细节 | ≥0.6 mm | 切片器能否稳定生成 |
| 最小窗洞/孔宽 | ≥1.2 mm | 洞口方向、桥接和切片结果 |
| 道路/绿化浮雕高度 | 0.4～0.6 mm 起评估 | 层高与颜色方案 |
| 场地底板厚度 | 2～3 mm 起评估 | 底座跨度、翘曲、连接结构 |
| 定位配合间隙 | 未定 | 试打印后确定 |

## 12.3 必检项目

每个独立 STL 必须检查：

- 文件可解析；
- 外包尺寸正确；
- 单件没有超出平台；
- 体积大于零；
- watertight / manifold；
- 无非预期自交、零面积面、退化三角面；
- 法线一致朝外；
- 壳体数量符合预期；
- 最小壁厚/特征尺寸可打印；
- 悬垂、桥接与支撑需求经过切片检查；
- 每件成功切片且警告已处理。

注意：网格拓扑检查不能单独证明最小壁厚满足要求；应结合 CAD 几何厚度检查和切片结果。

---

# 13. 交付文件与颜色策略

## 13.1 目录结构

```text
output/
├─ source/
│  ├─ building_model.json
│  ├─ project_config.yaml
│  ├─ specification_snapshot.md
│  └─ component_manifest.csv
├─ cad/
│  ├─ building_master.FCStd
│  └─ site_master.FCStd
├─ blender/
│  └─ complete_scene.blend
├─ stl/
│  ├─ site_base_A_1-200_v01.stl
│  ├─ site_base_B_1-200_v01.stl
│  ├─ factory_F01_1-200_v01.stl
│  ├─ factory_F02_1-200_v01.stl
│  ├─ factory_F03_1-200_v01.stl
│  ├─ factory_F04_1-200_v01.stl
│  ├─ office_F01_1-200_v01.stl
│  ├─ office_F02_1-200_v01.stl
│  ├─ office_F03_1-200_v01.stl
│  ├─ office_F04_1-200_v01.stl
│  ├─ office_F05_1-200_v01.stl
│  ├─ corridor_*.stl
│  ├─ gatehouse_03_F01_1-200_v01.stl
│  └─ gatehouse_04_F01_1-200_v01.stl
├─ 3mf/
│  ├─ complete_assembly_1-200_v01.3mf
│  ├─ building_white_1-200_v01.3mf
│  ├─ roads_gray_1-200_v01.3mf
│  └─ greenery_green_1-200_v01.3mf
├─ html/
│  └─ building_preview.html
├─ previews/
│  ├─ overall_top.png
│  ├─ overall_axonometric.png
│  ├─ elevation_north.png
│  ├─ elevation_south.png
│  ├─ factory_exploded.png
│  ├─ office_exploded.png
│  └─ floor_review_*.png
├─ slicer/
│  ├─ slicer_project.3mf
│  └─ slicing_report.csv
└─ reports/
   ├─ input_inventory.md
   ├─ page_matrix.csv
   ├─ drawing_analysis_report.md
   ├─ dimension_table.csv
   ├─ conflicts.json
   ├─ component_traceability.csv
   ├─ mesh_validation.json
   ├─ printability_report.md
   └─ final_acceptance_report.md
```

文件名中的比例、楼栋、楼层和版本必须与配置一致。若最终 1:200，文件名统一使用 `1-200`。

## 13.2 文件格式分工

- `FCStd`：FreeCAD 参数化源文件；
- `BLEND`：Blender 场景、装配和展示；
- `STL`：单个打印件的三角网格；
- `3MF`：多对象装配/颜色/切片项目（需核对软件支持）；
- `GLB`：浏览器预览模型交换；
- `HTML`：加载 GLB 的交互式模型浏览页面；
- `JSON/YAML/CSV/MD`：几何数据、配置、检查和来源追溯。

---

# 14. 完整 Mermaid 泳道数据流图

本图是当前 PDF-only 项目的主流程。八个泳道依次表示输入、解析、几何校验、AI/ACD 需求理解、结构化数据、参数化建模、模型审核、打印验证与交付。

```mermaid
flowchart LR

  subgraph L0["Lane 0 输入与文件盘点"]
    direction TB
    A1(["建筑矢量 PDF"])
    A2(["设计规范文档 MD"])
    A3["文件盘点、哈希校验、页码索引"]
    A4["逐页检查矢量路径、文字和嵌入图片"]
    A5{"PDF 页面几何是否可提取？"}
    A1 --> A3
    A2 --> A3
    A3 --> A4
    A4 --> A5
  end

  subgraph L1["Lane 1 PDF 文件解析"]
    direction TB
    B1["PyMuPDF 提取矢量路径"]
    B2["PyMuPDF 提取文字、尺寸标注和坐标"]
    B3["页面渲染与嵌入图片检查"]
    B4["异常页面视觉辅助识别 / OCR"]
    B5["原始 PDF 几何与文字 JSON"]
    B1 --> B5
    B2 --> B5
    B3 --> B5
    B4 --> B5
  end

  subgraph L2["Lane 2 几何校验与坐标统一"]
    direction TB
    C1["页面坐标、旋转、CropBox / UserUnit 检查"]
    C2["控制尺寸标定 PDF 坐标到真实 mm"]
    C3["线段、曲线、闭合轮廓规范化"]
    C4["标注尺寸、轴网、轮廓长度交叉核验"]
    C5["平面、立面、剖面、总平面跨页对齐"]
    C6["生成二维叠加校验图和尺寸表"]
    C7{"几何证据是否足够可靠？"}
    C8["形成冲突清单与缺失信息"]
    C9["用户核对并确认控制尺寸"]
    C1 --> C2
    C2 --> C3
    C3 --> C4
    C4 --> C5
    C5 --> C6
    C6 --> C7
    C7 -->|否| C8
    C8 --> C9
    C9 --> C2
  end

  subgraph L3["Lane 3 AI 建筑理解与 ACD 需求审查"]
    direction TB
    D1["GPT-Astra 分析图元与页面证据"]
    D2["识别建筑、楼层、外墙、门窗、屋顶和场地语义"]
    D3["Architectural Concept Design Skill"]
    D4["Requirement Matrix / Decision Questions"]
    D5["Specification 与适用规则检查"]
    D6["生成 ACD 兼容 design.json 子集"]
    D7["运行 ACD 规则检查与概念预览"]
    D8{"是否存在待确认事项？"}
    D9["用户决策：确认、补充或纠正"]
    D10{"需求与证据是否已确认？"}
    D1 --> D2
    D2 --> D3
    D3 --> D4
    D4 --> D5
    D5 --> D6
    D6 --> D7
    D7 --> D8
    D8 -->|是| D9
    D9 --> D10
    D10 -->|否，继续分析/修正| D1
  end

  subgraph L4["Lane 4 结构化设计数据"]
    direction TB
    E1["building_model.json 项目主模型，真实 mm"]
    E2["project_config.yaml 项目参数与比例"]
    E3["modeling_plan.md 可选建模执行计划"]
    E4["drawing_analysis_report.md / 尺寸表 / 冲突报告"]
    E5["design.json ACD 派生适配数据，不可覆盖主模型"]
    E6["版本、来源与 verified 状态管理"]
    E1 --> E6
    E2 --> E6
    E3 --> E6
    E4 --> E6
    E5 --> E6
  end

  subgraph L5["Lane 5 参数化建模与三维装配"]
    direction TB
    F1["FreeCAD Python 读取 building_model.json"]
    F2["构建楼栋、楼层、外墙、门窗和屋顶实体"]
    F3["构建场地、道路、停车位与绿化对象"]
    F4["建立楼层独立模块和定位连接结构"]
    F5["Blender Modeler Skill 辅助场景处理"]
    F6["Blender 导入几何、装配和生成爆炸视图"]
    F7["输出白模预览 PNG / GLB / HTML"]
    F1 --> F2
    F2 --> F3
    F3 --> F4
    F4 --> F6
    F5 -.辅助.-> F6
    F6 --> F7
  end

  subgraph L6["Lane 6 模型审核与细节优化"]
    direction TB
    G1["检查总尺寸、比例、坐标和标高"]
    G2["逐栋检查外墙、门窗、屋顶和连廊"]
    G3["检查场地道路、停车位、绿化和颜色分区"]
    G4["检查每层独立拆卸与整体装配"]
    G5["生成俯视、轴测、立面和楼层爆炸图"]
    G6{"用户是否确认白模？"}
    G7["修正 building_model.json 或建模参数"]
    G1 --> G2
    G2 --> G3
    G3 --> G4
    G4 --> G5
    G5 --> G6
    G6 -->|否| G7
    G7 --> F1
  end

  subgraph L7["Lane 7 打印工程化与最终交付"]
    direction TB
    H1["freecad-3dprint / FDM 验证规则"]
    H2["1:200 缩放、壁厚、公差和平台分件"]
    H3["逐件网格检查：水密、manifold、法线、自交"]
    H4["PrusaSlicer 使用目标配置切片"]
    H5{"切片与工程检查是否通过？"}
    H6["修正实体、拆分或打印参数"]
    H7["STL 独立打印件"]
    H8["3MF 多对象装配 / 颜色项目"]
    H9["FCStd / BLEND / GLB 源文件"]
    H10["尺寸、来源、冲突与打印报告"]
    H11(["用户授权后实体打印"])
    H1 --> H2
    H2 --> H3
    H3 --> H4
    H4 --> H5
    H5 -->|否| H6
    H6 --> H2
    H5 -->|是| H7
    H5 -->|是| H8
    H5 -->|是| H9
    H5 -->|是| H10
    H7 --> H11
  end

  A5 -->|可提取| B1
  A5 -->|局部不可提取| B3
  B3 --> B4
  B5 --> C1
  C7 -->|是| D1
  D8 -->|否| E1
  D10 -->|是，确认| E1
  D6 --> E5
  E6 --> F1
  E2 --> F1
  E3 --> F1
  F7 --> G1
  G6 -->|是| H1

  classDef decision fill:#fff2cc,stroke:#d6a400,color:#333
  classDef ai fill:#dceafe,stroke:#4385d8,color:#222
  classDef output fill:#dff3e4,stroke:#49a66b,color:#222
  classDef review fill:#fce8df,stroke:#d88762,color:#222
  class A5,C7,D8,D10,G6,H5 decision
  class D1,D2,D3,D4,D5,D6,D7 ai
  class E1,E2,E3,E4,E5,F7,H7,H8,H9,H10 output
  class C8,C9,D9,G7,H6 review
```

---

# 15. G0～G4 阶段执行与验收

## 15.1 G0 输入检查

工作内容：

1. 检查 PDF 文件存在、页数、文件哈希和页面尺寸；
2. 对全部页面生成缩略图联系表；
3. 按总平面、平面、立面、剖面、节点、效果图分类；
4. 检查每页矢量对象、文本对象和嵌入图像分布；
5. 建立 1#厂房、连廊、2#办公楼、3#/4#门卫的楼层图纸矩阵；
6. 列出缺失楼层图纸、无明确标高的构件和需确认的地下室范围；
7. 固定 1:200、完整场地、外观简化、建筑白色/道路灰色/绿地绿色配置；
8. 记录 220×220×250 mm 打印平台，制定后续拆分评估。

必须输出：

- `G0_input_inventory.md`
- `G0_page_catalog.csv`
- `G0_drawing_matrix.csv`
- `G0_missing_information.md`
- `G0_page_contact_sheet.png`

验收：用户确认 PDF 页码分类、楼栋楼层清单、建模范围、地下室处理方式和当前项目参数。未确认不得进入 G1。

## 15.2 G1 几何提取

工作内容：

1. 使用 PyMuPDF 提取全部页面矢量与文字；
2. 分页识别 PDF 页面坐标与方向；
3. 通过标注尺寸对每张关键图纸标定真实尺寸；
4. 几何清洗时保留原始对象和修改日志；
5. 建立项目统一 XY 坐标和 Z 标高基准；
6. 进行平面、立面、剖面、总平面之间的交叉校验；
7. 生成二维叠加图、尺寸对照表和冲突清单。

必须输出：

- `pdf_geometry.json`
- `pdf_text.json`
- `coordinate_transforms.json`
- `dimension_table.csv`
- `drawing_analysis_report.md`
- `overlays/` 页面校验图
- `conflicts.json`

验收：用户确认关键控制尺寸、建筑外轮廓、楼栋位置、坐标基准和主要高度来源。没有确认的数据不能标为 `verified`。

## 15.3 G2 语义数据与白模

工作内容：

1. GPT-Astra 解释建筑矢量图元的语义；
2. ACD Skill 建立需求矩阵、决策问题和可支持的概念数据；
3. 生成 `building_model.json` 项目主模型；
4. 可选导出 `design.json` 供 ACD 规则检查/预览；
5. 检查 ACD 不支持的复杂几何并保留在项目主模型；
6. FreeCAD 按已确认数据建立外观白模；
7. Blender 完成整体场地装配和每栋/每层视图；
8. 逐栋输出俯视、轴测、立面、楼层爆炸图和尺寸报告。

必须输出：

- `building_model.json`
- `component_manifest.csv`
- `modeling_plan.md`（如启用）
- `design.json`（仅当存在可映射子集时）
- FreeCAD 白模文件
- Blender 白模场景
- 预览 PNG/GLB/HTML

验收：先确认 1#厂房，再确认 2#办公楼，再确认连廊、门卫和完整场地；顺序可按用户要求调整。每栋修改后重新生成对应预览和尺寸检查。

## 15.4 G3 模块化与打印适配

工作内容：

1. 每层边界独立定义；
2. 设计屋顶、底座与楼层定位接口；
3. 将建筑、道路、绿化作为可区分对象；
4. 依据 220×220×250 mm 成型空间拆分场地底座；
5. 对薄墙、窗洞和小特征进行打印补偿；
6. 设计公差测试件；
7. 逐件检查尺寸、壁厚、网格和装配；
8. 输出分件图与装配说明。

必须输出：

- `module_plan.md`
- `module_dimensions.csv`
- 定位销/插槽参数表
- 公差测试件 STL
- 初版分件 STL
- 网格检查报告

验收：用户确认模块拆分和连接方式。公差参数必须通过试件确定；若用户暂不实体试印，则应明确标记为“未实测公差”。

## 15.5 G4 切片验证与交付

工作内容：

1. 最终输出 1:200 二进制 STL 分件；
2. 输出 3MF 多对象装配/颜色项目；
3. 输出 FCStd、BLEND 和 GLB/HTML 源文件；
4. 使用目标打印机配置逐件运行 PrusaSlicer；
5. 记录材料、打印时间、支撑、警告和单件尺寸；
6. 核对所有文件名、版本号、构件来源和最终比例；
7. 汇总最终验收报告。

验收：每个零件能够被切片器读取；所有未解决警告有记录；独立楼层可按装配方案重新组合；比例和颜色分区符合用户确认。

---

# 16. 冲突管理、自动测试与回归

## 16.1 冲突记录

每项冲突使用唯一 ID：`CONFLICT-0001`、`CONFLICT-0002`……

每个冲突至少记录：

| 字段 | 说明 |
|---|---|
| `conflict_id` | 唯一编号 |
| `component_id` | 关联构件 |
| `source_a` / `source_b` | PDF 页码、页面区域、尺寸标注或图元引用 |
| `value_a` / `value_b` | 两项证据值 |
| `difference` | 差值及单位 |
| `priority_rule` | 使用的判读优先级 |
| `impact` | 对几何、比例、装配或打印的影响 |
| `proposed_resolution` | 建议处理，不直接代替用户决策 |
| `user_decision` | 用户确认结果 |
| `status` | open / resolved / accepted_assumption |

## 16.2 数据测试

- JSON Schema 验证；
- `component_id` 唯一；
- 所有几何单位为 mm；
- 每个重要构件都存在来源；
- `verified` 状态有人工确认记录；
- PDF 页码和页面区域可回查；
- 坐标变换记录控制点、矩阵和残差。

## 16.3 几何测试

- 闭合轮廓有效；
- 构件尺寸与标注尺寸一致或存在已记录的差异；
- 门窗洞口位于对应外墙范围；
- 楼层标高关系符合立面/剖面证据；
- 连廊与两栋建筑位置和标高相容；
- 道路/绿化不遮挡建筑定位；
- 颜色分区对象没有意外几何重叠。

## 16.4 打印测试

- STL 可读、体积非零；
- manifold/watertight；
- 无自交和退化面；
- 法线方向一致；
- 单件不超打印平台；
- 最小壁厚/特征经过几何或切片验证；
- 切片器成功完成切片，警告已分类。

## 16.5 回归规则

任何比例、尺寸、坐标、楼层标高、定位接口、外墙、门窗或底座边界发生变化，都必须重新执行受影响对象的模型生成、几何检查、装配检查和切片检查。不得复用旧报告冒充新版本。

---

# 17. Agent 执行规范与分阶段启动指令

## 17.1 Agent 执行规范

1. 每次开始前读取主 Skill、`project_config.yaml`、当前阶段状态和最近检查报告；
2. 检查实际文件存在，不根据文件名猜测内容；
3. 原始 PDF 只读，不覆盖；
4. 几何提取、AI 判断、用户确认分别存储；
5. 对大 PDF 按页/图纸类别分批处理，避免重复传入完整文件；
6. 缓存已验证的页面几何和语义数据，输入未变时不重复推理；
7. 任何估算必须标注“估算”，不得标注为实测；
8. 任何不确定构件必须标记 `needs_review`；
9. 每个 G 阶段必须先输出成果和问题，再等待用户确认；
10. 工具未真实执行，不得声称文件已生成、检查通过或切片成功；
11. 不得自动发送打印任务或启动实体打印机。

## 17.2 首次启动指令：只执行 G0

```text
请先读取：
1. .agents/skills/architectural-sandtable-workflow/SKILL.md
2. .agents/skills/architectural-pdf-vector-analysis/SKILL.md
3. .agents/skills/architectural-semantic-reconstruction/SKILL.md
4. inputs/pdf/ 中的建筑矢量 PDF
5. inputs/specification/ 中的设计规范 Markdown

本轮只执行 G0：输入盘点与图纸完整性检查。

要求：
- 当前项目只有矢量 PDF 和设计规范 MD 输入；不要寻找或假定存在 DXF/独立 PNG；
- 检查 PDF 实际页数、页面尺寸、旋转、矢量对象、文本对象及嵌入图片；
- 建立所有页面目录和页面类型分类；
- 建立 1#厂房、连廊、2#办公楼、3#门卫、4#门卫的楼层图纸矩阵；
- 根据已确认范围固定 1:200、完整场地、外观简化、建筑白色/道路灰色/绿化绿色；
- 地下室实体模块单独标记待确认；
- 输出文件清单、页码矩阵、缺失信息和页面联系图；
- 不执行 PDF 几何提取以后的建模工作。

完成后停在 G0，等待用户确认。
```

## 17.3 G1 启动指令

```text
G0 已确认。请执行 G1：
使用 PyMuPDF 提取 PDF 所有页面的矢量路径与文字；逐页校正页面坐标、旋转和比例；通过图纸标注尺寸建立真实 mm 坐标；对平面、立面、剖面和总平面进行跨页校验；生成二维叠加校验图、尺寸表和冲突清单。
不得使用 DXF 输入解析流程。不得把 PDF point 坐标直接当作 mm。完成后停在 G1，等待确认。
```

## 17.4 G2 启动指令

```text
G1 已确认。请执行 G2：
让 GPT-Astra 基于已核验的 PDF 几何和页面证据完成建筑语义识别；使用 Architectural Concept Design Skill 建立需求矩阵、决策问题和可适配的 design.json 子集；building_model.json 仍是项目主数据。对 ACD 不支持的曲线、斜向或复杂几何，不得擅自简化，保留在主模型并交给 FreeCAD。
按 1#厂房、2#办公楼、连廊、门卫和场地逐个建立外观白模。每栋输出俯视、轴测、立面和楼层爆炸图，逐栋等待用户确认。
不制作无需求的室内家具、完整房间和机电细节。
```

## 17.5 G3 启动指令

```text
白模已确认。请执行 G3：
根据 1:200、220×220×250 mm FDM 平台规划底座分块和楼层模块；设计定位销、插槽和装配基准；区分建筑白色、道路灰色、绿化绿色对象；对薄墙和小洞口进行打印适配；先输出公差测试件与模块图，不得假定公差已实测。完成后等待确认。
```

## 17.6 G4 启动指令

```text
G3 已确认。请执行 G4：
输出最终二进制 STL 分件和 3MF 多对象装配/颜色项目，保留 FCStd、BLEND、GLB/HTML 源文件；使用实际打印机配置运行 PrusaSlicer，逐件检查网格、平台、耗材、打印时间和警告；生成完整验收报告。不得仅凭软件预览声称实体打印成功。
```

---

# 18. 项目首次启动检查表

- [ ] 建筑矢量 PDF 已放入 `inputs/pdf/`；
- [ ] 建筑沙盘设计规范 MD 已放入 `inputs/specification/`；
- [ ] 没有把 DXF 或独立 PNG 误设为必需输入；
- [ ] Python 3.10+ 环境已建立；
- [ ] PyMuPDF / Pillow / Shapely / NumPy / JSON Schema 依赖可用；
- [ ] Architectural Concept Design Skill 已安装并检查当前版本；
- [ ] 已理解 ACD 的轴对齐矩形、概念阶段等限制；
- [ ] FreeCAD 已安装且 Python/命令行可调用；
- [ ] Blender 已安装且后台模式可运行；
- [ ] PrusaSlicer 已安装；
- [ ] 最终比例固定为 1:200；
- [ ] 打印平台尺寸 220×220×250 mm；
- [ ] 建筑白色、道路灰色、绿化绿色方案已写入配置；
- [ ] 地下室是否制作实体模块已列为待确认事项；
- [ ] 主 Skill 与子 Skill 位于 Agent 可识别目录；
- [ ] 项目原始 PDF 已完成哈希记录并设为只读。

---

# 19. 官方仓库与软件文档

## Skills / Agent 文档

- Architectural Concept Design：<https://github.com/Mhrnqaruni/ai-agent-skill-architectural-concept-design>
- freecad-3dprint：<https://github.com/nicholaslimck/freecad-3dprint>
- blender-modeler：<https://github.com/calebrisc/blender-modeler>
- DCC Buddy for Blender：<https://github.com/dcc-mcp/dcc-mcp-blender>
- Codex Skills：<https://learn.chatgpt.com/docs/build-skills?translationFallback=zh-Hans>
- Claude Code Skills：<https://code.claude.com/docs/en/skills>

## 软件 / API 文档

- PyMuPDF：<https://pymupdf.readthedocs.io/>
- Shapely：<https://shapely.readthedocs.io/>
- FreeCAD：<https://www.freecad.org/>
- Blender Python API：<https://docs.blender.org/api/current/>
- PrusaSlicer：<https://www.prusa3d.com/page/prusaslicer_424/>
- 3MF Consortium：<https://3mf.io/>

## Architectural Concept Design 已知信息（以仓库当前 README 为准）

- Skill 目录：`skills/architectural-concept-design`；
- 面向 Python 3.10+；
- README 列出的依赖包括 `ezdxf`、`PyMuPDF`、`Pillow`；
- HTML 渲染需要 Chrome / Edge / Chromium；
- 提供 `concept.py init/check/build/schedule` 命令；
- 输出包括 CAD 图纸、HTML 三维模型、面积表和规则检查报告；
- README 声明其定位为概念设计工具，并列出轴对齐矩形等限制；
- 安装或升级前必须重新阅读仓库 README、SKILL.md、依赖和许可证，不要依赖本手册中的固定版本假设。

---

# 20. 最终实施建议

本项目最合理的执行路线是：

1. **先做 PDF 盘点，不急于建模。** 先确认 30 页图纸中每张页面的类型、矢量完整性和尺寸标注质量。
2. **先建立可信的二维几何，再做建筑语义。** PDF 提取准确不等于建筑语义正确；必须用标注、轴网及跨页关系校验。
3. **将 Architectural Concept Design Skill 用作需求与概念规则层。** 复用其 requirement matrix、decision questions、specification、design.json 和规则检查，但不要让其受限的矩形几何替代完整建筑主模型。
4. **保持 `building_model.json` 为单一可信主数据。** ACD `design.json`、FreeCAD、Blender 和报告都是从主数据派生的工作产物。
5. **FreeCAD 负责精确实体，Blender 负责装配与展示。** 避免两个软件各自重新解释 PDF 或重复创建主几何。
6. **按外观简化原则控制范围。** 保留建筑外观、主要门窗、屋顶、楼层承托和拆卸接口；不制作无需求的室内房间、家具与机电细节。
7. **打印工程化必须独立验收。** 通过网格拓扑检查并不代表打印一定成功，必须使用实际打印配置切片，公差最好先用测试件验证。
8. **按 G0～G4 逐级确认。** 任何阶段未通过，不得跳到后续阶段。

最终成功标准不是“模型看起来像建筑”，而是：**主要建筑几何可以追溯到 PDF 页码和尺寸依据；建筑与场地位置、楼层高度经过校验；每层可独立拆卸并能重新装配；比例为 1:200；建筑、道路和绿化能按颜色方案区分；每个 STL 均通过检查并能被目标切片器正常处理。**
