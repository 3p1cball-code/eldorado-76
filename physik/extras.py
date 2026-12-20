"""Lights, damage switches for lamps, click and key operation, steering wheel prop.
Executed by build.py after panels.py and drive.py. Lamp positions follow the meshes
(parts.json bounds); bulbs are the stock parts in vehicles/common/lightEmitters.
"""
# ------------------------------------------------------------- light bulbs
j['slots2']=[['name','allowTypes','denyTypes','default','description']]
# The game discovers plates via slotType, then draws the selected design and
# the player's registration on the common 30-15 mesh.
options={}
j['slots2'].append(['licenseplate_design_2_1',['licenseplate_design_2_1'],[],'','License Plate Design'])
for end,title,group,y,z,angle in [('F','Front','bumperF',-2.750,.322,0),('R','Rear','cabin',2.731,.5705,180)]:
    slot='eld76_licenseplate_'+end
    desc=title+' License Plate'
    j['slots2'].append([slot,[slot],[],slot,desc])
    rows=[j['flexbodies'][0]]
    for holder in (['plate_F','plate_surround'] if end=='F' else ['plate_surround_rear']):
        row=['eld76_'+holder,[group]]
        j['flexbodies'].remove(row)
        rows.append(row)
    rows.append(['licenseplate',[group],[],dict(pos=dict(x=0,y=y,z=z),rot=dict(x=0,y=0,z=angle))])
    options[slot]=dict(slotType=slot,information=dict(name=desc,authors='Alex Riedel',value=0),flexbodies=rows)
j['props']=[['func','mesh','idRef:','idX:','idY:','baseRotation','rotation','translation','min','max','offset','multiplier']]
# Filament response like the contemporary stock cars. One source for the light
# cone and its visible lens, with a separate 5 W parking filament.
channels=['lowbeam','highbeam','lowhighbeam','signal_L','signal_R','brakelight_signal_L','brakelight_signal_R']
j.setdefault('components',{})['electrics']={
    'customValues':[['electricsName','electricsFunction','electricsDefault']]+[
        [k+'_filament',f'electrics.{k} * electrics.electricalLoadCoef',0] for k in channels],
    'smoothers':[['electricsName','smootherType','params']]+[
        [k+'_filament','temporalNonLinear',[15,15] if 'signal' in k else [10,10]] for k in channels]}

def bulb(name,kind,electric,group_nodes,pos,rot,deform,desc):
    ref=nearest_frame(pos,group_nodes)
    var={'$electric':electric,'$nodeRef':ref[0],'$nodeX':ref[1],'$nodeY':ref[2],
         '$posX':pos[0],'$posY':pos[1],'$posZ':pos[2],'$rotX':rot[0],'$rotY':rot[1],'$rotZ':rot[2],
         '$deformGroup':deform}
    if kind.startswith('sealedBeam_'):var['$lightPattern']='US'
    j['slots2'].append([name,[kind],[],kind,desc,{'coreSlot':True,'variables':var}])
def nearest_frame(pos,keys):
    """Three close, well spread nodes that carry the lamp."""
    p=[q*1000 for q in pos]
    cand=nearest_mm(p,keys,8)
    a=cand[0]
    for b in cand[1:]:
        for c in cand[2:]:
            u=np.subtract(xyz[b],xyz[a]);v=np.subtract(xyz[c],xyz[a])
            if b!=c and np.linalg.norm(np.cross(u,v))>.25*np.linalg.norm(u)*np.linalg.norm(v):return a,b,c
    raise AssertionError(pos)
def nearest_mm(p,keys,n):
    return sorted(keys,key=lambda k:math.dist(xyz[k],[q*.001 for q in p]))[:n]

