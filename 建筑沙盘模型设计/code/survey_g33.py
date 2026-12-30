"""用原始 PDF 路径复核 G3.3。场地坐标单位 m，输出给 FreeCAD 的坐标为 mm。"""
import csv
import hashlib
import json
from pathlib import Path
import pymupdf as pdf
from shapely import Polygon, union_all, box, get_parts, set_precision
from shapely.ops import split
from shapely.geometry import LineString

root=Path("model_v1")
out=root/"01_evidence/G3_3"
out.mkdir(parents=True,exist_ok=True)
source,=Path("material").glob("*.pdf")
digest=hashlib.sha256(source.read_bytes()).hexdigest()
assert digest==json.loads((root/"00_input/manifest.json").read_text("utf8"))["sha256"]
doc=pdf.open(source)
paths={n:doc[n-1].get_drawings() for n in (16,17,20,26,31,32,33,34,35,36)}
clips={26:(525,300,993,610),31:(119,202,279,606),32:(110,217,258,604),33:(102,155,368,625),
       34:(82,447,560,752),35:(394,35,1042,470),36:(115,109,960,608)}
for n,rect in clips.items():
    doc[n-1].get_pixmap(clip=pdf.Rect(rect),dpi=432).save(out/f"P{n}.png")

def lines(n):
    return [(a.x,a.y,b.x,b.y) for path in paths[n] for t,*pts in path["items"]
            if t=="l" for a,b in [pts]]

# 第20页边线可能拆成数段，因此核读两端而非依赖路径序号。
def anchor(n,x,y):
    pt=min((pt for row in lines(n) for pt in [complex(*row[:2]),complex(*row[2:])]),
           key=lambda pt:abs(pt-complex(x,y)))
    assert abs(pt-complex(x,y))<.02
    return pt

def frame(n,start,end):
    origin=anchor(n,*start)
    axis=anchor(n,*end)-origin
    def transform(point):
        v=(complex(*point)-origin)*167.04/axis
        return v.real-29.4,-v.imag-12.7
    return transform

site=frame(20,(441.12,648.69),(810.84,354.45))
plan=frame(17,(288.861,683.027),(686.259,366.837))
assert doc[15].get_image_info()[0]["bbox"]==doc[16].get_image_info()[0]["bbox"]
boundary=Polygon([site(p) for p in [(441.12,648.69),(810.84,354.45),(673.56,175.41),(303.24,469.41)]])
def masks(n):
    polys=[]
    for path in paths[n]:
        fill=path["fill"]
        if not fill or path["items"][0][0]!="l":
            continue
        if n==17 and not (.44<fill[0]<.45 and .71<fill[1]<.73):
            continue
        if n==16 and fill!=(1.,0.,0.):
            continue
        points=[plan(e[1]) for e in path["items"]]+[plan(path["items"][-1][2])]
        poly=Polygon(points)
        assert poly.is_valid
        polys.append(poly)
    assert len(polys)=={16:227,17:34}[n]
    return union_all(polys,grid_size=.01)

green=masks(17)
fire=masks(16)
print(len(green.geoms),[(k.area,len(k.interiors)) for k in get_parts(fire)])
assert len(green.geoms)==13 and sum(len(k.interiors) for k in get_parts(fire))==1
gate3=box(-25.27,.25,-21.27,13.65)
gate4=box(131.45,54.04,135.45,62.04)
# 投影微差在红线处裁切，保留地块内的孔洞。
model=json.loads((root/"02_data/model.json").read_text("utf8"))
ground=union_all([Polygon([(x/1000,y/1000) for x,y in part["xy"]])
                  for part in model["parts"] if part["id"] in ("F01_L01","O02_L01")]+[gate3,gate4])
grass=set_precision(green.intersection(boundary).difference(ground),.01)
# P16 标示消防通行带；用 P20 的铺装边界补足主车道和入口。
paving=union_all([fire,box(-20.27,-6.7,130.32,-1.2),box(-20.75,61.35,129.71,66.85),
                  box(-20.75,-6.7,-14.37,61.35),box(119.95,-6.7,131.64,61.35),
                  box(-30,15.5,-14.37,27.5),box(123,39.03,140,54.03)])
