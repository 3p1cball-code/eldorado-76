"""Bake translations only in the test DAE. All test meshes are flexbodies."""
import re
import copy
import random
import meshwork
from PIL import Image,ImageDraw

def unwarp(value):
    t=max(0,min(1,value))
    return t*t*t*(10+t*(-15+6*t))

def kickup(pts):
    # Taper the underside of the rear rail at the axle. Leave the top flange
    # and body mounts fixed, including the trunk and top well interface.
    for i in range(0,len(pts),3):
        x,y,z=pts[i:i+3]
        weight=unwarp((.465-abs(y-1.497))/.328)*unwarp((.652-z)/.168)
        pts[i+2]+=.065*weight

def new_uv(uv):
    for j in range(2):
        lo,hi=min(uv[j::2]),max(uv[j::2])
        assert hi-lo>1e-5
        uv[j::2]=[.005+.99*(v-lo)/(hi-lo) for v in uv[j::2]]

def divided_geometry(name,block):
    """Partition triangles of the exporter’s position/normal/UV indexed meshes."""
    src=[i for i,l in enumerate(block) if l.startswith('<source ')]
    arrays=[np.array(block[i].split('>',2)[2].split('<')[0].split()).reshape(-1,d)
            for i,d in zip(src,(3,3,2))]
    assert len(src)==3 and not any(parts[name]['pivot'])
    coords=arrays[0].astype(float)
    sets=[]
    for i,line in enumerate(block):
        if not line.startswith('<triangles '):continue
        assert block[i+2].startswith('<p>')
        indices=np.array(block[i+2][3:].split('<')[0].split(),int).reshape(-1,3,3)
        p=coords[indices[:,:,0]]
        x,y,z=p.mean(axis=1).T
        if 'rocker_bead' in name:
            mask=(y>-.883)&(y<.527)&(np.abs(p[:,:,0]).min(axis=1)>.968)
        elif 'window_binding' in name:
            mask=y>.537
        elif 'parking_optics' in name:
            # Corner lamp ribs on the fender stay; reflectors behind the bumper lens split off.
            mask=abs(x)<.86
        elif 'plate_surround' in name:
            mask=y>0
        elif name in glass_int:
            # Faces turned towards the cabin go to the inner shell, rims included.
            n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
            m=p.mean(axis=1)
            ref=np.column_stack([np.zeros(len(m)),np.clip(m[:,1],-1.5,1.5),np.full(len(m),.62)])
            mask=(n*(m-ref)).sum(axis=1)<0
        else:
            # Keep the one-piece chrome bezel as a unit.
            mask=(abs(x)<.671)&('eld76_chrome' not in line)
        sets.append((i,indices,mask))
    def counted(line,n):return re.sub(r'count="\d+"',f'count="{n}"',line)
    for second,label in enumerate((name,splits[name])):
        lines=block.copy()
        chunks=[t[m==second] for _,t,m in sets]
        indices=np.concatenate(chunks).reshape(-1,3)
        assert len(indices)>0
        for col,(i,array) in enumerate(zip(src,arrays)):
            used=sorted(set(indices[:,col]))
            lookup={v:n for n,v in enumerate(used)}
            indices[:,col]=[lookup[v] for v in indices[:,col]]
            vals=array[used].ravel()
            head=block[i].split('>',2)
            lines[i]=counted(head[0]+'>'+head[1]+'>',len(vals))+' '.join(vals)+'</float_array>\n'
            lines[i+1]=counted(block[i+1],len(used))
            if col==0:parts[label]['vertices']=len(used)
        start=0
        for (i,_,_),chunk in zip(sets,chunks):
            if not len(chunk):
                lines[i:i+3]=['','','']
                continue
            lines[i]=counted(block[i],len(chunk))
            end=start+3*len(chunk)
            lines[i+2]='<p>'+' '.join(map(str,indices[start:end].ravel()))+'</p></triangles>\n'
            start=end
        for l in lines:
            if not l:continue
            l=l.replace(name,label)
            if second and name in glass_int:l=l.replace('material="eld76_glass-material"','material="eld76_glass_int-material"')
            yield l