front=groups['nose']+groups['apron']
rear=[k for k in groups['cabin'] if k.startswith(('c15','c16','c14'))]+groups['bumperR']
for side,s in sides.items():
    # Quad rectangular sealed beams: outer lamp low and high, inner lamp high only.
    for mode,x,watts,angle in [('low',.765,40,-.57),('high',.765,50,0),('high',.578,50,0)]:
        ring='outer' if x>.67 else 'inner'
        bulb(f'eld76_{mode}_{ring}_{side}',f'sealedBeam_tungsten_{watts}W',mode+'beam_filament',
             flat(nose),(s*x,-2.69,.70),(angle,0,180),f'headlight_{side}_break',f'{watts} W {ring} {side}')
    bulb(f'eld76_park_{side}','incandescent_amber_5W','lowhighbeam_filament',groups['bumperF'],(s*.68,-2.625,.36),(0,0,180),f'signal_{side}_break',f'Standlicht {side}')
    bulb(f'eld76_signalF_{side}','incandescent_amber_21W',f'signal_{side}_filament',groups['bumperF'],(s*.70,-2.625,.36),(0,0,180),f'signal_{side}_break',f'Blinker vorn {side}')
    bulb(f'eld76_tail_{side}','incandescent_red_5W','lowhighbeam',rear,(s*.885,2.85,.60),(0,0,0),f'taillight_{side}_break',f'Rücklicht {side}')
    bulb(f'eld76_stop_{side}','incandescent_red_21W',f'brakelight_signal_{side}_filament',rear,(s*.885,2.85,.56),(0,0,0),f'taillight_{side}_break',f'Brems- und Blinklicht {side}')
    bulb(f'eld76_stop2_{side}','incandescent_red_21W','brakelights',rear,(s*.46,2.83,.46),(0,0,0),f'taillight_{side}_break',f'Bremslicht Stoßstange {side}')
    bulb(f'eld76_reverse_{side}','incandescent_white_21W','reverse',rear,(s*.30,2.84,.41),(0,0,0),f'taillight_{side}_break',f'Rückfahrlicht {side}')

# Lamp lenses light up via the glow map: the mesh carries a key material, the
# glow map swaps between the plain and the emissive version.
j['glowMap']={
    'eld76_marker':    {'simpleFunction':{'lowhighbeam':.49},'off':'eld76_lights','on':'eld76_lights_lit','on_intense':'eld76_lights_lit'},
    'eld76_sidemarker':{'simpleFunction':{'lowhighbeam':.49},'off':'eld76_atlas','on':'eld76_atlas_lit','on_intense':'eld76_atlas_lit'},
    # Round 13: dial without the printed needle, and the needle prop.
    'eld76_r13gauges': {'simpleFunction':{'lowhighbeam':.49},'off':'eld76_r13dial','on':'eld76_r13dial_dim','on_intense':'eld76_r13dial_dim'},
    'eld76_needle':    {'simpleFunction':{'lowhighbeam':.49},'off':'eld76_amber','on':'eld76_r13needle_lit','on_intense':'eld76_r13needle_lit'},
}
def filament(key,off,lit,inputs):
    j['glowMap']['eld76_'+key]=dict(simpleFunction=inputs,off='eld76_'+off,on='eld76_'+lit,
                                   materialEmissiveScaling={'on_max':1})
for lamp in ('headlamp','highlamp'):
    inputs={'highbeam_filament':1}
    if lamp=='headlamp':inputs['lowbeam_filament']=.49
    filament(lamp,'atlas','atlas_lit_hi',inputs)
    filament(lamp+'_lens','lens','lens_on',inputs)
for side in sides:
    inputs={'lowhighbeam_filament':.08,f'signal_{side}_filament':.92}
    filament('signal_'+side,'amber','amber_lit_hi',inputs)
    filament('ribs_'+side,'brass','brass_on',inputs)
    filament('taillight_'+side,'tail','tail_lit_hi',
             {'lowhighbeam_filament':.12,f'brakelight_signal_{side}_filament':.88})
# Per mesh: plain material -> glow key. Applied to the DAE copy in assets.py.
lamp_materials={'headlight_L':{'eld76_atlas':'eld76_headlamp'},'headlight_R':{'eld76_atlas':'eld76_headlamp'},
                'headlight_glass_L':{'eld76_atlas':'eld76_headlamp'},'headlight_glass_R':{'eld76_atlas':'eld76_headlamp'},
                'turnsignal_L':{'eld76_amber':'eld76_signal_L'},'turnsignal_R':{'eld76_amber':'eld76_signal_R'},
                'taillight_L':{'eld76_tail':'eld76_taillight_L'},'taillight_R':{'eld76_tail':'eld76_taillight_R'},
                'corner_L':{'eld76_lights':'eld76_marker'},'corner_R':{'eld76_lights':'eld76_marker'},
                'sidemarker_L':{'eld76_atlas':'eld76_sidemarker'},'sidemarker_R':{'eld76_atlas':'eld76_sidemarker'},
                'gauges':{'eld76_r13dial':'eld76_r13gauges'},'r13needle':{'eld76_amber':'eld76_needle'}}
