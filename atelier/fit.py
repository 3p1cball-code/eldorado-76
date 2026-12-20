"""Fit the side view of the body onto the 1976 reference and lift the frame to factory standing height.

Reference: bilder/exterieur/30_conv_schwarz_serie_seite_links.jpg, a near orthographic studio shot
(both tyres the same size). Features in soll30.json come from soll_photo.py in the wheel frame:
wheel centres at z=.365 and the factory wheelbase. That frame does not depend on tyre deflection.
The low resolution coupe drawings (bilder/blueprints) agree within ~20 mm in height once the tyre
deflection (~40 mm) is allowed for; their door and windscreen positions belong to a 1973/74 car.

Photo samples are measurements, not interpolation constraints. Use a single broad vertical
datum for body and trim. Fit the side mouldings separately, without pulling the metal.
Wheels, axles and the drivetrain stay. The frame and the parts hung on it follow frame_dz(y):
Shop Manual Fig. 3-2 asks for 4-13/16..5-9/16 in between frame and rear axle.

Inside refine.py (before upp.py) it exports body_point, bodyp and frame_dz for the front package.
Standalone: blender -b FILE -P fit.py -- [test] [chassis] [save]
"""
import bpy,json,math,sys
import numpy as np
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
def _fit():
    root=Path(__file__).resolve().parent if '__file__' in globals() else Path(bpy.data.filepath).parent
    sys.path.insert(0,str(root))
    from datum import FIELD,rise
    g=globals();standalone='refine_fit' not in g and 'geo' not in g
    def obj(n):return bpy.data.objects['eld76_'+n]
    def smooth(t):
        t=max(0,min(1,t));return t*t*(3-2*t)
    soll=json.loads((root/'soll30.json').read_text())
    WF,WR=V((0,-1.711,.365)),V((0,1.497,.365))
    # Readings by eye on the equalised photo, metres in the wheel frame.
    HOOD=[(-2.68,.930),(-2.60,.958),(-2.50,.980),(-2.30,1.000),(-2.00,1.020),(-1.60,1.035),(-1.30,1.045)]
    DOOR_TOP=1.003
    WINDSCREEN_TOP=1.365
    TOP_RISE=.042    # factory height 1374 mm is loaded; static tyre deflection in the photo ~42 mm
    LAMP=(-2.500,-2.195,.645,.735)
    DOOR_CUT=(-.870,.545)
    BODY_EXTRA={'bay_liners','core_support','enginebay','underpan','radiator'}
    def group(o):
        try:return int(o.users_collection[0].name[:2])
        except (ValueError,IndexError):return None
    def is_body(o):
        if o.type!='MESH' or not o.name.startswith('eld76_'):return False
        return group(o) in (1,2,3,8,9,10) or o.name[6:].split('.')[0] in BODY_EXTRA
    def tree(names):
        dg=bpy.context.evaluated_depsgraph_get();verts=[];faces=[]
        for n in names:
            o=bpy.data.objects.get('eld76_'+n)
            if not o:continue
            ev=o.evaluated_get(dg);me=ev.to_mesh();mw=o.matrix_world
            base=len(verts);verts+=[mw@v.co for v in me.vertices]
            faces+=[[base+i for i in p.vertices] for p in me.polygons]
            ev.to_mesh_clear()
        return BVHTree.FromPolygons(verts,faces)
    side=tree(['fender_FL','door_L','quarter_RL','body','corner_L','rear_panel'])
    def edge_from_side(y,z,xmin=.80):
        hit=side.ray_cast(V((1.6,y,z)),V((-1,0,0)))
        return hit[0] is not None and hit[0].x>xmin
    def ours_arch(c,deg):
        t=math.radians(deg);d=V((0,math.sin(t),math.cos(t)))
        for r in np.arange(.22,.70,.001):
            p=c+d*float(r)
            if edge_from_side(p.y,p.z):return p
        return None
    def top_of(t,y,xs=np.arange(0,1.0,.02),z0=1.8):
        best=None
        for x in xs:
            hit=t.ray_cast(V((float(x),y,z0)),V((0,0,-1)))
            if hit[0] is not None and (best is None or hit[0].z>best):best=hit[0].z
        return best
    def bottom_edge(y):
        for z in np.arange(.20,.45,.002):
            if edge_from_side(y,float(z),.85):return float(z)
        return None
    pairs=[]
    def pair(kind,a,b,wt=1.):
        if a is not None and b is not None and a[1] is not None:pairs.append((kind,(float(a[0]),float(a[1])),(float(b[0]),float(b[1])),wt))
    for key,c in (('arch_F',WF),('arch_R',WR)):
        for deg,r,y,z in soll[key]:
            if key=='arch_R' and z>.80:continue                    # stray reading above the rear lip
            if key=='arch_F' and y<-1.711 and z<.49:continue       # bumper end and valance confuse the lip
            p=ours_arch(c,deg)
            if p is not None:pair(key,(p.y,p.z),(y,z),2.)
    mo=np.array(soll['moulding']);slope,icept=np.polyfit(mo[:,0],mo[:,1],1)
    for y in np.arange(-1.40,1.10,.10):
        if -1.46<y<-.912 or -.905<y<.526 or .532<y<1.102:pair('moulding',(y,.6186),(y,icept+slope*y))
    for y,z in soll['sill_reflection'][::5]:pair('sill',(y,bottom_edge(y)),(y,z),.7)
    deck=tree(['body','quarter_RL','trunklid','rear_panel'])
    for y,z in soll['deck_top']:
        if 1.74<y<2.62:pair('deck',(y,top_of(deck,y)),(y,z))
    hood=tree(['hood','fender_FL','body','grille','corner_L','headlight_L'])
    for y,z in HOOD:pair('hood',(y,top_of(hood,y)),(y,z),1.5)
    door=tree(['door_L'])
    for y in (-.70,-.40,-.10,.20,.45):pair('door_top',(y,top_of(door,y,np.arange(.70,1.03,.01))),(y,DOOR_TOP))
    pts=[obj('windscreen_frame').matrix_world@v.co for v in obj('windscreen_frame').data.vertices]
    tip=max(pts,key=lambda p:p.z);pair('windscreen',(tip.y,tip.z),(tip.y,WINDSCREEN_TOP),2.)
    pts=[obj('convertible_top').matrix_world@v.co for v in obj('convertible_top').data.vertices]
    tip=max(pts,key=lambda p:p.z);pair('top',(tip.y,tip.z),(tip.y,tip.z+TOP_RISE))
    pts=[obj('sidemarker_L').matrix_world@v.co for v in obj('sidemarker_L').data.vertices]
    ys=[p.y for p in pts];zs=[p.z for p in pts]
    # Centre only: the lamp is 65 mm high in the model, the photo shows ~90 mm with bezel.
    pair('lamp',((min(ys)+max(ys))/2,(min(zs)+max(zs))/2),((LAMP[0]+LAMP[1])/2,(LAMP[2]+LAMP[3])/2),2.)
    pts=[p for p in (obj('door_L').matrix_world@v.co for v in obj('door_L').data.vertices) if p.x>.9]
    for z in (.45,.60,.75,.90):
        band=[p.y for p in pts if abs(p.z-z)<.015]
        if band:pair('door_cut',(min(band),z),(DOOR_CUT[0],z),1.5);pair('door_cut',(max(band),z),(DOOR_CUT[1],z),1.5)
    # Bumpers hang on the frame horns and agree with the photo within a few millimetres.
    for y,z in ((-2.80,.42),(-2.80,.58),(2.80,.36),(2.80,.55)):pair('bumper',(y,z),(y,z))
    report={'reference':soll['photo'],'field':FIELD,
            'moulding_line':{'z_at_y0':round(float(icept),4),'slope':round(float(slope),5)},
            'samples':[]}
    for k,(y,z),(ty,tz),_ in pairs:
        final=z+float(rise(y,z))
        if k=='door_cut':tz=final
        if k=='lamp':final=.690
        if k=='moulding':final=icept+slope*y
        report['samples'].append(dict(kind=k,source=[y,z],target=[ty,tz],mapped=[y,final],
            delta_mm=[round(1000*(y-ty),1),round(1000*(final-tz),1)]))
    def body_point(p):
        return V((p[0],p[1],p[2]+rise(p[1],p[2])))
    # Frame: unchanged under the front cradle (drivetrain and front suspension geometry stay).
    # Side rails under the floor get a shallower section: lower flange +45 mm, upper flange +8 mm,
    # so they no longer hang below the sill and still clear the carpet. Over the rear axle +20 mm,
    # as far as the floor of the top well allows. Fig. 3-2 asks for ~132 mm frame to axle; see README.
    def frame_dz(y,z=.25):
        mid=smooth((y+1.25)/.50)*(1-smooth((y-.75)/.40))
        rear=smooth((y-1.00)/.30)*(1-smooth((y-2.00)/.30))
        return mid*(.008+.037*min(1,max(0,(.300-z)/.12)))+.020*rear
    def warp_object(o,fn):
        me=o.data;mw=o.matrix_world.copy();co=np.empty(len(me.vertices)*3);me.vertices.foreach_get('co',co)
        world=co.reshape(-1,3)@np.array(mw.to_3x3()).T+np.array(mw.translation)
        # Flexbodies keep their origin at 0; props carry their pivot along with the field.
        new=fn(world);newloc=fn(np.array(o.location)[None,:])[0] if o.location.length>1e-9 else np.zeros(3)
        o.location=V(newloc.tolist());inv=np.linalg.inv(np.array(o.matrix_basis.to_3x3()))
        me.vertices.foreach_set('co',((new-newloc)@inv.T).ravel());me.update()
    def body_fn(world):
        out=world.copy();out[:,2]+=rise(world[:,1],world[:,2])
        return out
    def frame_fn(world):
        out=world.copy();out[:,2]+=np.array([frame_dz(y,z) for y,z in world[:,1:3]]);return out
    def repose(name,fixed,moving,stretch=False):
        a=V(fixed);b=V(moving);b2=b+V((0,0,frame_dz(b.y,b.z)))
        q=(b-a).rotation_difference(b2-a);s=(b2-a).length/(b-a).length;u=(b2-a).normalized()
        def fn(world):
            out=[]
            for p in world:
                v=q@(V(p.tolist())-a)
                if stretch:v=v+u*(v.dot(u)*(s-1))
                out.append(list(a+v))
            return np.array(out)
        warp_object(obj(name),fn)
    apply=not standalone or 'test' in sys.argv
    if apply:
        moved=[o for o in bpy.data.objects if is_body(o)]
        for o in moved:warp_object(o,body_fn)
        # Side photo 30: allow more space aft of the front tyre; centre the
        # rear opening farther aft. Carry the tub returns and skirts with it.
        # One broad plateau per opening, fading out before seams and shoulders.
        def aperture(world):
            x,y,z=world.T
            def ramp(t):
                t=np.clip(t,0.,1.)
                return t*t*t*(10+t*(-15+6*t))
            front=.038*ramp((y+1.85)/.38)*ramp((-y-.945)/.29)
            rear=.029*ramp((y-.59)/.44)*ramp((2.46-y)/.50)
            out=world.copy()
            # Keep the engine-side tub fixed where it meets the bay liner.
            out[:,1]+=(front*ramp((abs(x)-.875)/.083)+rear*ramp((abs(x)-.76)/.155))*ramp((.935-z)/.20)
            return out
        for o in moved:
            if o.name[6:].startswith(('fender_F','wheelhouse_','quarter_R','skirt_','script_')) or o==obj('body'):
                warp_object(o,aperture)
        report['arch_offset_mm']={'front_trailing':38,'rear':29}
        # Level the two rectangular corner lamps as units, independently of the wing.
        for sd in ('L','R'):
            me=obj('sidemarker_'+sd).data
            vs=me.vertices
            ends=[f(v.co.y for v in vs) for f in (min,max)]
            centres=[]
            for y in ends:
                band=[v.co.z for v in vs if abs(v.co.y-y)<.005]
                centres.append((min(band)+max(band))*.5)
            for v in vs:
                t=(v.co.y-ends[0])/(ends[1]-ends[0])
                v.co.z+=.690-((1-t)*centres[0]+t*centres[1])
            me.update()
        report['body_objects']=sorted(o.name for o in moved)
    if apply and (not standalone or 'chassis' in sys.argv):
        for n in ('frame','exhaust','tailpipe_lip'):warp_object(obj(n),frame_fn)
        for s,sd in ((1,'L'),(-1,'R')):
            f,r=V((.460*s,-1.556,.253)),V((.405*s,-.184,.249))     # torsion bar: arm end fixed, crossmember end lifted
            warp_object(obj('torsionbar_'+sd),lambda w:np.column_stack([w[:,0],w[:,1],w[:,2]+frame_dz(r.y,r.z)*np.clip((w[:,1]-f.y)/(r.y-f.y),0,1)]))
            repose('link_R_lower_'+sd,(.597*s,1.497,.308),(.621*s,.797,.237))
            repose('link_R_upper_'+sd,(.397*s,1.497,.426),(.187*s,.797,.355))
            repose('spring_R_'+sd,(.462*s,1.497,.411),(.462*s,1.497,.689),True)
            repose('damper_R'+sd,(.617*s,1.579,.304),(.382*s,1.678,.710))
            lo=V((.617*s,1.579,.304));hi=V((.382*s,1.678,.710));hi2=hi+V((0,0,frame_dz(hi.y,hi.z)))
            q=(hi-lo).rotation_difference(hi2-lo)
            warp_object(obj('damper_rod_R'+sd),lambda w:np.array([list(hi2+q@(V(p.tolist())-hi)) for p in w]))
            repose('endlink_R'+sd,(.640*s,1.456,.239),(.640*s,1.456,.387),True)
        report['frame_dz_mm']={'%d (bottom/top)'%y:[round(frame_dz(y/1000,.18)*1000,1),round(frame_dz(y/1000,.30)*1000,1)] for y in range(-2400,2601,200)}
    bpy.context.view_layer.update()
    (root/'fit_side.json').write_text(json.dumps(report,indent=1))
    return body_point,frame_dz,(float(icept),float(slope)),apply
