---
name: architectural-sandtable-workflow
description: 按阶段组织华易航数字外观模型的读图、白模审核、外观细化与交付。
---

读取 ../../doc/02_外观模型执行手册.md 和 ../../material/ 中的原始 PDF，按手册建立 model_v1。G0–G1 读取 ../architectural-pdf-vector-analysis/SKILL.md。G1 参考 ../architectural-concept-design/SKILL.md 的需求矩阵与决策问题章节，按对象记录外观要求、来源和确认状态，将影响外形的疑点汇入 issues.csv。此处仅复用需求整理方法，跳过住宅布局与概念引擎生成步骤。再读取 ../architectural-semantic-reconstruction/SKILL.md。G2–G4 读取 ../freecad-exterior-modeling/SKILL.md。

核查每项交接物后推进。涉及证据的修订回到对应视图；涉及体量的修订重新出白模叠图。按手册在 G2、G3 提供用户可看的预览并记录反馈；只暂停受未决尺寸影响的对象。G4 用终版重新生成图集，保留源数据和重建入口。

阶段交接或评审反馈时更新 ../../doc/03_项目进度与核图记录.md；流程改动同步更新手册、数据流图与自建规则。以项目根目录为工作目录，原始资料只读，代码进 code，项目依赖进 env。

G3.7 当前审阅入口为 model_v1/04_review/G3_7/index.html。记录用户对街景、场地与分层的反馈后转入 G4。

在生成外观参数前运行 code/verify_pdf.py，核对原 PDF 指纹、十条控制线与 P28、P29 条窗边界。缩略图仅供定位。尺寸从原图标注和标定后的矢量路径取得；图像页保留原生分辨率和缺证记录。

## 外观复核与回归检查

按 verify_pdf.py → survey_g33.py → audit_g36.py → signage.py → bridge_doors.py → exterior.py → FreeCAD 内置 Python 执行 save_exterior.py → render.py → check_g33.py --g37 → review_g37.py 的顺序运行。逐步核对退出状态与新文件时间。按单体保留证据、取值、复开结果和未决项。变更版本时同步审阅页、数据流图、手册、疑点单及 README，保留旧版供比较。

先完成逐页核对记录，区分明确标注、矢量量取、效果图推定、冲突和建模范围外内容。标识设计在图面核对后进行，保留前版和原始文件。

按每道连廊两端和地面层逐项销核，检查门表、宿主楼层、复开报告和双向视图一致。上一版记录以原页为准，新增节点问题单列。
