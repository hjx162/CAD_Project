"""从 FreeCAD 复开网格绘制带投影的正交审图图集。"""
from pathlib import Path
import json
import pymupdf as pdf
import numpy as np
import moderngl as gl
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

root=Path("model_v1")
out=root/"04_review/G3_7"
out.mkdir(exist_ok=True)
palette=json.loads((root/"02_data/exterior_g37.json").read_text())["colors"]
mesh=json.loads((root/"03_build/exterior_mesh_g37.json").read_text())
blocks=[]
for name,tris in mesh.items():
    material=name.split("_")[-1]
    color=np.array(list(bytes.fromhex(palette[material])))/255
    v=np.array(tris)/1000
    n=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])
    n/=np.maximum(np.linalg.norm(n,axis=1)[:,None],1e-7)
    points=v.reshape(-1,3)
    blocks.append(np.column_stack([points,n.repeat(3,0),np.tile(color,(len(points),1))]))
ctx=gl.create_standalone_context()
ctx.enable(gl.DEPTH_TEST)
buf=ctx.buffer(np.vstack(blocks).astype("f4").tobytes())
shader=ctx.program(vertex_shader="""#version 330
in vec3 pos,normal,rgb;
uniform mat4 camera;
out vec3 P,N,C;
void main(){
    P=pos; N=normal; C=rgb;
    gl_Position=camera*vec4(pos,1);
}
""",fragment_shader="""#version 330
in vec3 P,N,C;
uniform mat4 sun;
uniform sampler2D depths;
uniform vec3 eye,light;
uniform int evening;
out vec4 result;
void main(){
    vec3 n=faceforward(N,-eye,N);
    vec3 q=(sun*vec4(P,1)).xyz*.5+.5;
    float lit=0.;
    for(int i=-2;i<=2;i++)for(int j=-2;j<=2;j++){
        float z=texture(depths,q.xy+vec2(i,j)/4096.).r;
        lit+=step(q.z-.00036,z)/25.;
    }
    float diff=max(dot(n,normalize(light)),0.);
    vec3 color=C*(vec3(.73,.77,.83)+.05*n.z+lit*diff*vec3(.41,.36,.29)-.19*(1.-lit));
    if(abs(C.r-.2784)<.002 && abs(C.g-.392)<.005){
        color+=vec3(.10,.13,.14)*smoothstep(.0,26.,P.z);
    }
    bool icon=distance(C,vec3(35,70,161)/255.)<.002;
    bool word=distance(C,vec3(27,57,156)/255.)<.002;
    float u=P.x<0.?(56.20-P.y)/3.417:(P.y-42.35)/2.345;
    if(icon)color=mix(color,vec3(.25,.72,.98),.87*exp(-26.*pow(abs(u-.48),2.)));
    if(evening==1){
        color*=vec3(.32,.40,.61);
        if(distance(C,vec3(71,100,128)/255.)<.002){
            float bay=floor(P.y/4.6);
            float storey=floor((P.z-.5)/4.55);
            float lightOn=.76+.18*cos(2.4*bay+storey);
            if(P.x<0. && (P.z>22.4 || (P.z>13.7 && P.z<14.96 && P.x<-12.)))lightOn=.13;
            color+=vec3(.65,.62,.54)*lightOn;
        }
        if(icon||word||distance(C,vec3(1.))<.002)color=vec3(.87,.97,1.);
    }
    result=vec4(color,1);
}
""")
depth_shader=ctx.program(vertex_shader="""#version 330
uniform mat4 sun;
in vec3 pos;
void main(){gl_Position=sun*vec4(pos,1);}
""",fragment_shader="""#version 330
void main(){}
""")
def camera(center,eye,width,ratio):
    eye=np.array(eye)/np.linalg.norm(eye)
    right=np.cross([0,0,1],eye)
    right/=np.linalg.norm(right)
    up=np.cross(eye,right)
    m=np.eye(4)
    m[:3,:3]=np.array([right*2/width,up*ratio*2/width,-eye/240])
    m[:3,3]=-m[:3,:3]@center
    return m.T.astype("f4").tobytes()

