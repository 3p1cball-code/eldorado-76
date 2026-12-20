"""Overlay the measured opening in axle coordinates, never fit the lip to the photo."""
from pathlib import Path
from math import hypot, sin, cos, radians
import json
from PIL import Image, ImageDraw, ImageFont

root=Path(__file__).resolve().parents[1]
model=root/'modell'
arcs=json.loads((model/'wheels.json').read_text())
# Original pixels, front then rear: hub cap centre, inside of chrome above centre.
# 03 has unequal magnification: included only to show perspective bias.
marks={'30':((337.7,730,638),(1100.7,730,655)),
       '16':((1605,1079,951),(466,1062,958)),
       '03':((554,838,714),(1594,812,744))}
font=ImageFont.truetype('/usr/share/fonts/google-noto-vf/NotoSans[wght].ttf',22)
board=Image.new('RGB',(1260,1212),'#141c22')
draw=ImageDraw.Draw(board)
draw.text((18,8),'Vorn                                               Modell: Radlauf in Türkis                   Hinten',font=font)
rows={}
for i,(key,(front,rear)) in enumerate(marks.items()):
    photo=Image.open(next((root/'bilder/exterieur').glob(key+'_*')))
    dx,dy=rear[0]-front[0],rear[1]-front[1]
    px=hypot(dx,dy)/3208
    sign=1 if dx>0 else -1
    rows[key]=[]
    for j,(u,v,top) in enumerate((front,rear)):
        # Output is always nose-left. Remove apparent roll, no perspective correction.
        a,b=dx/3208/.52,dy/3208/.52
        tile=photo.transform((624,336),Image.Transform.AFFINE,
            (a,-sign*b,u-312*a+255*sign*b,b,sign*a,v-312*b-255*sign*a),Image.Resampling.BICUBIC)
        p=ImageDraw.Draw(tile)
        code='FR' if j==0 else 'RR'
        arc=arcs[code]['lip_radius']
        p.line([(312+.52*r*sin(radians(int(t))),255-.52*r*cos(radians(int(t)))) for t,r in arc.items() if r],fill='#00f9dc',width=3)
        for w,h in [(14,0),(0,14)]:p.line((312-w,255-h,312+w,255+h),fill='#00f9dc',width=2)
        y=46+i*388
        board.paste(tile,(j*630,y))
        value=round((v-top)/px)
        rows[key].append(dict(hub=[u,v],lip_y=top,apparent_mm=value,model_mm=arc['0']))
        label=f"Foto {key}   Nabe bis Kante ca. {value} mm   |   Modell {arc['0']} mm"
        if key=='03':label=f'Foto 03   Schrägansicht, perspektivisch verzerrt'
        draw.text((j*630+14,y+340),label,font=font)
board.save(model/'vergleich/Radlage.png')
(model/'radlage.json').write_text(json.dumps(rows,indent=2))
