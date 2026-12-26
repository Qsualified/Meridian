"""Rebuild the two packed, purely graphic surface atlases with Python and Pillow."""
from math import cos, exp, sin
from pathlib import Path
from random import Random
from functools import cache
import json
import numpy as np
from PIL import Image, ImageDraw, ImageFont

root = Path(__file__).parent
rng = Random(37)
coords = {}
white = '#e6e5da'
dark = '#172028'
slate = '#294362'
amber = '#e9ac2a'
red = '#ac301c'

@cache
def font(size, family='arialbd'):
    return ImageFont.truetype(f'C:/Windows/Fonts/{family}.ttf', size)

def atlas(filename, graphics, width=3072):
    # Leave a gutter around every patch to prevent filtering across label edges.
    x = y = row = 0
    for name, picture in graphics.items():
        w, h = picture.size
        if x+w > width:
            x = 0
            y += row + 12
            row = 0
        coords[name] = [x, y, w, h]
        row = max(row, h)
        x += w+12
    sheet = Image.new('RGB', (width, y+row), dark)
    for name, picture in graphics.items():
        x, y, w, h = coords[name]
        sheet.paste(picture, (x, y))
        coords[name] = [(x+2)/width, (y+2)/sheet.height, (w-4)/width, (h-4)/sheet.height]
    sheet.save(root / filename, optimize=True)

labeled = {}
for title, caption, band in [
    ('AIRLOCK  A', 'EVA ACCESS     /     SOUTH', slate),
    ('AIRLOCK  B', 'EVA ACCESS     /     NORTH', slate),
    ('WORKSHOP', '01    /    SURFACE SUPPORT', slate),
    ('SAMPLE LAB', '02    /    CURATION', slate),
    ('OPERATIONS', '03    /    REMOTE SYSTEMS', slate),
    ('UTILITIES', '04    /    ECLSS & THERMAL', slate),
    ('VENTED', 'EVA SUITS REQUIRED', red),
    ('DUST CONTROL', 'CLEAN EQUIPMENT BEFORE TRANSFER', red),
    ('HATCH HOLD', 'RELEASE BEFORE CYCLING', red),
    ('STOWED', 'CLAMP LOCKED', slate),
    ('HEPA', 'PRIMARY FILTER       04-18', slate),
    ('NITROGEN', 'PURGE       /       DRY', slate),
    ('CHILLED WATER', 'RETURN   /   122-P-6', slate),
    ('LOOP A', 'WATER  +  GLYCOL', slate),
    ('LOOP B', 'WATER  +  GLYCOL', red),
    ('SERVICE', 'EVA TOOLS   /   SET 02', slate),
    ('CHARGE', 'BATTERY SERVICE', slate),
    ('COLD STORAGE', 'SAMPLE TRANSFER', slate),
    ('SEALED', 'VERIFY PRESSURE BEFORE USE', red),
    ('TOOLS', 'INVENTORY CHECKED', slate),
    ('CAUTION', 'DO NOT USE AS HANDHOLD', red),
    ('POWER', 'ISOLATE BEFORE SERVICE', red),
    ('PUMP 01', 'STANDBY     /     INHIBIT', slate),
    ('RELAY', 'ANTENNA   /   UPLINK', slate),
    ('MEDICAL', 'TRAUMA & FIRST AID', red),
    ('MANUAL', 'HATCH   /   OVERRIDE', red),
    ('TRANSFER', 'SAMPLE CONTAINERS', slate),
    ('SPARES', 'FILTERS    /    GASKETS', slate),
    ('EMERGENCY', 'PORTABLE SUPPLIES', red),
    ('COOLANT', 'CLOSE BEFORE SERVICE', red),
    ('ISOLATE', 'KEEP CLOSED', red),
    ('SUPPLY', 'CONNECT BLUE FIRST', slate),
    ('RETURN', 'KEEP DUST CAP ATTACHED', red),
    ('GEOLOGY', 'HAND TOOLS   /   DRILL SET', slate),
    ('DRAIN', 'CAP BEFORE TRANSFER', slate),
]:
    p = Image.new('RGB', (500, 130), white)
    d = ImageDraw.Draw(p)
    d.rectangle((0,0,499,91), fill=band)
    d.text((250,47), title, fill=white, font=font(min(72, int(457/(len(title)*.696)))), anchor='mm')
    d.text((250,112), caption, fill=dark, font=font(22,'ARIALNB'), anchor='mm')
    labeled[title] = p