def split_stream(fp):
    for line in fp:
        if line.startswith(('<node ','<geometry ')):
            key=line.split('name="')[1].split('"')[0]
            if key in splits:
                if line.startswith('<node '):
                    yield line
                    twin=line.replace(key,splits[key])
                    if key in glass_int:
                        twin=twin.replace('symbol="eld76_glass-material" target="#eld76_glass-material"',
                                          'symbol="eld76_glass_int-material" target="#eld76_glass_int-material"')
                    yield twin
                else:
                    block=[line]
                    for l in fp:
                        block.append(l)
                        if l.startswith('</mesh></geometry>'):break
                    yield from divided_geometry(key,block)
                continue
        yield line

def frame_of(mesh):
    """Right-handed DAE basis, matched by the explicit global pitch in extras.py."""
    r,x,y=(np.array(xyz[k]) for k in prop_frames[mesh])
    u=(x-r)/np.linalg.norm(x-r)
    w=(y-r)-u*u.dot(y-r);w/=np.linalg.norm(w)
    return u,w,np.cross(u,w)
art=src/'vehicles'/car
file=art/(car+'.dae')
seen=set()
glow_keys={}
for mesh,swap in lamp_materials.items():
    for off,key in swap.items():glow_keys[key]=off
name=None
glow_faces=set()
glow_bindings=set()
surface_materials={}
node_materials={}
with file.open() as read,(out/file.name).open('w') as dest:
    for line in split_stream(meshwork.adapt(read,parts,sk('body'))):
        if line.startswith('</library_materials>'):
            # Glow keys share the effect of their plain material.
            line=''.join(f'<material id="{k}-material" name="{k}"><instance_effect url="#{k}-fx"/></material>\n'
                         for k,off in glow_keys.items())+line
            line='<material id="eld76_glass_int-material" name="eld76_glass_int"><instance_effect url="#eld76_glass-fx"/></material>\n'+line
            line='<material id="eld76_lr78-material" name="eld76_lr78"><instance_effect url="#eld76_tire-fx"/></material>\n'+line
            line='<material id="eld76_mirror_F-material" name="mirror_F"><instance_effect url="#eld76_chrome-fx"/></material>\n'+line
        if line.startswith('<effect '):
            for key,off in glow_keys.items():
                # The retouched dial has no effect of its own in the source.
                off={'eld76_r13dial':'eld76_atlas'}.get(off,off)
                if f'id="{off}-fx"' in line:
                    dest.write(line.replace(f'id="{off}-fx"',f'id="{key}-fx"'))
        if line.startswith('<geometry '):
            name=line.split('name="')[1].split('"')[0]
            loc=parts[name]['pivot']
            seen.add(name)
            swap=lamp_materials.get(name[6:],{})
        if line.startswith('<triangles ') and swap:
            for off,key in swap.items():
                line=line.replace(f'material="{off}-material"',f'material="{key}-material"')
                if f'material="{key}-material"' in line:glow_faces.add((name,key))
        if line.startswith('<triangles '):
            surface_materials.setdefault(name,set()).add(line.split('material="')[1].split('-material"')[0])
        if name in prop_frames and line.startswith('<source ') and ('-positions"' in line[:100] or '-normals"' in line[:100]):
            # Props keep their own origin; express the mesh in the prop frame.
            source_tag,values,end=line.split('>',2)
            v=np.array(end.split('<',1)[0].split(),float).reshape(-1,3)
            u,w,a=frame_of(name)
            v=np.column_stack([v@u,v@w,v@a])
            line=source_tag+'>'+values+'>'+' '.join('%.8g'%q for q in v.ravel())+'<'+end.split('<',1)[1]
            dest.write(line);continue
        positions='-positions"' in line[:100]
        glazing='-uv0"' in line[:100] and parts[name]['materials']==['eld76_glass'] if line.startswith('<source ') else False
        if line.startswith('<source ') and ((positions and (any(loc) or name=='eld76_frame')) or glazing):
            source_tag,values,end=line.split('>',2)
            head,coords=values,end.split('<',1)[0].split()
            if positions:
                assert len(coords)==3*parts[name]['vertices']
                values=[float(q)+loc[i%3] for i,q in enumerate(coords)]
                if name=='eld76_frame':kickup(values)
            else:
                values=list(map(float,coords))
                new_uv(values)
            text=' '.join('%.8g'%q for q in values)
            line=source_tag+'>'+head+'>'+text+'<'+end.split('<',1)[1]
        if line.startswith('<node '):
            matrix=[float(x) for x in line.split('transform">')[1].split('<')[0].split()]
            name=line.split('name="')[1].split('"')[0]
            for off,key in lamp_materials.get(name[6:],{}).items():
                line=line.replace(f'symbol="{off}-material" target="#{off}-material"',f'symbol="{key}-material" target="#{key}-material"')
                if f'symbol="{key}-material" target="#{key}-material"' in line:glow_bindings.add((name,key))
            node_materials[name]=set(re.findall(r'symbol="(eld76_\w+)-material" target="#\1-material"',line))
            assert math.dist(matrix[3:12:4],parts[name]['pivot'])<1e-6
            if name in prop_frames:
                # Props use their DAE origin. Only flexbodies bake the translation.
                dest.write(line)
                continue
            matrix[3:12:4]=[0,0,0]
            assert matrix==[1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1]
            line=re.sub('(<matrix sid="transform">)[^<]+',lambda m:m[1]+' '.join(str(int(x)) for x in matrix),line)
        dest.write(line)
