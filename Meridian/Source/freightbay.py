"""Northern receiving bays, slings and the S0 tow apron."""
scene=bpy.context.scene
rng=random.Random(74313)
layer=collection('94   /   Freight finishing')
for idx,stations in enumerate([
    [(-15,1,2),(-15,6.2,1),(-10.65,1,3),(-10.65,-6,1),(9.86,-6.3,1)],
    [(-11.3,-20.47,1),(-11.3,-14.633,2),(-11,6,3),(-10.923,11.45,1),(13.33,-9.687,1)],
    [(3.184,11.43,1),(-1.31,11.43,2),(7.8,11.43,1),(3.14,4.87,2),
     (3.14,-2.07,2),(-2,-2.07,2),(-7,-2.07,2),(3.14,-8.11,1),(-2,-8.11,1)]]):
    origin=bpy.data.objects['Northern Logistics   /   stand '+str(idx+1)]
    load=Part()
    for i,(x,y,h) in enumerate(stations):
        foot=V((x,y,.225))
        for level in range(h):
            p=foot+Z*(.939+1.573*level)
            for sign in (-1,1):
                d=X*sign
                if (i+idx+level)%3:
                    # Slings pass over the protective lip to the underside
                    # cleats. A pair of recessed handles turns into the frame.
                    q=p+d*1.701
                    for k in (-1,1):
                        a=q+1.251*k*Y
                        load.box(a,(.077,.138,1.523),strap,.014)
                        load.bar(a+.752*Z,a+.752*Z-d*1.71,.137,.055,strap,.009)
                        load.box(a-.308*Z+d*.062,(.144,.241,.251),steel_blue,.023)
                        load.box(a-.308*Z+d*.137,(.041,.172,.089),brushed,.008)
                        a=q+k*.734*Y
                        load.box(a,(.103,.527,.319),navy,.024)
                        load.bar(a-.173*Y+.109*d,a+.173*Y+.109*d,.052,.069,titanium,.014)
                        for t in (-1,1):
                            load.tube(a+t*.174*Y,a+t*.174*Y+.126*d,.052,brushed,8)
                    for j in range(3):
                        u=q+Y*(j-1)*.191+Z*.177
                        load.bar(u-.572*Z,u+.318*Z,.052,.081,aged,.008,d)
                    load.box(q-.491*Z,(.071,.672,.237),graphite,.017)
                    mark('L'+str(idx+1)+'   '+str(i+1)+'-'+str(level+1),q-.491*Z+.041*d,d,.132,white)
                    b=p+1.938*sign*Y
                    for k in (-1,1):
                        v=b+1.162*k*X
                        load.bar(v-.643*Z,v+.661*Z,.111,.073,steel_blue,.016,Y)
                        for t in (-1,1):
                            u=v+t*.516*Z
                            load.box(u,(.192,.141,.169),navy,.021)
                            load.tube(u,u+.096*sign*Y,.047,alu,6)
                    for k in range(6):
                        u=b+.467*Z+X*(k-2.5)*.221
                        load.box(u,(.127,.051,.229),aged if (k+i)%3 else sleeve,.012)
                else:
                    for k in (-1,0,1):
                        q=p+d*1.686+k*Y*1.19
                        load.tube(q-.021*d,q+.049*d,.463,navy,24)
                        load.loop(q+.053*d,d,.487,.031,titanium,28)
                        load.bolts(q+.046*d,d,.394,10,.035,brushed)
                        load.tube(q+.024*d,q+.14*d,.172,brushed,16)
                        load.tube(q+.111*d,q+.163*d,.115,sulphur if k==0 else redoxide,12)
                        load.loop(q-.638*d,d,.609,.037,graphite,20)
                for k in (-1,1):
                    v=p+1.831*d+2.021*k*Y
                    load.box(v-.534*Z,(.272,.279,.246),redoxide,.017)
                    load.tube(v-.534*Z,v-.534*Z+.174*d,.064,graphite,6)
        for k in (-1,1):
            v=foot-.007*Z+X*.881*k
            load.box(v-2.254*Y,(.51,.063,.212),gasket,.019)
            for j in (-1,1):
                q=v-2.279*Y+X*.313*j
                load.box(q,(.108,.071,.182),sulphur,.014)
    load.build('Receiving '+str(idx+1)+'   /   retainers, fork pockets and valve lids')

    mover=Part()
    c=V(((1.14,-8.442,.925),(-10.23,-7.69,.926),(9.462,-7.448,.926))[idx])
    for sign in (-1,1):
        d=sign*X
        for j in range(5):
            pt=c+d*2.234+Y*(j-2)*1.514-.135*Z
            hub=pt+d*.447
            mover.loop(pt+d*.343,d,.621,.028,tread,28)
            mover.tube(hub-.031*d,hub+.063*d,.249,navy,22,.217)
            mover.bolts(hub+.067*d,d,.185,8,.028,titanium)
            mover.tube(hub+.033*d,hub+.111*d,.111,aged,12)
            mover.tube(hub+.107*d,hub+.125*d,.061,graphite,6)
            for k in range(10):
                a=tau*(k+.134*j)/10
                v=Y*cos(a)+Z*sin(a)
                q=pt+d*.378+v*.347
                mover.tube(q,q+.027*d,.053,graphite,10)
                mover.tube(q+.026*d,q+.046*d,.032,alu,6)
            for k in range(5):
                a=(k-2)*.334
                v=Y*sin(a)+Z*cos(a)
                mover.box(pt+v*.761,(.816,.291,.061),tread if j%3 else aged,.012,Matrix.Rotation(-a,3,'X'))
            q=pt-d*.251+Z*.611
            mover.bar(q-.411*Y,q+.411*Y,.201,.165,steel_blue,.013)
            for k in (-1,1):
                mover.bar(q+k*.336*Y,d*.291+q+k*.217*Y+.136*Z,.083,.099,graphite,.016)
        q=c+3.521*Y+1.32*Z+d*1.614
        mover.box(q,(.082,1.109,1.474),steel_blue,.039)
        for j in range(7):
            v=q+d*.061+Z*(j-3)*.146
            mover.box(v,(.17,.964,.069),aged,.012,Matrix.Rotation(.341*sign,3,'Y'))
        mover.box(c+d*1.714-4.219*Y,(.512,.181,.531),navy,.046)
        mover.box(c+d*1.714-4.316*Y+.106*Z,(.391,.027,.158),red,.012)
        mover.box(c+d*1.714-4.319*Y-.133*Z,(.389,.028,.153),titanium,.013)
        for k in (-1,1):
            q=c+d*.914+Y*4.254*k
            mover.tube(q,q+.271*Y*k,.133,navy,16)
            mover.loop(q+.269*k*Y,X,.164,.041,sulphur,16)
    mover.build('Mover '+str(idx+1)+'   /   hub motors, lugs and suspension links')
