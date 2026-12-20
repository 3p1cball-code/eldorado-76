"""Measure the getoutlines 1976 Eldorado coupe drawing (885 x 155 px) column by column.
Writes blueprint_profile.json with the raw pixel profiles of the side view."""
import json,sys
from pathlib import Path
from PIL import Image
BP='/home/ariedel/work/1976-cadillac-eldorado/bilder/blueprints/01_blueprint_1976_coupe_side_front_getoutlines.gif'
im=Image.open(BP).convert('L');W,H=im.size;px=im.load()
side=(0,600)
prof={}
for x in range(*side):
    col=[px[x,y] for y in range(H)]
    ink=[y for y,v in enumerate(col) if v<200]
    dark=[y for y,v in enumerate(col) if v<70]
    if not ink:continue
    prof[x]=dict(top=ink[0],bottom=ink[-1],dark=dark)
# Horizontal extremes of the body (exclude tyres by looking above y=125)
body=[x for x,p in prof.items() if p['top']<125]
print('car x extent',min(prof),max(prof),'body top rows',min(p['top'] for p in prof.values()))
# Ground: lowest ink of the tyre columns
ground=max(p['bottom'] for p in prof.values())
print('ground row',ground)
Path(__file__).with_name('blueprint_profile.json').write_text(json.dumps({'size':[W,H],'ground':ground,'profile':prof}))
# Row darkness between the wheels to locate long horizontal lines (mouldings, belt, rocker)
rows={}
for y in range(H):
    rows[y]=sum(1 for x in range(200,440) if px[x,y]<90)
print('dark rows between wheels',[(y,n) for y,n in rows.items() if n>60])
for x in (30,60,100,150,200,250,300,350,400,450,500,550,590):
    p=prof.get(x);print(x,p['top'] if p else None,p['bottom'] if p else None,(p['dark'][:3],p['dark'][-3:]) if p else None)
