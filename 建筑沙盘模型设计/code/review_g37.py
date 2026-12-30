"""输出离线审阅页与逐页索引。"""
import csv,json,html
from pathlib import Path
from PIL import Image
out=Path("model_v1/04_review/G3_7")
evidence=Path('model_v1/01_evidence/G3_6')
pfx='../../01_evidence/G3_6/'
pdf='../../../'+next(Path('material').glob('*.pdf')).as_posix()
rows=list(csv.reader((evidence/'pages.csv').open(encoding='utf-8-sig')))[1:]
assert len(rows)==49
css="""*{box-sizing:border-box}body{background:#f5f7f7;color:#163343;font:16px/1.6 'Microsoft YaHei',sans-serif;margin:0 auto;max-width:1740px;padding:2% 3%}header,.row{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:8px}header{border-bottom:1px solid #c1d0d4;padding-bottom:14px}strong{font-size:21px}a{color:#09695e;text-decoration:none}header a{margin-left:18px}h1{margin:24px 0 5px;font-size:clamp(23px,2.1vw,36px)}p{margin:5px 0 18px;color:#48606b}nav{display:flex;gap:7px;flex-wrap:wrap;margin:10px 0}button,input{color:#224653;background:white;border:1px solid #bdcfd5;border-radius:5px;padding:6px 13px;font:inherit}button{cursor:pointer}button:hover{background:#e5efef}button.on{background:#105c59;border-color:#105c59;color:white}section{display:grid;grid-template-columns:1fr 1.25fr;gap:18px;align-items:center}figure{margin:0;min-width:0}img{width:100%;display:block}figure:only-child{grid-column:1 / -1;width:min(100%,1160px);margin:auto}figcaption{margin:10px 0;font-size:15px;color:#536b76}footer{border-top:1px solid #c1d0d4;padding-top:12px;color:#516877;margin:18px 0}table{width:100%;border-collapse:collapse;background:white}th,td{text-align:left;padding:12px;border-bottom:1px solid #dde6e9}th{background:#173847;color:white;position:sticky;top:0}td:first-child,td:nth-child(3){white-space:nowrap}td:nth-child(2){min-width:9em}tr:hover{background:#edf6f5}.flag{color:#ac461f}small{letter-spacing:.08em;color:#507071}@media(max-width:820px){section{display:block}header a{margin:0 12px 0 0}button{padding:5px 9px}td,th{font-size:14px;padding:7px}td:nth-child(2){min-width:4em}}"""
def page(title):
    return f"""<!DOCTYPE html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>华易航 · {title}</title><style>{css}</style><header><strong>华易航　/　{title}　 <small>G3.7</small></strong><div><a href="index.html">场景对照</a><a href="audit.html">逐页核对</a><a href="{pfx}huayihang.svg">标识矢量图</a><a href="../../01_evidence/G3_7/doors.csv">门表</a><a href="../../03_build/site_exterior_g37.FCStd">FreeCAD 模型</a></div></header>"""
s=page('逐页核对')+f"""<h1>原始规划方案　/　49 页</h1><p>点击页码查看原始 PDF。按文件顺序编号，P39 对应说明书第 1 页。表内记载外观建模的处理范围。<a href="{pfx}pages.csv">下载核对表</a></p><div class="row"><nav></nav><input placeholder="搜索页码、对象或关键词" aria-label="检索记录"></div>
<table><thead><tr><th>原页</th><th>主题</th><th>处理</th><th>复核记录</th></tr></thead><tbody>"""
for n,title,status,note,*counts in rows:
    color='flag' if status in ['近似','差异','缺证'] else ''
    s+=f'<tr><td><a href="{pdf}#page={n}" target="_blank">P{n}</a></td><td>{title}</td><td class="{color}">{status}</td><td>{html.escape(note)}</td></tr>'
