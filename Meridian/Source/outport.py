"""S0. Powered heavy arrival site below the southern ridge. Dimensions in metres."""
layer=collection("83   /   S0 • outboard landing field")
origin=group("S0   /   Low saddle", (1036,-1380,-19.2))
# The widened throat admits a twin transporter. Tap the east side through
# a separate, offset opening for the tracker and its field-replaceable power unit.
limits=[(-82,-28,36),(-76,-61,57),(-57,-88,83),(-18,-92,92),
        (-15,-111,93),(-12,-167,93),(12,-167,93),(15,-109,93),
        (21,-91,92),(37,-88,89),(44,-86,124),(56,-82,124),
        (60,-77,83),(74,-46,58),(84,-21,24)]
paving("S0",limits,False)
revetment("S0",(-166,163,-149,151),limits,[
    [(-137,-34,10.6),(-121,-64,14.6),(-89,-95,15.9),(-54,-112,15.1),
     (-23,-117,13.8),(27,-117,14.9),(81,-102,13.4),(116,-66,13.1),
     (122,-37,12.5),(126,1,9.4),(118,20,5.9)],
    [(139,18,8.3),(143,45,9.7),(139,77,12.1),(115,97,14.2),(74,109,14.3),
     (48,114,12.9),(-19,119,15.4),(-76,112,15.8),(-113,81,13.6),
     (-125,44,10.2),(-118,34,5.8)],
    [(-149,18,8.6),(-148,63,12.7),(-120,105,12.4),(-97,122,8.4)],
    [(-154,-38,7.9),(-147,-68,9.9),(-119,-95,10.6)],
    [(-37,135,6.4),(1,132,7.6),(73,132,7.2),(97,122,5.6)]])
markers("S0",[(-85,-31,3.2),(-49,-74,3.4),(15,-79,4.9),(72,-56,6.7),
              (91,-8,3.3),(103,42,3.5),(74,64,6.8),(-12,81,4.2),
              (-66,68,3.6),(-85,31,4.7)],51)
mark("S  0", (-61,-44,floor_z+.009),Z,7.8,paint,Y)
mark("S  0", (57,45,floor_z+.009),Z,7.8,paint,-Y)
origin["Use"]="Prepared heavy arrival. S1 is the standby berth. S2 is occupied for unloading."
origin["Survey centre m"]=[1036.,-1380.,-19.2]

origin=group("S0   /   Remote apron servicing", (1036,-1380,-19.02))
# Towing winches and guide rollers kept under a shallow blast hood. The two
# staggered shelters have different service lengths and clear the central lane.
shelters=Part()
for side,x,span in [(-1,-139.4,28.3),(1,-118.1,16.5)]:
    c=V((x,side*8.08,0))
    for end in (-1,1):
        a=c+.5*span*end*X
        shelters.box(a+2.43*Z+side*Y*2.281,(.694,1.14,4.98),wirecoat,.069)
        shelters.box(a+.397*Z+side*Y*2.281,(1.44,1.854,.923),titanium,.041)
        shelters.tube(a+side*Y*1.902+.71*Z,a+4.69*Z-1.656*side*Y,.207,aged,16)
        shelters.bar(a+4.657*Z-3.31*side*Y,a+4.657*Z+side*3.28*Y,.418,.406,navy,.022)
    shelters.box(c+2.341*Z+2.826*side*Y,(span,.369,4.766),navy,.047)
    for k in range(round(span/2.34)):
        step=span/round(span/2.34)
        q=c+X*(-span*.5+(k+.5)*step)
        shelters.box(q+Z*5.159,(step-.027,6.873,.635),aged if k%5 else wirecoat,.053)
        shelters.box(q+Z*4.934-side*Y*3.402,(step-.188,.062,.277),sulphur if k%3 else graphite,.013)
        shelters.bar(q-step*.5*X+2.49*side*Y+.264*Z,
                     q+step*.5*X+2.48*side*Y+4.617*Z,.15,.253,titanium)
    for k in (-1,1):
        v=c+X*k*.328*span+Y*side*.481
        shelters.box(v+.205*Z,(2.916,2.22,.429),titanium,.028)
        for a in (-1,1):
            q=v+.996*a*X
            shelters.box(q+.967*Z,(.231,1.046,1.417),sulphur,.028)
            shelters.tube(q+.49*Z-.829*Y,q+1.451*Z,.101,navy,12)
            shelters.tube(q+.49*Z+.829*Y,q+1.451*Z,.101,navy,12)
        hub=v+1.331*Z
        shelters.tube(hub-1.28*X,hub+1.28*X,.362,aged,20)
        shelters.tube(hub-.761*X,hub+.763*X,.672,graphite,32)
        for a in (-1,1):
            q=hub+.771*X*a
            shelters.tube(q-.06*X,q+.06*X,.841,titanium,28)
        for j in range(16):
            shelters.loop(hub+(j-7.5)*.091*X,X,.672,.036,sleeve,24)
        shelters.cable(rounded_lead([hub+.619*Z,hub-.116*X+.032*Z-side*.863*Y,
                         hub-.174*X-.818*Z-side*1.209*Y,v-side*1.57*Y+.24*Z]),.043,gasket,8)
        shelters.box(v-side*1.562*Y+.161*Z,(.855,.56,.347),wirecoat,.083)
    for k in (-1,1):
        q=c+Z*4.751+1.361*k*Y
        shelters.tube(q-.493*span*X,q+.493*span*X,.069,titanium,10)
shelters.build("S0   /   Recovery capstans and canopy")

# Protected ranging cabin off the taxiway. The tilting telescope sits inside
# an open yoke and is aiming at the centre of the landing area.
station=Part()
p=V((113.2,49.939,0))
container(station,p,(7.266,3.819,3.719),aged,"SR  062")
for side in (-1,1):
    a=p+3.335*X*side
    station.box(a+1.116*Z,(.254,4.112,2.272),navy,.022)
    station.box(a+.068*Z,(.751,4.461,.148),wirecoat,.019)
    station.bar(a+1.853*Y+.2*Z,a-1.853*Y+3.5*Z,.174,.174,titanium)
station.tube(p+Z*3.684,p+Z*4.216,1.32,navy,36)
station.tube(p+Z*4.18,p+Z*4.713,.919,paint,32)
q=p+Z*5.813
az=(-q).normalized()
side=Z.cross(az).normalized()
for j in (-1,1):
    a=q+j*side*.811
    station.bar(a,a-Z*1.34,.234,.274,titanium,.016)
    station.tube(a-.22*side,a+.22*side,.294,navy,20)
station.tube(q-1.125*az,q+1.384*az,.673,wirecoat,36)
station.tube(q+1.382*az,q+1.539*az,.695,graphite,40)
station.tube(q+1.537*az,q+1.553*az,.471,glass,40)
station.loop(q+1.536*az,az,.575,.039,sulphur,40)
for i in range(3):
    a=p-8.421*X+(i-1)*2.803*X-.407*Y
    station.box(a+Z*.897,(2.396,2.011,1.742),wirecoat,.069)
    tied_cover(station,a+1.803*Z,(2.396,2.011,.602),silver if i==1 else aged,strap)
station.build("S0   /   Landing recorder and field power")