for i, description in enumerate([
    'POWER SUPPLY', 'THERMAL CONTROL', 'VACUUM TEST', 'EVA REPAIR', 'SAMPLE MEDIA',
    'HOLD FOR RETURN', 'SPARE PARTS', 'PAYLOAD 02', 'DATA RELAY', 'LOW TEMP',
    'WATER LOOP', 'INSPECTION KIT', 'SPENT FILTERS', 'CABLES', 'CONTAINMENT',
    'TOOLS', 'FASTENERS', 'LIFE SUPPORT', 'PATCH KIT', 'STOWAGE', 'SAMPLER',
    'OPTICS', 'OBSERVATION', 'DC BUS', 'HARDWARE', 'PROCEDURES', 'HARNESS',
]):
    p = Image.new('RGB', (409,161), white)
    d = ImageDraw.Draw(p)
    d.rectangle((0,0,68,161),fill=[red,slate,dark,'#53706b'][i%4])
    d.text((34,70),chr(65+i%20),fill=white,font=font(61),anchor='mm')
    d.text((34,119),str(201+i),fill=white,font=font(25),anchor='mm')
    d.text((82,10),description,fill=dark,font=font(33,'ARIALNB'))
    x=83
    while x<394:
        w=rng.choice((1,2,3,6))
        d.rectangle((x,62,x+w,109),fill=dark)
        x+=w+rng.choice((2,3,4,7))
    d.text((83,116),f'PN 412-{1426+i*7}   SC {19033+23*i}',fill=dark,font=font(26,'consolab'))
    labeled[f'id{i}']=p

for i, title in enumerate(('EVA TOOL CHECK', 'CORE SAMPLE TRANSFER', 'LINK ACQUISITION', 'PRESSURE ISOLATION')):
    p = Image.new('RGB', (474,640), '#e9e8df')
    d = ImageDraw.Draw(p)
    d.rectangle((22,20,452,76),fill=dark)
    d.text((37,47),title,font=font(34,'ARIALNB'),fill=white,anchor='lm')
    d.text((22,88),f'P-4.{i+1}    /    REV 3   /   VERIFY BEFORE START',fill=dark,font=font(19,'consola'))
    tasks = [
        ('CHECK RETRACTOR', 'CLEAN DUST CAPS', 'INSPECT TETHER', 'LOAD CARTRIDGE', 'BAG ALL FASTENERS', 'MARK CONTAINER', 'SECURE RACK'),
        ('SEAL CORE TUBE', 'INSPECT LID', 'RECORD TRAVERSE', 'VERIFY PURGE', 'MEASURE MASS', 'LOG CONTAINER ID', 'SECURE VAULT'),
        ('VERIFY CONFIG', 'ENABLE RECEIVER', 'CHECK POLARITY', 'TRANSFER TRACKS', 'RECORD SIGNAL', 'OPEN DATA LINK', 'ROUTE TELEMETRY'),
        ('CLOSE SUPPLY', 'CHECK LOCKING PIN', 'STOP FANS', 'LOG PRESSURE', 'TRIP INTERLOCK', 'VENT TO SURFACE', 'TAG HATCH')
    ][i]
    for row, item in enumerate(tasks):
        y=145+row*59
        d.line((22,y-9,452,y-9),fill=slate,width=1)
        d.text((26,y),f'{row+1:02d}',fill=slate,font=font(26,'consolab'))
        d.text((75,y),item,fill=dark,font=font(23,'ARIALNB'))
        d.rectangle((401,y-1,432,y+30),outline=slate,width=2)
        if row < 6-i:
            d.line((391,y+9,411+rng.randint(-4,4),y+29,444,y-15+rng.randint(-5,6)),fill='#193c91',width=5)
    d.rectangle((22,566,452,615),fill='#dfb956')
    d.text((38,582),'CHECK ALL FITTINGS   /   TWO CREW',fill=dark,font=font(21))
    labeled[f'list{i}']=p
