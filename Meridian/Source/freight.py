"""South freight interchange and North Ridge technical park, full scale."""
# Reuse the same pressure locks, electrical trusses and ore handling gear.
section("41   /   South valley freight")
for x,y,h,tag in [(-135,-1081,16.2,'R-11'),(-32,-1081,19.1,'R-12'),
                  (-53,-810,14.7,'R-14'),(-132,-810,18.9,'R-15'),
                  (-133,-490,22.6,'R-17'),(-41,-490,13.7,'R-18')]:
    screenhouse((x,y,0),h,tag)
for a,b,m in [
    ((-135,-1081,16.2),(-32,-1081,19.1),woven),
    ((-32,-1081,19.1),(-53,-810,14.7),heatshield),
    ((-53,-810,14.7),(-132,-810,18.9),woven),
    ((-132,-810,18.9),(-133,-490,22.6),heatshield),
    ((-133,-490,22.6),(-41,-490,13.7),woven),
    ((-41,-490,13.7),(-57,-222,13.42),heatshield)]:
    transfer_span(a,b,m)

# The open service road parallels two narrow-gauge mould rails. Each rail
# sits on bearing pads, with a discontinuity at the lorry crossings.
for line_id,(x,y0,y1) in enumerate([(-100,-1129,-1021),(-100,-998,-755),
                                     (-100,-733,-607),(-100,-586,-387),
                                     (246,343,494),(246,515,607)]):
    spans=round((y1-y0)/9.6)
    pitch=(y1-y0)/spans
    for j in range(spans):
        p=V((x,y0+pitch*(j+.5),0))
        for side in (-1,1):
            q=p+X*2.31*side
            box(q+.132*Z,(.814,pitch-.036,.528),ceramic)
            box(q+.438*Z,(.258,pitch-.018,.149),oxide)
            box(q+.548*Z,(.148,pitch-.016,.093),alu)
            for k in (-1,0,1):
                shoe=q+Y*(pitch*.334*k)
                box(shoe+.374*Z,(.64,.29,.076),steel)
                for w in (-1,1):
                    axial(shoe+X*w*.228+Z*.394,shoe+X*w*.228+Z*.472,.061,alu,6)
        for off in (-.39,0,.39):
            box(p+.152*Z+Y*off*pitch,(5.69,.419,.369),dust)
        if j in (3,4,5,spans-3) and line_id!=4:
            box(p+Z*1.177,(5.54,8.51,.409),steel)
            for side in (-1,1):
                for end in (-1,1):
                    q=p+side*X*2.31+end*Y*3.236
                    axial(q-.193*X+.816*Z,q+.193*X+.816*Z,.248,oxide,14)
                    box(q+side*.217*X+.877*Z,(.339,1.172,.432),ochre_oxide)
            if (line_id+j)%4:
                for offset in (-1,0,1):
                    q=p+X*1.523*offset+Z*2.222
                    axial(q-3.71*Y,q+3.71*Y,.741,wrap if j%2 else nickel,24)
                    for sign in (-1,1):
                        end=q+Y*sign*3.316
                        axial(end,end+sign*.149*Y,.793,oxide,20)
                        box(end-.644*Z,(1.522,.377,.386),weathered)
            else:
                for off in (-1,1):
                    box(p+Y*off*1.948+Z*2.419,(4.669,3.794,2.08),coating)
                    for side in (-1,1):
                        box(p+Y*off*1.948+Z*2.407+X*side*2.145,(.126,3.895,2.217),oxide)
    finish("Heavy pallet siding "+str(line_id+1))

# The delivery portal, cross-feeds and the enclosed process buildings break
# up the long sightline. The larger arches are open at both ends for cranes.
bent(-84,-928,26,46)
for x,y,h,name in [(-136,-1112,24,'F-09'),
                   (-29,-867,28,'F-14'),(-18,-802,19,'F-16'),(-29,-530,27,'F-18'),
                   (-155,-529,20,'F-22'),(-144,-443,31,'F-23'),(-31,-351,18,'F-25')]:
    factory(x,y,h,name)
for k,(x,y,r,h) in enumerate([(-133,-1041,6.2,20),(-153,-1043,5.1,16),
                              (-23,-969,5.64,23),(-19,-949,5.64,20),
                              (-151,-843,5.1,21),(-23,-452,6.1,15),(-22,-426,5.1,19),
                              (287,387,6.03,26),(305,386,5.13,21),(319,412,4.48,17)]):
    loxtank(x,y,r,h,k+10)
for path in [[(-136,-1112),(-154,-1109),(-154,-1041),(-133,-1041)],
             [(-23,-969),(-23,-949),(-20,-867),(-18,-802)],
             [(-29,-530),(-23,-452),(-22,-426),(-31,-351)],
             [(287,387),(305,386),(319,412),(319,471)]]:
    rackway(path,5.85,3)

section("42   /   Remote array services")
for k,x,y in [(0,-200,-1118),(19,204,592)]:
    solar(V((x,y,0)),23+3*(k%4),32+(k%3)*4,5+k%2,True)
wing_pair(307,642,56,30,15)
rackway([(-200,-1118),(-185,-1066),(-192,-973),(-161,-978)],4.81,2)
section("43   /   Northern laboratories")
for facilities,links in [
    ([(269,433,12.5,12,"N41",0),(289,468,16,14.3,"N42",1),
      (311,441,9.7,10,"N43",2),(285,544,17.8,14,"N45",1),
      (307,584,13.5,10.3,"N46",0),(266,591,10,11,"N47",2)],
     [(0,1),(0,2),(1,2),(1,3),(3,4),(3,5),(4,5)])]:
    ports=[[] for node in facilities]
    for i,j in links:
        a=V((*facilities[i][:2],4.8))
        b=V((*facilities[j][:2],4.8))
        d=(b-a).normalized()
        ports[i].append(d)
        ports[j].append(-d)
        bridge(a+d*(facilities[i][2]-1.12),b-d*(facilities[j][2]-1.12),2.29,True)
    for data,directions in zip(facilities,ports):
        pressure_hub(*data,directions)
scene["Transfer waypoints"]=json.dumps(traverses)

section("44   /   Northern assembly yard")
for x,y,h,name in [(298,295,27,'N-17'),(269,357,22,'N-19'),(318,471,24,'N-20')]:
    factory(x,y,h,name)
bent(224,395,24,30)
screenhouse((267,396,0),21.4,'N-5')
screenhouse((305,359,0),18.3,'N-6')
transfer_span((267,396,21.4),(305,359,18.3),woven)