assert seen==set(parts)
assert seen==set(node_materials)==set(surface_materials)
for name,keys in surface_materials.items():
    assert keys<=node_materials[name],(name,keys-node_materials[name])
for name in glass_int:
    assert surface_materials[name]=={'eld76_glass'}
    assert surface_materials[name+'_int']=={'eld76_glass_int'}
for wheel_id in ('FL','FR','RL','RR'):
    assert surface_materials['eld76_tire_lr78_15_'+wheel_id]=={'eld76_lr78'}
expected={('eld76_'+mesh,key) for mesh,swap in lamp_materials.items() for key in swap.values()}
assert glow_faces==expected,expected-glow_faces
assert glow_bindings==expected,expected-glow_bindings
for tex in art.glob('*.png'):shutil.copyfile(tex,out/tex.name)
def retouch_dial(path,target):
    """The needle printed at 0 mph is a prop now (round 13). Fill it from
    the surrounding face. Rows from 388 on are not part of the dial."""
    a=np.asarray(Image.open(path).convert('RGB')).astype(float)
    sub=a[262:388,292:572].copy()
    r,g,b=sub[...,0],sub[...,1],sub[...,2]
    # Axis of the clearly red pixels, then everything within 11 px of it,
    # including the dark fringe. Stop below the 0 mph tick (row 291).
    ys,xs=np.nonzero((r-b>40)&(r>90))
    pts=np.c_[xs,ys].astype(float)
    c=pts.mean(0);d=np.linalg.svd(pts-c)[2][0]
    gy,gx=np.mgrid[:sub.shape[0],:sub.shape[1]]
    rel=np.stack([gx,gy],-1)-c
    along=rel@d
    across=abs(rel@np.array([-d[1],d[0]]))
    span=(pts-c)@d
    mask=(across<12)&(along>span.min()-8)&(along<span.max()+18)&(gy+262>=291)
    mask[[0,-1]]=False;mask[:,[0,-1]]=False
    assert 3000<mask.sum()<9000,mask.sum()
    sub[mask]=sub[~mask].mean(0)
    for _ in range(800):
        avg=(sub[:-2,1:-1]+sub[2:,1:-1]+sub[1:-1,:-2]+sub[1:-1,2:])/4
        inner=mask[1:-1,1:-1]
        sub[1:-1,1:-1][inner]=avg[inner]
    a[262:388,292:572]=sub
    # The white ticks have a warm fringe in the photograph. Check the needle field only.
    assert not (((sub[...,0]-(sub[...,1]+sub[...,2])/2>12)&(sub[...,0]>45))[mask]).any()
    Image.fromarray(a.round().astype(np.uint8)).save(target)