atlas('placards.png', labeled)

displays={}
for i,(title, data, trace, color) in enumerate([
    ('Airlock A', [('CABIN','0.00','kPa'),('HATCH A','OPEN',''),('AFT SEAL','OPEN',''),('PUMP','OFF','')], 'Equalization history    (kPa)', '#d9a358'),
    ('Airlock B', [('CABIN','0.00','kPa'),('HATCH B','OPEN',''),('FWD SEAL','OPEN',''),('PUMP','OFF','')], 'Equalization history    (kPa)', '#d9a358'),
    ('Surface power', [('BUS A','122.3','V'),('BUS B','121.7','V'),('CHARGE','84.2','%'),('RESERVE','18.6','kWh')], 'PV output    (kW)', '#82cdb0'),
    ('Core vault', [('VAULT 1','-22.1','C'),('VAULT 2','-21.6','C'),('TRANSFER','CLOSED',''),('ISOLATION','OK','')], 'Cold plate temperature    (C)', '#8cc2d5'),
    ('Glovebox', [('PURGE','HOLD',''),('MAIN','SEALED',''),('N2 LINE','0.21','MPa'),('TRANSFER','SEALED','')], 'Purge history    (L/min)', '#9cc3d6'),
    ('Relay / S band', [('RX','-93','dBm'),('SNR','12.6','dB'),('FRAME','LOCK',''),('PACKETS','99.8','%')], 'Signal margin    (dB)', '#94d4bf'),
    ('Thermal loops', [('SUPPLY','13.8','C'),('RETURN','18.2','C'),('FLOW','4.82','L/min'),('RESERVE','AUTO','')], 'Heat rejection    (kW)', '#92b3e0'),
    ('M03 / Access', [('MODE','EVA',''),('CABIN','0.00','kPa'),('HATCH A','OPEN',''),('HATCH B','OPEN','')], 'Pressure history    (kPa)', '#e0ad60'),
    ('Sample 04-216', [('RUN','0182',''),('STAGE','HOLD',''),('GAIN','1.0','x'),('BIN','2.1','keV')], 'Detector counts    (normalized)', '#a1cdbd'),
    ('Rover / 04', [('DRIVE','PARK',''),('LATCH','SET',''),('CELLS','76.5','%'),('LINK','LOCAL','')], 'Ground speed    (km/h)', '#b5c2b9'),
    ('Crew quarters', [('CABIN','56.5','kPa'),('TEMP','21.8','C'),('HATCH A','CLOSED',''),('HATCH B','CLOSED','')], 'Cabin temperature    (C)', '#93d4ba'),
    ('Stores', [('CABIN','56.5','kPa'),('TEMP','18.2','C'),('HATCH A','CLOSED',''),('HATCH B','CLOSED','')], 'Cabin temperature    (C)', '#9fcbd7'),
]):
    p=Image.new('RGB',(1008,588),'#111c27')
    d=ImageDraw.Draw(p)
    d.rectangle((0,0,1007,82),fill='#334f64')
    d.text((28,42),title,fill='#dfede7',font=font(42),anchor='lm')
    module={10:'H01',11:'L02'}.get(i,'M03')
    d.text((978,42),'KEPLER RIDGE   /   '+module,fill='#c9dadc',font=font(25,'consola'),anchor='rm')
    d.text((32,129),trace,fill='#b4c5c8',font=font(24),anchor='lm')
    d.text((657,129),'PARAMETER      VALUE',fill='#b4c5c8',font=font(23,'consolab'),anchor='lm')
    for r,(label,value,unit) in enumerate(data):
        y=165+87*r
        d.rectangle((640,y,979,y+80),fill='#1e2e3d')
        d.text((657,y+16),label,fill='#b4c5c8',font=font(22,'consola'))
        d.text((915,y+41),value,fill=color,font=font(36,'consolab'),anchor='rm')
        d.text((923,y+46),unit,fill='#d1ded7',font=font(20,'consola'),anchor='lm')
    for j in range(9):
        x=53+j*68
        d.line((x,168,x,469),fill='#2d4557',width=2)
        if j%2==0:
            d.text((x,486),str(j*15),fill='#a2b2be',font=font(19,'consola'),anchor='mm')
    for j in range(7):
        y=168+j*50
        d.line((53,y,597,y),fill='#2d4557',width=2)
    pts=[]
    for j in range(273):
        t=j/272
        # Each instrument has its own physical history. Use one random
        # sample per tick on the pressure channels so the other pages keep
        # their original sampling sequence and the atlas layout stays fixed.
        if i==0:
            v=.023+.878*exp(-7.21*max(0,t-.137))+rng.uniform(-.005,.005)
        elif i==1:
            v=.026+.39*exp(-12*max(0,t-.19))+.468*exp(-8.56*max(0,t-.55))
            v+=rng.uniform(-.003,.003)
        elif i==7:
            v=float(np.interp(t,[0,.12,.316,.37,.48,.615,.711,.783,1],
                               [.938,.938,.46,.339,.334,.127,.051,.021,.021]))
            v+=rng.uniform(-.004,.004)
        elif i==8:
            v=.02+.8*exp(-((t-.18)/.017)**2)+.57*exp(-((t-.26)/.01)**2)+.48*exp(-((t-.61)/.025)**2)+.15*exp(-((t-.55)/.007)**2)+.3*exp(-t*6)*rng.random()+.03*rng.random()
        elif i==4:
            start=(.037<t<.189) or (.263<t<.449) or (.533<t<.697)
            v=(.69 if start else .043)+rng.uniform(-.014,.014)
        elif i==9:
            v=np.interp(t,[0,.151,.368,.463,.64,.79,.894,1],
                        [.036,.533,.536,.226,.818,.657,.023,.023])+rng.uniform(-.012,.012)
        elif i==2:
            v=.34+.43*t-.196*exp(-((t-.671)/.041)**2)+rng.uniform(-.019,.019)
        elif i==3:
            v=.521+.153*sin(11*t-.81)+.047*cos(20*t)+rng.uniform(-.009,.009)
        elif i==5:
            v=.594+.071*sin(27*t)-.283*exp(-((t-.212)/.044)**2)+rng.uniform(-.064,.056)
        elif i==6:
            v=.151+.576*(1-exp(-4.41*t))-.146*(t>.722)+rng.uniform(-.013,.013)
        elif i==10:
            v=.682-.157*t+.057*cos(5.6*t)+rng.uniform(-.006,.006)
        else:
            v=.51+.083*sin(15*t)+.068*cos(11*t)+rng.uniform(-.006,.006)
        pts.append((53+j*2,468-v*300))
    d.line(pts,fill=color,width=4)
    d.rectangle((0,530,1007,587),fill='#263947')
    d.text((30,560),'SYS   |   PWR   |   DATA   |   TCS   |   LOG',fill='#c8d8d7',font=font(22,'consola'),anchor='lm')
    d.text((978,560),'UNCREWED   /   VENTED' if i<10 else 'ISOLATED   /   SEALED',fill=('#eabc75' if i<10 else color),font=font(22,'consolab'),anchor='rm')
    displays[f'lcd{i}']=p
