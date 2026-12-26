"""Field coring rig, screened sample return casks and the northern feeder station."""
section("60   /   N57 borehole station")
# Independent rock anchors stand on the irregular floor of the north bench.
shoes=[survey_foot(196+i*6.427,630+j*7.481) for i in [-1,1] for j in [-1,1]]
origin=V((196,630,max(p.z for p in shoes)+2.429))
for shoe in shoes:
    top=V((shoe.x,shoe.y,origin.z))
    round_bin(shoe,-1.561,.28,1.767,ceramic,12)
    axial(shoe,top,.426,steel,12)
    round_bin(top,-1.567,.467,.731,ochre_oxide,16)
    chord(top,origin,.841,.816,oxide)
    for h in [-1,1]:
        d=(top-origin).normalized()
        chord(top-1.318*Z,top-2.275*d+.445*h*X,.171,.19,alu)
box(origin,(14.332,16.34,.767),weathered)
bore=origin+4.361*X-4.317*Y
soil=survey_foot(bore.x,bore.y)
axial(soil-.38*Z,bore+Z*2.121,1.171,oxide,24)
round_bin(soil,-.435,.191,2.248,basalt,16)
for j in range(3):
    q=bore+(1.714*X if j<2 else 2.2*Y)+Y*(j-.5)*1.389
    b=q-2.48*X+Z*26.16
    chord(q,b,.587,.71,weathered)
    for h in (0,5,7,14,19,23):
        a=q.lerp(b,h/26.16)
        box(a,(.773,.889,.366),ochre_oxide if h==19 else alu)
    chord(q+Z*12.71-X*1.21,q+8.14*Y-X*.72,.53,.459,oxide)
    for k in (-1,1):
        a=b+X*k*.562
        axial(a-.11*X,a+.11*X,.78,alu,20)
        axial(a-.124*X,a+.124*X,.643,dark,20)
    line([b-2.336*X,b+Z*.75,b+Y*2.264,bore+Y*7.656+Z*3],.069,steel)
box(bore-X*.477+Z*25.276,(5.586,4.118,1.218),coating)
round_bin(bore,1.747,14.35,.407,steel,20)
for j in range(17):
    q=bore+(2.261+j*.687)*Z
    if j in (0,8,16):
        round_bin(q,-.172,.249,.536,alu,12)
for h in [13.132,16.157]:
    box(bore+Z*h,(2.287,2.919,1.018),ochre)
round_bin(bore,13.64,15.68,.841,oxide,16)
line([bore-X*.26+Z*14.61,bore-3.37*X+14.81*Z,bore-5.737*X+Z*10.55,
      bore-5.027*X+Z*5.412,bore-2.94*X+Y*4.18+Z*2.117],.214,dark)
for i in range(9):
    end=origin-X*5.42+Y*(i-4)*1.236
    stop=end-Z*.045+X*.726+Z*(7.43 if i<6 else 4.79)
    axial(end,stop,.511,tube,16)
    axial(stop-.171*Z,stop+.066*Z,.541,ribbon,16)
    box(end+Z*1.14,(1.92,1.16,.231),oxide)
deckrail(origin-6.73*X-7.893*Y+.417*Z,origin+2.63*X-7.893*Y+.417*Z)
q0=origin-1.786*X+4.149*Y
box(q0+2.513*Z,(6.196,6.421,4.219),wrap)
box(q0+3.33*Z,(6.362,6.58,1.014),glass)
box(q0+4.687*Z,(6.914,6.842,.361),steel)
mark(q0-Y*3.23+Z*1.808,"N 57",.681,dark)
finish("N57  /  drill string and rack")
# Feeder houses have removable cooling plates and a high-voltage disconnect.
for i,(x0,y0,h0) in enumerate([(212.4,584,3.986),(211.8,603.8,5.472),(212,612,4.11)]):
    p=survey_foot(x0,y0)
    box(p,(6.408,7.269,.764),ceramic)
    box(p+Z*h0*.51,(5.74,6.59,h0),wrap if i!=1 else oxide)
    for k in range(3):
        face=p+X*2.886+Y*(k-1)*2.167+Z*h0*.546
        box(face,(.174,2.073,h0*.794),steel)
        box(face+.107*X,(.078,1.937,h0*.758),weathered if k==1 else coating)
        for a in [-1,1]:
            chord(face+X*.244+Y*a*.798-Z*.71,face+X*.244+Y*a*.798+Z*.71,.058,.054,alu)
    for k in range(4):
        terminal=p+X*(k-1.5)*1.224+Z*h0
        round_bin(terminal,-.127,1.24,.181,alu,8)
        for j in range(5):
            round_bin(terminal,j*.167+.11,j*.167+.18,.294,ceramic,12)
        line([terminal+Z*1.241,terminal-Y*.79+Z*1.872,
              terminal+Y*3.132+Z*1.581,p+Y*3.971+X*(k-1.5)*.79+Z*.079],.059,dark)
    box(p-Y*3.31+Z*1.744,(4.87,.093,1.43),weathered)
    mark(p-Y*3.382+Z*1.748,"DC   "+str(81+i),.616,wrap)
    finish("N57  /  distribution cabinet "+str(i))

# Narrow utility spur on the rail side of the thermal bridge. Leave the
# actual road and the entrance to the return loop open for passing vehicles.
for i,(xx,yy,r) in enumerate([(235,445,1.67),(235.6,449.6,1.18),(235.8,454.7,1.89)]):
    q=survey_foot(xx,yy)
    a=q+Z*(r+.661)
    box(q+Z*.241,(4.984,4.144,.693),ceramic)
    for side in (-1,1):
        k=a+side*X*1.411
        axial(k-X*.079,k+X*.079,r,ochre_oxide if i==1 else weathered,32,r-.124)
        for index in range(8):
            d=Z*cos(tau*index/8)+Y*sin(tau*index/8)
            axial(k,k+d*(r-.066),.106,alu,8)
        b=k+X*side*.22
        for offset in (-1,1):
            chord(b,q+X*side*1.637+Y*offset*1.214+Z*.47,.292,.24,steel)
    axial(a-1.98*X,a+1.98*X,.379,oxide,14)
    for index in range(15):
        k=a+X*(index-7)*.172
        axial(k-X*.083,k+X*.083,r*.76,dark if i!=1 else tube,24)
    line([a-Y*r*.706,a-X*1.122-Y*2.337-Z*1.22,
          q-Y*1.976-X*2.812+Z*.163,q-X*(3.4+i*.141)-Y*.723+Z*.12,
          q-X*(3.421+i*.141)+Y*1.818+Z*.469],.091,dark)
    rod=q+X*2.17-Y*1.457
    round_bin(rod,.17,4.073,.098,alu,10)
    box(rod+4.092*Z,(.244,.734,.437),oxide)
    box(rod+4.092*Z-.133*X,(.037,.669,.358),warm)
finish("N53  /  transfer umbilical reels")