sun=camera([54,27,10],[.60,-.65,1],210,1)
depth_shader["sun"].write(sun)
shader["sun"].write(sun)
shader["light"].value=(.60,-.65,1.)
tex=ctx.depth_texture((4096,4096))
tex.compare_func=""
shadow=ctx.framebuffer(depth_attachment=tex)
shadow.use()
shadow.clear()
ctx.vertex_array(depth_shader,[(buf,"3f 24x","pos")]).render()
tex.use(0)
vao=ctx.vertex_array(shader,[(buf,"3f 3f 3f","pos","normal","rgb")])
frame=ctx.simple_framebuffer((3600,2000))
frame.use()
vertex_count=vao.vertices
def street_camera(center,eye,width,portal=False):
    # 水平两点透视，眼高以地面为基准，偏移画幅以保留屋顶。
    forward=-np.array(eye,dtype=float)/np.linalg.norm(eye)
    right=np.cross(forward,[0,0,1])
    origin=np.array(center)+eye
    m=np.zeros((4,4))
    m[3,:3]=forward
    m[0,:3]=right*2/width
    shift=.042 if portal else (.218 if eye[0]<0 else .281)
    m[1,:3]=(np.array([0,0,1])-shift*forward)*3.6/width
    m[2,:3]=1.01*forward
    m[:,3]=-m[:,:3]@origin
    m[2,3]-=2
    return m.T.astype("f4").tobytes()

def render(key,title,center,eye,width):
    evening=key.endswith("_night")
    shader["evening"].value=int(evening)
    frame.clear(*((.19,.27,.46) if evening else (.953,.959,.96)))
    portal="_Door" in key
    shader["camera"].write(street_camera(center,eye,width,portal) if portal or key.removesuffix("_night") in ("office","factory") else camera(center,eye,width,1.8))
    shader["eye"].value=tuple(np.array(eye)/np.linalg.norm(eye))
    vao.render(vertices=vertex_count)
    image=Image.frombytes("RGB",frame.size,frame.read()).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    image=image.resize((1800,1000),Image.Resampling.LANCZOS)
    if evening:
        mask=image.convert('L').point(lambda v:max(0,v-194)*4)
        blur=ImageChops.add(mask.filter(ImageFilter.GaussianBlur(5)),mask.filter(ImageFilter.GaussianBlur(17)))
        image=ImageChops.screen(image,Image.merge('RGB',(blur.point(lambda v:v*.55),blur.point(lambda v:v*.76),blur)))
    board=Image.new("RGB",(1800,1110),"#f3f5f5")
    board.paste(image,(0,110))
    draw=ImageDraw.Draw(board)
    draw.text((50,32),title,font=ImageFont.truetype("C:/Windows/Fonts/msyhbd.ttc",36),fill="#193747")
    draw.text((1730,56),"苏州华易航    /    G3.7    ·    外观审阅",anchor="rm",font=ImageFont.truetype("C:/Windows/Fonts/msyh.ttc",25),fill="#34665e")
    board.save(out/(key+".png"))

render("overview","园区鸟瞰   ·   发达路侧",[54,27,7],[-.45,-.83,.68],202)

render("factory","厂房   ·   兴旺路街景  /  P11 对照",[115,35,1.75],[45,33,0],1.38)
render("factory_night","厂房   ·   标识夜景示意  /  P12",[115,35,1.75],[45,33,0],1.38)
render("factory_logo","兴旺路   ·   厂房顶标",[117.25,46.12,22.1],[1,.28,-.14],10)
render("gate4_name","兴旺路   ·   次入口厂牌",[135.12,36,1],[1,-.13,.07],7.5)
render("platform","厂房北侧   ·   吊装平台与条窗",[81,58,13],[.3,1,.12],46)

render("plan","场地总览   ·   左侧为发达路",[54,27,0],[0,-.0001,1],183)
render("north","北侧立面与屋顶",[54,27,7],[.38,.87,.58],201)
render("gate3","3 号门卫   ·   主入口",[-23,7,2],[-1,.48,.36],24)
render("gate4","4 号门卫   ·   次入口",[133,58,2],[1,-.45,.38],20)
render("bridge","开敞连廊   ·   两楼交接处",[20,11,12],[.04,-1,.13],53)

# 用同一视点对比楼层显隐，保留楼顶与连廊以检查分组。
visible=[block for name,block in zip(mesh,blocks) if not name.startswith(("O02_L04_","F01_L03_","O02_Door3_","F01_Door3_"))]
buf.write(np.vstack(visible).astype("f4").tobytes())
vertex_count=sum(len(block) for block in visible)
shadow.use()
shadow.clear()
ctx.vertex_array(depth_shader,[(buf,"3f 24x","pos")]).render(vertices=vertex_count)
frame.use()
render("layers","分层对比   ·   隐藏办公四层与厂房三层",[54,27,7],[-.45,-.83,.68],202)

