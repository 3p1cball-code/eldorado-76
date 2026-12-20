"""Factory exterior colours, Cadillac 1976.
Names and codes: paintref.com and the Cadillac Owners Forum list "Official Cadillac Color
Names and Paint Codes" (both read 19 Dec 2026). automotivemileposts.com gives Academy Gray
as code 15, the other two as 16. The colour values are approximations from the colour
names and period photos, not measured paint chips. Firemist = heavy metallic flake.
"""
SOLID=dict(clearcoat=1,clearcoatRoughness=.06,metallic=0,roughness=.62)
METAL=dict(clearcoat=1,clearcoatRoughness=.05,metallic=.8,roughness=.44)
FIRE=dict(clearcoat=1,clearcoatRoughness=.04,metallic=1,roughness=.36)
factory=[
    ('Cotillion White',11,(.90,.89,.85),SOLID),
    ('Georgian Silver',13,(.63,.64,.65),METAL),
    ('Academy Gray',16,(.33,.34,.36),METAL),
    ('Sable Black',19,(.025,.025,.03),SOLID),
    ('Innsbruck Blue',28,(.15,.23,.41),METAL),
    ('Dunbarton Green',32,(.11,.21,.15),METAL),
    ('Firethorn',36,(.42,.09,.08),METAL),
    ('Claret',37,(.32,.05,.09),METAL),
    ('Pueblo Beige',38,(.80,.71,.55),SOLID),
    ('Kingswood Green',39,(.39,.48,.36),METAL),
    ('Calumet Cream',50,(.91,.86,.66),SOLID),
    ('Phoenician Ivory',52,(.92,.89,.77),SOLID),
    ('Brentwood Brown',67,(.40,.27,.17),METAL),
    ('Chesterfield Brown',69,(.22,.14,.09),METAL),
    ('Crystal Blue Firemist',90,(.36,.58,.80),FIRE),
    ('Amberlite Firemist',91,(.62,.40,.18),FIRE),
    ('Greenbrier Firemist',93,(.30,.42,.30),FIRE),
    ('Galloway Green Firemist',94,(.45,.55,.38),FIRE),
    ('Florentine Gold Firemist',95,(.70,.58,.30),FIRE),
    ('Emberglow Firemist',96,(.55,.16,.10),FIRE),
]
DEFAULT='Phoenician Ivory'
# Sierra grain leather, 1976 Eldorado Convertible. Cadillac prestige brochure,
# convertible spread; trim numbers: https://rrrclc.org/wp-content/uploads/2014/05/19761.pdf p.2
# Estimated sRGB for leather and coordinated dash/carpet. White had four contrasts.
WHITE=(.94,.923,.87)
trim={
    '022':('White / Dark Blue',WHITE,(.115,.195,.305)),
    '072':('White / Dark Firethorn',WHITE,(.435,.095,.105)),
    '112':('White / Black',WHITE,(.105,.10,.10)),
    '312':('White / Dark Blue-Green',WHITE,(.10,.28,.255)),
    '152':('Antique Light Gray',(.73,.725,.695),(.36,.37,.38)),
    '192':('Black',(.14,.135,.13),(.105,.10,.10)),
    '242':('Antique Light Blue',(.53,.68,.77),(.20,.33,.46)),
    '322':('Antique Dark Blue-Green',(.16,.36,.33),(.10,.28,.255)),
    '532':('Light Ivory-Gold',(.90,.805,.54),(.60,.50,.265)),
    '642':('Antique Light Buckskin',(.881,.799,.63),(.57,.477,.323)),
    '712':('Antique Dark Firethorn',(.52,.14,.145),(.435,.095,.105)),
}
def swatch(code,index):
    label=trim[code][0].split(' / ')
    return ('Leather - ' if index==1 else 'Trim - ')+label[min(index-1,len(label)-1)]

defaults={f'defaultPaintName{i+1}':v for i,v in enumerate([DEFAULT,swatch('642',1),swatch('642',2)])}
def info():
    paints={name:dict(baseColor=[*rgb,1.2],**finish) for name,code,rgb,finish in factory}
    for code,row in trim.items():
        for i in (1,2):
            paints[swatch(code,i)]=dict(baseColor=[*row[i],1],metallic=0,roughness=1,clearcoat=0,clearcoatRoughness=1)
    return paints

def options(slots):
    parts={}
    def option(slot,key,title,**fields):
        parts[key]=dict(slotType=slot,information=dict(name=title,authors='Alex Riedel',value=0),**fields)
    slots.append(['skin_interior',['skin_interior'],[],'eld76_trim_custom','Interior Color',{'coreSlot':True}])
    option('skin_interior','eld76_trim_custom','Custom - Paint 2: Leather, Paint 3: Dash and Carpet',skinName='custom')
    for code,(title,_,_) in trim.items():
        option('skin_interior','eld76_trim_'+code,code+' - '+title,skinName='trim'+code)
    return parts