retouch_dial(art/'eld76_atlas.color.png',out/'eld76_r13dial.color.png')
materials=json.loads((art/'main.materials.json').read_text())
# Glass without textures. From round 8 to 9 the game never loaded the glass
# maps: BeamNG keeps material definitions of a name for the whole session
# (Ctrl+R reloads shapes, not materials), so the round 7 glass stayed, an
# opaque dark metal without opacityFactor. Translucency now comes from
# opacityFactor as on the stock gauge glass (bluebuck_gauges_glass), with a
# light green tint; the names change below so that a running game loads them.
# The outer face is a dielectric like bluebuck_glass (no metallic): reflections
# follow Fresnel, weak when looking through, strong at grazing angles. The
# stock pane colour is linear (0.20, 0.31, 0.32) at 43 % opacity; here 24 %.
for old in out.glob('eld76_glass_*.png'):old.unlink()
glass=materials['eld76_glass']
stage=glass['Stages'][0]
for k in [k for k in stage if k.endswith('Map')]:stage.pop(k)
stage.update(baseColorFactor=[.22,.30,.30,.24],opacityFactor=.24,metallicFactor=0,roughnessFactor=0,pixelSpecular=True)
glass.update(translucent=True,translucentBlendOp='PreMulAlpha',castShadows=False,translucentRecvShadows=True,alphaRef=0)
for lens in ('eld76_lens',):
    materials[lens].update(translucentBlendOp='PreMulAlpha',castShadows=False,translucentRecvShadows=True)
    materials[lens]['Stages'][0].update(metallicFactor=1,roughnessFactor=.03)
inner=copy.deepcopy(glass)
inner['name']=inner['mapTo']='eld76_glass_int'
inner['cubemap']='BlackSkyCubemap'
inner['alphaRef']=0
# Inner face as the stock *_glass_int: metallic with a black sky, so it only
# darkens the view from the seat, by 8 %.
inner['Stages'][0].update(baseColorFactor=[.22,.30,.30,.08],opacityFactor=.08,metallicFactor=1)
inner.pop('dynamicCubemap',None)
materials['eld76_glass_int']=inner
crack=copy.deepcopy(materials['eld76_glass'])
crack['name']=crack['mapTo']='eld76_fracture'
crack['Stages'][0].pop('opacityFactor')
crack['Stages'][0].update(baseColorMap='/vehicles/'+car+'/eld76_fracture.color.png',
                          normalMap='/vehicles/'+car+'/eld76_fracture.normal.png',
                          baseColorFactor=[.82,.88,.88,1],roughnessFactor=.3,metallicFactor=.6)
materials['eld76_fracture']=crack
def variant(base,name,**stage):
    m=copy.deepcopy(materials[base]);m['name']=m['mapTo']=name
    m['Stages'][0].update(stage);materials[name]=m
texture_dir=f'/vehicles/{car}/'
# Keep the headlight damage separate. Both faces of a cracked window use
# the same linear opacity map, with a transparent field between the cracks.
variant('eld76_fracture','eld76_r11cracks',opacityMap=texture_dir+'eld76_fracture_o.data.png',
        opacityFactor=1,metallicFactor=0,roughnessFactor=.12)
