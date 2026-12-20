"""Static studio pose. Full-size, circular basis for the motion study and export."""
import math
import bpy

KEY='Stand | 323 mm'

def stand(scene,loaded=True):
    def ease(t):
        t=max(0.,min(1.,t))
        return t*t*(3-2*t)
    for o in scene.objects:
        if not o.name.startswith('eld76_tire_lr78_15_'):continue
        if not o.data.shape_keys and loaded:
            o.shape_key_add(name='Basis',from_mix=False)
            key=o.shape_key_add(name=KEY,from_mix=False)
            for v in key.data:
                p=v.co
                if p.z>-.205 or abs(p.y)>.245:continue
                r=math.hypot(p.y,p.z)
                # Deform the carcass up to the tread, not the bead or rim. Round off
                # the sides of the footprint without pressing the grooves flat.
                crown=math.sqrt(.365**2-p.y**2)
                d=crown-.323
                if d<-.031:continue
                if d<.031:d=(d+.031)**2/.124
                side=ease((r-.241)/.100)
                p.x+=math.copysign(.009*4*side*(1-side)*d/.042,p.x)
                p.z+=d*side
                p.z=max(p.z,-.323)
        if o.data.shape_keys:o.data.shape_keys.key_blocks[KEY].value=float(loaded)
    scene.objects['Slate'].location.z=.042 if loaded else 0
    bpy.context.view_layer.update()

if __name__=='__main__':stand(bpy.context.scene)
