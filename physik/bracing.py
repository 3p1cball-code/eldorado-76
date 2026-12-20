"""Equivalent shear webs of the convertible frame and cowl.

The diagonals represent the stiffness of boxed sections, not additional
visible tubes. Keep the webs on the sprung side of the suspension. Short
front and rear webs yield independently; none spans a crush zone end to end.
"""
for side in sides:
    other='R' if side=='L' else 'L'
    def rail(i,h=0,s=side):return f'r{i}{s}{h}'
    def body(i,role,s=side):return k_of(i,role,s)
    def web(a,b,k=2400000,d=360,y=31000,f=82000):
        # Round 6: these webs carry most of the global twist and bending, so they
        # also damp the body modes (20 to 50 Hz). Damping only below 150 Hz, as
        # the stock suspension arms do, keeps the stability margin.
        beam(a,b,k,3*d,y,f,dampCutoffHz=150)

    # Deep X of the passenger cell: carry pitch through the bulkheads
    # instead of bending the two 138 mm deep rail sections under the doors.
    for i,near,far in ((1,5,7),(9,7,5)):
        upper=body(i,'D0')
        inner=body(i,'D1')
        web(upper,rail(6),3800000,650)
        web(upper,rail(far,1),2800000,550)
        web(inner,rail(6,0,other),2800000,510)
        web(inner,rail(near),2900000,420)
        web(upper,body(4,'S0'),2100000,350)
        web(upper,body(i,'F1',other),1700000,310)
    web(body(1,'D0'),body(9,'D0'),2050000,460,23000,65000)
    web(body(1,'D1'),body(9,'D1',other),1750000,400,22000,61000)
    web(body(7,'P4'),rail(6),1900000,310)
    web(body(7,'P4'),body(9,'D1'),2100000,320)
    for i in (7,8,9):
        for role in ('P1','P3'):
            web(body(i,role),body(i,'F1'),1250000,180,16500,49000)
            web(body(i,role),body(i+1,'F2'),1150000,185,16000,48000)

    # Cowl and front spring tower. Triangulate in pitch as well as roll.
    t='tower'+side
    for a in [body(0,'D0'),body(1,'D1'),rail(5),rail(4,0,other)]:
        web(t,a,2800000,520,28000,80000)
    for a in (body(0,'D0'),body(0,'D1')):
        web(a,rail(3),2950000,430,24500,70000)
        web(a,rail(5),2800000,470,29000,76000)
    web(body(1,'D0'),rail(3,0,other))
    web(body(0,'M2'),rail(4,0,other))
    web('apillarIn1'+side,body(0,'D1'),1400000,240,13500,45000)
    web('apillar1'+side,body(1,'F2'),1700000,290,19000,54000)
    web('headerLow'+side,body(1,'F1'),950000,180,11000,35000)
    web('header0',body(1,'D0'),1250000,215,14000,39000)
    for i in (0,1,2,3):
        top=f'apron{i}b{side}'
        foot=f'apron{i}a{side}'
        web(top,rail(i),1650000,250,11500,39000)
        web(top,rail(i+1,0,other),1150000,195,10500,34000)
        web(foot,rail(i+1,1,other),980000,165,9800,32000)
    web('apron0b'+side,rail(2),1700000,290,13500,42000)
    web('core930',rail(1),1300000,240,11500,37500)
    web('core420','apron0b'+side,1300000,220,11000,34000)
    # Torque reaction through the upper part of the engine bracket.
    for i,r in ((0,2),(2,4)):
        a=f'e{i}{side}1'
        beam(a,rail(r,1),420000,670,14000,27000,breakGroup=f'e{i}{side}0mount')

    # Anchor rear shelf, axle bridge and trunk sides. The loose tail corners
    # otherwise behave like long levers on the lower rear body mounts.
    for i,r in ((9,8),(10,9),(11,10),(12,11)):
        web(body(i,'D0'),rail(r),2000000,345,24000,64000)
        web(body(i,'D1'),rail(r,0,other),1800000,320,22000,62000)
        web(body(i,'D1'),rail(r+1),1850000,300,21500,60000)
    web(body(9,'D0'),rail(10),2350000,470)
    web(body(12,'D0'),rail(12),1800000,350,18000,55000)
    for i in (13,14,15,16):
        r=11 if i==13 else 12 if i<16 else 13
        for role in ('S2','P2','D0'):
            web(body(i,role),body(i-1,'F1'),1140000,190,13200,46000)
            web(body(i,role),rail(r),1250000,210,14500,46000)
        web(body(i,'D0'),rail(r,1,other),1120000,180,12800,41000)

    # Local fender returns and compliant hood/deck buffers. These must
    # release with the panel, not make the hood structural in a crash.
    for i in (0,1,2,5,6):
        a=f'wing{side}_{i}_0'
        if a in xyz:
            bolt(a,[q for q in groups['apron'] if q.endswith('b'+side)],2,630000,6900,13500)
    for row in (hood[0],hood[-1]):
        c=3 if side=='L' else 1
        bolt(row[c],['apron0a'+side] if row is hood[0] else [body(0,'M1')],
             1,550000,5100,10500,'hoodRest'+side)
    c=4 if side=='L' else 0
    for i in (0,3):
        bolt(lid[i][c],[body(13 if i==0 else 15,'F2')],1,465000,4900,9800,'lidRest'+side)

    # Give the bumper brackets a vertical lever arm. The two rows on the
    # rear bumper are only 65 mm apart; a shallow bracket lets them nod.
    for end,row,hardpoint in [('R',1,body(16,'D1')),('F',2,'apron0b'+side)]:
        g='bumper'+end
        for col in (4,6,8):
            corner=f'{g}_{row}_{col if side=="L" else 8-col}'
            beam(corner,hardpoint,1030000,330,9000,19500,breakGroup=g+'mount'+side)
        for i in (2,3):
            foot=g+'back'+str(i if side=='L' else 3-i)
            beam(foot,hardpoint,950000,315,12000,22000,breakGroup=g+'mount'+side)
    # Close the rear kick-up and bridge the gap between shelf and tail.
    for a,b in [(body(12,'D1'),rail(13)),(body(13,'D0'),rail(13)),
                (body(14,'D0'),rail(11)),(body(15,'D0'),rail(12,0,other)),
                (body(16,'D1'),body(14,'F1')),(body(16,'D0'),rail(12)),
                (body(12,'D0'),body(15,'D0'))]:
        web(a,b,1650000,380,15500,46000)
    web(body(9,'D1'),rail(7),2400000,480)
    web(body(9,'D0'),rail(8,0,other),2300000,510)
    web(body(10,'D1'),rail(8),2400000,550)
    web(body(11,'D1'),rail(8,0,other),2050000,480)
    # Tie the spring seat into the full depth of the cowl, leaving the
    # horns forward of the radiator support free to collapse.
    for a,b in [(rail(2),body(0,'D1')),(rail(2),body(1,'D0')),
                (rail(3),body(1,'D1')),(rail(2,0,other),body(0,'D0')),
                ('apron1b'+side,body(0,'D1')),('apron2b'+side,rail(4)),
                ('apron3b'+side,rail(5)),(rail(1),t)]:
        web(a,b,1950000,415,18500,52000)
