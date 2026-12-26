"""Reuses the cabin construction kit in the interior namespace."""
for xpos,y0,length,center,radius,code in [(-14,5,28,2.84,2.46,"H01"),(14,10,21,2.44,2.05,"L02")]:
    section=bpy.data.collections.new(code+"   /   "+("Crew quarters" if xpos<0 else "Stores"))
    bpy.context.scene.collection.children.link(section)
    zfloor=1.25 if xpos<0 else 1.38
    width=1.82 if xpos<0 else 1.55
    top=4.51 if xpos<0 else 4.22
    for j in range(length):
        y=y0+j+.5
        g=Part(f"Deck {j+1:02}")
        ring(linen,(0,y,2.65),Y,radius-.042,radius,.994,72)
        ring(trim,(0,y-.475,2.65),Y,radius-.09,radius,.055,72)
        for k in (-1,1):
            box(trim,(k*width*.5,y,zfloor-.044),(width-.01,.99,.087),.009)
            box(oxide,(k*.755,y,zfloor+.003),(.032,.96,.006))
            box(alu,(k*.67,y,top),(.15,1,.133),.01)
            rod(orange,(k*.806,y-.5,top-.159),(k*.806,y+.5,top-.159),.024)
            rod(alu,(k*.806,y,top-.159),(k*.67,y,top),.024)
        box(ivory,(0,y,top), (1.21,.986,.132),.011)
        if j%2==0:
            box(lamp_warm if xpos<0 else lamp_white,(0,y,top-.086),(.27,.82,.042),.012)
            panel_light((0,y,top-.122),(.28,.82),22,(1,.83,.62) if xpos<0 else (.86,.91,1))
        else:
            for k in range(11):
                box(graphite,(0,y+(k-5)*.043,top-.068),(.434,.019,.009))
        g.finish()
    g=Part("Isolation")
    for y,s in [(y0,1),(y0+length,-1)]:
        q=Vector((0,y,2.65))
        ring(alu,q+s*Y*.063,Y,1.02,radius,.124)
        ring(oxide,q+s*Y*.129,Y,1.04,1.15,.033)
        sticker("SEALED",q+s*Y*.136+1.32*Z,s*Y,.692)
        for i in range(3):
            box(trim,q+s*Y*(.19+.32*i)-Z*(1.092+i*.13),(1.09,.32,.122),.015)
        for k in (-1,1):
            box(graphite,q+s*Y*.18+k*X*1.37,(.425,.144,.685),.035)
            sticker("lcd10" if xpos<0 else "lcd11",q+s*Y*.256+k*X*1.37,s*Y,.348,.213)
            sticker("MANUAL",q+s*Y*.256+k*X*1.37-.179*Z,s*Y,.25)
        # Second pressure boundary
        q+=s*Y*2.9
        ring(ivory,q,Y,1.075,radius,.15)
        ring(steel,q,Y,1.04,1.17,.18)
        for k in (-1,1):
            rod(orange,q+k*X*1.3-Z*.56,q+k*X*1.3+Z*.45,.029)
            sticker("AIRLOCK  A" if s>0 else "AIRLOCK  B",q+k*Y*.08+Z*1.37,k*Y,.67)
    g.finish()
    for j in range((length-6)//2):
        y=y0+4+2*j
        for s in [-1,1]:
            g=Part(("Port " if s<0 else "Starboard ")+str(j+1))
            x=1.33 if xpos<0 else 1.18
            back=1.79 if xpos<0 else 1.54
            box(oxide,(s*back,y,2.55),(.14,1.985,2.15),.021)
            box(graphite,(s*(x+.178),y,(zfloor+1.584)/2),(.382,1.945,1.584-zfloor),.011)
            box(alu,(s*(x+.146),y,1.576),(.459,1.945,.047),.009)
            for k in [-1,1]:
                box(alu,(s*x,y+k*.96,2.56),(.121,.07,2.37),.012)
                for h in [1.53,2.47,3.55]:
                    box(trim,(s*(x+back)*.5,y+k*.95,h),(back-x,.075,.079),.008)
            if xpos<0 and 2<=j<=5 and s==-1:
                # Inflatable mattress, restraint straps and pinned curtain
                for i in range(2):
                    z=1.57+i*1.09
                    box(alu,(-1.41,y,z),(.932,1.914,.092),.026)
                    box(linen,(-1.425,y,z+.116),(.875,1.852,.147),.066)
                    box(fabric,(-1.402,y-.214,z+.227),(.694,1.317,.159),.076)
                    box(linen,(-1.419,y+.64,z+.252),(.588,.396,.182),.081)
                    for k in [-1,1]:
                        box(sage,(-1.414,y-.12+k*.39,z+.315),(.8,.07,.018))
                    rod(orange,(-.951,y-.83,z+.1),(-.951,y+.29,z+.1),.028)
                    # Curtain weights hang from a continuous track, with the lower hem tied back.
                    folds=[8,14,6,23,16,28,7,11][2*(j-2)+i]
                    vertices,faces=[],[]
                    for b in range(9):
                        t=b/8
                        for k in range(4*folds+1):
                            f=k/(4*folds)
                            pleat=.021*sin(k*pi/2+.7*sin(5*t+2*f+2*j))+.004*sin(f*29+9*t)
                            yy=y-.896+folds*.042*f*(1-.16*sin(3.7*t)*f)
                            zz=z+.056+t*.971+.018*(1-t)*sin(f*14+j)
                            xx=-.946+pleat+.04*f*sin(pi*t)
                            vertices.append((xx,yy,zz))
                            if b*k:
                                l=len(vertices)-1
                                w=4*folds+1
                                faces.append((l-w-1,l-w,l,l-1))
                    g.add(nylon if j!=4 else sage,vertices,faces,range(len(faces)))
                    rod(alu,(-.925,y-.909,z+1.037),(-.925,y+.926,z+1.037),.014,8)
                    for k in range(0,folds,2):
                        ring(steel,(-.929,y-.891+k*.042,z+1.03),Y,.018,.024,.009,10)
                    # Quilted sleeping restraint, pinched under the two cinch bands.
                    vertices,faces=[],[]
                    for b in range(15):
                        t=b/14-.5
                        for k in range(31):
                            f=k/30-.5
                            rise=.074*(.72+.27*sin(12*f+21*t+.826*j)+.168*sin(48*f-9*t))
                            rise*=max(0,cos(t*pi)*cos(f*pi))**.38
                            rise*=min(1,abs(f+(.214-.12+.39)/1.307)*19,abs(f+(.214-.12-.39)/1.307)*19)
                            vertices.append((-1.402+.676*t,y-.214+1.307*f,z+.302+rise))
                            if b*k:
                                l=len(vertices)-1
                                faces.append((l-32,l-1,l,l-31))
                    g.add(fabric if j%2 else linen,vertices,faces,range(len(faces)))
                    if (j+2*i)%3==0:
                        box(nylon,(-1.078,y+.649,z+.446),(.186,.297,.289),.04)
                        box(trim,(-.985,y+.649,z+.471),(.006,.182,.123),.002)
                        sticker('id'+str(j+2*i),(-.979,y+.649,z+.47),X,.161)
                        cable(black,[(-1.018,y+.639,z+.538),(-1.129,y+.777,z+.642),(-1.42,y+.832,z+.67),(-1.685,y+.761,z+.641)],.006,6)

                    sticker('id'+str(2*j+i),(-.938,y+.59,z),X,.192)
                    if (j+i)%3==0:
                        sticker('list2',(-1.72,y+.039,z+.556),X,.26,tilt=.074)
                    for k in [-1,1]:
                        rod(alu,(-.951,y+(-.83 if k<0 else .29),z),(-.951,y+(-.83 if k<0 else .29),z+.1),.022)
                    box(lamp_warm,(-1.43,y+.79,z+.81),(.29,.071,.031),.007)
                    panel_light((-1.43,y+.79,z+.773),(.29,.07),1.45,(1,.66,.45))
                    box(graphite,(-1.707,y+.47,z+.61),(.058,.414,.295),.011)
                    sticker("lcd"+str((j+i)%7),(-1.675,y+.47,z+.61),X,.362,.23)
                    for k in [-1,1]:
                        box(sage,(-1.414,y-.12+k*.39,z+.218),(.784,.055,.027))
                        box(sage,(-1.011,y-.12+k*.39,z+.21),(.029,.073,.219),.009)
                rod(alu,(-.978,y-.94,3.769),(-.978,y+.94,3.769),.027)
            elif xpos<0 and j in (6,7):
                bench(s,y,1.91,j)
                for k in range(3):
                    q=Vector((s*1.36,y-.57+k*.37,1.955))
                    disc(steel,q,Z,.075,.191)
                    disc(black,q+Z*.099,Z,.078,.018)
                    disc(red,q+Z*.118,Z,.033,.028)
                box(ivory,(s*1.67,y,2.536),(.181,1.83,1.09),.019)
                box(oxide,(s*1.541,y+.35,2.61),(.079,.846,.488),.013)
                sticker('lcd10',(s*1.499,y+.35,2.61),-s*X,.789,.429)
                sticker('list0',(s*1.577,y-.356,2.536),-s*X,.286)
                for i in range(3):
                    sticker('id'+str(i+5),(s*1.283,y-.57+i*.37,1.955),-s*X,.101)
                # Refill station. One mug clipped to the tray, a pulled-out note and charging lead.
                if s==1 and j==6:
                    p=Vector((1.248,y+.617,1.864))
                    ring(steel,p+.083*Z,Z,.071,.076,.164,32)
                    disc(oxide,p+.116*Z,Z,.069,.017,24)
                    disc(alu,p+.011*Z,Z,.076,.016,24)
                    ring(black,p+.114*Z,Z,.073,.082,.059,32)
                    ring(alu,p+.081*Z-.077*Y,X,.047,.058,.023,24,pi/2,pi)
                    sticker('list1',(1.287,y+.362,1.863),Z,.194,tilt=.544)
                    rod(blue,(1.106,y+.247,1.877),(1.145,y+.423,1.877),.011)
                    cable(black,[(1.714,y+.627,2.037),(1.562,y+.483,1.893),(1.455,y+.693,1.873),
                                 (1.619,y+.767,1.872),(1.803,y+.739,2.308)],.009,6)

                locker(s,x,y,3.43,1.82,.53,"COLD STORAGE",j)
            elif j%3==0:
                rack(s,x,y-.44,2.5,.93,1.886,j)
                for i in range(6):
                    drawer(s,x,y+.49,1.717+i*.311,.841,.303,j+i)
            elif j%3==1:
                for k in (-1,1):
                    locker(s,x,y+k*.464,2.51,.901,1.91,"MEDICAL" if xpos<0 and j==1 else "SPARES",j+k+1)
            else:
                for i in range(4):
                    z=1.721+i*.502
                    box(alu,(s*(x+.17),y,z-.25),(.49,1.886,.044),.009)
                    for k in range(3):
                        bag(s,x,y+(k-1)*.615,z,.598,.438,3*i+k+j)
            if xpos>0 and j in (1,3,6):
                # An open inspection panel is clipped to one rack, temporary netting holds the cargo.
                q=Vector((s*1.092,y,3.674))
                for i in range(7):
                    v=q+.122*Y*(i-3)
                    cable([black,liner,sage,blue,black,oxide,alu][i],[v,v-.239*Z-.115*X*s,
                          v-.529*Z-.211*X*s+Y*(.177+.052*i),v-.807*Z-.082*X*s+Y*.261,v-.71*Z+.243*Y+.162*X*s],.01,6,3)
                box(alu,q-Z*.641+Y*.212+X*s*.07,(.105,1.197,.283),.014)
                for k in [-1,1]:
                    for h in [-1,1]:
                        rod(sage,(s*.99,y+k*.807,1.621),(s*.99,y+h*.63,2.919),.016,6)
                    disc(steel,(s*1.03,y+.807*k,1.621),X,.036,.142,10)
                    disc(steel,(s*1.03,y+.63*k,2.919),X,.036,.142,10)
                sticker('POWER',(s*1.099,y,3.068),-s*X,.343)

            g.finish()
    for ob in section.objects:
        ob.location+=Vector((xpos,0,center-2.65))
        ob.name=ob.name.replace("M03",code)