for side in sides:
    for stem in ('headlight','headlight_glass'):
        source=stem+'_'+side
        new=stem+'_inner_'+side
        splits['eld76_'+source]='eld76_'+new
        parts['eld76_'+new]=parts['eld76_'+source].copy()
        skin(new,'nose')
        lamp_materials[new]={'eld76_atlas':'eld76_highlamp'}
    lamp_materials['headlight_glass_'+side]['eld76_lens']='eld76_headlamp_lens'
    lamp_materials['headlight_glass_inner_'+side]['eld76_lens']='eld76_highlamp_lens'
    lamp_materials['parking_'+side]={'eld76_brass':'eld76_ribs_'+side}

# Lamps break when the structure around them deforms or tears.
def lamp_break(group,centre,radius,members,ratio=.02,min_set=0):
    c=[q*.001 for q in centre]
    for a,b,opts in j['beams'][1:]:
        if a in members and b in members and math.dist(c,xyz[a])<radius and math.dist(c,xyz[b])<radius and 'deformGroup' not in opts:
            opts['deformGroup']=group
            opts['deformationTriggerRatio']=max(ratio,min_set/math.dist(xyz[a],xyz[b]))
for side,s in sides.items():
    lamp_break(f'headlight_{side}_break',(s*670,-2590,700),.30,set(front))
    # The stiffer apron lets the grille move back as a block. Also break the
    # lamps when the bucket is pushed against its bolts (about 45 mm set).
    for a,b,opts in j['beams'][1:]:
        if 'deformGroup' in opts or not opts.get('breakGroup','').endswith('Bolt'):continue
        lamp=a if a.startswith('nose') else b if b.startswith('nose') else None
        if lamp and math.dist(xyz[lamp],(s*.67,-2.59,.70))<.30:
            opts['deformGroup']=f'headlight_{side}_break'
            opts['deformationTriggerRatio']=round(.045/math.dist(xyz[a],xyz[b]),3)
    # The indicator moves on the bumper. Plastic set of the neighbouring
    # grille or a short backing tab alone shouldn't break the lens.
    lamp_break(f'signal_{side}_break',(s*690,-2620,360),.30,set(groups['bumperF']),.035,.0035)
    lamp_break(f'taillight_{side}_break',(s*800,2800,560),.30,set(rear),.06)
# Flexbody damage switches: glass cracks, lamp lenses go dark and broken.
lamp_glass={}
for side in sides:
    lamp_glass[f'headlight_glass_{side}']=(f'headlight_{side}_break','eld76_lens','eld76_fracture')
    lamp_glass[f'headlight_glass_inner_{side}']=lamp_glass[f'headlight_glass_{side}']
    lamp_glass[f'turnsignal_{side}']=(f'signal_{side}_break','eld76_amber','eld76_amber_dmg')
    lamp_glass[f'parking_{side}']=(f'signal_{side}_break','eld76_brass','eld76_amber_dmg')
    for stem in ('headlight_', 'headlight_inner_'):
        lamp_glass[stem+side]=(f'headlight_{side}_break','eld76_atlas','eld76_atlas')
    lamp_glass[f'taillight_{side}']=(f'taillight_{side}_break','eld76_tail','eld76_tail_dmg')
for row in j['flexbodies'][1:]:
    name=row[0][6:]
    if name in lamp_glass:
        g,base,dmg=lamp_glass[name]
        del row[2:]
        row.extend([[],dict(deformGroup=g,deformMaterialBase=base,deformMaterialDamaged=dmg,
                            deformSound='event:>Destruction>Vehicle>Glass>glassbreaksound2',deformVolume=.5)])

# --------------------------------------------------- operation: click and keys
actions={'eld76_doorL':('Driver door','Open or close the driver door','doorL'),
         'eld76_doorR':('Passenger door','Open or close the passenger door','doorR'),
         'eld76_roof':('Convertible top','Open or close the top; the side windows follow','roof')}
write(out/'eld76_default.interaction.json',{'fileversion':2,'actions':{
    k:{'order':2001+i,'onDown':f"controller.getControllerSafe('eld76Motion').toggle('{m}')",'title':t,'desc':d}
    for i,(k,(t,d,m)) in enumerate(actions.items())}})
(out/'inputmaps').mkdir(exist_ok=True)
for old in (out/'input_actions.json',out/'inputmaps'/'keyboard.json'):
    if old.exists():old.unlink()
# Format "alt f": modifier, space, key. alt+digit is taken by the camera keys.
write(out/'inputmaps'/'keyboard_eld76.json',{'bindings':[
    {'control':'alt f','action':'eld76_doorL'},{'control':'alt b','action':'eld76_doorR'},{'control':'alt v','action':'eld76_roof'}]})
