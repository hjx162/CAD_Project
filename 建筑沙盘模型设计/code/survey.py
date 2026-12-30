"""从项目根目录运行。坐标为未旋转 PDF point，页号从 1 起。"""
from pathlib import Path
import csv
import json
import hashlib
import sys
import pymupdf as pdf

root = Path("model_v1")
inputs = root / "00_input"
evidence = root / "01_evidence"
for folder in [inputs, evidence, root/"02_data", root/"03_build", root/"04_review/G2"]:
    folder.mkdir(exist_ok=True, parents=True)

def table(path, header, rows):
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(header.split())
        writer.writerows(rows)

source, = Path("material").glob("*.pdf")
digest = hashlib.sha256(source.read_bytes()).hexdigest()
if digest != "f4f27a1dfbb807f2f001c0ff9b70b3c6191761fb10fa9b5c97b92056e4af762a":
    raise ValueError("PDF 版本变化，请重新核对裁框和控制点")
doc = pdf.open(source)
manifest = dict(source=str(source), sha256=digest, pages=len(doc), python=sys.version,
                pymupdf=pdf.VersionBind, freecad="26.3.0")
(inputs/"manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), "utf8")
views = {
    20:[("总平面",270,135,875,690),("指标",680,570,1090,825)],
    27:[("1-1",65,60,1070,410),("2-2",60,440,710,770),("连廊剖面",710,460,1060,736)],
    28:[("上立面",45,30,1080,425),("下立面",45,425,1080,815)],
    29:[("A-G立面",60,35,1070,408),("3-3",60,410,1070,810)],
    33:[("办公屋面",60,30,520,780),("办公剖面",530,90,1080,520)],
    37:[("围墙平面",55,60,1060,355),("围墙立面",55,355,1060,800)]
}
for n, name in enumerate(["首层","局部层待核","二层","三层","四层","屋顶"],21):
    views[n]=[("厂房及连廊"+name,50,26,1075,770)]
for n, names in [(30,["地下一层","首层"]),(31,["二层","三层"]),(32,["四层","五层"])]:
    views[n]=[("办公"+name,45+490*i,65,545+500*i,780) for i,name in enumerate(names)]
views[35]=[("门卫平面",40,32,718,300),("屋面",718,32,1080,300),
           ("立面一",40,300,750,475),("立面二",750,300,1070,475),
           ("立面三",40,475,750,650),("立面四",750,475,1070,650),("剖面",55,650,700,820)]
views[36]=[("门卫平面",45,40,710,335),("屋面",710,40,1075,335),
           ("立面一",50,335,390,503),("立面二",390,335,1075,503),
           ("立面三",50,503,400,670),("立面四",400,503,1075,670),("剖面",55,670,700,810)]
views[34]=[("5-1立面",50,35,500,410),("A-G立面",500,35,1080,410),
           ("G-A立面",50,410,610,816),("1-5立面",610,410,1080,816)]
rows=[]
for n,page in enumerate(doc,1):
    text=page.get_text().strip()
    paths=page.get_drawings()
    images=page.get_images()
    read="图像复读" if not paths else "矢量与渲染对照"
    page.get_pixmap(matrix=pdf.Matrix(.4,.4)).save(inputs/f"P{n:02}.png")
    for i,(name,*rect) in enumerate(views.get(n,[("整页",*page.rect)]),1):
        key=f"P{n:02}_{i}"
        rows.append([n,key,name,*rect,page.rotation,len(paths),len(text),len(images),read])
        if n in views:
            page.get_pixmap(matrix=pdf.Matrix(2,2),clip=pdf.Rect(rect)).save(evidence/f"{key}.png")
    if n in views:
        (evidence/f"P{n}_text.json").write_text(json.dumps(page.get_text("words"),ensure_ascii=False),"utf8")
table(inputs/"views.csv","页 视图 名称 x0 y0 x1 y1 旋转 路径 字符 图片 读取",rows)
# 同一视图两组控制线，第二组用于复核；端点取自原页尺寸线。
pairs=[
("P21_1","厂房总轴距",163.2,136.89,971.04,136.89,114150),
("P21_1","标准跨",163.2,148.17,230.52,148.17,9500),
("P30_2","办公宽",718.92,622.17,897.24,622.17,25200),
("P30_2","办公长",678.24,187.65,678.24,582.57,55800),
("P27_3","连廊跨度",839.28,677.01,915.36,677.01,10750),
("P27_3","办公标高差",780.72,599.01,780.72,629.85,4350),
("P35_1","门卫长",405,235.17,594.72,235.17,13400),
("P35_1","门卫宽",405,175.77,405,119.13,4000),
("P36_1","门卫长",204.84,127.17,318,127.17,8000),
("P36_1","门卫宽",318,178.17,318,234.81,4000)]
scales={}
checks=[]
for key,name,x,y,u,v,value in pairs:
    length=((x-u)**2+(y-v)**2)**.5
    kind="复核" if key in scales else "标定"
    scale=scales.setdefault(key,value/length)
    checks.append([key,name,x,y,u,v,value,kind,round(scale,6),round(length*scale-value,2)])
table(evidence/"controls.csv","视图 量 x1 y1 x2 y2 标注mm 用途 mm每点 差mm",checks)
print(len(doc),len(rows),checks)
