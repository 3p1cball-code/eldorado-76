"""Sections on the evaluated model or its export. blender -b FILE -P lines.py -- [--dae] report.json"""
import bpy,json,sys
from pathlib import Path
import numpy as np

if '--dae' in sys.argv:
    # Read the actual reduced triangle positions in a disposable background scene.
    # Only the panels measured below are needed. All of them have identity transforms.
    import xml.etree.ElementTree as ET
    assert bpy.app.background
    root=Path(bpy.data.filepath).parent
    doc=ET.parse(root/'vehicles'/'eld76_cadillac'/'eld76_cadillac.dae')
    for el in doc.iter():el.tag=el.tag.split('}')[-1]
    parts={'hood','hood_spear','trunklid'}|{name+s for name in ('door_','quarter_R','fender_F') for s in 'LR'}
    for geo in doc.findall('library_geometries/geometry'):
        name=geo.get('name')
        if name[6:] not in parts:continue
        parts.remove(name[6:])
        ob=bpy.data.objects[name]
        assert ob.matrix_world.is_identity
        values=list(map(float,geo.findtext('mesh/source/float_array').split()))
        faces=[]
        for tri in geo.findall('mesh/triangles'):
            idx=list(map(int,tri.findtext('p').split()))[::len(tri.findall('input'))]
            faces.extend(zip(idx[0::3],idx[1::3],idx[2::3]))
        ob.modifiers.clear()
        me=bpy.data.meshes.new(name+'_DAE')
        me.from_pydata(list(zip(values[0::3],values[1::3],values[2::3])),[],faces)
        me.update()
        ob.data=me
    assert not parts,parts
    bpy.context.view_layer.update()

def hit(part,origin,direction):
    ob=bpy.data.objects['eld76_'+part]
    ok,p,_,_=ob.ray_cast(tuple(v*.001 for v in origin),direction)
    if ok:return p*1000

def upper(part,x,y):
    p=hit(part,(x,y,1800),(0,0,-1))
    if p is None:raise ValueError((part,x,y))
    return p.z

def gap(s,z):
    a,b=-960,-750
    for _ in range(16):
        y=(a+b)*.5
        p=hit('door_'+('L' if s>0 else 'R'),(1200*s,y,z),(-s,0,0))
        if p is not None and abs(p.x)>913:b=y
        else:a=y
    return b

def lip(s,front,y):
    part=('fender_F' if front else 'quarter_R')+('L' if s>0 else 'R')
    # The rear arch trim is a narrow separate strip, not a continuous panel.
    for b in range(550,830):
        p=hit(part,(1200*s,y,b),(-s,0,0))
        if p is not None and abs(p.x)>840:break
    else:raise ValueError((part,y))
    a=b-1
    for _ in range(16):
        z=(a+b)*.5
        p=hit(part,(1200*s,y,z),(-s,0,0))
        if p is not None and abs(p.x)>840:b=z
        else:a=z
    return b

report={}
def section(label,axis,start,stop,func):
    stations=list(range(start,stop+1,5))
    a=np.array([func(q) for q in stations])
    # 100 mm chord: local sag, independent of overall slope. Count only
    # reversals beyond 0.3 mm so mesh quantisation does not count as a dent.
    sag=a[10:-10]-(a[20:]+a[:-20])*.5
    turns=[]
    for i,v in enumerate(a):
        if not turns or abs(v-turns[-1][1])>.3:
            if len(turns)>=2 and (turns[-1][1]-turns[-2][1])*(v-turns[-1][1])>0:turns.pop()
            turns.append((stations[i],v))
    summary=dict(min_mm=round(float(min(a)),2),max_mm=round(float(max(a)),2),
                 turns=max(0,len(turns)-2),peak_sag_100mm=round(float(max(abs(sag))),2))
    print('Metric',label,summary)
    report[label]=dict(**summary,axis=axis,stations_mm=stations,values_mm=a.round(3).tolist())

for s,side in ((1,'L'),(-1,'R')):
    section('door_front_'+side,'z',370,900,lambda z:gap(s,z))
    section('front_lip_'+side,'y',-1930,-1550,lambda y:lip(s,True,y))
    section('rear_lip_'+side,'y',1220,1650,lambda y:lip(s,False,y))
    section('wing_'+side,'y',-2490,-1080,lambda y:upper('fender_F'+side,950*s,y))
    for x in (100,360,650):
        section('hood_'+side+str(x),'y',-2500,-1250,lambda y:upper('hood',x*s,y))
        section('deck_'+side+str(x),'y',1960,2510,lambda y:upper('trunklid',x*s,y))
print('Metric spear',[(y,round(upper('hood_spear',0,y)-upper('hood',0,y),2)) for y in range(-2660,-1325,50)])
Path(sys.argv[-1]).write_text(json.dumps(report,indent=1))