body_point,frame_dz,_line,_applied=_fit()
def bodyp(p_mm):
    return body_point(V(p_mm)*.001)*1000
if 'run_all' in globals() and _applied:
    # Match the ends in depth as well as in side elevation. The door strip was
    # compressed with the handle in refine.py. Restore the same section on all six ends.
    LINE=_line
    for _sd in ('L','R'):
        for _base,_ends in [('fender_F',(1.0028,1.0033)),('door_',(1.0033,1.0035)),('quarter_R',(1.0035,1.0094))]:
            _me=obj(_base+_sd).data
            for _faces in _islands(_me):
                if not _me.materials[_me.polygons[_faces[0]].material_index].name.startswith('eld76_chrome'):continue
                _vs={v for f in _faces for v in _me.polygons[f].vertices}
                _p=[_me.vertices[v].co for v in _vs]
                _ys=[q.y for q in _p];_zs=[q.z for q in _p]
                if max(_ys)-min(_ys)<.4 or max(_zs)-min(_zs)>.09 or min(abs(q.x) for q in _p)<.95:continue
                _mid=(min(_ys)+max(_ys))*.5
                for _side,_peak in enumerate(_ends):
                    _cap=[q for q in _p if (q.y>_mid)==_side]
                    _xmax=max(abs(q.x) for q in _cap);_xmin=min(abs(q.x) for q in _cap)
                    _zmax=max(q.z for q in _cap);_zmin=min(q.z for q in _cap)
                    _offset=max(_ys)-1.070 if _base=='quarter_R' and _side else 0
                    for q in _cap:
                        q.y-=_offset
                        q.x=math.copysign(_peak-.0098*(_xmax-abs(q.x))/(_xmax-_xmin),q.x)
                        q.z=LINE[0]+LINE[1]*q.y+.010*((q.z-_zmin)/(_zmax-_zmin)-.5)
            _me.update()