j['triggers2']=[['id','idRef:','idX:','idY:','type','size','baseRotation','rotation','translation','baseTranslation']]
j['triggerEventLinks2']=[['triggerId:triggers2','triggerInput','inputAction']]
def trigger(tid,ref,x,y,size,action):
    j['triggers2'].append([tid,ref,x,y,'box',dict(zip('xyz',size)),{'x':0,'y':0,'z':0},{'x':0,'y':0,'z':0},
                           {'x':0,'y':0,'z':0},{'x':0,'y':0,'z':0}])
    j['triggerEventLinks2'].append([tid,'action0',action])
for side in sides:
    g='door'+side
    out_ref=[k for k in groups[g] if k.startswith(g+'_2_')]
    in_ref=[k for k in groups[g] if k.startswith(g+'in_2_')]
    handle=max(out_ref,key=lambda k:abs(xyz[k][1]-.0))   # rearmost outer node at handle height
    trigger(f'eld76_handle_{side}',handle,*nearest(handle,[k for k in groups[g] if k!=handle and k.startswith(g+'_')],2),(.18,.14,.12),'eld76_door'+side)
    inner=max(in_ref,key=lambda k:xyz[k][1])
    trigger(f'eld76_handleIn_{side}',inner,*nearest(inner,[k for k in groups[g] if k!=inner and k.startswith(g+'in_')],2),(.18,.14,.12),'eld76_door'+side)
trigger('eld76_topSwitch','header0','header1L','headerBL',(.45,.12,.10),'eld76_roof')
j['actionsEnabled']=[['id']]+[[k] for k in actions]

# Interior mirror: camera offset from the upper windshield header, in metres.
j['mirrors']=[['mesh','idRef:','id1:','id2:'],
    ['eld76_mirror_center','header0','header1R','headerLow0',
     dict(refBaseTranslation=dict(x=0,y=-.076759,z=-.11118),
          baseRotationGlobal=dict(x=5.5,y=0,z=19.8),label='Rearview Mirror')]]

# ----------------------------------------------------------- steering wheel
# Prop frame: origin at the hub, X and Y along two rim nodes, Z along the column.
prop_frames={}
for piece in ('steeringwheel','steering_trim'):
    assigned[piece]=['prop']
    mesh='eld76_'+piece
    prop_frames[mesh]=('steer0','steer1','steer2')
    assert math.dist(parts[mesh]['pivot'],xyz['steer0'])<1e-6
    axis=parts[mesh]['axis']
    # Rotation about +X by -78 degrees maps the DAE column axis onto the real one in
    # a right-handed frame. In the game that showed the wheel turned round (Alex,
    # round 4): BeamNG turns baseRotationGlobal the other way. Hence the plus sign.
    pitch=math.degrees(math.atan2(axis[1],axis[2]))
    mount=dict(baseTranslationGlobal=dict(zip('xyz',parts[mesh]['pivot'])),
               baseRotationGlobal=dict(x=pitch,y=0,z=0))
    j['props'].append(['steering',mesh,*prop_frames[mesh],dict(x=0,y=0,z=0),dict(x=0,y=0,z=1),
                       dict(x=0,y=0,z=0),-1000,1000,0,1,mount])

# ------------------------------------------------------- speedometer needle
# Sweep needle about the common pivot of the printed ticks (meshwork.py),
# between the scale and the odometer band. eld76Motion.lua converts the
# wheel speed to the angle of the non-linear scale (eld76_speedo, degrees,
# positive towards higher speeds, clockwise from the seat). The prop frame
# is the steering wheel's: local Z towards the driver, same global pitch
# convention. electrics.steering is negative to the right (console check,
# round 13) and the wheel turns the right way with rotation z=+1, so a
# positive prop angle is counterclockwise from the seat. Hence z=-1.
if str(root) not in sys.path:sys.path.insert(0,str(root))
import meshwork
assigned['r13needle']=['prop']
parts['eld76_r13needle']=dict(parts['eld76_gauges'])
pivot,pitch=meshwork.needle_pivot()
needle_ref=nearest_frame(tuple(pivot),groups['cabin'])
j['props'].append(['eld76_speedo','eld76_r13needle',*needle_ref,dict(x=0,y=0,z=0),dict(x=0,y=0,z=-1),
                   dict(x=0,y=0,z=0),-70,70,0,1,
                   dict(baseTranslationGlobal=dict(zip('xyz',(round(float(c),6) for c in pivot))),
                        baseRotationGlobal=dict(x=round(float(pitch),4),y=0,z=0))])
