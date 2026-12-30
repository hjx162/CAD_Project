"""华易航 G3。基于 G2 标注尺寸，以下立面分格与铺装为图示近似，单位 mm。"""
from pathlib import Path
import json
from collections import defaultdict

root=Path("model_v1")
model=json.loads((root/"02_data/model.json").read_text("utf8"))
colors=dict(wall="e7e9e9",glass="476480",metal="364855",alu="bbc6cd",blue="304969",
            road="818991",line="fffdf0",grass="85aa68",paving="c7ccca",dark="687786",wood="ae8662")
layers=defaultdict(list)
survey=json.loads((root/"01_evidence/G3_3/geometry.json").read_text())
office=json.loads((root/"01_evidence/G3_5/office.json").read_text())
assert office["sha256"]==survey["source"]
wing=-12550
recess,step,total=office["nominal_mm"]
middle=wing+recess
tower=middle+step
assert tower==wing+total==-9450
colors["panel"]="788fa7"
extra=json.loads((root/"01_evidence/G3_6/audit.json").read_text())
assert extra["sha256"]==survey["source"] and extra["pages"]==49
colors.update(stone="babac0",charge="208078")
gates={"G03_Gate":(-25270,250,13400,3600),"G04_Gate":(131450,54040,8000,3800)}

def prism(group,material,points,z,h,rise=0):
    layers[group,material].append([points,z,h,rise])

def box(group,material,x,y,u,v,z,h):
    assert u>x and v>y and h>0
    prism(group,material,[(x,y),(u,y),(u,v),(x,v)],z,h)

for item in model["parts"]:
    name=item["id"]
    if name in gates:
        x,y,w,h=gates[name]
        box(name,"wall",x,y,x+4000,y+w,-150,h+150)
        continue
    if name.startswith("SITE_") and name!="SITE_Base":
        continue
    mat="paving" if name=="SITE_Base" else "glass" if "Rail" in name else "wall"
    points=item["xy"]
    if name=="SITE_Base":
        points=survey["site"]
    if name=="O02_Roof":
        points=[(x,50500 if y==48600 else y) for x,y in points]
        for (x,y),(u,v) in zip(points,points[1:]+points[:1]):
            box(name,"wall",min(x,u)-65,min(y,v)-65,max(x,u)+65,max(y,v)+65,22400,900)
        # P33 两个 2% 坡面共用斜线，面顶按两向投影统一。
        prism(name,"alu",[(-12550,0),(7250,19800),(-150,19800),(-150,57600),
                          (-9350,57600),(-9350,50500),(-12550,50500)],22796,50,-396)
        prism(name,"paving",[(-12550,0),(14450,0),(14450,19800),(7250,19800)],22796,50,-396)
        continue
    if name=="O02_Core":
        points=[(tower,42800),(-150,42800),(-150,57600),(tower,57600)]
    if name=="F01_Roof":
        for (x,y),(u,v) in zip(points,points[1:]+points[:1]):
            box(name,"wall",min(x,u)-65,min(y,v)-65,max(x,u)+65,max(y,v)+65,22600,700)
        prism(name,"alu",points,22600,40)
        continue
    if name in ("O02_L02","O02_L03","O02_L05"):
        points=[(x,50500 if y==48600 else y) for x,y in points]
    if name in ("O02_L02","O02_L03","O02_L05"):
        points.extend([(-12550,36550),(-10750,36550),(-10750,13840),(-12550,13840)])
    if name=="O02_L04":
        points=[(max(x,-10750),max(y,1800)) for x,y in points]
    base=item["z"]
    if name=="O02_Core":
        base=22400
    if name.startswith("F01_Core"):
        base=22640
    prism(name,mat,points,base,item["z"]+item["height"]-base,item["rise"])

# 平面轴向为面外法向，a、b 为沿立面的起止坐标。
def strip(group,face,plane,a,b,z,h,mat,depth=80,offset=0):
    sign=1 if face in "NE" else -1
    lo,hi=sorted([plane+sign*offset,plane+sign*(offset+depth)])
    if face in "NS":
        box(group,mat,a,lo,b,hi,z,h)
    else:
        box(group,mat,lo,a,hi,b,z,h)

def window(group,face,plane,a,b,z,h,pitch=1500):
    strip(group,face,plane,a,b,z,h,"glass")
    count=max(1,round((b-a)/pitch))
    bars=[a+(b-a-65)*i/count for i in range(count+1)]
    if group.startswith("O02") and face=="W":
        bars=[a]+[v-32 for v in survey["mullions"] if a+90<v<b-90]+[b-65]
    for t in bars:
        strip(group,face,plane,t,t+65,z,h,"metal",42,80)
    for level in [z,z+h-75]:
        strip(group,face,plane,a,b,level,75,"metal",42,80)

