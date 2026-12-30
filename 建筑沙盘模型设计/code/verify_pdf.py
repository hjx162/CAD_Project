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

# 兴旺路立面。长线只给出通长条窗，短线标出上三层的局部下延。
detail=root/"01_evidence/G3_4"
detail.mkdir(exist_ok=True)
vectors[23]=lines(23)
for n,clip in [(23,(940,164,1026,297)),(27,(900,148,1030,343)),
               (28,(113,410,214,622)),(29,(296,65,787,292))]:
    doc[n-1].get_pixmap(clip=pdf.Rect(clip),dpi=432).save(detail/f"P{n}.png")
scale=23450/(265.29-99.33)
def nominal(mm):
    return round(mm/100)*100
measure={}
def length(key,n,coords):
    a,b,c,d=match(n,coords)
    mm=((a-c)**2+(b-d)**2)**.5*scale
    measure[key]=dict(page=n,points=[a,b,c,d],mm=mm)
    return nominal(mm)
depth=length("projection",23,[993,233.13,971.76,233.13])
assert depth==length("side",28,[937.2,233.73,958.44,233.73])==3000
match(27,[933,286.89,933,321.45])
match(27,[954.24,292.41,954.24,286.89])
match(29,[724.2,264.21,744,264.21])
match(29,[310.92,235.89,671.88,235.89])
soffit=nominal((264.21-235.89)*scale)
assert soffit==nominal((262.05-233.73)*scale)==4000
section_bottom=nominal((321.45-292.41)*scale)
assert section_bottom==4100
rows=[]
for i,(sill,seam,ret) in enumerate([(193.41,199.77,539.97),(160.17,166.53,506.73),
                                      (126.93,133.29,473.49)],2):
    split=length(f"left_{i}",29,[447.12,seam,310.92,seam])
    match(29,[447.12,seam,699.48,seam])
    match(29,[710.04,seam,720,seam])
    match(29,[671.88,sill,310.92,sill])
    assert length(f"return_{i}",28,[145.2,ret,123.96,ret])==depth
    extension=nominal((seam-sill)*scale)
    assert split==19200 and extension==900
    rows.append(dict(level=i,split=split,extension=extension,seam=by_page[1][i-1][0]-extension,
                     seam_pt=seam,sill_pt=sill))
assert length("south_corner",28,[797.04,131.13,958.44,131.13])==22800
assert length("ground_window",29,[455.28,248.25,574.2,248.25])==16800
factory=dict(sha256=digest,mm_per_pt=scale,measurements=measure,projection=depth,soffit=soffit,section_bottom=section_bottom,
             rows=rows,south_length=22800)
(detail/"factory.json").write_text(json.dumps(factory,indent=2),"utf8")

# P31、P32 各层平面分别量取，第四层外线为阳台栏板。
office_dir=root/"01_evidence/G3_5"
office_dir.mkdir(exist_ok=True)
for n,clip in [(30,(691,151,806,304)),(31,(133,129,267,390)),
               (32,(132,129,267,390)),(33,(134,155,267,326)),(34,(109,474,299,720))]:
    vectors[n]=lines(n)
    doc[n-1].get_pixmap(clip=pdf.Rect(clip),dpi=432).save(office_dir/f"P{n}.png")
match(31,[249,144.81,174,144.81])
unit=10600/75
match(33,[183.84,306.45,249.72,306.45])
assert abs(65.88*unit-9300)<20
office_rows=[]
for level,(page,outer,inner,tower) in enumerate([
        (31,(160.56,266.97,237.93),(173.28,497.25,336.69),(182.4,186.93,237.93)),
        (31,(699.36,337.17,237.93),(712.08,497.25,337.89),(721.32,186.93,237.93)),
        (32,(160.56,237.93,596.01),(173.28,283.17,250.65),(182.4,186.93,250.65)),
        (32,(738,335.25,237.93),(750.72,464.73,336.69),(759.84,186.93,237.93))],2):
    coords=[match(page,[x,y,x,v]) for x,y,v in (outer,inner,tower)]
    a,b,c=[line[0] for line in coords]
    offsets=[round(delta*unit,1) for delta in (b-a,c-b,c-a)]
    assert [nominal(mm) for mm in offsets]==[1800,1300,3100]
    office_rows.append(dict(page=page,level=level,lines_pt=coords,offsets_mm=offsets))
match(30,[727.44,186.93,727.44,250.65])
match(30,[718.2,315.09,718.2,250.65])
assert nominal((727.44-718.2)*unit)==1300
match(33,[182.4,186.93,182.4,237.93])
match(34,[139.2,499.53,243.96,499.53])
for y in (548.37,579.21,609.93,640.77,671.49):
    match(34,[190.08,y,139.2,y])
office=dict(sha256=digest,mm_per_pt=unit,levels=office_rows,
            offsets_order=["wing_to_middle","middle_to_tower","wing_to_tower"],
            nominal_mm=[nominal(v) for v in office_rows[0]["offsets_mm"]])
(office_dir/"office.json").write_text(json.dumps(office,indent=2),"utf8")