rng_state=rng.getstate()
# Workstation displays are mounted on physical LCD surfaces. The access pages
# above are common to each airlock. The hall uses dedicated instruments.
def workstation(title,facility,labels):
    image=Image.new('RGB',(1008,588),'#12191d')
    draw=ImageDraw.Draw(image)
    draw.rectangle((0,0,1007,41),fill='#464f54')
    draw.text((18,21),facility,fill='#dadcda',font=font(20,'consolab'),anchor='lm')
    draw.text((981,21),'DOY  113   08  56    UTC',fill='#bcc9ce',font=font(18,'consola'),anchor='rm')
    draw.text((22,77),title,font=font(40 if title in ('Taurus-Littrow   /   NAC','S-band   /   Earth track') else 32,'arialbd'),fill='#e3e4e0',anchor='lm')
    for k,word in enumerate(labels):
        left=19+k*162
        draw.rectangle((left,531,left+153,572),outline='#586269',width=2)
        draw.text((left+76,551),word,fill='#c6cdcd',font=font(20,'consola'),anchor='mm')
    return image,draw

# Survey: a co-registered raster from the NAC photometry calculation. Values
# are deliberately shown in local grid offsets and relative brightness.
p,d=workstation('Taurus-Littrow   /   NAC','GEO  04     Terrain processing',
                ['Layer','Profile','Mask','Pick','Catalogue','Export'])