audit=json.loads((root/"01_evidence/source/bands.json").read_text())
assert audit["sha256"]==json.loads((root/"00_input/manifest.json").read_text("utf8"))["sha256"]
factory=json.loads((root/"01_evidence/G3_4/factory.json").read_text())
assert factory["sha256"]==audit["sha256"]
rear=114150
east=rear+factory["projection"]
soffit=factory["soffit"]
assert east==117150
def joint(g,z,start):
    # 由条窗下方的分缝转过端面，沿后墙延伸，在竖窗处断开。
    for face,plane,a,b in [("E",east,start,50500),("N",50500,rear,east),
                           ("E",rear,50500,54800),("E",rear,56300,57600)]:
        strip(g,face,plane,a,b,z-24,48,"metal",22)

for i,(z,band_height) in enumerate(audit["bands"],1):
    g=f"F01_L0{i}"
    if i==1:
        box(g,"wall",rear,0,east,50500,soffit,9000-soffit)
    else:
        row=factory["rows"][i-2]
        assert row["level"]==i and row["seam"]+row["extension"]==z
        for face,plane,a,b in [("E",east,0,row["split"]),("S",0,east-factory["south_length"],east)]:
            window(g,face,plane,a,b,row["seam"],row["extension"],1200)
        joint(g,row["seam"],row["split"])
    window(g,"S",0,33200,east,z,band_height,1200)
    window(g,"E",east,0,50500,z,band_height,1200)
    window(g,"N",50500,rear,east,z,band_height,1500)
    if i==1:
        window(g,"N",57600,10750,103150,z,1500,1200)
    else:
        window(g,"N",57600,10750,75550,z,1500,1200)
        window(g,"N",57600,86350,103150,z-900,2400,1200)
        strip(g,"N",57600,86350,103150,z-35,70,"metal",42,80)
        level=z-1000
        window(g,"N",57600,78900,82900,level,3000,1300)
        box(g,"alu",77900,57600,83900,58600,level-170,170)
        box(g,"metal",77900,58550,83900,58600,level+1020,60)
        for dx in range(77900,83900,150):
            box(g,"dark",dx,58550,dx+26,58600,level,1020)
        for dx in (77900,83850):
            box(g,"metal",dx,57600,dx+50,58550,level+1020,60)
        if i==4: box(g,"alu",77900,57600,83900,58700,level+3350,160)
    window(g,"W",25200,800,8900,z,1500)
    window(g,"S",30400,1900,23800,z,1500)
    strip(g,"S",0,32500,east,z+band_height,95,"alu",180)
    strip(g,"E",east,0,50500,z+band_height,95,"alu",180)
for face,plane,a in [("S",0,26600),("N",57600,1400),("N",57600,105800)]:
    for i,(z,top) in enumerate([(2500,9000),(9000,13700),(13700,18400),(18400,22600),(22600,26100)],1):
        window(f"F01_L0{i}" if i<5 else "F01_Roof",face,plane,a,a+1370,z,top-z)
g="F01_L01"
for a,b in [(49000,75000),(88100,94100),(96500,102500)]:
    window(g,"S",0,a,b,1250,2000,1200)
for a,b in [(20200,27600),(40200,64600)]:
    window(g,"N",57600,a,b,1250,2000)
for i,(bottom,top) in enumerate([(1000,9000),(9000,13700),(13700,18400),(18400,22600),(22600,25100)],1):
    group=f"F01_L0{i}" if i<5 else "F01_Roof"
    window(group,"E",rear,54800,56300,bottom,top-bottom)
    for level in range(bottom+1100,top-300,1100):
        strip(group,"E",rear,54800,56300,level,46,"metal",42,80)
for a,b in [(50500,54800),(56300,57600)]:
    strip("F01_Roof","E",rear,a,b,23276,48,"metal",92)
window(g,"E",rear,20300,37100,1000,2000,1200)
for a in (12400,41200):
    strip(g,"E",rear,a,a+4000,0,soffit,"dark")
    for level in range(250,soffit,250):
        strip(g,"E",rear,a,a+4000,level,30,"alu",30,80)
    window(g,"E",rear,a+4500,a+6000,0,3000,750)
