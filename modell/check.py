"""Verify the actual interchange file, independently of Blender."""
from pathlib import Path
import json, math
from collections import Counter
import xml.etree.ElementTree as ET

root=Path(__file__).resolve().parent
folder=root/'vehicles'/'eld76_cadillac'
meta=json.loads((root/'parts.json').read_text())
mats=json.loads((folder/'main.materials.json').read_text())
xml=ET.parse(folder/'eld76_cadillac.dae')
for el in xml.iter():
    el.tag=el.tag.split('}')[-1]
assert xml.findtext('asset/up_axis')=='Z_UP' and xml.find('asset/unit').get('meter')=='1'
ids=[el.get('id') for el in xml.iter() if el.get('id')]
assert len(ids)==len(set(ids))
idx=set(ids)
for el in xml.iter():
    for k in ('url','source','target'):
        if el.get(k,'').startswith('#'): assert el.get(k)[1:] in idx
nodes={n.get('name'):n for n in xml.findall('.//visual_scene/node')}
assert set(nodes)==set(meta)
assert {m.get('name') for m in xml.findall('library_materials/material')}==set(mats)
assert (folder/'eld76_palette.color.png').read_bytes()[:8]==b'\x89PNG\r\n\x1a\n'
for k,m in mats.items():
    for field in ('baseColorMap','colorPaletteMap'):
        ref=m['Stages'][0].get(field)
        if ref:
            assert ref.startswith('/vehicles/eld76_cadillac/'),ref
            assert (root/ref[1:]).read_bytes()[:8]==b'\x89PNG\r\n\x1a\n',ref
bounds=[];count=0; axles={}
for geo in xml.findall('library_geometries/geometry'):
    name=geo.get('name'); n=nodes[name]; obj=meta[name]
    matrix=list(map(float,n.findtext('matrix').split()))
    pivot=matrix[3:12:4]
    assert all(abs(q-v)<1e-6 for q,v in zip(pivot,obj['pivot']))
    if obj['role']=='flexbody': assert pivot==[0,0,0]
    if name.startswith('eld76_tire_lr78_15_'): axles[name[-2:]]=pivot
    sizes={}; nt=0;edges=Counter()
    for src in geo.findall('mesh/source'):
        arr=src.find('float_array')
        vals=list(map(float,arr.text.split()))
        acc=src.find('technique_common/accessor')
        entries=int(acc.get('count'))
        assert len(vals)==int(arr.get('count'))==entries*int(acc.get('stride'))
        assert all(map(math.isfinite,vals))
        sizes['#'+src.get('id')]=entries
        if src.get('id').endswith('-positions'):
            sizes['#'+geo.find('mesh/vertices').get('id')]=entries
            if name.startswith('eld76_tire_lr78_15_'):
                xs,ys,zs=(vals[j::3] for j in range(3))
                assert .242<max(xs)-min(xs)<.246,name
                # A baked footprint stretched to the correct bounding box is still out of round.
                for a in range(0,360,10):
                    c,s=math.cos(math.radians(a)),math.sin(math.radians(a))
                    support=max(c*y+s*z for y,z in zip(ys,zs))
                    assert .361<support<.369,(name,a,support)
            if not name.startswith('eld76_mirror'):
                bounds.append([[f(vals[j::3])+pivot[j] for j in range(3)] for f in (min,max)])
    for tri in geo.findall('mesh/triangles'):
        inputs=tri.findall('input')
        assert {it.get('semantic') for it in inputs}=={'VERTEX','NORMAL','TEXCOORD'}
        mat=tri.get('material').removesuffix('-material')
        assert mat in mats and mats[mat]['mapTo']==mat and mat in obj['materials']
        if mat=='eld76_main': assert len(inputs)==4
        data=list(map(int,tri.findtext('p').split()))
        vi=data[::len(inputs)]
        for a,b,c in zip(vi[0::3],vi[1::3],vi[2::3]):
            assert a!=b and b!=c and c!=a,name
            for x,y in ((a,b),(b,c),(c,a)):edges[min(x,y),max(x,y)]+=1
        nt+=int(tri.get('count'))
        assert len(data)==int(tri.get('count'))*3*len(inputs)
        for i in inputs:
            sub=data[int(i.get('offset'))::len(inputs)]
            assert min(sub)>=0 and max(sub)<sizes[i.get('source')]
    assert nt==obj['triangles'] and nt>0,name
    assert set(edges.values())=={2},(name,Counter(edges.values()))
    count+=nt
assert count==sum(el['triangles'] for el in meta.values())
lo=[min(b[0][j] for b in bounds) for j in range(3)]
hi=[max(b[1][j] for b in bounds) for j in range(3)]
dims=[round(1000*(hi[j]-lo[j]),2) for j in (1,0,2)]
# Height with unloaded tyres: factory 1374 mm is the loaded car, the tyres deflect ~42 mm (README, Massabgleich).
assert dims[:2]==[5692,2027] and 1405<=dims[2]<=1425 and abs(lo[2])<1e-6,(lo,hi,dims)
for tag,track in [('F',1.618),('R',1.615)]:
    l,r=axles[tag+'L'],axles[tag+'R']
    assert abs(l[0]-r[0]-track)<1e-6 and abs(l[2]-.365)<1e-6 and l[1:]==r[1:]
assert abs(axles['RL'][1]-axles['FL'][1]-3.208)<1e-6 and axles['FL'][1]<0
print(len(nodes),'meshes,',count,'triangles,',len(mats),'materials')
print('L/W/H mm, closed, excluding mirrors:',dims,'ground:',round(lo[2],6))
print('Wheel centres:',axles)
