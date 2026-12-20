"""Section and dress rings of the LR78-15, applied after closing the original Max meshes."""
def dress_wheel(code):
    sign=1 if code[-1]=='L' else -1
    me=obj('tire_lr78_15_'+code).data
    # Keep the bead, tread, and the original continuous boundaries of the white insert.
    # Re-space the sidewall loops, then fair the section independently of their spacing.
    for v in me.vertices:
        p=v.co
        x,y,z=p*1000
        r=math.hypot(y,z)
        if r<=205:continue
        if x*sign>0 and r<327:
            if r<263:q=205+(r-205)*20/58
            elif r<293:q=225+(r-263)*39/30
            else:q=264+(r-293)*63/34
            p.y*=q/r;p.z*=q/r
            r=q
        # Hermite shoulder. 9.60" overall section (Firestone 721), not tread width.
        axial=abs(x)
        if r<283:
            t=(r-205)/78
            axial=72+78*1.04*t*(1-t)**2+50*smooth(t)
        else:
            arc=122-.0065*(r-283)**2
            t=smooth((r-310)/36)
            axial=arc*(1-t)+axial*t
        p.x=math.copysign(axial/1000,x)
    me.update()
    # The Max insert is an embossed ring. Darken the recessed floors only.
    wheel=obj('wheel_15x6jk_'+code).data
    dark=slot(wheel,K)
    for f in wheel.polygons:
        x,y,z=f.center*1000
        r=math.hypot(y,z)
        if 149<r<185 and abs(x)<69.5-.16*(r-149)+1.2:f.material_index=dark
    wheel.update()
    # Bring the wreath and shield up to the proportions of detail 06.
    cap=obj('hubcap_'+code).data
    badge={i for f in cap.polygons if cap.materials[f.material_index].name!='eld76_main' for i in f.vertices}
    for i in badge:
        p=cap.vertices[i].co
        p.y*=1.28;p.z*=1.28
    cap.update()
for _code in ('FL','FR','RL','RR'):dress_wheel(_code)