if 'geo' in globals() and _applied:
    # Rocker chrome after photo 30: ribbed strip from ~316 to ~383 mm (wheel frame), slightly falling to the rear.
    from datum import rise as _rise
    # Sweep one folded profile along the sill. Sampling the panel gaps had
    # pulled individual ribs into the bodywork at the front door cut.
    _prof=[(944,295),(950,296),(963,308),(964,310),(964.5,314),(965,323),
           (970,336),(974,346),(973.5,347),(974,348),(975.8,349),
           (976.2,351),(975.5,352),(976,353),(978,354),(978.4,356),
           (977.6,357),(978,358),(980,359),(980.4,361),(977,362)]
    for _s,_sd in ((1,'L'),(-1,'R')):
        _rows=[]
        for _y in seq(-1212,1044,48):
            _bow=1.25*(_y/1100)**2
            _rows.append([(_s*(x+_bow),_y,z+1000*float(_rise(_y*.001,z*.001))) for x,z in _prof])
        geo('rocker_bead_'+_sd,2)
        grid(C,_rows if _s<0 else _rows[::-1]);finish(1.2)
        print('Rocker chrome',_sd,len(_rows),'stations',flush=True)
if 'standalone' in sys.argv or ('test' in sys.argv and 'save' in sys.argv):
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(bpy.data.filepath).parent/'fit_test.blend'),compress=True)
