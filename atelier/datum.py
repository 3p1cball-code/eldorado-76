"""One vertical adjustment for the entire shell, including the soft top and its pivots."""
import numpy as np

# Four Bernstein ordinates in height, in metres. The end blends are metres long.
# No displacement along the car: door cuts and wheel openings keep their stations.
FIELD=dict(method='vertical_cubic_v1',z0=.25,z1=1.374,
           centre=[.006,.095,.065,.042],nose=[.0,.019,-.030,-.035],
           tail=[0.,.006,-.013,-.012],front_span=[.45,3.10],rear_span=[.50,2.18],
           lower_front=[1.32,3.36],lower_rear=[.72,2.49],shoulder=[.64,.985])

def rise(y,z,field=FIELD):
    assert field['method']=='vertical_cubic_v1'
    def blend(x,span):
        t=np.clip((x-span[0])/(span[1]-span[0]),0,1)
        return t*t*t*(10+t*(-15+6*t))
    # Extrapolate the cubic below the nominal sill for the underpan, without a crease.
    t=(z-field['z0'])/(field['z1']-field['z0'])
    u=1-t
    def profile(p):
        return p[0]*u**3+3*p[1]*u*u*t+3*p[2]*u*t*t+p[3]*t**3
    mid=profile(field['centre'])
    # Keep the lower flanks high above the tyres. Fade towards the deck and bonnet
    # over the full depth of the shoulder, not at individual arch or lamp vertices.
    top=blend(z,field['shoulder'])
    front=top*blend(-y,field['front_span'])+(1-top)*blend(-y,field['lower_front'])
    rear=top*blend(y,field['rear_span'])+(1-top)*blend(y,field['lower_rear'])
    return mid+(profile(field['nose'])-mid)*front+(profile(field['tail'])-mid)*rear