road=set_precision(set_precision(paving.intersection(boundary).difference(ground),.01),0).difference(set_precision(grass,0))
# 在孔洞中线拆分，保留真实曲折边界，避免为实体塞入有洞的单环。
def rings(shape):
    for poly in get_parts(shape):
        if poly.area<.0001:
            continue
        if poly.interiors:
            x=Polygon(poly.interiors[0]).representative_point().x
            yield from rings(split(poly,LineString([(x,-100),(x,200)])))
        else:
            yield [[round(x*1000,3),round(y*1000,3)] for x,y in list(poly.exterior.coords)[:-1]]

# P34 G-A 立面分格，按 G、A 轴间 55800 校准。过滤密集填充短划线。
grid=sorted({round(x,2) for x,y,u,v in lines(34) if abs(x-u)<.01 and 190<x<549
             and min(y,v)<527<max(y,v) and 3<abs(y-v)<45})
assert len(grid)==32
def station(x):
    return round((57600-(x-139.92)*55800/(534.72-139.92))/10)*10
mullions=sorted(station(x) for x in grid)
def rectangle(n,x,y):
    rect,=[k["rect"] for k in paths[n] if k["items"][0][0]=="re"
           and abs(k["rect"].x0-x)<.02 and abs(k["rect"].y0-y)<.02]
    return list(rect)
canopy=rectangle(31,147.72,336.69)
assert abs((canopy[2]-canopy[0])*55800/394.92-3600)<20
skylight=rectangle(33,178.2,381.21)
measurements=[]
for n,corner,wall,span in [(35,(791.64,106.41),(808.68,119.13,998.28,175.77),13400),
                            (36,(784.08,173.85),(796.8,178.17,910.08,234.81),8000)]:
    roof=rectangle(n,*corner)
    scale=span/(wall[2]-wall[0])
    sides=[round(abs(a-b)*scale/100)*100 for a,b in zip(roof,wall)]
    measurements.append(dict(page=n,rect=roof,overhang=sides))
ridge=next(r for r in lines(26) if abs(r[0]-767.28)<.02 and abs(r[2]-565.92)<.02)
pv=next(k["rect"] for k in paths[26] if abs(k["rect"].x0-572.88)<.1 and abs(k["rect"].width-129.24)<.1)
def roof_xy(x,y):
    return [round((x-163.2)*114150/807.84/50)*50,round((591.21-y)*114150/807.84/50)*50]
steel=rectangle(26,901.68,318.69)
values=dict(entry=canopy,skylight=skylight,source=digest,clips=clips,grid=grid,mullions=mullions,canopies=measurements,
            ridge=[roof_xy(*ridge[:2]),roof_xy(*ridge[2:])],
            pv=[roof_xy(pv.x0,pv.y1),roof_xy(pv.x1,pv.y0)],
            steel=[roof_xy(steel[0],steel[3]),roof_xy(steel[2],steel[1])],
            area_m2=dict(site=boundary.area,green_raw=green.area,grass=grass.area,fire_in_site=fire.intersection(boundary).area,road=road.area),
            site=next(rings(boundary)),grass=list(rings(grass)),road=list(rings(road)),fire=list(rings(fire.intersection(boundary))))
for name,shape in [('grass',grass),('road',road)]:
    assert abs(sum(Polygon(p).area for p in values[name])/1e6-shape.area)<.1
with (out/"green.csv").open("w",encoding="utf-8-sig",newline="") as f:
    writer=csv.writer(f)
    writer.writerow(["按面积排序","图形面积㎡","最小X","最小Y","最大X","最大Y"])
    for i,g in enumerate(sorted(green.geoms,key=lambda g:-g.area),1):
        writer.writerow([i,round(g.area,3),*g.bounds])
(out/"geometry.json").write_text(json.dumps(values,indent=2),"utf8")
print({k:v for k,v in values.items() if k not in ("clips","grid","grass","road","fire")})



