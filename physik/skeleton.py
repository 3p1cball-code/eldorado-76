"""Side, top and front views of the JBeam nodes and beams over the mesh vertices.
uv run --with numpy --with pillow python -I skeleton.py OUT.png
"""
import json,sys
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
sys.path.insert(0,str(Path(__file__).parent))
from skin import load

root=Path(__file__).resolve().parent
verts=load()
jb=json.loads((root/'testprofil/vehicles/eld76_cadillac/eld76_cadillac.jbeam').read_text())['eld76_cadillac']
nodes={r[0]:np.array(r[1:4]) for r in jb['nodes'][1:] if isinstance(r,list)}
group={r[0]:r[4]['group'] for r in jb['nodes'][1:] if isinstance(r,list)}
beams=[(r[0],r[1]) for r in jb['beams'][1:] if isinstance(r,list) and r[0] in nodes and r[1] in nodes]
S=260
font=ImageFont.truetype('/usr/share/fonts/google-noto-vf/NotoSans[wght].ttf',30)
palette={'cabin':'#ffd166','rail':'#ef476f','engine':'#c77dff','hood':'#06d6a0','lid':'#06d6a0','nose':'#118ab2',
         'roof':'#f4f1de','screen':'#8ecae6'}
def colour(g):
    for k,c in palette.items():
        if g.startswith(k):return c
    if g.startswith(('door','window','quarterWindow')):return '#90be6d'
    if g.startswith('wing'):return '#4cc9f0'
    if g.startswith('bumper'):return '#adb5bd'
    return '#ff9f1c'
body=['body','quarter_RL','quarter_RR','door_L','door_R','fender_FL','fender_FR','hood','trunklid','rear_panel',
      'bumper_F','bumper_R','convertible_top','windshield','grille','corner_L','corner_R','frame','interior','dashboard']
cloud=np.concatenate([verts[n].reshape(-1,3) for n in body])
views=[('Seite',(1,2),-1,None),('Draufsicht',(1,0),-1,None),('Front',(0,2),1,None)]
size=[(1700,520),(1700,640),(680,520)]
out=Image.new('RGB',(1720,1760),'#11161b')
y0=10
for (title,(a,b),sa,_),(w,h) in zip(views,size):
    im=Image.new('RGB',(w,h),'#11161b')
    d=ImageDraw.Draw(im)
    def proj(p):
        # Nose left in side and top view; front view as seen from ahead, driver side right.
        return w/2+p[a]*S,(h-30-p[b]*S) if b==2 else (h/2-p[b]*S)
    pts=np.array([proj(p) for p in cloud[::7]])
    for u,v in pts:im.putpixel((int(min(w-1,max(0,u))),int(min(h-1,max(0,v)))),(70,82,92))
    for p,q in beams:
        if title=='Draufsicht' and min(nodes[p][2],nodes[q][2])<.15:continue
        d.line([proj(nodes[p]),proj(nodes[q])],fill=colour(group[p]),width=1)
    for k,p in nodes.items():
        u,v=proj(p)
        d.ellipse((u-3,v-3,u+3,v+3),fill=colour(group[k]))
    d.text((12,6),title,font=font,fill='white')
    out.paste(im,(10,y0))
    y0+=h+10
ImageDraw.Draw(out).text((720,y0-520+10),f'{len(nodes)} Knoten, {len(beams)} Balken\n(ohne Radknoten)',font=font,fill='white')
out.save(sys.argv[1])
