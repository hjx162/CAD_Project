"""复开网格与原始总图对位。运行于项目虚拟环境。"""
import json, hashlib, math, sys
from pathlib import Path
import pymupdf as pdf
from shapely import Polygon, union_all
from PIL import Image, ImageDraw, ImageFont

root=Path('model_v1')
e=root/'01_evidence/G3_3'
current='--g34' in sys.argv
revision='G3_4' if current else 'G3_3'
review=root/'04_review'/revision
s=json.loads((e/'geometry.json').read_text())
m=json.loads((root/'03_build'/('exterior_mesh_g34.json' if current else 'exterior_mesh_g33.json')).read_text())
source,=Path('material').glob('*.pdf')
assert hashlib.sha256(source.read_bytes()).hexdigest()==s['source']
def top(key,z):
    return union_all([Polygon([p[:2] for p in t]) for t in m[key] if all(p[2]==z for p in t)])
grass=top('SITE_grass_grass',-5)
road=top('SITE_road_road',-120)
line=top('SITE_line_line',-100)
stats={'grass_m2':grass.area/1e6,'road_m2':road.area/1e6,
       'grass_road_m2':grass.intersection(road).area/1e6,
       'grass_line_m2':grass.intersection(line).area/1e6}
for key,obj in [('road',road),('grass',grass)]:
    stats[key+'_diff_m2']=obj.symmetric_difference(union_all([Polygon(r) for r in s[key]])).area/1e6
gates=[top('G03_Gate_alu',3200),top('G04_Gate_alu',3500)]
stats['gate_mm']=[g.bounds for g in gates]
ys={p[1] for t in m['O02_L05_metal'] for p in t if p[0]<-10000}
stats['grid_missing_mm']=[y for y in s['mullions'] if min(abs(v-y) for v in ys)>33]
for key,axis,lo,hi in [('F01_Roof_dark',0,104350,114450),('O02_Roof_paving',1,0,19800)]:
    def z(a):
        return max(p[2] for t in m[key] for p in t if p[axis]==a and (key.startswith('O') or 19100<=p[1]<=38500))
    stats[key]=(z(hi)-z(lo))/(hi-lo)
print(stats)
assert not stats['grid_missing_mm']
assert stats['gate_mm']==[(-25870,-650,-20370,14850),(131150,53140,136350,63240)]
assert stats['F01_Roof_dark']==-.1 and stats['O02_Roof_paving']==-.02
assert max(stats[k] for k in ('grass_road_m2','grass_line_m2','road_diff_m2','grass_diff_m2'))<.001
if current:
    data=json.loads((root/'01_evidence/G3_4/factory.json').read_text())
    assert data['sha256']==s['source']
    wall=[p for t in m["F01_L01_wall"] for p in t]
    lower=max(x for x,y,z in wall if z<0)
    upper=max(x for x,y,z in wall)
    soffit=min(z for x,y,z in wall if x==upper)
    assert upper-lower==data['projection'] and soffit==data['soffit']
    stats['factory_mm']=dict(lower=lower,upper=upper,depth=upper-lower,soffit=soffit,levels=[])

    def surface(key,axis,value):
        return union_all([Polygon([(p[1-axis],p[2]) for p in t]) for t in m[key]
                          if all(p[axis]==value for p in t)])
    from shapely import box
    for i,(z,height) in enumerate(json.loads((e.parent/'source/bands.json').read_text())['bands'],1):
        group=f'F01_L0{i}_'
        front=surface(group+'glass',0,upper+80)
        side=surface(group+'glass',1,50580)
        expected=box(0,z,50500,z+height)
        if i>1:
            row=data['rows'][i-2]
            h=row['seam']
            expected=expected.union(box(0,h,row['split'],z))
            for axis,value,a,b in [(0,upper+22,row['split'],50500),(1,50522,lower,upper),
                                   (0,lower+22,50500,54800),(0,lower+22,56300,57600)]:
                assert surface(group+'metal',axis,value).covers(box(a,h-24,b,h+24)),(i,axis,value)
        assert front.equals(expected) and side.equals(box(lower,z,upper,z+height)),i
        stats['factory_mm']['levels'].append(dict(level=i,front_area=front.area,return_width=side.bounds[2]-side.bounds[0],
                                               extension=z-front.bounds[1],joint_mm=h if i>1 else None))
    print(stats['factory_mm'])
(root/'01_evidence'/revision/'validation.json').write_text(json.dumps(stats,indent=2),'utf8')

doc=pdf.open(source)
page=doc[19]
axis=complex(369.72,-294.24)
def point(x,y):
    v=complex(441.12,648.69)+complex(x/1000+29.4,-y/1000-12.7)*axis/167.04
    return (v.real,v.imag)
colors=['#126bb1','#09864c','#d25b00','#8426aa']
for geom,color in zip([road,grass,union_all(gates),line],colors):
    rgb=tuple(x/255 for x in bytes.fromhex(color[1:]))
    for part in getattr(geom,'geoms',[geom]):
        shape=page.new_shape()
        for ring in [part.exterior,*part.interiors]:
            shape.draw_polyline([point(*p) for p in ring.coords])
        shape.finish(color=rgb,fill=rgb,fill_opacity=.29,width=.32,even_odd=True)
        shape.commit()
matrix=pdf.Matrix(5,5).prerotate(math.degrees(math.atan2(-axis.imag,axis.real)))
pix=page.get_pixmap(matrix=matrix,clip=pdf.Rect(275,140,845,680))
x,y=pdf.Point(441.12,648.69)*matrix
x,y=round(x-pix.x),round(y-pix.y)
im=Image.frombytes('RGB',(pix.width,pix.height),pix.samples).crop((x-70,y-1210,x+2460,y+70))
canvas=Image.new('RGB',(im.width,im.height+90),'white')
canvas.paste(im,(0,90))
draw=ImageDraw.Draw(canvas)
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',34)
draw.text((42,20),revision.replace('_','.')+'   /   P20 原图与复开模型投影   ·   南侧红线 167.04 m 标定',font=font,fill='#203443')
for i,label in enumerate(['道路','绿地','门卫挑檐','停车线']):
    draw.text((1390+i*275,20),'■ '+label,font=font,fill=colors[i])
canvas.save(review/'overlay.png')