# Cold-spare lifting derrick at the edge of the west head. The approach,
# protected recovery winches and their central traffic lane stay open.
origin=bpy.data.objects["S0   /   Remote apron servicing"]
crane=Part()
hub=V((-111.34,-8.057,0))
for sign in (-1,1):
    for end in (-1,1):
        q=hub+sign*2.487*X+end*2.047*Y
        crane.box(q+.214*Z,(1.43,1.284,.482),tread,.051)
        u=hub+sign*1.553*X+end*1.307*Y+6.686*Z
        crane.bar(q+.313*Z,u,.437,.552,aged,.057)
        crane.bar(q+.416*Z,u-sign*3.106*X,.173,.232,steel_blue,.026)
        crane.bar(q+.412*Z,u-end*2.614*Y,.152,.202,titanium,.023)
        crane.bolts(q+.454*Z,Z,.431,8,.057,graphite)
crane.box(hub+6.845*Z,(4.617,3.901,.534),steel_blue,.096)
crane.tube(hub+7.011*Z,hub+7.712*Z,1.718,graphite,32)
crane.loop(hub+7.387*Z,Z,1.737,.123,redoxide,36)
crane.box(hub+8.239*Z,(6.681,3.744,1.19),navy,.161)
for j in (-1,1):
    q=hub+X*2.146+Y*j*1.627+Z*9.591
    crane.box(q,(2.183,.618,2.416),aged,.063)
    crane.box(q+.323*j*Y,(1.728,.119,1.938),graphite,.023)
    for k in range(8):
        v=q+Y*j*.452+Z*(k-3.5)*.212
        crane.box(v,(1.534,.248,.102),sleeve,.011)
p=hub-X*1.838+Z*9.423
end=hub-19.183*X+Z*16.278
tip=hub+Z*18.817+.529*X
for j in (-1,1):
    d=Y*j
    for z in (-.781,.781):
        v=d*.723+Z*z
        crane.tube(p+v,end+v,.139,sulphur if z>0 else aged,12)
        for k in range(11):
            a=p.lerp(end,k/11)
            b=p.lerp(end,(k+1)/11)
            crane.tube(a+v,b+v-2*z*Z,.066,titanium,9)
            crane.tube(a+v,b+v-1.446*d,.057,steel_blue,8)
    crane.tube(hub+2.934*X+d*1.237+8.711*Z,tip+d*.714,.183,aged,12)
    crane.tube(p+d*.783,tip+d*.714,.212,steel_blue,14)
    crane.tube(tip+d*.714,end+d*.684,.056,wire,10)
    crane.tube(tip+d*.744,p.lerp(end,.662)+d*.709,.05,wire,10)
    crane.tube(end+d*.286,end+d*.286-Z*7.214,.061,gasket,8)
    crane.tube(end+d*.681,end+d*.924,.483,steel_blue,18)
    crane.tube(tip+d*.553,tip+d*.862,.413,graphite,18)
crane.box(end-7.321*Z,(.732,.994,.958),sulphur,.048)
crane.loop(end-8.044*Z,Y,.351,.087,heated,24)
crane.tube(tip-.746*Y,tip+.746*Y,.248,titanium,16)
crane.box(hub+X*3.253+9.769*Z,(.076,2.711,1.028),aged,.016)
mark('S0  /  RECOVERY',hub+3.297*X+9.758*Z,X,.31,navy)
crane.build('S0   /   west recovery derrick, parked over the tow hood')
