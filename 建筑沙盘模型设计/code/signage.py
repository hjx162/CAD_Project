"""G3.6 标识放样。P9 原生图局部三倍网格手工描线。平面坐标自左上起，单位 mm。"""
import hashlib,json,io
from pathlib import Path
from PIL import Image
import pymupdf as pdf
from fontTools.pens.basePen import BasePen
from fontTools.svgLib.path import parse_path
from fontTools.ttLib import TTFont
from shapely import Polygon,GeometryCollection,get_parts,union_all
from shapely.affinity import translate,scale

root=Path('model_v1')
out=root/'01_evidence/G3_6'
audit=json.loads((out/'audit.json').read_text())
source,=Path('material').glob('*.pdf')
assert audit['pages']==49 and audit['sha256']==hashlib.sha256(source.read_bytes()).hexdigest()
doc=pdf.open(source)
for n in (9,10,11,12):
    im=Image.open(io.BytesIO(doc.extract_image(doc[n-1].get_images()[0][0])['image']))
    w,h=im.size
    for tag,r in zip(['top','gate'],[(.15,.35,.33,.43),(.34,.775,.51,.84)] if n<11 else
                      [(.54,.34,.68,.45),(.294,.79,.385,.845)]):
        im.crop(tuple(round(a*b) for a,b in zip(r,[w,h,w,h]))).save(out/f'P{n}_{tag}.png')

# 相对于 P9 裁片 (60,30) 起点，乘三后的描线坐标。字孔保留。
symbol=[
'M112 275 C143 146 291 77 411 20 L404 71 C281 109 165 196 119 289 Z',
'M124 304 C167 215 281 140 401 97 L398 126 C288 160 177 239 136 311 Z',
'M148 316 Q209 217 388 154 C337 212 292 273 327 273 C377 273 408 302 408 340 Q374 352 322 355 C372 310 264 315 176 329 Z',
'M67 186 C-32 327 151 419 318 414 C462 410 564 330 505 232 C533 344 340 397 177 331 C94 297 50 254 67 186 Z',
'M24 452 Q146 439 224 419 Q283 430 338 428 Q215 466 24 452 Z']
word=[
'M621 174 H643 L669 141 H709 L683 175 L666 270 H626 L640 196 H618 Z',
'M733 174 H754 L760 141 H803 L797 174 H877 L883 141 H925 L919 175 Q914 196 890 196 H793 L784 246 H905 L901 270 H756 Q735 270 739 248 L749 196 H730 Z',
'M599 295 H718 L721 281 H764 L761 295 H895 L891 318 H758 L751 354 H708 L715 318 H595 Z',
'M990 141 H1279 L1264 223 Q1261 245 1236 245 H1047 L1030 260 H1256 L1243 334 Q1239 354 1215 354 H1150 L1154 337 H1199 L1209 279 H1012 L993 294 H949 L953 275 H966 L998 245 H969 Z M1030 161 L1026 182 H1219 L1223 161 Z M1023 201 L1019 222 H1212 L1216 201 Z',
'M940 337 H969 L1017 297 H1064 L1006 348 Q999 354 988 354 H937 Z',
'M1044 337 H1066 L1113 297 H1162 L1099 354 H1040 Z',
'M1286 337 H1298 L1311 266 H1302 L1306 243 H1316 L1333 152 H1372 L1374 141 H1406 L1404 152 H1472 L1438 334 Q1434 354 1416 354 H1358 L1361 336 H1400 L1413 266 H1343 L1330 337 Q1326 354 1309 354 H1283 Z M1365 172 L1352 240 H1417 L1429 172 Z',
'M1377 188 H1404 V202 H1412 L1409 224 H1386 Q1370 224 1373 209 Z',
'M1359 280 H1386 V299 H1394 L1390 321 H1367 Q1352 321 1355 305 Z',
'M1485 152 H1535 L1538 141 H1574 L1572 152 H1627 L1624 168 H1482 Z',
'M1482 188 H1606 L1577 337 H1588 L1585 354 H1555 Q1538 354 1543 333 L1567 211 H1517 L1494 335 Q1490 354 1472 354 H1438 L1441 336 H1454 Z']

class Contour(BasePen):
    def __init__(self,glyphs=None,n=8):
        super().__init__(glyphs)
        self.shape=GeometryCollection()
        self.n=n
    def _moveTo(self,pt): self.points=[pt]
    def _lineTo(self,pt): self.points.append(pt)
    def _curveToOne(self,b,c,d):
        a=self.points[-1]
        for j in range(1,self.n+1):
            t=j/self.n
            self.points.append(tuple((1-t)**3*x+3*(1-t)**2*t*y+3*(1-t)*t*t*z+t**3*w for x,y,z,w in zip(a,b,c,d)))
    def _closePath(self):
        poly=Polygon(self.points)
        self.shape=self.shape.symmetric_difference(poly.buffer(0))
    _endPath=_closePath