materials['eld76_r11cracks'].update(alphaTest=True,alphaRef=20)
# Print on the outer sidewall only. One continuous surface through both edges.
axis=((np.arange(2048)+.5)/2048-.5)*760
radius=np.hypot(axis[:,None],axis)
stripe=np.clip((18.5-abs(radius-244))*2048/760+.5,0,1).astype(np.float32)
rubber=np.array([18,18,20],np.float32)+stripe[:,:,None]*np.array([219,217,205],np.float32)
Image.fromarray(rubber.round().astype(np.uint8)).save(out/'eld76_lr78.color.png')
variant('eld76_tire','eld76_lr78',baseColorFactor=[1,1,1,1],baseColorMap=texture_dir+'eld76_lr78.color.png')
del radius,stripe,rubber
# Round 13: speedometer face without the printed needle, under new names
# (a running game keeps material definitions per name), and the needle.
dial_map=texture_dir+'eld76_r13dial.color.png'
variant('eld76_atlas','eld76_r13dial',baseColorMap=dial_map)
variant('eld76_r13dial','eld76_r13dial_dim',emissiveFactor=[1,1,1],emissiveIntensityNits=120,emissiveMap=dial_map)
variant('eld76_amber','eld76_r13needle_lit',emissiveFactor=[1,.36,.02],emissiveIntensityNits=250)
for key,off in glow_keys.items():variant(off,key)
variant('eld76_lens','eld76_lens_on',emissiveFactor=[1,.72,.40],emissiveIntensityNits=8500)
variant('eld76_brass','eld76_brass_on',emissiveFactor=[1,.27,.012],emissiveIntensityNits=6200)
atlas=materials['eld76_atlas']['Stages'][0]['baseColorMap']
for name,nits in (('eld76_atlas_lit',5000),('eld76_atlas_lit_hi',9000),('eld76_atlas_dim',120)):
    variant('eld76_atlas',name,emissiveFactor=[1,1,1],emissiveIntensityNits=nits,emissiveMap=atlas)
for base,rgb,lo,hi in (('eld76_amber',[1,.36,.02],3500,9000),('eld76_tail',[1,.03,.02],2500,9000),('eld76_lights',[1,.86,.62],1500,1500)):
    variant(base,base+'_lit',emissiveFactor=rgb,emissiveIntensityNits=lo)
    variant(base,base+'_lit_hi',emissiveFactor=rgb,emissiveIntensityNits=hi)
for base in ('eld76_amber','eld76_tail'):
    c=materials[base]['Stages'][0]['baseColorFactor']
    variant(base,base+'_dmg',baseColorMap='/vehicles/'+car+'/eld76_fracture.color.png',
            baseColorFactor=[c[0]*.55,c[1]*.55,c[2]*.55,1],roughnessFactor=.72)
assert set(glow_keys)==set(j['glowMap'])
for key,gm in j['glowMap'].items():
    assert gm['off']==glow_keys[key] and materials[key]['mapTo']==key
    for name in {gm['on'],gm.get('on_intense',gm['on'])}:
        assert materials[name]['Stages'][0]['emissiveIntensityNits']>0
assert surface_materials['eld76_mirror_center']=={'eld76_black','eld76_mirror_F'}
assert set.union(*surface_materials.values())<=materials.keys()|{'eld76_mirror_F'}
# Chrome as the stock generic_chrome, a little smoother.
materials['eld76_chrome']['Stages'][0].update(baseColorFactor=[.95,.95,.98,1],metallicFactor=1,roughnessFactor=.05)
# New names for the materials whose definition changed after round 7, see
# above. Same mapping in the DAE, the materials and the flexbody options.
# The dashboard material and the dashboard mesh share the same stem.
pattern=re.compile(r'\b('+'|'.join(map(re.escape,RENAME))+r')(?=-material\b)')
for old,new in RENAME.items():
    m=materials.pop(old);m['name']=m['mapTo']=new;materials[new]=m
