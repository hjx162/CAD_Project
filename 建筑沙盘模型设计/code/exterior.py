"""华易航 G3。基于 G2 标注尺寸，以下立面分格与铺装为图示近似，单位 mm。"""
from pathlib import Path
import json
from collections import defaultdict

root=Path("model_v1")
model=json.loads((root/"02_data/model.json").read_text("utf8"))
colors=dict(wall="e7e9e9",glass="476480",metal="364855",alu="bbc6cd",blue="304969",
            road="818991",line="fffdf0",grass="85aa68",paving="c7ccca",dark="687786",wood="ae8662")
layers=defaultdict(list)

def prism(group,material,points,z,h,rise=0):
    layers[group,material].append([points,z,h,rise])

def box(group,material,x,y,u,v,z,h):
    assert u>x and v>y and h>0
    prism(group,material,[(x,y),(u,y),(u,v),(x,v)],z,h)

for item in model["parts"]:
    name=item["id"]
    if name.startswith("SITE_") and name!="SITE_Base":
        continue
    mat="paving" if name=="SITE_Base" else "glass" if "Rail" in name else "wall"
    points=item["xy"]
    if name=="F01_Roof":
        for (x,y),(u,v) in zip(points,points[1:]+points[:1]):
            box(name,"wall",min(x,u)-65,min(y,v)-65,max(x,u)+65,max(y,v)+65,22600,700)
        prism(name,"alu",points,22600,40)
        continue
    if name=="O02_L04":
        points=[(max(x,-10750),max(y,1800)) for x,y in points]
    base=item["z"]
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
    for i in range(count+1):
        t=a+(b-a-65)*i/count
        strip(group,face,plane,t,t+65,z,h,"metal",42,80)
    for level in [z,z+h-75]:
        strip(group,face,plane,a,b,level,75,"metal",42,80)

for i,z in enumerate([6200,10100,14800,19500],1):
    g=f"F01_L0{i}"
    east=117150
    if i==1:
        box(g,"wall",114150,0,117150,50500,4300,4700)
    window(g,"S",0,33200,east,z,1550,1200)
    window(g,"E",east,0,50500,z,1550,1200)
    window(g,"N",57600,10600,93400,z,1500)
    window(g,"N",57600,96900,103600,z,1700)
    window(g,"W",25200,800,8900,z,1500)
    window(g,"S",30400,1900,23800,z,1500)
    strip(g,"S",0,32500,east,z+1550,95,"alu",180)
    strip(g,"E",east,0,50500,z+1550,95,"alu",180)
for face,plane,a in [("E",114150,53100),("S",0,26600),("N",57600,1400),("N",57600,105800)]:
    for i,(z,top) in enumerate([(2500,9000),(9000,13700),(13700,18400),(18400,22600),(22600,26100)],1):
        window(f"F01_L0{i}" if i<5 else "F01_Roof",face,plane,a,a+1370,z,top-z)
g="F01_L01"
for a,b in [(49000,75000),(88100,94100),(96500,102500)]:
    window(g,"S",0,a,b,1250,2000,1200)
for a,b in [(20200,27600),(40200,64600)]:
    window(g,"N",57600,a,b,1250,2000)
window(g,"E",114150,20700,38900,1300,2000)
for face,plane,a in [("S",0,40600),("S",0,78400),("E",114150,11800),("E",114150,41000),("N",57600,13100)]:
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
    west,south=(-10750,1800) if i in (1,4) else (-12550,0)
    for face,plane,a,b in [("W",west,south,48600),("S",south,west,14450),
                           ("E",14450,south,9500),("E",14450,14700,19800)]:
        window(g,face,plane,a,b,z,top-z)
        strip(g,face,plane,a,b,top-1000,1000,"wall",155,125)
        strip(g,face,plane,a,b,z+1050,75,"alu",50,122)
    for x in [-7200,-2700,1900,6600,11100]:
        window(g,"N",19800 if x>0 else 57600,x,x+1250,z+950,2450)
    box(g,"alu",-12550,48600,-9350,57600,z,top-z)
    for y in range(49000,57600,1500):
        strip(g,"W",-12550,y,y+44,z,top-z,"dark",22)
    if i in (2,3,5):
        for a,b in [(0,13800),(35200,48600)]:
            box(g,"alu",-13500,a,-12830,b,z,top-z)
            window(g,"W",-13500,a,b,z+140,top-z-1110)
            strip(g,"W",-13500,a,b,top-970,970,"wall",140)
        strip(g,"W",west,13800,35200,z+80,190,"wood",390,125)
        for y in (13800,35100):
            strip(g,"W",west,y,y+120,z+80,top-z-1080,"wall",400,125)
