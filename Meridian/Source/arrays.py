"""Rotary mast, tensioned flexible blankets and power collection switchyards."""
section("31   /   Vertical blanket farm")
ribbon=material("PV / plated polyimide",(.318,.154,.052),.691,.323,47)
busbar=material("PV / silver collector",(.279,.277,.251),.832,.408)
frame_dark=material("PV / graphite boom",(.041,.047,.052),.521,.446,131)
cells=[material("PV / blanket "+str(i),c,.284,.337+i*.029,51) for i,c in enumerate([
 (.0071,.0123,.035),(.0103,.0142,.0261),(.0164,.0216,.0382)])]
for m in [*cells,cell]:
    shader=m.node_tree.nodes['Principled BSDF']
    shader.inputs['Specular IOR Level'].default_value=.173
    shader.inputs['IOR'].default_value=1.284

def wing_pair(x,y,height,length,number):
    p=V((x,y,0))
    spoil(p,5.31,1.631,4.42,.794*number)
    round_bin(p,-1.613,.843,5.487,ceramic,24)
    round_bin(p,.85,2.498,3.17,oxide,24)
    lattice(p+Z*1.8,p+Z*(height-1.7),3.14,3.14,3.57,.138,alu)
    for k in range(4):
        d=rotate(pi*k/2+.7854)@X
        u=Z.cross(d)
        base=p+d*6.8
        round_bin(base,-1.47,1.17,1.522,ceramic,12)
        round_bin(base,1.14,1.64,1.185,steel,16)
        chord(base+Z*1.612,p+d*2.17+Z*(height*.417),.55,.541,steel)
        for j in [-1,1]:
            axial(p+d*2.281+Z*1.432+u*j*.187,p+d*2.281+Z*(height-1.041)+u*j*.187,.129,alu if j==1 else dark,10)
        for j in range(6):
            v=p+d*2.332+Z*height*(.138+j*.147)
            box(v,(.52,.978,.317),binding,0,axis_frame(d))
    for z in [height*.26,height*.52,height-4.08]:
        box(p+Z*z,(6.68,6.62,.313),weathered)
        for k in range(4):
            a=p+Z*(z+.171)+rotate(k*pi/2)@V((3.2,3.2,0))
            b=p+Z*(z+.171)+rotate((k+1)*pi/2)@V((3.2,3.2,0))
            deckrail(a,b,1.19)
    for i in [-1,1]:
        switchboard(p+X*i*6.71-Y*1.54+Z*.23,3.61,4.116)
    round_bin(p,height-2.43,height-.81,2.891,steel)
    round_bin(p,height-.81,height+.52,1.424,mirror)
    round_bin(p,height+.52,height+1,1.966,oxide)
    round_bin(p,height+.979,height+5.71,.242,alu)
    round_bin(p,height+5.671,height+6.05,.25,red)
    axis=Z.cross(sun).normalized()
    up=sun.cross(axis)
    pivot=p+Z*(height+.48)-sun*.614
    lattice(pivot-axis*25,pivot+axis*25,2.192,2.493,2.342,.147,alu)
    for sign in [-1,1]:
        axis_out=axis*sign
        for k in range(3):
            off=axis_out*(5.775+k*7.117)
            top=pivot+off+sun*1.033-up*.834
            a0=top-axis*3.158
            a1=top+axis*3.158
            axial(a0,a1,.397,alu,22)
            # Four distinct service states. The same telescope rails, collector
            # and crossbar shorten with a partially rolled blanket.
            extension={(1,1,2):.41,(2,-1,1):.19,(2,-1,2):.14,
                       (10,1,0):.82,(11,-1,2):.31,(12,1,2):.22,
                       (13,-1,0):.44,(13,-1,1):.53,(14,1,1):.19,
                       (15,1,0):.31,(15,1,1):.29,(15,1,2):.25}.get((number,sign,k),1.)
            deployed=length*extension
            if extension<1:
                axial(a0-axis*.131,a1+axis*.131,.416+.31*(1-extension),ribbon,24)
                for lug in (-2.83,0,2.83):
                    at=top+axis*lug
                    axial(at-axis*.13,at+axis*.13,.46+.31*(1-extension),oxide,16)
            axial(a0-up*deployed,a1-up*deployed,.278,ribbon,14)
            for j in [-1,1]:
                a=top+axis*j*3.083
                chord(a,a-up*deployed,.214,.185,frame_dark)
                axial(a-up*deployed*.037,a-up*deployed*.226,.151,alu,8)
                axial(a-up*deployed*.786,a-up*deployed,.146,alu,8)
                axial(a-up*deployed,a+sun*.67-up*deployed,.231,steel,8)
                for h in [.151,.41,.758,.966]:
                    b=a-up*deployed*h
                    axial(b-up*.158,b+up*.159,.167,ochre_oxide,8)
            start=top-up*.34
            # Slight sag between deployment bars. The two independent strips roll
            # out along their own booms. Finger conductors sit above the cover glass.
            rows=round((deployed-.648)/.821)
            span=(deployed-.65)/rows
            for j in range(rows):
                a=start-up*(j*span)
                b=start-up*((j+1)*span)
                drift=.193*sin(pi*j/rows)+.021*sin(2.6*j+k)
                drift2=.193*sin(pi*(j+1)/rows)+.021*sin(2.6*j+2.6+k)
                for t in [-1,1]:
                    ll=a+axis*(1.496*t-1.478)+sun*drift
                    lr=a+axis*(1.496*t+1.478)+sun*drift
                    bl=b+axis*(1.496*t-1.478)+sun*drift2
                    br=b+axis*(1.496*t+1.478)+sun*drift2
                    solid([ll,bl,br,lr],[(0,1,2,3)],cells[(int(j/7)+k+int(t))%3])
                    solid([v-sun*.026 for v in (ll,lr,br,bl)],[(0,1,2,3)],ribbon)
                    for i in range(1,4):
                        v=ll.lerp(lr,i/4)
                        w=bl.lerp(br,i/4)
                        solid([v+sun*.011,w+sun*.011,w+sun*.011+.015*axis,v+sun*.011+.015*axis],[(0,1,2,3)],busbar)
                q=a+sun*(drift+.017)
                axial(q-axis*3.012,q+axis*3.012,.013,busbar,5)
                if j%8==3:
                    q=a+sun*(drift-.093)
                    axial(q-axis*3.08,q+axis*3.08,.057,alu,8)
            line([top-.394*sun,top+.425*up+sun*.83,top+up*1.438+sun*.49,pivot+axis_out*2.42+sun*.91,p+Z*height],.101,dark)
    finish('Power tower '+str(number))
for k,data in enumerate([(160,-103,51,26),(-178,171,60,35)]):
    wing_pair(*data,k)
rackway([(105,-137),(105,-91),(160,-91),(160,-103)],5.94,3)
rackway([(-178,171),(-178,157),(-110,157),(-110,168)],6.3,3)