def trace(items):
    shapes=[]
    for path in items:
        pen=Contour(n=24)
        parse_path(path,pen)
        assert pen.shape.is_valid and pen.shape.area>0
        shapes.append(pen.shape)
    assert abs(sum(p.area for p in shapes)-union_all(shapes).area)<.01
    return union_all(shapes)

def line(text,font,shear):
    f=TTFont('C:/Windows/Fonts/'+font,fontNumber=0)
    glyphs=f.getGlyphSet()
    x=0
    parts=[]
    for letter in text:
        glyph=glyphs[f.getBestCmap()[ord(letter)]]
        pen=Contour(glyphs,4)
        glyph.draw(pen)
        parts.append(translate(pen.shape,x,0))
        x+=glyph.width+45
    f.close()
    from shapely.affinity import skew
    return scale(skew(union_all(parts),xs=shear,origin=(0,0)),1,-1,origin=(0,0))

icon,letters=trace(symbol),trace(word)
brand=icon.union(letters)
chinese=line('苏州华易航动力科技有限公司','msyhbd.ttc',9)
english=line('SUZHOU HYPROP TECHNOLOGY CO. LTD','arialbd.ttf',0)
svg='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1650 480"><title>华易航 · P9 场景放样</title><defs><linearGradient id="blue" x1="0%" x2="100%" y1="0%" y2="20%"><stop stop-color="#18328d"/><stop offset=".46" stop-color="#55caff"/><stop offset="1" stop-color="#172785"/></linearGradient></defs>'
for paths,fill in [(symbol,'url(#blue)'),(word,'#173996')]:
    svg+=''.join(f'<path fill-rule="evenodd" d="{path}" fill="{fill}"/>' for path in paths)
(out/'huayihang.svg').write_text(svg+'</svg>','utf8')

layers={}
def place(group,key,shape,x,y,top,width,height,side,depth,mat,back=0):
    # 从场地外正视，西面由北至南，东面由南至北，文字均从左至右。
    a,b,c,d=shape.bounds
    height=height or width*(d-b)/(c-a)
    shape=scale(translate(shape,-a,-b),width/(c-a),height/(d-b),origin=(0,0))
    pieces=[]
    for part in get_parts(shape):
        if part.area<1:continue
        poly=part.simplify(.75,preserve_topology=True)
        assert poly.is_valid and poly.geom_type=='Polygon'
        rings=[[[round(y+side*u,4),round(top-v,4)] for u,v in list(r.coords)[:-1]] for r in [poly.exterior,*poly.interiors]]
        assert Polygon(rings[0],rings[1:]).is_valid
        pieces.append(rings)
    for material,start,thick in [('silver',0,back),(mat,back,depth)]:
        if thick:
            solids=layers.setdefault((group,material),[])
            solids.extend(dict(x=x+side*start,dx=side*thick,rings=p,kind=key) for p in pieces)
    print(group,key,len(pieces),round(width),round(height))
# P9 塔楼上缘可见宽约 723px 对应14.8m。P11 按顶层窗以上 2.4m 墙带控制高度。
for group,x,y,z,w,side in [('O02_Logo',-9450,56200,28180,11000,-1),('F01_Logo',117215,42350,23160,7550,1)]:
    factor=w/(brand.bounds[2]-brand.bounds[0])
    for name,part,mat in [('icon',icon,'emblem'),('word',letters,'brand')]:
        place(group,name,part,x,y+side*(part.bounds[0]-brand.bounds[0])*factor,
              z-(part.bounds[1]-brand.bounds[1])*factor,(part.bounds[2]-part.bounds[0])*factor,None,side,20,mat,105)
for group,x,y,w,side in [('G03_Name',-25305,37150,4650,-1),('G04_Name',135120,33720,4780,1)]:
    place(group,'cn',chinese,x,y,1330,w,315 if side==1 else 250,side,42,'brand')
    place(group,'en',english,x,y,940,w,196,side,42,'white')
place('G03_Name','word',letters,-25305,32150,1410,3070,665,-1,68,'white')
(out/'signs.json').write_text(json.dumps(dict(sha256=audit['sha256'],layers=[
    dict(group=g,material=m,solids=v) for (g,m),v in layers.items()])),'utf8')