box("O02_L01","metal",-15250,18500,-10880,31000,4120,220)
box("O02_L01","alu",-15250,18500,-10880,31000,4340,80)
box("O02_Core","alu",-12550,48600,-9350,57600,22400,5900)
window("O02_Core","W",-9350,43500,48500,23300,3650)
for y in (19900,21900,23900,25900,27900):
    strip("O02_L01","W",-10750,y,y+100,0,3500,"alu",100,135)
strip("O02_L01","W",-10750,19900,28000,3440,100,"alu",120,130)
for x in (14450,25020):
    for y in (9600,14420):
        box("LINK_Deck1","metal",x,y,x+180,y+180,0,4750)

# 屋顶栏杆和光伏区域。
for face,plane,a,b in [("S",0,29000,104000),("E",117150,0,50000),("N",57600,19500,104000)]:
    strip("F01_Roof",face,plane,a,b,24500,100,"metal")
    for t in range(a,b,1100):
        strip("F01_Roof",face,plane,t,t+60,23300,1200,"dark")
for g,x,y,n,m in [("F01_Roof",59000,2300,14,4),("O02_Roof",8500,2500,3,6)]:
    for col in range(n):
        for row in range(m):
            a,b=x+col*1380,y+row*1650
            base=22640+0.03*b if g=="F01_Roof" else 23300
            box(g,"blue",a,b,a+1290,b+1550,base+50,130)
box("F01_Roof","dark",104500,19700,114000,38900,22640,660)
for x in range(104500,114000,600):
    box("F01_Roof","alu",x,19700,x+470,38900,23300,150)
for g,x,y,w,h in [("G03_Gate",-25300,0,13400,3600),("G04_Gate",131000,53900,8000,3800)]:
    for face,plane in [("W",x),("E",x+4000)]:
        window(g,face,plane,y+280,y+w-280,850,2000)
    for face,plane in [("S",y),("N",y+w)]:
        window(g,face,plane,x+400,x+3600,800,2050)
    box(g,"wall",x-950,y-1100,x+4950,y+w+1100,h,240)

    face="N" if g.startswith("G03") else "S"
    plane=y+w if face=="N" else y
    strip(g,face,plane,x+1350,x+2650,0,2750,"metal",140)
    strip(g,face,plane,x+1430,x+2570,70,2590,"glass",20,140)

# P20 环道、主次出入口及停车分区。车道面共用消防环线。
def patch(mat,x,y,u,v,z=-150,h=30):
    box("SITE_"+mat,mat,x,y,u,v,z,h)
for rect in [(-19300,-7000,129000,-900),(-19300,57800,129000,61900),
             (-19300,-900,-13200,57900),(119000,-900,129000,57900),
             (-28800,16300,-19300,26300),(129000,41700,138100,51700)]:
    patch("road",*rect)
for rect in [(-28800,-12200,-20000,-400),(-28400,27000,-20800,40500),
             (-13200,300,-12700,14700),(-13200,32600,-12700,49500),
             (15000,17000,24200,19000),(23700,19000,24900,29600),
             (300,28500,23700,30100),(17600,-900,35800,0),(49700,-900,75900,0),
             (86500,-900,104000,0),(130000,52300,137300,53500),
             (135500,53500,137300,65400),(129500,37500,137300,40700)]:
    patch("grass",*rect,-150,145)

for rect in [(-28200,0,-25800,15500),(-20900,0,-19700,15500),(-25500,13800,-20900,15500)]:
    patch("grass",*rect,-150,145)

def parking(x,y,count,vertical=False,pitch=2500,length=5000):
    for i in range(count+1):
        t=i*pitch
        if vertical:
            patch("line",x,y+t,x+length,y+t+95,-110,20)
        else:
            patch("line",x+t,y,x+t+95,y+length,-110,20)
parking(-19700,-12100,60)
parking(-28100,41100,9,True)
parking(130500,300,11,True)
parking(130500,-12200,5,True)
parking(115200,62000,6,pitch=2250,length=4500)
parking(20500,62000,2,length=4500)
parking(86600,62000,2,length=4500)
for i in range(41):
    patch("line",135900,-11000+i*600,137200,-10920+i*600,-110,20)
for y in [-12600,66600]:
    box("SITE_Fence","alu",-28200,y,137000,y+175,-150,2000)
for x,start,end in [(-28500,-12300,16300),(-28200,26300,66500),(137000,-12300,41700),(137900,51700,66500)]:
    box("SITE_Fence","metal",x,start,x+105,end,1770,80)
    for y in range(start,end-80,420):
        box("SITE_Fence","dark",x,y,x+90,y+65,-150,1920)
output=dict(roof_slope=0.03,unit="mm",revision="G3.1",colors=colors,
            layers=[dict(group=g,material=m,solids=solids) for (g,m),solids in layers.items()])
(root/"02_data/exterior.json").write_text(json.dumps(output),"utf8")
print(len(layers),sum(map(len,layers.values())))
