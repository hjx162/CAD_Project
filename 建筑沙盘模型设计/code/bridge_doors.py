"""连廊门洞测量。页码从 1 起。坐标 pt，模型单位 mm。"""
from pathlib import Path
import csv,json,hashlib
import pymupdf as pdf
root=Path('model_v1')
out=root/'01_evidence/G3_7'
out.mkdir(exist_ok=True)
source,=Path('material').glob('*.pdf')
digest=hashlib.sha256(source.read_bytes()).hexdigest()
assert digest==json.loads((root/'00_input/manifest.json').read_text('utf8'))['sha256']
doc=pdf.open(source)
clips={21:(249,462,371,541),22:(249,462,371,541),23:(249,462,371,541),
       24:(249,462,371,541),25:(249,462,371,541),27:(774,465,984,704),
       29:(583,437,764,709),30:(853,462,974,550),31:(321,462,440,551),
       32:(893,462,1015,551),34:(634,93,749,333)}
paths={}
for n,rect in clips.items():
    p=doc[n-1]
    paths[n]=p.get_drawings()
    p.get_pixmap(clip=pdf.Rect(rect),dpi=432 if n!=22 else 180).save(out/f'P{n}.png')
for n,k,r in [(31,3,(856,462,976,551)),(32,4,(321,462,440,551))]:
    doc[n-1].get_pixmap(clip=pdf.Rect(r),dpi=432).save(out/f'P{n}_L{k}.png')

def line(n,x,y,u,v):
    ref=(x,y,u,v)
    def delta(row):return max(abs(a-b) for a,b in zip(row,ref))
    found=min([(*a,*b) for path in paths[n] for kind,*pts in path['items'] if kind=='l' for a,b in [pts]],key=delta)
    assert delta(found)<.02,(n,found,ref)
    return found

# P31 轴向 1400 + 1800 + 2000，中心偏向高 Y 一侧 300 mm。
for y,v in [(530.13,515.97),(515.97,503.25),(503.25,493.41)]:
    line(31,911.04,y,911.04,v)
scale=5000/(529.53-494.13)
assert abs(scale*(515.97-503.25)-1800)<10
def snap(a):return round(a*scale/50)*50
sections=[]
for p in paths[29]:
    for kind,*args in p['items']:
        if kind=='re':
            r=args[0]
            if abs(r.x0-645.36)<.02 and abs(r.x1-655.92)<.02 and r.y0>500:
                sections.append(list(r))
sections.sort(key=lambda v:-v[3])
assert len(sections)==5
drawings=[]
def plan_width(n,x,u,a,b):
    for y in (a,b):line(n,x,y,u,y)
    return snap(b-a)
office_plans=[(30,897.24,902.4,504.69,515.37),(31,352.32,346.08,503.25,515.97),
              (31,891.12,884.88,503.25,515.97),(32,352.32,346.08,503.25,515.97),
              (32,929.76,924.6,504.33,515.01)]
doors=[]
for j,r in enumerate(sections):
    page=[21,22,23,24,25][j]
    sf=snap(r[2]-r[0])
    if j!=1:
        w=plan_width(page,341.52,336.36 if j==0 else 346.8,502.41,512.97)
        assert w==sf==1500
    assert abs((r[3]-r[1])*scale-(3000 if not j else 2300))<20
    a=office_plans[j]
    wo=plan_width(*a)
    assert wo==[1500,1800,1800,1800,1500][j]
    base=[298.53,263.13,232.41,201.57,170.73][j]
    top=[270.21,239.37,208.65,177.81,147.09][j]
    split=[278.73,247.53,216.81,185.97,155.25][j]
    line(34,691.8,base,691.8,top)
    line(34,685.44,split,698.16,split)
    assert snap(698.16-685.44)==1800
    drawings.append(dict(level=j,office_plan=a,office_elevation=[base,split,top],factory_section=r))
    for side in ('O02','F01'):
        office=side=='O02'
        wall=side+'_L0'+str(j+1 if office else max(1,j))
        z=([0,5000,9350,13700,18050] if office else [0,5000,9000,13700,18400])[j]
        # 小体块只建门洞进深，不建楼内房间。门保持关闭。
        doors.append(dict(id=side+'_Door'+str(j),host=wall,deck=j,
            x=14450 if office else 25200,y=12400 if office else 12100,z=z,
            inward=-1 if office else 1,width=wo if office else sf,
            height=snap(base-top) if office else 2300 if j else 3000,
            leaf=snap(base-split) if office else 2300,depth=1200,
            source=f'P{a[0]} / P34' if office else 'P29 section 3-3 / P22 raster' if j==1 else f'P{page} / P29',
            swing=('朝连廊下方' if j==0 else '朝办公楼内' if office else '朝厂房内（推定）' if j==1 else '朝厂房内'),
            note=('P34立面约1800，取分层平面1500' if office and j in (0,4) else
                  'P31二层有重叠弧线，取1800并与P34互证' if office and j==1 else
                  'P22不能辨认开启方向，以P29确认门及尺寸' if not office and j==1 else '按平剖面量取')))
(out/'doors.json').write_text(json.dumps(dict(sha256=digest,scale=scale,records=drawings,doors=doors),
    ensure_ascii=False,indent=2),'utf8')
with (out/'doors.csv').open('w',encoding='utf-8-sig',newline='') as f:
    writer=csv.writer(f)
    writer.writerow('组 楼层组 通行板序号 X Y 门底标高 向内方向X 门洞宽 门洞高 门扇段高 表现进深 来源 开启方向 说明'.split())
    writer.writerows(v.values() for v in doors)
print([(v['id'],v['z'],v['width'],v['height'],v['leaf']) for v in doors])

