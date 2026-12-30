"""原图证据与条窗复测。由项目 env 在根目录执行，原始几何以 PDF point 记录。"""
from pathlib import Path
import csv
import json
import hashlib
import pymupdf as pdf

root=Path("model_v1")
out=root/"01_evidence/source"
out.mkdir(exist_ok=True)
file,=Path("material").glob("*.pdf")
digest=hashlib.sha256(file.read_bytes()).hexdigest()
manifest=json.loads((root/"00_input/manifest.json").read_text("utf8"))
if digest!=manifest["sha256"]:
    raise ValueError("PDF 已更换，需重新确认视图及控制线")
doc=pdf.open(file)
def save_table(name,header,rows):
    with (out/name).open("w",encoding="utf-8-sig",newline="") as stream:
        writer=csv.writer(stream)
        writer.writerow(header.split())
        writer.writerows(rows)

# 原始嵌入图片与页面叠印标注分开存储。
inventory=[]
for n in (7,9,11,13,17,22):
    page=doc[n-1]
    for info in page.get_image_info(xrefs=True):
        if info["width"]<500:
            continue
        ref=info["xref"]
        image=doc.extract_image(ref)
        path=out/f"P{n}_xref{ref}.{image['ext']}"
        path.write_bytes(image["image"])
        inventory.append([n,ref,info["width"],info["height"],info["bbox"],path.name])
save_table("images.csv","页 xref 原宽px 原高px 页面矩形pt 文件",inventory)
details={21:(120,105,1000,175),26:(298,196,919,520),27:(710,460,1060,732),
         28:(272,56,1040,295),29:(253,47,826,329),30:(653,137,965,652),
         34:(65,443,595,761),35:(375,80,670,265),36:(145,110,398,303)}
for n,rect in details.items():
    doc[n-1].get_pixmap(clip=pdf.Rect(rect),dpi=432).save(out/f"P{n}_432dpi.png")
save_table("clips.csv","页 x0 y0 x1 y1 dpi",[[n,*r,432] for n,r in details.items()])

def lines(n):
    return [(a.x,a.y,b.x,b.y) for path in doc[n-1].get_drawings()
            for kind,*points in path["items"] if kind=="l" for a,b in [points]]

vectors={n:lines(n) for n in [21,27,28,29,30,35,36]}
def match(n,coords):
    def distance(seg):
        return min(max(abs(x-y) for x,y in zip(coords,s)) for s in (seg,seg[2:]+seg[:2]))
    best=min(vectors[n],key=distance)
    if distance(best)>.015:
        raise ValueError((n,coords,best))
    return best

verified=[]
with (root/"01_evidence/controls.csv").open(encoding="utf-8-sig") as stream:
    for row in list(csv.reader(stream))[1:]:
        page=int(row[0][1:3])
        points=match(page,list(map(float,row[2:6])))
        verified.append([row[0],row[1],*points,row[6]])
save_table("matched.csv","视图 量 x1 y1 x2 y2 人工标注mm",verified)
# 以竖向总标注 23450 和首层 5000 尺寸的下端确定比例与零标高。
rows=[]
by_page=[]
for n,x,top,bottom,start,end in [(28,990.12,97.17,263.13,721.32,797.04),
                                 (29,751.68,99.33,265.29,310.92,671.88)]:
    _,y1,_,y2=match(n,[x,top,x,bottom])
    scale=23450/abs(y2-y1)
    zero,=[max(b,d) for a,b,c,d in vectors[n] if abs(a-x)<45 and abs(a-c)<.01
           and abs(abs(b-d)-35.4)<.15 and abs(max(b,d)-bottom)<2]
    edges=sorted({b for a,b,c,d in vectors[n] if abs(b-d)<.01 and 110<b<225
                  and abs(min(a,c)-start)<.02 and abs(max(a,c)-end)<.02},reverse=True)
    # 同跨度的楼层线也会出现，保留有成对上下边的条窗。
    pairs=[(a,b) for a,b in zip(edges,edges[1:]) if 1200<(a-b)*scale<1800]
    assert len(pairs)==4,(n,edges)
    values=[]
    for i,(base,head) in enumerate(pairs):
        sill=(zero-base)*scale
        height=(base-head)*scale
        values.append([round(sill/50)*50,round(height/50)*50])
        rows.append([n,i+1,start,end,base,head,zero,scale,round(sill,1),round(height,1),
                     [6200,10100,14800,19500][i],1550,*values[-1]])
    by_page.append(values)
assert by_page[0]==by_page[1],by_page
save_table("bands.csv","页 自下第几道 x起 x止 窗底pt 窗顶pt 零点pt mm每点 估算窗底mm 估算高度mm 旧窗底mm 旧高度mm 采用窗底mm 采用高度mm",rows)
(out/"bands.json").write_text(json.dumps(dict(sha256=digest,bands=by_page[0])),"utf8")
print(len(verified),by_page)