raw=Image.open(root.parent/'maps'/'TaurusReflectance.png')
raw=raw.crop((279,513,1097,1025)).resize((627,395),Image.Resampling.BILINEAR)
shade=Image.fromarray(np.clip((np.asarray(raw,dtype=np.float32)-24300)*.0134,0,255).astype('uint8'))
p.paste(shade.convert("RGB"),(22,112))
for x,y,number in [(106,323,17),(217,259,18),(319,193,19),(386,312,20),(571,241,21)]:
    selected=number==19
    radius=33 if selected else 14
    tint='#ffe6a7' if selected else '#cedde1'
    d.ellipse((x-radius,y-radius,x+radius,y+radius),outline='#2a353c',width=8 if selected else 4)
    d.ellipse((x-radius+1,y-radius+1,x+radius-1,y+radius-1),outline=tint,width=5 if selected else 2)
    for sign in (-1,1):
        d.line((x+sign*(radius+15),y,x+sign*(radius-8),y),fill=tint,width=3)
    d.text((x+radius+6,y+6),str(number),font=font(41 if selected else 24,'consolab'),
           fill=tint,stroke_width=3 if selected else 2,stroke_fill='#273033')
d.line((48,468,202,468),fill='#1c2226',width=13)
d.line((48,468,202,468),fill='white',width=6)
d.text((48,421),'200 m',font=font(34),fill='white',stroke_width=2,stroke_fill='#222829')
for y,word,size,tint in [
        (113,'TARGET  19',49,'#f1d094'),(181,'EAST  /  m',29,'#abc1cb'),
        (207,'+ 386',67,white),(292,'NORTH  /  m',29,'#abc1cb'),
        (317,'+ 408',67,white),(420,'GRID  04    LOCAL',28,'#adb7ba'),
        (459,'1.30 m / sample',28,'#adb7ba')]:
    d.text((681,y),word,fill=tint,font=font(size,'consolab'))
d.line((676,405,976,405),fill='#626e71',width=3)
displays['lcd12']=p

p,d=workstation('Surface distribution   120 V DC','EPS    SWBD-4      Distribution monitor',
                ['Feeders','Balance','Batteries','Protection','Trend','Log'])
for row,(bus,volts,amps) in enumerate([('FIELD W1',122.3,168),('FIELD W2',121.8,204),('FIELD N',121.7,146),('STORAGE',120.9,58)]):
    y=140+row*96
    d.rectangle((25,y,219,y+68),outline='#75959a',width=2)
    d.text((38,y+9),bus,fill='#e2e7e1',font=font(20))
    d.text((39,y+36),f'{volts:.1f} V {amps:3d} A',fill='#b2d6bf',font=font(19,'consola'))
    d.line((221,y+34,373,y+34),fill='#92c4b0',width=3)
    d.ellipse((282,y+26,298,y+42),outline='#bcdbc5',width=3)
d.line((373,121,373,491),fill='#abd6b7',width=9)
for row,(name,status,val) in enumerate([('M03','ON',.69),('H21','ON',.43),('H22','ON',.55),
                                        ('H23','ON',.73),('N07','ON',.64),('CR1','HOLD',0),
                                        ('OXYGEN','ON',.92),('P02','ON',.33)]):
    y=138+row*47
    color='#8fbdac' if val else '#bd9d65'
    d.line((382,y,442,y,476,y if val else y-18),fill=color,width=3)
    d.line((476,y,552,y),fill=color,width=3)
    for x in [440,477]:
        d.ellipse((x-4,y-4,x+4,y+4),fill=color)
    d.text((576,y),name+'   '+status,anchor='lm',font=font(21,'consola'),fill='#d0d9d4')
    d.rectangle((788,y-8,982,y+7),fill='#303539')
    d.rectangle((788,y-8,788+int(193*val),y+7),fill=color)