for face,plane,a in [("S",0,40600),("S",0,78400),("N",57600,13100)]:
    strip(g,face,plane,a,a+4300,0,4650,"dark")
    for level in range(300,4600,310):
        strip(g,face,plane,a,a+4300,level,40,"alu",30,80)
    strip(g,face,plane,a-300,a+4600,4700,150,"alu",1150)
for x in (33100,38900,83100,104100):
    window(g,"S",0,x,x+1100,0,2600)
    strip(g,"S",0,x-450,x+1550,2950,140,"alu",900)

# 办公幕墙按各层独立分组，四层内收。
for i,(z,top) in enumerate(zip([0,5000,9350,13700,18050],[5000,9350,13700,18050,22400]),1):
    g=f"O02_L0{i}"
    west,south=(middle,1800) if i in (1,4) else (wing,0)
    ends=48600 if i in (1,4) else 50500
    front=[("W",west,south,ends)]
    if i in (2,3,5):
        front=[("W",west,south,13840),("W",middle,13840,36550),("W",west,36550,ends)]
    for face,plane,a,b in front+[("S",south,west,14450),
                           ("E",14450,south,9500),("E",14450,14700,19800)]:
        window(g,face,plane,a,b,z,top-z)
        if face=="W" and a==13840 and i==2:
            strip(g,face,plane,a,b,top-160,160,"alu",90,125)
        else:
            strip(g,face,plane,a,b,top-1000,1000,"wall",155,125)
        strip(g,face,plane,a,b,z+1050,75,"alu",50,122)
    # P34 5–1 轴，楼梯间竖窗与办公翼窄窗在不同进深。
    for x,w in [(12650,900),(7850,900),(3250,1500)]:
        window(g,"N",19800,x,x+w,z if i>1 else 1300,3350 if i>1 else 2700)
    window(g,"N",57600,-2550,-850,z,top-z,2000)
    for level in range(z+1100,top-200,1100):
        strip(g,"N",57600,-2550,-850,level,46,"metal",42,80)
    # P30–34 塔楼外饰贴在后墙上。仅在转角回折，保留幕墙前的错位。
    box(g,"panel",tower,ends,-9350,57600,z,top-z)
    for y in range(50400,57600,1440):
        if y>=ends-100:
            strip(g,"W",tower,max(ends,y),max(ends,y)+28,z,top-z,"metal",15)
    strip(g,"W",tower,ends,57600,top-1018,36,"metal",16)
    window(g,"N",ends,west,tower,z,top-z)
    strip(g,"N",ends,west,tower,top-1000,1000,"wall",155,125)
    if i==4:
        # 四层内退，外沿只保留三层顶的阳台护栏。
        window(g,"W",wing,0,50500,z,1250)
        window(g,"N",50500,wing,tower,z,1250)
        window(g,"S",0,wing,14450,z,1250)
    if i in (2,3,5):
        if i!=3: strip(g,"W",-10750,13840,36550,z+80,150,"wood",1650,125)
        for y in (13840,36430):
            strip(g,"W",-10750,y,y+120,z+80,top-z-1080,"wall",1680,125)
# P31 入口雨棚、P34 屋顶幕墙收边。
box("O02_L01","metal",-14350,13840,-10750,36550,4120,220)
box("O02_L01","alu",-14350,13840,-10750,36550,4340,80)
window("O02_Roof","W",-12550,0,50500,23300,1300)
window("O02_Roof","S",0,-12550,14450,23300,1300)
window("O02_Roof","N",50500,wing,tower,23300,1300)
window("O02_Core","N",57600,-2550,-850,22400,4300,2000)
for level in range(23500,26700,1100):
    strip("O02_Core","N",57600,-2550,-850,level,46,"metal",42,80)
for y in range(43200,57600,1440):
    strip("O02_Core","W",tower,y,y+28,22400,5900,"dark",15)
for y in (19900,21900,23900,25900,27900):
    strip("O02_L01","W",-10750,y,y+100,0,3500,"alu",100,135)
strip("O02_L01","W",-10750,19900,28000,3440,100,"alu",120,130)
for x in (14450,25020):
    for y in (9600,14420):
        box("LINK_Deck1","metal",x,y,x+180,y+180,0,4750)

# 屋顶栏杆和光伏区域。
for face,plane,a,b in [("S",0,29000,104000),("E",east,0,50500),("N",50500,rear,east),("N",57600,19500,104000)]:
    strip("F01_Roof",face,plane,a,b,24500,100,"metal")
    corner=face=="E" or plane==50500
    for t in range(a,b,160 if corner else 1100):
        strip("F01_Roof",face,plane,t,min(t+(28 if corner else 60),b),23300,1200,"dark")
