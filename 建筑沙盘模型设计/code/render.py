"""从 FreeCAD 复开网格绘制带投影的正交审图图集。"""
from pathlib import Path
import json
import pymupdf as pdf
import numpy as np
import moderngl as gl
from PIL import Image, ImageDraw, ImageFont

root=Path("model_v1")
out=root/"04_review/G3_4"
out.mkdir(exist_ok=True)
palette=json.loads((root/"02_data/exterior_g34.json").read_text())["colors"]
mesh=json.loads((root/"03_build/exterior_mesh_g34.json").read_text())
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
uniform vec3 eye;
out vec4 result;
void main(){
    vec3 n=faceforward(N,-eye,N);
    vec3 q=(sun*vec4(P,1)).xyz*.5+.5;
    float lit=0.;
    for(int i=-2;i<=2;i++)for(int j=-2;j<=2;j++){
        float z=texture(depths,q.xy+vec2(i,j)/4096.).r;
        lit+=step(q.z-.00036,z)/25.;
    }
    float diff=max(dot(n,normalize(vec3(.60,-.65,1.))),0.);
    vec3 color=C*(vec3(.73,.77,.83)+.05*n.z+lit*diff*vec3(.41,.36,.29)-.19*(1.-lit));
    if(abs(C.r-.2784)<.002 && abs(C.g-.392)<.005){
        color+=vec3(.10,.13,.14)*smoothstep(.0,26.,P.z);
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
def street_camera(center,eye,width):
    # 水平两点透视，眼高以地面为基准，偏移画幅以保留屋顶。
    forward=-np.array(eye,dtype=float)/np.linalg.norm(eye)
    right=np.cross(forward,[0,0,1])
    origin=np.array(center)+eye
    m=np.zeros((4,4))
    m[3,:3]=forward
    m[0,:3]=right*2/width
    m[1,:3]=(np.array([0,0,1])-.281*forward)*3.6/width
    m[2,:3]=1.01*forward
    m[:,3]=-m[:,:3]@origin
    m[2,3]-=2
    return m.T.astype("f4").tobytes()

def render(key,title,center,eye,width):
    frame.clear(.953,.959,.96)
    shader["camera"].write(street_camera(center,eye,width) if key=="factory" else camera(center,eye,width,1.8))
    shader["eye"].value=tuple(np.array(eye)/np.linalg.norm(eye))
    vao.render(vertices=vertex_count)
    image=Image.frombytes("RGB",frame.size,frame.read()).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    image=image.resize((1800,1000),Image.Resampling.LANCZOS)
    board=Image.new("RGB",(1800,1110),"#f3f5f5")
    board.paste(image,(0,110))
    draw=ImageDraw.Draw(board)
    draw.text((50,32),title,font=ImageFont.truetype("C:/Windows/Fonts/msyhbd.ttc",36),fill="#193747")
    draw.text((1730,56),"苏州华易航    /    G3.4    ·    外观审阅",anchor="rm",font=ImageFont.truetype("C:/Windows/Fonts/msyh.ttc",25),fill="#34665e")
    board.save(out/(key+".png"))

render("overview","园区鸟瞰   ·   发达路侧",[54,27,7],[-.45,-.83,.68],202)
render("office","办公楼   ·   发达路入口",[-8,28,12],[-1,-.04,.055],78)
render("factory","厂房   ·   兴旺路街景  /  P11 对照",[115,35,1.75],[45,33,0],1.38)

render("plan","场地总览   ·   左侧为发达路",[54,27,0],[0,-.0001,1],183)
render("north","北侧立面与屋顶",[54,27,7],[.38,.87,.58],201)
render("gate3","3 号门卫   ·   主入口",[-23,7,2],[-1,.48,.36],24)
render("gate4","4 号门卫   ·   次入口",[133,58,2],[1,-.45,.38],20)
render("bridge","开敞连廊   ·   两楼交接处",[20,11,12],[.04,-1,.13],53)

# 用同一视点对比楼层显隐，保留楼顶与连廊以检查分组。
visible=[block for name,block in zip(mesh,blocks) if not name.startswith(("O02_L04_","F01_L03_"))]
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

with pdf.open(next(Path("material").glob("*.pdf"))) as source:
    for n in (7,9,11,13):
        source[n-1].get_pixmap(matrix=pdf.Matrix(1.4,1.4)).save(out/f"p{n}.jpg",jpg_quality=92)