displays['lcd13']=p

p,d=workstation('North receiving apron','SFC   /   LOGISTICS   2',
                ['Stands','Vehicle','Clearance','Weigh','Manifest','Transfer'])
for i,status in enumerate(['RECEIVED','OFFLOAD','HOLD']):
    x=185+i*319
    d.ellipse((x-121,134,x+121,376),outline='#48535a',width=2)
    d.ellipse((x-98,157,x+98,353),outline='#99adb1',width=3)
    d.line((x-9,364,x-9,416),fill='#c1c5c1',width=2)
    d.line((x+9,364,x+9,416),fill='#c1c5c1',width=2)
    d.text((x,238),f'P0{i+1}',font=font(34,'consolab'),fill='#dde4e1',anchor='mm')
    d.text((x,276),status,font=font(22,'consolab'),fill='#d6b874' if i!=0 else '#9ec2a2',anchor='mm')
    if i==1:
        d.line((x-124,185,x+124,185),fill='#dcad6b',width=5)
        d.rectangle((x-18,173,x+18,199),fill='#91492f',outline='#eaba8c',width=2)
d.text((34,454),'HOIST B   LOAD  0.00 kN     LOCK   SET     TRACK   7.42 m',fill='#dfdede',font=font(23,'consola'))
d.text((34,485),'CARGO  08/12    RECEIVER   M03     NEXT   RACK  2A-04',fill='#b4c1c6',font=font(21,'consola'))
displays['lcd14']=p
p,d=workstation('Analytical run   04-216 B','M03   XRF     Head 3',
                ['Acquire','Peak ID','Reference','Integrate','Subtract','Store'])
for y in range(155,481,65):
    d.line((77,y,959,y),fill='#343e3f')