# 光伏板在主坡面上按 3% 随坡布置，板数仅示意。
(x0,y0),(x1,y1)=survey["pv"]
for col in range(14):
    for row in range(6):
        width=(x1-x0)/14
        height=(y1-y0)/6
        a,b=x0+col*width,y0+row*height
        points=[(a,b),(a+width-60,b),(a+width-60,b+height-60),(a,b+height-60)]
        prism("F01_Roof","blue",points,22640+.03*(b-100),120,0.03*(height-60))
for a in range(8200,12200,1350):
    for b in range(2200,11700,1600):
        prism("O02_Roof","blue",[(a,b),(a+1280,b),(a+1280,b+1520),(a,b+1520)],
              22846-.02*b,130,-30.4)
# P33 办公屋面采光构件外框，内部网格为示意。
box("O02_Roof","alu",-10150,20550,-3250,30400,22450,850)
box("O02_Roof","glass",-10150,20550,-3250,30400,23300,130)
box("O02_Roof","wall",-850,12700,2450,19800,22450,1200)
box("O02_Roof","alu",5350,12700,6550,14700,22450,1750)
for x in range(-10150,-3250,1150):
    box("O02_Roof","alu",x,20550,x+65,30400,23430,60)
for y in range(20550,30400,1640):
    box("O02_Roof","alu",-10150,y,-3250,y+65,23430,60)
(x0,y0),(x1,y1)=survey["steel"]
for y in range(y0,y1,600):
    prism("F01_Roof","dark",[(x0,y),(x1,y),(x1,min(y+588,y1)),(x0,min(y+588,y1))],
          23700,110,-.10*(x1-x0))

for g,(x,y,w,h) in gates.items():
    main=g=="G03_Gate"
    left,back,right,front=survey["canopies"][0 if main else 1]["overhang"]
    if main:
        box(g,"alu",x-front,y-right,x+4000+back,y+w+left,3000,200)
        window(g,"W",x,y,y+w,2200,790,900)
        window(g,"W",x,y+w-4500,y+w,0,2200,900)
        window(g,"E",x+4000,y+250,y+w-250,850,1900,1200)
        window(g,"N",y+w,x+300,x+3700,850,1950)
    else:
        box(g,"alu",x-back,y-left,x+4000+front,y+w+right,3300,200)
        window(g,"E",x+4000,y+1000,y+2000,900,1700)
        window(g,"E",x+4000,y+6400,y+7500,0,2550)
        for t in (0,2200):
            window(g,"W",x,y+t+50,y+t+1850,900,1500,900)
        window(g,"S",y,x+400,x+3400,900,1500)
    face="N" if main else "E"
    if main:
        strip(g,face,y+w,x+1350,x+2650,0,2750,"metal",140)
        strip(g,face,y+w,x+1430,x+2570,70,2590,"glass",20,140)

for mat,height in [("road",30),("grass",145)]:
    for ring in survey[mat]:
        prism("SITE_"+mat,mat,ring,-150,height)

def parking(x,y,count,vertical=False,pitch=2400,length=5300):
    for i in range(count+1):
        offset=i*pitch
        if vertical:
            box("SITE_line","line",x,y+offset,x+length,y+offset+75,-150,50)
        else:
            box("SITE_line","line",x+offset,y,x+offset+75,y+length,-150,50)
# 南排留出三段两米绿岛，东侧两组车位在厂房一侧。
for x in (-20250,18280,56280,94330):
    parking(x,-11950,15,pitch=2390,length=5200)
parking(-26050,45100,9,True,pitch=2380)
parking(131660,5650,11,True,pitch=2380,length=5200)
parking(114700,0,5,True)
parking(114700,48050,4,True)
parking(108750,57880,2,False,pitch=2900,length=2250)
for x in (20500,86600):
    parking(x,58900,2,False,pitch=5800,length=2400)
for x in (130300,134930):
    parking(x,-12000,20,True,pitch=866,length=1980)
# P20 闪电符号的坐标，标线不代表充电桩施工点。
for x,y in extra["ev_mm"]:
    box("SITE_EV","charge",x-450,y-530,x+450,y+530,-120,24)
    prism("SITE_EV","line",[(x+i,y+j) for i,j in
          [(-30,410),(240,410),(40,55),(260,55),(-180,-410),(-60,-80),(-265,-80)]],-96,10)
