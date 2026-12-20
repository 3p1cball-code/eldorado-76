def garnish():
    # Coachlines are left to a paint texture later. Geometry here was too coarse (Alex, 18.12.2026).
    for s,side in ((1,'L'),(-1,'R')):
        # Return the narrow door seals to the inner edge of the skin at each station.
        geo('door_reveal_'+side,1)
        door=obj('door_'+side)
        for front in (True,False):
            path=[]
            for z in seq(332,912,40):
                lo,hi=(-955,-725) if front else (570,350)
                for j in range(13):
                    y=(lo+hi)*.5
                    ok,p,_,_=door.ray_cast(mm((1120*s,y,z)),(-s,0,0))
                    if ok and abs(p.x)>.913:hi=y
                    else:lo=y
                ok,p,_,_=door.ray_cast(mm((1120*s,hi+(2 if front else -2),z)),(-s,0,0))
                if ok:
                    pt=V((p.x*1000+s*.1,hi,z))
                    if not path or (path[-1]-pt).length<35:path.append(pt)
            if len(path)>3:tube('reveal',path,1.65,7)
        finish()
garnish()
