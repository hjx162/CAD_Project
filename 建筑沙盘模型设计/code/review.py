"""从复开的 FreeCAD 三角面生成白模评审图。"""
import json
from pathlib import Path
import numpy as np
import pymupdf as pdf
from PIL import Image,ImageDraw,ImageFont

root=Path("model_v1")
out=root/"04_review/G2"
mesh=json.loads((root/"03_build/mesh.json").read_text())
data=json.loads((root/"02_data/model.json").read_text("utf8"))
ink="#163641"
teal="#007d77"
def label(image,x,y,text,size=24,color=ink):
    font=ImageFont.truetype("C:/Windows/Fonts/msyh.ttc",size)
    ImageDraw.Draw(image).text((x,y),text,font=font,fill=color)

def render(hidden):
    # 从发达路一侧斜看厂房，深度缓冲处理连廊和屋面的遮挡。
    right=np.array([.8,-.6,0])
    depth=np.array([-.48,-.64,.6])
    matrix=np.array([right,np.cross(right,depth),depth]).T
    size=(3000,1640)
    frame=np.full((size[1],size[0],3),247,np.uint8)
    zmap=np.full(frame.shape[:2],-np.inf)
    ids=np.zeros(frame.shape[:2],int)
    for number,(name,tris) in enumerate(mesh.items(),1):
        if hidden and name.startswith(("O02_L04","F01_L03")):
            continue
        for tri in tris:
            v=(np.array(tri)-[54000,27000,7000])@matrix*.0134+[1500,855,0]
            a,b,c=v
            normal=np.cross(b-a,c-a)
            if abs(normal[2])<1e-5:
                continue
            normal*=np.sign(normal[2])/np.linalg.norm(normal)
            color=np.array([246,248,250])
            if name.startswith("SITE"):
                color=np.array([209,222,220])
            if name in ("SITE_Main","SITE_Side"):
                color=np.array([145,172,170])
            if name.startswith("LINK"):
                color=np.array([64,172,163])
            light=.77+.22*np.dot(normal,[-.47,-.47,.76])
            x,y=np.maximum(0,v.min(0)[:2].astype(int))
            u,w=np.minimum(size,v.max(0)[:2].astype(int)+1)
            yy,xx=np.ogrid[y:w,x:u]
            weights=np.linalg.inv(np.vstack([v[:,:2].T,np.ones(3)]))
            p,q=[i*xx+j*yy+k for i,j,k in weights[:2]]
            z=p*a[2]+q*b[2]+(1-p-q)*c[2]
            rect=np.s_[y:w,x:u]
            visible=(p>=-1e-7)&(q>=-1e-7)&(p+q<=1.0000001)&(z>zmap[rect])
            frame[rect][visible]=color*light
            zmap[rect][visible]=z[visible]
            ids[rect][visible]=number
    edges=(ids!=np.roll(ids,1,0))|(ids!=np.roll(ids,1,1))
    frame[edges]=[72,94,101]
    image=Image.fromarray(frame).resize((1500,820),Image.Resampling.LANCZOS)
    label(image,42,22,"分层检查    /    隐藏办公四层、厂房三层" if hidden else "苏州华易航    /    园区轴测白模",32)
    label(image,42,80,"G2.1     发达路侧斜视     ·     青色为开敞连廊     ·     场地与屋突为初步包络",21,teal)
    image.save(out/("layers.png" if hidden else "axon.png"))

render(False)
render(True)
doc=pdf.open(next(Path("material").glob("*.pdf")))
pix=doc[19].get_pixmap(matrix=pdf.Matrix(2.3,2.3).prerotate(38.3))
site=Image.frombytes("RGB",(pix.width,pix.height),pix.samples).crop((1007,1205,2247,1930))
draw=ImageDraw.Draw(site,"RGBA")
for part in data["parts"]:
    name=part["id"]
    if name not in ["SITE_Base","SITE_Main","SITE_Side","G03_Gate","G04_Gate","O02_L04","F01_L04","LINK_Deck1"]:
        continue
    pts=[(256.5+x/153.61,510.7-y/153.61-x/153.61*.00255) for x,y in part["xy"]]
    draw.polygon(pts,fill=(0,135,128,26) if not name.startswith("SITE") else None,outline=teal,width=3)
board=Image.new("RGB",(1300,880),"white")
board.paste(site,(30,100))
label(board,40,20,"总图套合    /    P20   原图顺时针旋转 38.3°",30)
label(board,40,65,"青线为场地、主楼上层、门卫及连廊投影    ·    左侧发达路，右侧兴旺路",21,teal)
label(board,40,826,"以厂房 1/A 轴为局部原点，场地长边 167.04 m 用于量图。青线和原图间的退台差异待细核。",20)
board.save(out/"overlay.png")
board=Image.new("RGB",(1550,835),"white")
label(board,45,28,"开敞连廊    /    剖面与模型顶标高对照",34)
label(board,45,90,"左侧为第 27 页局部，右侧为复开后读取的连廊顶面。单位为米，水平跨度 10.750 米。",22,teal)
section=Image.open(root/"01_evidence/P27_3.png")
board.paste(section,(26,168))
draw=ImageDraw.Draw(board)
label(board,784,160,"办公楼端",23)
label(board,1330,160,"厂房端",23)
for n in range(1,6):
    vertices=np.array(mesh["LINK_Deck"+str(n)]).reshape(-1,3)
    left,right=[vertices[vertices[:,0]==x,2].max()/1000 for x in [14450,25200]]
    y1,y2=700-left*20,700-right*20
    draw.line((925,y1,1310,y2),teal,7)
    label(board,792,y1-18,f"{left:.3f}")
    label(board,1330,y2-18,f"{right:.3f}")
    label(board,1035,y1-42,f"高差 {right-left:+.3f}",19)
label(board,48,763,"水平顶板按厂房端 22.600 m 示意。办公屋面 22.400 m，交接处构造待复核。",22)
board.save(out/"link.png")
