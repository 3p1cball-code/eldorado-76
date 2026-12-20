import bpy,json,sys
from pathlib import Path
from collections import Counter,defaultdict
from mathutils import Vector,Matrix
root=Path(__file__).parent
sys.path.insert(0,str(root))
from ortho import ortho
sc=bpy.context.scene
def comps(me):
    p=list(range(len(me.vertices)))
    def find(i):
        while p[i]!=i:
            p[i]=p[p[i]];i=p[i]
        return i
    for e in me.edges:
        i,j=map(find,e.vertices)
        if i!=j:p[max(i,j)]=min(i,j)
    sets=defaultdict(list)
    for f in me.polygons:sets[find(f.vertices[0])].append(f.index)
    return sorted(sets.values(),key=lambda g:(-len(g),g[0]))
def report(o):
    me=o.data; vs=[o.matrix_world@v.co for v in me.vertices]
    islands=comps(me)
    details=[]
    for i,faces in enumerate(islands):
        verts={v for f in faces for v in me.polygons[f].vertices}
        pts=[vs[v] for v in verts]
        lo,hi=[[round(fn(p[k] for p in pts)*1000) for k in range(3)] for fn in (min,max)]
        mat=Counter(me.polygons[f].material_index for f in faces)
        details.append([i,len(faces),lo,hi,dict(mat.most_common())])
    return details
def inspect47():
    # Native coordinates cm; longitudinal axis towards the grille, x=614.00 front.
    mx=Matrix(((0,.01,0,-6.7581),(-.01,0,0,4.413),(0,0,.01,3.614),(0,0,0,1)))
    result={}
    for o in list(sc.objects):
        if o.type!='MESH':continue
        mat=mx@o.matrix_world
        o.parent=None
        o.matrix_world=mat
        if len(o.data.vertices)<200 and not o.data.materials:o.hide_render=True
        for m in o.data.materials:
            if not m:continue
            c=(.66,.57,.34)
            if 'chrom' in m.name: c=(.32,.37,.45)
            if 'gummi' in m.name or 'black' in m.name:c=(.045,.04,.04)
            if 'licht' in m.name:c=(.65,.01,.01)
            if m.name=='Leder':c=(.84,.77,.71)
            m.diffuse_color=(*c,1)
    bpy.context.view_layer.update()
    for o in sc.objects:
        if o.type!='MESH': continue
        data=report(o)
        print(o.name,len(data),data[:1])
        result[o.name]=data
    (root/'islands.json').write_text(json.dumps(result,ensure_ascii=False))
    bpy.ops.wm.save_as_mainfile(filepath=str(root/'oriented.blend'),compress=True)
    ortho(sc,'Original',['Links','Rechts','Top','Frontansicht','Heckansicht'])
if __name__=='__main__':inspect47()
