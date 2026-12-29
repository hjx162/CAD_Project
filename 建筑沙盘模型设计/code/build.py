"""使用 FreeCAD 内置 Python 从项目根目录执行。"""
import FreeCAD as App
import Part
import json
from pathlib import Path

root = Path("model_v1")
data = json.loads((root/"02_data/model.json").read_text("utf8"))
assert data["unit"] == "mm"
target = (root/"03_build/site_white.FCStd").resolve()
doc = App.newDocument("WhiteModel")
groups = {}
for part in data["parts"]:
    name = part["id"]
    key = name.split("_")[0]
    if key not in groups:
        groups[key] = doc.addObject("App::DocumentObjectGroup", "Group_"+key)
        groups[key].Label = key
    obj = doc.addObject("Part::Feature", name)
    groups[key].addObject(obj)
    obj.addProperty("App::PropertyString", "DrawingSource", "Evidence")
    obj.DrawingSource = part["source"]
    xs = [x for x,y in part["xy"]]
    slope = part["rise"] / (max(xs)-min(xs))
    corners = [App.Vector(x,y,part["z"]+slope*(x-min(xs))) for x,y in part["xy"]]
    face = Part.Face(Part.makePolygon(corners + corners[:1]))
    obj.Shape = face.extrude(App.Vector(0,0,part["height"]))
    assert obj.Shape.isValid() and obj.Shape.Volume > 0, name
doc.recompute()
stage = target.with_name("candidate.FCStd")
doc.saveAs(str(stage))
App.closeDocument(doc.Name)
doc = App.openDocument(str(stage))
doc.recompute()
mesh = {}
for part in data["parts"]:
    obj = doc.getObject(part["id"])
    assert obj.Shape.isValid() and len(obj.Shape.Solids)==1
    vertices, faces = obj.Shape.tessellate(1)
    mesh[obj.Name] = [[list(vertices[i]) for i in tri] for tri in faces]
for name, dim, expected in [("F01_L01","XLength",114150),("LINK_Deck2","XLength",10750),
                            ("O02_L01","YLength",55800),("G03_Gate","YLength",13400)]:
    assert abs(getattr(doc.getObject(name).Shape.BoundBox,dim)-expected)<0.01
for n,(left,right) in enumerate([(5000,5000),(9350,9000),(13700,13700),(18050,18400),(22600,22600)],1):
    vertices = doc.getObject("LINK_Deck"+str(n)).Shape.Vertexes
    for x,z in [(14450,left),(25200,right)]:
        assert abs(max(v.Point.z for v in vertices if abs(v.Point.x-x)<0.01)-z)<0.01
App.closeDocument(doc.Name)
stage.replace(target)
(root/"03_build/mesh.json").write_text(json.dumps(mesh),"utf8")
print("Reopened and checked",len(mesh),"solids", App.Version()[:3])
