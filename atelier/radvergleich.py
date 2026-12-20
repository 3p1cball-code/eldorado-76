"""Compare orthographic L67_Rechts renders and photo 30 on the same wheelbase.
python3 -I radvergleich.py PREVIOUS.png CURRENT.png PHOTO.jpg OUTPUT.png
"""
import sys
from PIL import Image,ImageDraw,ImageFont

old,new,ref=[Image.open(path).convert('RGB') for path in sys.argv[1:4]]
assert old.size==new.size==(1920,600) and ref.size==(1488,992)
out=Image.new('RGB',(1408,1624),'#161c20')
font=ImageFont.truetype('/usr/share/fonts/google-noto-vf/NotoSans[wght].ttf',24)
for k,(label,im) in enumerate([('Vorher',old),('Jetzt, im Stand',new),('Foto 30, gespiegelt und am Radstand skaliert',ref)]):
    y=544*k
    ImageDraw.Draw(out).text((20,y+4),label,font=font,fill='white')
    for i,ax in enumerate([1.497,-1.711]):
        if im is ref:
            u,v,S=[1100.7,337.7][i],730,-763/3.208
        else:
            S=1920/6.28
            u,v=960-ax*S,300+.322*S
        step=S/550
        tile=im.transform((700,496),Image.Transform.AFFINE,
            (step,0,u-350*step,0,abs(step),v-274*abs(step)),Image.Resampling.BICUBIC)
        out.paste(tile,(i*708,y+40))
out.save(sys.argv[4])