s+='''</tbody></table><script>
let tag="全部"
const rows=Array.from(document.querySelectorAll("tbody tr")),input=document.querySelector("input")
function filter(){
 for(const r of rows)r.hidden=!(tag=="全部"||r.cells[2].textContent==tag)||!r.textContent.toLowerCase().includes(input.value.toLowerCase())
 for(const b of document.querySelectorAll("button"))b.classList.toggle("on",b.dataset.tag==tag)
}
for(const name of ["全部",...new Set(rows.map(r=>r.cells[2].textContent))]){
 let b=document.createElement("button");b.dataset.tag=name
 b.textContent=name+" "+rows.filter(r=>name=="全部"||r.cells[2].textContent==name).length
 b.onclick=()=>{tag=name;filter()};document.querySelector("nav").append(b)
}
input.oninput=filter;filter()
</script></html>'''
(out/'audit.html').write_text(s,'utf8')
views=[
('标识','办公楼顶标','office_logo',9,'P9_top.png','塔楼上部，图形在左，定制字在右。按画面比例估算约 11.00 × 2.99 m。'),
('标识','厂房顶标','factory_logo',11,'P11_top.png','兴旺路侧窗带上方，靠近右端转角。按墙带高度估算约 7.55 × 2.05 m。'),
('标识','主入口厂牌','gate3_name',9,'P9_gate.png','P35 厂牌宽 10 m，高 2 m。按白天场景布置中英文全称和白色简称。'),
('标识','次入口厂牌','gate4_name',11,'P11_gate.png','P36 厂牌宽 6 m，高 2 m。按场景设置中英文两行，未另加图形。'),
('街景','办公楼白天','office',9,'../../01_evidence/source/P9_xref70.jpeg','发达路。注意塔楼退进与二三层中间玻璃的连续性。'),
('街景','办公楼夜景','office_night',10,'p10.jpg','发光和室内亮度仅作预览。'),
('街景','厂房白天','factory',11,'../../01_evidence/source/P11_xref86.jpeg','兴旺路。注意转角窗及首层内退。'),
('街景','厂房夜景','factory_night',12,'p12.jpg','蓝白发光为渲染示意，非照度模拟。'),
('建筑','办公楼转角','office_step',0,'','塔楼位于两翼幕墙后约 3.1 m。'),
('建筑','办公楼进深','office_plan',31,'../../01_evidence/G3_5/P31.png','进深方向放大，墙面间距不计装饰厚度。'),
('建筑','厂房正立面','factory_front',29,'../../01_evidence/G3_4/P29.png','上三层左段玻璃加高。'),
('建筑','首层退进','factory_detail',0,'','隐藏门卫和围墙。'),
('建筑','北侧吊装平台','platform',28,'P28.png','三处 6 × 1 m 平台，P23–25 平面与 P28 立面互证。'),
('建筑','连廊','bridge',0,'','两道通行板端部高差 350 mm，顶板水平示意。'),
('建筑','主门卫','gate3',35,'P35.png','门卫长 13.4 m。'),
('建筑','次门卫','gate4',36,'P36.png','门卫长 8 m。'),
('园区','鸟瞰','overview',7,'p7.jpg','模型只保留用地内建筑与场地。'),
('园区','总平面','plan',13,'p13.jpg','左侧发达路。P20 闪电符号定位西侧 4 个、南侧 5 个充电位。'),
('园区','场地叠合','overlay',0,'','P20 与复开模型对位，色块为几何投影。'),
('园区','北侧及屋面','north',0,'','屋面设备、采光顶及分水线局部简化。'),
('园区','分层','layers',0,'overview.png','右侧隐藏办公四层和厂房三层。')]
extra=Path("model_v1/01_evidence/G3_7")
doors=json.loads((extra/"doors.json").read_text('utf8'))["doors"]
entrances=[('连廊','十处门对照','bridge_doors',0,'','左侧办公楼、右侧厂房。前四排为架空层，最下排为地面。点击图片查看原尺寸。')]
for d in doors:
    j=d['deck']
    office=d['id'].startswith('O02')
    n=([30,31,31,32,32] if office else [21,29,23,24,25])[j]
    label=(['办公首层','办公二层','办公三层','办公四层','办公五层'] if office else ['厂房首层','厂房夹层','厂房二层','厂房三层','厂房四层'])[j]
    name='P'+str(n)+('_L'+str(j+1) if office and j in (2,3) else '')+'.png'
    note=f"门洞 {d['width']} × {d['height']} mm，含门框及上亮（如有）。{d['swing']}，模型静态关闭。{d['note']}。"
    entrances.append(('连廊',label,d['id'],n,'../../01_evidence/G3_7/'+name,note))
views=entrances+views
data=[]
for cat,title,k,n,file,note in views:
    if file.startswith('P'):file=pfx+file
    for f in (file,k+'.png'):
        if f: Image.open(out/f).verify()
    data.append([cat,title,k,n,file,note])
s=page('场景对照')+'''<nav id="category"></nav><nav id="views"></nav><h1></h1><p></p><section></section><footer>点击图片查看原尺寸。楼顶标识由效果图描线，入口小字采用近似字体。各尺寸用于外观建模。夜景及蓝色渐变仅在预览图中表达。</footer><script>
const data='''+json.dumps(data,ensure_ascii=False)+'''
function button(parent,text,active,click){
 const b=document.createElement("button")
 b.textContent=text;b.classList.toggle("on",active);b.onclick=click;parent.append(b)
}
function show(){
 const [category,title,k,n,file,note]=data.find(v=>v[2]==location.hash.slice(1))||data[0]
 const cats=document.querySelector("#category"),nav=document.querySelector("#views"),section=document.querySelector("section")
 cats.replaceChildren();nav.replaceChildren();section.replaceChildren()
 for(const c of new Set(data.map(v=>v[0])))button(cats,c,c==category,()=>location.hash=data.find(v=>v[0]==c)[2])
 for(const v of data.filter(v=>v[0]==category))button(nav,v[1],v[2]==k,()=>location.hash=v[2])
 document.querySelector("h1").textContent=title
 document.querySelector("p").textContent=note
 function fig(label,src){let f=document.createElement("figure");f.innerHTML='<figcaption>'+label+'</figcaption><a href="'+src+'" target="_blank"><img src="'+src+'" alt="'+label+'"></a>';section.append(f)}
 if(file)fig(n?"原方案　/　P"+n:"完整模型",file)
 fig("复开模型　/　"+title,k+".png")
}
window.onhashchange=show;show()
</script></html>'''
(out/'index.html').write_text(s,'utf8')
print(len(data),'views',len(rows),'pages')


