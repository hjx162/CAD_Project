"""复开网格与原始总图对位。运行于项目虚拟环境。"""
import json, hashlib, math, sys
from pathlib import Path
import pymupdf as pdf
from shapely import Polygon, union_all
from PIL import Image, ImageDraw, ImageFont

root=Path('model_v1')
e=root/'01_evidence/G3_3'
portals='--g37' in sys.argv
latest=portals or '--g36' in sys.argv
office=latest or '--g35' in sys.argv
current=office or '--g34' in sys.argv
revision='G3_7' if portals else 'G3_6' if latest else 'G3_5' if office else 'G3_4' if current else 'G3_3'
review=root/'04_review'/revision
s=json.loads((e/'geometry.json').read_text())
m=json.loads((root/'03_build'/('exterior_mesh_'+revision.lower().replace('_','')+'.json')).read_text())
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
if office:
    evidence=json.loads((root/'01_evidence/G3_5/office.json').read_text())
    assert evidence['sha256']==s['source']
    from shapely.geometry import LineString
    levels=[]
    for i,z in enumerate([-150,5000,9350,13700,18050],1):
        g=f'O02_L0{i}_'
        faces=top(g+'wall',z)
        footprint=max(getattr(faces,'geoms',[faces]),key=lambda p:p.area)
        panel=top(g+'panel',max(z,0))
        def edge(shape,y):
            return shape.intersection(LineString([(-20000,y),(0,y)])).bounds[0]
        left=edge(panel,55000)
        mid=edge(footprint,25000)
        wing=edge(footprint,43500)
        assert left-mid==1300 and left==-9450
        if i in (2,3,5):
            assert [mid-wing,left-mid,left-wing]==evidence['nominal_mm']
            assert edge(footprint,10000)==wing
        else:
            assert mid==wing
        # 另查塔楼外所有装饰，不允许重新补平。分缝厚度另计。
        outer=min(x for name in m if name.startswith(g) for t in m[name] for x,y,_ in t if y>51000)
        assert outer>=left-20
        levels.append(dict(level=i,tower=left,middle=mid,side_wall=wing,min_x_at_tower=outer))
        if i==2:
            plan=footprint.union(panel)
    assert min(p[0] for name in m if name.startswith('O02_Core_') for t in m[name] for p in t)>=-9470
    stats['office_mm']=levels
    print(levels)
    # 按发达路正视方向布置平面。纵向放大以便阅读尺寸。
    im=Image.new('RGB',(1800,760),'#f4f7f8')
    pen=ImageDraw.Draw(im)
    def label(x,y,txt,size=30,color='#173747',anchor='mm'):
        pen.text((x,y),txt,fill=color,font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',size),anchor=anchor)
    label(64,64,'办公楼二层   /   发达路一侧的墙面进深',43,anchor='lm')
    label(1735,64,'G3.6     ·     P31 平面核对',28,'#427078','rm')
    def loc(x,y):
        return (90+(57600-y)*.028,220+(-9450-x)*.09)
    from shapely import get_parts
    for p in get_parts(plan.intersection(box(-15000,0,-8000,57600))):
        pen.polygon([loc(*q) for q in p.exterior.coords],fill='#d9e4ea')
    for a,b,x,color,txt in [(57600,50500,-9450,'#b05227','左端塔楼'),(50500,36550,-12550,'#126864','左翼幕墙'),
                             (36550,13840,-10750,'#205c9a','中间内凹玻璃'),(13840,0,-12550,'#126864','右翼幕墙')]:
        pen.line([loc(x,a),loc(x,b)],color,10)
        label(*loc(x+490,(a+b)/2),txt,29,color)
    for y,x1,x2 in [(50500,-9450,-12550),(36550,-12550,-10750),(13840,-10750,-12550)]:
        pen.line([loc(x1,y),loc(x2,y)],'#355264',5)
    for y,a,b in [(220,275,1040),(337,160,680),(499,130,1370)]:
        for x in range(a,b,20):pen.line((x,y,x+9,y),'#79909d',2)
    for x,y,u,txt in [(155,220,499,'3.1 m'),(758,220,337,'1.3 m'),(1040,337,499,'1.8 m')]:
        pen.line((x,y,x,u),'#173747',3)
        for k in (y,u):pen.line((x-10,k,x+10,k),'#173747',3)
        label(x+18,(y+u)/2,txt,30,anchor='lm')
    label(900,582,'↑   从发达路望向办公楼',34)
    label(900,687,'取复开模型二层墙体和塔楼饰面基准线，进深方向放大显示。尺寸不含窗框、分缝及雨棚。',27,'#45636c')
    im.save(review/'office_plan.png')
if latest:
    folder=root/'01_evidence/G3_6'
    signs=json.loads((folder/'signs.json').read_text())
    report=json.loads((folder/'audit.json').read_text())
    assert signs['sha256']==report['sha256']==s['source']
    anchors={'F01_Logo':(117215,1,7550),'O02_Logo':(-9450,-1,11000),
             'G03_Name':(-25305,-1,None),'G04_Name':(135120,1,None)}
    stats['signs']={}
    for group,(wall_x,side,width) in anchors.items():
        vertices=[p for key in m if key.startswith(group+'_') for tri in m[key] for p in tri]
        x,y,z=zip(*vertices)
        assert min((v-wall_x)*side for v in x)==0
        supports={'F01_Logo':['F01_Roof_wall','F01_L04_wall'],'O02_Logo':['O02_Core_wall'],
                  'G03_Name':['G03_Plaque_alu'],'G04_Name':['G04_Plaque_stone']}
        backing=union_all([surface(key,0,wall_x) for key in supports[group]])
        base=union_all([surface(key,0,wall_x) for key in m if key.startswith(group+'_')])
        assert base.area>0 and base.difference(backing).area<1,(group,base.difference(backing).area)
        if width:
            assert abs(max(y)-min(y)-width)<1 and max((v-wall_x)*side for v in x)==125
            assert min(z)>(24600 if side==-1 else 20995) and max(z)<(28300 if side==-1 else 23300)
            icon=[p[1]*side for tri in m[group+'_emblem'] for p in tri]
            label=[p[1]*side for tri in m[group+'_brand'] for p in tri]
            assert max(icon)<min(label)
        stats['signs'][group]=dict(width_mm=max(y)-min(y),height_mm=max(z)-min(z),z_mm=[min(z),max(z)])
    for layer in signs['layers']:
        key=layer['group']+'_'+layer['material']
        for x in set(v['x']+v['dx'] for v in layer['solids']):
            rings=[v['rings'] for v in layer['solids'] if v['x']+v['dx']==x]
            target=union_all([Polygon(r[0],r[1:]) for r in rings])
            delta=surface(key,0,x).symmetric_difference(target).area
            assert delta<1,(key,x,delta)
    badges=top('SITE_EV_charge',-96)
    assert len(badges.geoms)==9 and badges.intersection(grass.union(line)).area<1
    assert top('G03_Plaque_stone',1995).area==10000000
    assert top('G04_Plaque_stone',1995).area==6000000
    for i,z in enumerate((9000,13700,18400),2):
        assert top(f'F01_L0{i}_alu',z).covers(box(77900,57600,83900,58600))
    stats.update(charging_bays=9,north_platforms=3)
    print(stats['signs'])
if portals:
    folder=root/'01_evidence'/revision
    schedule=json.loads((folder/'doors.json').read_text('utf8'))
    checked=json.loads((folder/'checked.json').read_text())
    assert schedule['sha256']==s['source'] and len(checked)==len(schedule['doors'])==10
    stats['doors']={}
    for d in schedule['doors']:
        key=d['id']
        x,y,z=d['x'],d['y'],d['z']
        left,right=y-d['width']/2,y+d['width']/2
        assert checked[key]['leaves']==2 and checked[key]['bottom']==z
        opening=box(left,z,right,z+d['height'])
        wall=surface(d['host']+'_wall',0,x)
        assert wall.intersection(opening).area<1
        assert wall.covers(box(left-30,z+1,left,z+d['height']-1))
        assert wall.covers(box(right,z+1,right+30,z+d['height']-1))
        vertices=[v for t in m[key+'_frame'] for v in t]
        bounds=[min(v[1] for v in vertices),min(v[2] for v in vertices),
                max(v[1] for v in vertices),max(v[2] for v in vertices)]
        assert tuple(bounds)==opening.bounds,key
        if d['deck']:
            deck='LINK_Deck'+str(d['deck'])+'_wall'
            edge=surface(deck,0,x)
            assert edge.covers(box(left,z-10,right,z))
            for index in (0,1):
                rail=surface('LINK_Rail'+str(d['deck'])+'_'+str(index)+'_glass',0,x)
                assert not rail.is_empty and rail.distance(opening)>0
        else:
            assert top(key+'_alu',0).area>0
        stats['doors'][key]=dict(frame_yz=bounds,leaf_count=2,deck=d['deck'])
    print('verified doors',len(stats['doors']))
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