# 仅显示厂房，单独核对 P29 及悬挑底面。同步重算阴影。
visible=[block for name,block in zip(mesh,blocks) if name.startswith("F01_")]
buf.write(np.vstack(visible).astype("f4").tobytes())
vertex_count=sum(len(block) for block in visible)
shadow.use()
shadow.clear()
ctx.vertex_array(depth_shader,[(buf,"3f 24x","pos")]).render(vertices=vertex_count)
frame.use()
render("factory_front","厂房   ·   A–G 轴正立面  /  P29 对照",[115,29,13],[1,0,0],67)
render("factory_detail","兴旺路   ·   首层退进与条窗转角  /  隐藏门卫及围墙",[115,41,9],[1,.55,-.16],45)

# 发达路视角采用西北侧光，侧面转折由模型本身投影。
light=(-.65,.82,1.)
sun=camera([54,27,10],light,210,1)
shader["light"].value=light
shader["sun"].write(sun)
depth_shader["sun"].write(sun)
for isolated in (False,True):
    visible=[block for name,block in zip(mesh,blocks) if not isolated or name.startswith("O02_")]
    buf.write(np.vstack(visible).astype("f4").tobytes())
    vertex_count=sum(len(block) for block in visible)
    shadow.use()
    shadow.clear()
    ctx.vertex_array(depth_shader,[(buf,"3f 24x","pos")]).render(vertices=vertex_count)
    frame.use()
    if isolated:
        render("office_step","办公楼   ·   左端塔楼与幕墙转角",[-10,43,14],[-1,.78,.23],63)
    else:
        render("office","办公楼   ·   发达路街景  /  P9 对照",[-12,27,1.8],[-54,0,0],1.32)
        render("office_night","办公楼   ·   标识夜景示意  /  P10",[-12,27,1.8],[-54,0,0],1.32)
        render("office_logo","发达路   ·   办公楼塔楼标识",[-9.5,50.7,26.55],[-1,.14,-.04],14)
        render("gate3_name","发达路   ·   主入口厂牌",[-25.3,33.55,1],[-1,.11,.05],12)

with pdf.open(next(Path("material").glob("*.pdf"))) as source:
    for n in (7,9,10,11,12,13):
        source[n-1].get_pixmap(matrix=pdf.Matrix(1.4,1.4)).save(out/f"p{n}.jpg",jpg_quality=92)

# 从连廊内部以 1.6 m 视高观察两端。保留完整场景，检查扶手、顶板和门底遮挡。
buf.write(np.vstack(blocks).astype("f4").tobytes())
vertex_count=vao.vertices
shadow.use()
shadow.clear()
ctx.vertex_array(depth_shader,[(buf,"3f 24x","pos")]).render()
frame.use()
board=Image.new("RGB",(1640,2620),"#f3f5f5")
pen=ImageDraw.Draw(board)
def caption(x,y,txt,size=30,ink="#193747"):
    pen.text((x,y),txt,font=ImageFont.truetype("C:/Windows/Fonts/msyhbd.ttc",size),fill=ink)
caption(42,24,"办公楼与厂房   /   连廊两端出入口",43)
caption(42,94,"左列朝办公楼，右列朝厂房。自上而下为四道架空通行板及地面层。标高为相对值。",26,"#34665e")
for d in json.loads((root/"01_evidence/G3_7/doors.json").read_text("utf8"))['doors']:
    i=d["deck"]
    office=d["id"].startswith("O02")
    label=["办公楼首层","办公楼二层","办公楼三层","办公楼四层","办公楼五层"][i] if office else ["厂房首层","厂房夹层","厂房二层","厂房三层","厂房四层"][i]
    text=f'{label}   /   门底 {d["z"]/1000:+.3f} m    ·    门洞宽 {d["width"]} mm'
    render(d["id"],text,[d["x"]/1000,d["y"]/1000,d["z"]/1000+1.6],[-4.55*d["inward"],-.38,0],1.96)
    tile=Image.open(out/(d["id"]+".png")).crop((0,110,1800,1110)).resize((770,428),Image.Resampling.LANCZOS)
    x,y=(40 if office else 830),158+(4-i)*491
    caption(x,y,text,25)
    board.paste(tile,(x,y+43))
board.save(out/"bridge_doors.png")

