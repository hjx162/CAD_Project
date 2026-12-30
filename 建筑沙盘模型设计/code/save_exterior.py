"""用 FreeCAD 26.3 内置解释器执行，独立进程写入带颜色的项目文件。"""
import FreeCADGui
FreeCADGui.showMainWindow()
import FreeCAD as App
import FreeCADGui as Gui
import Part
import json
from pathlib import Path
Gui.getMainWindow().hide()
root=Path("model_v1").resolve()
data=json.loads((root/"02_data/exterior_g37.json").read_text())
doors={d["id"]:d for d in data["doors"]}
def pocket(d,over=0):
    x,y,z=d["x"],d["y"],d["z"]
    outer=x-over*d['inward']
    inner=x+d["depth"]*d['inward']
    return Part.makeBox(abs(inner-outer),d["width"],d["height"],
                        App.Vector(min(inner,outer),y-d["width"]/2,z))
doc=App.newDocument("Exterior")
groups={}
sources={"F01":"P21–29, P11","O02":"P30–34, P9","SITE":"P16–17, P20, P37",
         "G03":"P20, P35","G04":"P20, P36","LINK":"P23–27"}

def body(values,along_y=False,wedge=False):
    if isinstance(values,dict):
        wires=[]
        for ring in values["rings"]:
            pts=[App.Vector(values["x"],y,z) for y,z in ring]
            wires.append(Part.makePolygon(pts+pts[:1]))
        face=Part.makeFace(wires,"Part::FaceMakerBullseye")
        assert face.isValid()
        return face.extrude(App.Vector(values["dx"],0,0))
    points,z,h,rise=values
    axis=[y if along_y else x for x,y in points]
    slope=rise/(max(axis)-min(axis))
    loop=[App.Vector(x,y,z+(t-min(axis))*slope) for (x,y),t in zip(points,axis)]
    wire=Part.makePolygon(loop+loop[:1])
    if wedge and rise:
        base=[App.Vector(x,y,22400) for x,y in points]
        return Part.makeLoft([Part.makePolygon(base+base[:1]),wire.translated(App.Vector(0,0,h))],True,True)
    return Part.Face(wire).extrude(App.Vector(0,0,h))

def color(material):
    return tuple(v/255 for v in bytes.fromhex(data["colors"][material]))

for layer in data["layers"]:
    group=layer["group"]
    key=group.split("_")[0]
    for label in (key,group):
        if label not in groups:
            parent=doc.addObject("App::DocumentObjectGroup","Folder_"+label)
            parent.Label=label
            if key!=label:
                groups[doors[group]['host'] if group in doors else key].addObject(parent)
            groups[label]=parent
    material=layer["material"]
    obj=doc.addObject("Part::Feature",group+"_"+material)
    groups[group].addObject(obj)
    obj.addProperty("App::PropertyString","DrawingSource","Evidence")
    obj.DrawingSource=sources[key]
    if group in doors:
        obj.DrawingSource=doors[group]["source"]
        obj.addProperty("App::PropertyString","DoorNote","Evidence")
        obj.DoorNote=doors[group]["swing"]+" / "+doors[group]["note"]
    if group.endswith(("_Logo","_Name")):
        obj.DrawingSource={"O02":"P9–10, P33–34","F01":"P11–12, P29","G03":"P9–10, P20, P35","G04":"P11–12, P20, P36"}[key]
    across=(group.endswith("_Roof") and material=="blue") or (group=="O02_Roof" and material=="paving")
    wedge=group=="O02_Roof" and material in ("alu","paving")
    solids=[body(v,across,wedge) for v in layer["solids"]]
    if material=="wall":
        for d in doors.values():
            if group==d["host"]:
                # 只修剪首个主体，保留同组其余立面包边。
                before=solids[0].Volume
                solids[0]=solids[0].cut(pocket(d,20))
                assert abs(before-solids[0].Volume-pocket(d).Volume)<10,d["id"]
    if group=="F01_Roof" and material=="alu":
        # 按第26页主坡面近似，四坡交汇处留窄脊。
        wires=[]
        for inset in (0,28600):
            z=22640+inset*data["roof_slope"]
            x,y=data["ridge"][1][0]-28700+inset,100+inset
            u,v=data["ridge"][0][0]+28700-inset,57500-inset
            wires.append(Part.makePolygon([App.Vector(a,b,z) for a,b in [(x,y),(u,y),(u,v),(x,v),(x,y)]]))
        solids.append(Part.makeLoft(wires,True,True))
    obj.Shape=Part.makeCompound(solids)
    obj.ViewObject.DisplayMode="Shaded"
    obj.ViewObject.ShapeColor=color(material)
doc.recompute()
view=Gui.getDocument(doc.Name).activeView()
view.setCameraOrientation(App.Rotation(App.Vector(.8,-.6,0),App.Vector(0,0,1),App.Vector(-.48,-.64,.6),"ZXY"))
view.fitAll()
stage=root/"03_build/exterior_stage.FCStd"
doc.saveAs(str(stage))
App.closeDocument(doc.Name)
doc=App.openDocument(str(stage))
doc.recompute()
mesh={}
count=0
for layer in data["layers"]:
    material=layer["material"]
    name=layer["group"]+"_"+material
    obj=doc.getObject(name)
    assert obj.Shape.isValid(),name
    assert max(abs(a-b) for a,b in zip(obj.ViewObject.ShapeColor,color(material)))<.01,name
    assert len(obj.Shape.Solids)==len(layer["solids"])+(name=="F01_Roof_alu"),name
    count+=len(obj.Shape.Solids)
    verts,faces=obj.Shape.tessellate(1)
    mesh[name]=[[list(verts[i]) for i in tri] for tri in faces]
checks={}
for key,d in doors.items():
    host=doc.getObject(d['host']+'_wall').Shape
    void=pocket(d)
    assert host.common(void).Volume<1,key
    leaves=doc.getObject(key+'_door').Shape.Solids
    assert len(leaves)==2 and all(abs(v.common(void).Volume-v.Volume)<1 for v in leaves),key
    if d['deck']:
        deck=doc.getObject('LINK_Deck'+str(d['deck'])+'_wall').Shape
        station=App.Vector(d['x'],d['y'],d['z'])
        assert deck.distToShape(Part.Vertex(station))[0]<.01,key
    checks[key]=dict(host=d['host'],opening_mm3=void.Volume,leaves=len(leaves),bottom=d['z'])
App.closeDocument(doc.Name)
stage.replace(root/"03_build/site_exterior_g37.FCStd")
(root/"03_build/exterior_mesh_g37.json").write_text(json.dumps(mesh),"utf8")
(root/"01_evidence/G3_7/checked.json").write_text(json.dumps(checks,indent=2),"utf8")
print("verified",len(mesh),count,flush=True)