for slot,channel in [(1,(0,255,0,255)),(2,(0,0,255,255))]:
    mask=f'eld76_palette{slot+1}.color.png'
    Image.new('RGBA',(16,16),channel).save(out/mask)
    # The welt (parade boot, top binding) was fixed buckskin until round 12.
    # It follows the leather, 0.66 as dark as in the source.
    for key in (['eld76_r12leather','eld76_r13welt'] if slot==1 else ['eld76_r12dashpad','eld76_r12carpet']):
        shade={'eld76_r12carpet':.69,'eld76_r13welt':.66}.get(key,1)
        # Fixed packages use the original dielectric roughness, independent
        # of paint edits. Only the custom interior reads palette G and B.
        for code,row in paints.trim.items():
            rgb=[round(shade*((c+.055)/1.055)**2.4,6) for c in row[slot]]
            variant(key,key+'.skin_interior.trim'+code,baseColorFactor=[*rgb,1])
        materials[key]['Stages'][0].update(baseColorFactor=[shade,shade,shade,1],
            instanceDiffuse=True,colorPaletteMap=texture_dir+mask,colorPaletteMapUseUV=0)
dae=out/file.name
with dae.open() as src,(out/(file.name+'.tmp')).open('w') as dst:
    for line in src:
        if 'eld76_mirror_F-material' in line:line=line.replace('eld76_mirror_F-material','mirror_F-material')
        if line.startswith('<material '):
            old=line.split('name="')[1].split('"')[0]
            if old in RENAME:line=line.replace(f'name="{old}"',f'name="{RENAME[old]}"')
        dst.write(pattern.sub(lambda m:RENAME[m[1]],line))
(out/(file.name+'.tmp')).replace(dae)

rng=random.Random(1976)
image=Image.new('RGBA',(4096,2048),(125,152,163,56))
pen=ImageDraw.Draw(image)
for cx,cy,rays in [(1290,1510,32),(3450,1120,19),(393,192,12)]:
    angles=[math.tau*(i+rng.uniform(-.31,.31))/rays for i in range(rays)]
    last=[(cx,cy)]*rays
    for radius in (13,24,39,62,90,135,194,265,366,508,700,932,1287,1750,2400,3300):
        ring=[]
        for i,angle in enumerate(angles):
            r=radius*rng.uniform(.85,1.15)
            t=angle+rng.uniform(-.044,.044)
            p=(cx+r*math.cos(t),cy+r*math.sin(t))
            ring.append(p)
            if i%2 or radius<910:
                pen.line([last[i],p],(224,241,245,rng.randint(160,252)),rng.choice([2,3,4,5]))
            if radius<560 and i and rng.random()<1-radius/680:
                pen.line([ring[-2],p],(201,224,233,180),2)
        last=ring
image=image.resize((2048,1024),Image.Resampling.LANCZOS)
image.save(out/'eld76_fracture.color.png')
image.getchannel('A').save(out/'eld76_fracture_o.data.png')
# Normal map from the crack lines: each crack is a shallow ridge.
from PIL import ImageFilter
h=np.asarray(image.getchannel('A').filter(ImageFilter.GaussianBlur(1.6)),float)/255
gy,gx=np.gradient(h)
n=np.dstack([-gx*6,gy*6,np.ones_like(h)])
n/=np.linalg.norm(n,axis=2,keepdims=True)
Image.fromarray(((n*.5+.5)*255).astype(np.uint8),'RGB').save(out/'eld76_fracture.normal.png')
for key,m in materials.items():
    for st in m.get('Stages',[]):
        for field,value in st.items():
            if field.endswith('Map') and isinstance(value,str):
                tex=value.removeprefix(texture_dir)
                assert value.startswith(texture_dir) and '/' not in tex and (out/tex).is_file(),(key,field,value)
for row in j['flexbodies'][1:]:
    if len(row)>3 and 'deformMaterialBase' in row[3]:
        assert row[3]['deformMaterialBase'] in materials and row[3]['deformMaterialDamaged'] in materials,row[0]
write(out/'main.materials.json',materials)