# P20 两处厂牌，长度以 P35/36 标注为准。
box("G03_Plaque","stone",-25270,28550,-24270,38550,-5,2000)
strip("G03_Plaque","W",-25270,28550,37550,515,1200,"alu",35)
box("G04_Plaque","stone",134120,33010,135120,39010,-5,2000)
# 围墙随红线偏角变化，开口向内转接到厂牌或门卫。
sw,se,ne,nw=survey["site"]
for (a,b),(c,d) in [(sw,se),(nw,ne)]:
    prism("SITE_Fence","alu",[(a,b),(c,d),(c,d-160 if b>0 else d+160),(a,b-160 if b>0 else b+160)],-150,2000)
for (a,b),(c,d),low,high in [(sw,nw,250,38550),(se,ne,33010,62040)]:
    def edge(y):
        return a+(c-a)*(y-b)/(d-b)+(130 if a<0 else -130)
    for start,end in [(b,low),(high,d)]:
        for z in (-50,1750):
            prism("SITE_Fence","metal",[(edge(start),start),(edge(start)+60,start),(edge(end)+60,end),(edge(end),end)],z,40)
        for k in range(round(start),round(end)-40,4200):
            box("SITE_Fence","metal",edge(k),k,edge(k)+60,k+40,-150,2000)
            for y in range(k+120,min(k+4150,round(end)-20),120):
                box("SITE_Fence","dark",edge(y),y,edge(y)+40,y+20,-10,1760)
    for y,target in [(low,-25270 if a<0 else 135120),(high,-25270 if a<0 else 135450)]:
        x,u=sorted((edge(y),target))
        for z in (-50,1750):
            box("SITE_Fence","metal",x,y-25,u,y+25,z,40)
        for i in range(round(x)+40,round(u)-20,120):
            box("SITE_Fence","dark",i,y-20,i+20,y+20,-10,1760)
signs=json.loads((root/"01_evidence/G3_6/signs.json").read_text())
assert signs['sha256']==survey['source']
colors.update(silver="dce1ee",brand="1b399c",emblem="2346a1",white="ffffff")
# 屋面女儿墙较下部墙面凸出65mm，补齐标识所在墙带。
strip("F01_L04","E",east,0,50500,21000,1600,"wall",65)
openings=json.loads((root/"01_evidence/G3_7/doors.json").read_text("utf8"))
assert openings['sha256']==survey['source']
colors.update(door="477d92",frame="293e4c",grip="e0e4e3")
def portal(d):
    x,y,z=d['x'],d['y'],d['z']
    g=d['id']
    w,h,l=d['width']//2,d['height'],d['leaf']
    def member(mat,t,u,a,b,c,e):
        p,q=sorted((x+t*d['inward'],x+u*d['inward']))
        box(g,mat,p,y+a,q,y+b,z+c,e-c)
    # 双扇门、外框、上亮、门扇边框、踢板及拉手，门洞由 FreeCAD 切出。
    if d['deck']==0:
        member('alu',-1000,0,-w-250,w+250,-150,0)
    for a,b in [(-w,-w+60),(w-60,w)]:
        member('frame',60,195,a,b,0,h)
    member('frame',60,195,-w+60,w-60,h-65,h)
    if h>l:
        member('frame',60,195,-w+60,w-60,l-65,l)
        member('frame',85,160,-25,25,l,h-65)
        for a,b in [(-w+60,-25),(25,w-60)]:
            member('glass',100,128,a,b,l,h-65)
    for a,b in [(-w+63,-3),(3,w-63)]:
        for u,v in [(a,a+50),(b-50,b)]:
            member('frame',80,150,u,v,0,l-68)
        member('frame',80,150,a+50,b-50,0,150)
        member('frame',80,150,a+50,b-50,l-128,l-68)
        member('door',105,131,a+50,b-50,150,l-128)
        center=95 if a>0 else -95
        member('grip',-15,16,center-18,center+18,820,1500)
        for low in (850,1440):
            member('grip',16,105,center-15,center+15,low,low+30)
for d in openings['doors']: portal(d)
output=dict(ridge=survey["ridge"],roof_slope=0.03,unit="mm",revision="G3.7",colors=colors,doors=openings['doors'],
            layers=[dict(group=g,material=m,solids=solids) for (g,m),solids in layers.items()]+signs["layers"])
(root/"02_data/exterior_g37.json").write_text(json.dumps(output,ensure_ascii=True),"utf8")
print(len(layers),sum(map(len,layers.values())))