for x in range(77,960,88):
    d.line((x,120,x,480),fill='#2a3437')
    d.text((x,501),str((x-77)//88),fill='#d9d9d7',font=font(15,'consola'),anchor='mm')
d.text((969,500),'keV',fill='#c0cbce',font=font(15,'consola'))
spectra=[('Mg',1.25,88),('Al',1.49,124),('Si',1.74,284),('K',3.31,47),
         ('Ca',3.69,126),('Ti',4.51,63),('Fe',6.40,245),('',7.06,51)]
for j in range(880):
    energy=j/88
    strength=6+17*exp(-energy/4)+rng.random()*5
    for label,pos,value in spectra:
        strength+=value*exp(-.5*((energy-pos)/.045)**2)
    height=round(strength*(.927+.143*rng.random()))
    d.line((77+j,480,77+j,480-height),fill='#8abeb6' if j%3 else '#6a8f8c')
for label,pos,value in spectra:
    d.text((77+round(pos*88),428-value),label,fill='#ded4a5',font=font(17),anchor='mm')
d.text((948,131),'185 s    3.8 kcps',anchor='rm',font=font(19,'consola'),fill='#eef0ea')
displays['lcd15']=p

p,d=workstation('S-band   /   Earth track','COMM     Relay 02    Tracking  /  local',
                ['Antenna','Pass','Pointing','IF','Receiver','Archive'])
for r in [160,106,53]:
    d.ellipse((229-r,311-r,229+r,311+r),outline='#66818a',width=3)
for j in range(12):
    a=j*3.14159265/6
    d.line((229,311,229+160*cos(a),311+160*sin(a)),fill='#395961',width=2)
    d.line((229+152*cos(a),311+152*sin(a),229+163*cos(a),311+163*sin(a)),fill='#bfcbce',width=4)
for label,x,y in [('N',229,122),('E',411,309),('W',49,309),('S',229,496)]:
    d.text((x,y),label,font=font(30),fill='#d7e0de',anchor='mm')
d.line((229,311,249,170),fill='#efd497',width=6)
d.ellipse((230,151,268,189),outline='#ebd484',width=5)
d.ellipse((244,165,254,175),fill='#ffedbc')
for j,(title,v) in enumerate([('AZ','008.04°'),('EL','009.97°')]):
    d.text((479,166+j*94),title,fill='#adc4ca',font=font(45,'consolab'),anchor='lm')
    d.text((968,166+j*94),v,anchor='rm',fill=white,font=font(80,'consolab'))
d.line((478,322,970,322),fill='#5a6a72',width=3)
d.text((481,370),'LOCK',font=font(47,'consolab'),fill='#93d4ab',anchor='lm')
d.text((967,370),'-93.4 dBm',font=font(49,'consolab'),fill='#d2dcdf',anchor='rm')
d.rectangle((477,427,973,491),fill='#1c2730')
for x in range(501,965,77):
    d.line((x,427,x,491),fill='#41505a')
d.line([(480+j,460+5*sin(j*.032)+9*cos(j*.013)+rng.uniform(-4.3,3.9)) for j in range(490)],fill='#94c5ae',width=3)
displays['lcd16']=p

p,d=workstation('Curation   sample return','L02   /   Inventory  38    Terminal 01',
                ['Receive','Allocate','Transfer','Seal','Scan','Log'])
d.rectangle((19,122,972,156),fill='#263038')
for x,word in [(35,'CAN'),(215,'LOCAL ID'),(505,'MASS'),(672,'STATE'),(827,'RACK')]:
    d.text((x,129),word,font=font(20,'consolab'),fill='#9aafb7')
for k,weight in enumerate([114.58,167.25,181.3,55.88,21.73,30.44,10.11,18.91,76.33]):
    y=163+k*38
    if k==3:
        d.rectangle((20,y-2,972,y+34),fill='#374e56')
    state='SEALED' if k<6 else 'HOLD'
    for x,word in [(35,f'L2-{29+k:03d}'),(215,f'04-{213+k}   '+('A' if k%2==0 else 'B')),
                   (505,f'{weight:6.2f} g'),(672,state),(827,f'E-{(k//4)+1}-{k%4+1:02d}')]:
        d.text((x,y+3),word,font=font(21,'consola'),fill='#cfb474' if word=='HOLD' else '#d4dad5')
displays['lcd17']=p
p,d=workstation('Primary mirror   pad survey','N07    Integration high bay     Probe 2B',
                ['Home','Offsets','Fit','Re-zero','Serials','Report'])
index=0
for j in range(-2,3):
    for k in range(-2,3):
        if max(abs(j),abs(k),abs(j+k))>2 or j==k==0:
            continue
        index+=1
        x=265+(j+k*.5)*84
        y=313-k*.8660254*84
        points=[(x+46*cos((h+.5)*1.04719755),y+46*sin((h+.5)*1.04719755)) for h in range(6)]
        d.polygon(points,fill='#395465' if (j,k)!=(2,-2) else '#927536',outline='#d3deda',width=2)
        d.text((x,y),f'{index:02d}',font=font(19,'consolab'),fill=white,anchor='mm')
for row,word in enumerate(['M1     SEG 16', 'RADIAL  1 696 mm','', 'CELL     IN JIG', 'SURVEY   PARTIAL',
                           'CONTACT  OPEN','', 'PAD   DELTA Z   um',' A      +  1.7', ' B      -  2.1', ' C      +  0.3']):
    d.text((572,122+row*33),word,font=font(23,'consola'),fill='#daba7e' if row in (0,5) else '#c6cfcd')
displays['lcd18']=p

p,d=workstation('Alignment   detector A','N07    Optical metrology    Test beam off',
                ['Exposure','Centroid','Section','Focus','Subtract','Archive'])
d.rectangle((69,112,447,489),outline='#677679',width=1)
for i in range(11):
    d.line((68,112+i*37.7,86,112+i*37.7),fill='#91a09a')
    d.line((69+i*37.8,477,69+i*37.8,490),fill='#91a09a')
for x in range(174,384):
    for y in range(185,392):
        radius=((x-268)**2+(y-282)**2)**.5
        v=exp(-radius*.047)*.89+exp(-((radius-46)/5.4)**2)*.17
        strength=round(min(1,v*rng.uniform(.86,1.14))*225)
        d.point((x,y),fill=(18+strength,25+strength,29+round(strength*.853)))
d.line((69,298,448,298),fill='#76a491')
d.line((257,112,257,486),fill='#76a491')
d.text((518,111),'STORED FRAME  001384',font=font(20,'consola'),fill='#e2b97b')
d.text((518,152),'Horizontal profile',font=font(21),fill=white)
for i in range(6):
    d.line((518,210+41*i,969,210+41*i),fill='#384851',width=2)
d.line([(518+j,411-159*exp(-abs(j-235)*.035)-22*exp(-((abs(j-235)-83)/12)**2)+rng.uniform(-3,3)) for j in range(452)],fill='#aecdbf',width=2)
d.text((517,456),'Integration 24 ms   /   3.5 um',font=font(22,'consola'),fill='#c5cbcd')
displays['lcd19']=p

atlas('telemetry.png', displays)
rng.setstate(rng_state)
(root/'uv.json').write_text(json.dumps(coords, indent=1))

# Floor transfer: dust clings to the stairs and fades after crossing the service threshold.
# Use the same sole and 39 mm spacing as the outdoor tracks, on a metre-addressed map.
from PIL import ImageFilter
noise_rng = np.random.default_rng(28)
W,H = 512,8192
u_axis=np.linspace(-.96,.96,W)[None,:]
v_axis=np.linspace(42,0,H)[:,None]
field=np.zeros((H,W),np.float32)
for size,amp in ((7,.46),(34,.26),(95,.21),(279,.13),(509,.16)):
    data=noise_rng.integers(0,255,(size*16,size),dtype=np.uint8)
    noise=np.asarray(Image.fromarray(data).resize((W,H),Image.Resampling.BICUBIC))
    field+=amp*(noise.astype(np.float32)/255-.5)

ink = np.zeros((H,W),np.float32)
for reverse, step, count, seed in ((False,.582,17,.262),(True,.673,9,.285)):
    for i in range(count):
        side=(-1)**i
        y=seed+i*step+rng.uniform(-.112,.112)
        t = rng.uniform(-.14,.184)+side*.071
        if reverse:
            y=42-y
            t+=3.14159
        x = side*.138+rng.uniform(-.046,.049)+.123*sin(i*.669)
        rows=abs(v_axis[:,0]-y)<.27
        u,v=(u_axis-x)*cos(t)-(v_axis[rows]-y)*sin(t), (u_axis-x)*sin(t)+(v_axis[rows]-y)*cos(t)
        width=.091+.008*np.tanh(v*19)-.009*np.exp(-((v+.047)/.039)**2)
        edge=np.hypot(np.maximum(abs(u)-width+.048,0),np.maximum(abs(v)-.132,0))-.048
        sole=np.clip((.008-edge)/.015,0,1)
        tread=np.clip((.014-abs((v+.02+u*.025*side)%.039-.0195))/.007,0,1)
        residual=1 if i<8 else max(.09,1-(i-8)*.115)
        grain=np.clip((.77+field[rows]*2.22),0,1.2)
        ink[rows]+=residual*sole*(.31+.56*tread)*grain

outside=np.minimum(v_axis,42-v_axis)
dirt=np.clip(.67-outside*.079,.037,.47)*np.clip(.77-abs(u_axis)*.91+field*1.27,0,.82)
field=np.maximum(ink,dirt)+np.maximum(field+.15,0)*.139
image=Image.fromarray(np.uint8(np.clip(field,0,1)*255)).filter(ImageFilter.GaussianBlur(.48))
d=ImageDraw.Draw(image)
for i in range(420):
    x=rng.randint(24,W-24)
    y=rng.randrange(H)
    d.line((x,y,x+rng.uniform(-6,8),y+rng.uniform(-42,55)),fill=rng.randint(2,68),width=1)
image.save(root/'sole_transfer.png',optimize=True)

