"""Estimated folding linkage, metres. Not factory hinge locations.

Sections 0 to 2 are rigid frames that Z-fold about the cut planes of the
fitted DAE. Section 3 (sails, rear bow and backlight) is cloth: it narrows,
gathers rearward against its tack line and flattens into the well behind the
rear seat. The well opening is only 0.48 m long (rear seat back at y=1.30 to
the tack line at y=1.785), the rear section 1.14 m. A rigid rear section
would have to pass through the deck.
"""
import math
import numpy as np

seams=((-0.047,1.407),(.300,1.354),(.644,1.414))
FOLD=.50          # front sections fold during t in [0, FOLD]
GATHER=(.42,.97)  # rear section gathers during this part of the stroke
FRONT=1.375       # front edge of the stowed top, wall behind the rear seat at 1.36
BELT=.955

def ease(t):
    t=max(0,min(1,t))
    return t*t*(3-2*t)

def rot(y,z,a):
    c,s=math.cos(a),math.sin(a)
    return c*y-s*z,s*y+c*z

def tack(x):
    """Rear edge of the well opening along the chrome tack strip."""
    return 1.785-.197*min(1,abs(x)/.85)**2.6

def phases(t):
    u=max(0,min(1,(t-GATHER[0])/(GATHER[1]-GATHER[0])))
    # Lift the cloth off the belt, gather it rearward, then flatten and lower
    # it: the rear bow and the sail corners pass the quarter trim and the
    # wall behind the rear seat (z up to 1.02 m) before they come down.
    lift=.05*ease(u/.2)*(1-ease((u-.7)/.3))
    return ease(u/.3),ease(u/.8),ease((u-.45)/.55),ease((u-.7)/.3),lift

def deform(p,t):
    return tuple(deform_many([p],t)[0])

def deform_many(P,t):
    """Rear section for an (n,3) array. Only the outer 180 mm of the sails
    move inward, so the rear bow keeps the width of the rigid stack."""
    P=np.asarray(P,float)
    narrow,gather,flat,sink,lift=phases(t)
    x,y,z=P.T
    r=1.785-.197*np.minimum(1,np.abs(x)/.85)**2.6
    keep=(r-FRONT)/(r-.66)
    side=np.clip((np.abs(x)-.68)/.18,0,1)
    side=side*side*(3-2*side)
    # The tack band moves 30 mm forward as it sinks, clear of the deck lip.
    band=np.clip((y-r+.15)/.15,0,1)
    return np.column_stack([x-np.sign(x)*.065*narrow*side,r-(r-y)*(1-(1-keep)*gather)-.03*sink*band,
                            BELT+(z-BELT)*(1-.95*flat)-.058*sink+lift])

HINGE=(0,)+seams[2]

def shift(t):
    """Translation of the front stack: it rides on the gathered rear bow."""
    return np.array(deform(HINGE,t))-np.array(HINGE)

def folded(i,p,t):
    """Z-fold of section i about the rear bow, which stays at rest."""
    x,y,z=p
    f=ease(t/FOLD)
    # Alternate the hinge axes above and below the cloth so that the folded
    # layers stack without separating the hinge centres.
    a=(-math.pi*f,1.04*math.sin(math.pi*f),-math.pi*f)
    py,pz=seams[2]
    for k in (2,1,0):
        cy,cz=seams[k]
        if i==k:
            dy,dz=rot(y-cy,z-cz,a[k])
            return x,py+dy,pz+dz
        ny,nz=seams[k-1]
        dy,dz=rot(ny-cy,nz-cz,a[k])
        py+=dy
        pz+=dz

def pose(i,p,t):
    if i==3:return deform(p,t)
    return tuple(np.array(folded(i,p,t))+shift(t))
