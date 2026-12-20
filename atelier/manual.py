"""Apply manual vertex edits made by Alex in the live Blender session.

Each file in manual/*.json holds the final world positions of one object (flexbody, origin 0).
The topology must match the generated mesh; otherwise the build stops instead of guessing.
"""
import json
for path in sorted((root/'manual').glob('*.json')):
    data=json.loads(path.read_text())
    ob=bpy.data.objects[data['object']]
    me=ob.data
    assert ob.location.length<1e-6 and len(me.vertices)==len(data['vertices']),(path.name,len(me.vertices),len(data['vertices']))
    for v,co in zip(me.vertices,data['vertices']):v.co=co
    me.update()
    print('Manual',path.name,len(me.vertices),flush=True)
