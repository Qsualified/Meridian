"""Meridian / Field. A body-mounted pickup plus the lab's near-equipment feeds.
Input is the original render's 60 Hz path and a set of CC0 recordings.
All times are seconds. Levels are dBFS before the final matched gain.
"""
from pathlib import Path
from functools import lru_cache
import re
import subprocess
import numpy as np
from scipy import signal, ndimage
import imageio_ffmpeg

HERE = Path(__file__).resolve().parent
FF = imageio_ffmpeg.get_ffmpeg_exe()
RATE = 48000
FPS = 60
path = np.loadtxt(HERE.parent/"flight.csv", delimiter=",", skiprows=1)
t = path[:,0]
pos = path[:,1:4]
yaw, pitch, bank, speed = path[:,4:].T
frames = int(t[-1]*RATE)
mix = np.zeros((frames,2), dtype=np.float64)
used = set()
# Freesound IDs, recorded sources. See the adjoining source list.
CONTACT = 188377
FLEX = 718386
MOTOR = 846904
ZOOM = 118210
COMPRESSOR = 448624
COMPUTERS = 841383
UTILITY = 212781
SOLENOID = 384698
RELAY = 479418
RAM = 623275
PUFF = 825617
GAS = 753127
HEAD = 843757
RADIO = 679385
LOGIC = 833624


def amp(db):
    return np.power(10., np.asarray(db) / 20)


def smooth(x, seconds):
    return ndimage.gaussian_filter1d(x, seconds*FPS, axis=0, mode="nearest")


def line(points):
    time, value = np.asarray(points).T
    return np.interp(t, time, value)


def ramp(x, a, b):
    y = np.clip((x-a)/(b-a),0,1)
    return y*y*(3-2*y)


def filter_audio(x, lo, hi, order=2):
    if lo and hi:
        filt = signal.butter(order,[lo, hi],btype="bandpass",fs=RATE,output='sos')
    else:
        filt = signal.butter(order,lo or hi,btype="highpass" if lo else "lowpass",
                             fs=RATE,output='sos')
    return signal.sosfilt(filt,x,axis=0)


@lru_cache(maxsize=4)
def recording(sound, channels):
    f = HERE / f"{sound}.mp3"
    samples = subprocess.check_output([FF,"-v","error","-nostdin","-i",str(f),
                                      "-f","f32le","-ac",str(channels),"-ar",str(RATE),"pipe:1"])
    used.add(sound)
    return np.frombuffer(samples,dtype="<f4").reshape(-1,channels)


def send(sound, start, length, offset, level, speed=1., pan=0., band=(42,8500),
         fade=(.012,.08), width=0., peak=False):
    """Read a tape region at a continuous, camera-controlled rate. No repeated loops."""
    start_frame = round(start*RATE)
    n = min(round(length*RATE), frames-start_frame)
    time = np.arange(n)/RATE
    def follow(a):
        return a if np.ndim(a) == 0 else np.interp(time+start,t,a)
    data = recording(sound, 2 if width else 1)
    v = follow(speed)
    if np.ndim(v)==0:
        read = time*RATE*v
    else:
        read = np.cumsum(v)-v[0]
    source = round(offset*RATE)
    take = data[source : source+int(read[-1])+2]
    if read[-1] > len(take)+.001*RATE:
        raise ValueError((sound,offset,read[-1]/RATE,len(take)/RATE))
    positions = np.arange(len(take))
    mid = np.interp(read,positions,take.mean(axis=1))
    lo, hi = band
    mid = filter_audio(mid, lo, hi)
    if width:
        diff = np.interp(read,positions,(take[:,0]-take[:,1])*.5)
        side = filter_audio(diff,max(lo,105),hi)*width
    else:
        side = 0
    norm = np.max(np.abs(mid)) if peak else np.sqrt(np.mean(mid*mid))
    if norm < 1.e-9:
        raise ValueError((sound,offset,"silent region"))
    gain = amp(follow(level))/norm
    gain = gain*ramp(time,0,fade[0]) * (1-ramp(time,time[-1]-fade[1],time[-1]))
    # Very short interaural delay for nearby equipment. No long reverb in a vacuum.
    p = np.clip(follow(pan),-.85,.85)
    direction = (p+1)*np.pi*.25
    for channel, sign in enumerate([1,-1]):
        a = mid + sign*side
        delay = np.maximum(0,sign*p)*.00038
        if np.max(delay) > 0:
            a = np.interp(time-delay,time,a)
        balance = np.cos(direction) if channel==0 else np.sin(direction)
        mix[start_frame:start_frame+n,channel] += a * gain * (np.sqrt(2)*balance)


def fixed(origin, reach):
    """Direction and attenuated pickup of one lab transducer in camera coordinates."""
    dx,dy,dz = (np.array(origin)-pos).T
    horizontal = dx*np.cos(yaw)-dy*np.sin(yaw)
    forward = dx*np.sin(yaw)+dy*np.cos(yaw)
    vertical = dz*np.cos(pitch)-forward*np.sin(pitch)
    side = horizontal*np.cos(bank)+vertical*np.sin(bank)
    distance = np.sqrt(dx*dx+dy*dy+dz*dz)
    pan = .79*side/np.hypot(distance,.25*reach)
    attention = -10*np.log10(1+(distance/reach)**2)
    return pan, attention


def pickup(sound, start, end, offset, xyz, reach, db, speed, band, width=0):
    pan, focus = fixed(xyz,reach)
    fade = min(.9,.185*(end-start))
    send(sound, start, end-start, offset, db+1.65*focus, speed, pan, band,
         (fade,fade),width)


def latch(at, db, side, rate, part=0):
    # Solenoid close, then a lighter rebound in the same mount.
    send(SOLENOID,at-.071/rate,.187/rate,0,db,rate,side,(155,6300),(.002,.028),peak=True)
    if part:
        send(RELAY,at+.017,.079/part,6.464,db-7,part,side,(460,7400),(.003,.014),peak=True)


def flex(at, offset, level, rate, side, length=1.3):
    send(FLEX,at-.13,length,offset,level,rate,side,(55,890),(.13,.42),peak=True)


# A gimbal responds to angular movement. Thruster and chassis load follow changes
# in the flight vector. A close view of a stationary object creates no sound by itself.
velocity = np.gradient(pos,axis=0)*FPS
accel = smooth(np.linalg.norm(np.gradient(velocity,axis=0)*FPS,axis=1),.19)
spin = smooth(np.gradient(path[:,4:7],axis=0)*FPS*180/np.pi,.115)
omega = np.linalg.norm(spin,axis=1)
steering = smooth(np.clip(omega/52,0,1),.115)
force = smooth(np.clip(accel/62,0,1.2),.15)
throttle = smooth(speed/125,.32)
lean = np.clip(spin[:,0]/90+bank*.5,-.6,.6)
in_lab = ramp(t,17.67,19.56)*(1-ramp(t,32.47,34.02))


def camera():
    # Low continuous electronics inside the recorder, with a little stereo leakage.
    quiet = smooth(line([(0,-43),(7,-42.5),(16,-43),(19,-46),(32,-45),
                         (34.2,-46),(37,-43),(50,-42),(55,-43),(59,-49),(60,-52)]),.3)
    send(COMPUTERS,0,60,1.55,quiet,.81,0,(58,2100),(.22,1.6),.71)

    # A contact microphone on a spinning hub is irregular, especially when coasting.
    # Map the two channels of load to different pieces from one continuous recording.
    low = -43.5 + 4*throttle + 7.5*force + 2*steering - 5*in_lab
    low += smooth(line([(0,-1),(16,0),(17.9,-2),(33,-2),(34,-6),(35,1),
                        (45,-1),(51.2,1),(55,0),(58,-4),(60,-10)]),.28)
    send(CONTACT,0,60,24,low,.72+.12*throttle+.088*force,0,(32,218),(.19,1.34))
    send(CONTACT,0,60,101,-49+8*force+5*steering-4*in_lab,.89+.083*force,
         .17*lean,(57,353),(.43,1.72))

    # Transmission from the onboard circulation pump, including the real motor harmonics.
    pump = -46+8.4*force+3*throttle-5*in_lab
    pump += smooth(line([(0,0),(15.9,0),(17.6,-4),(33.8,-5),(35.3,1),
                         (45,0),(51.5,1.6),(54,0),(55.5,-1),(58.4,-8),(60,-14)]),.2)
    send(COMPRESSOR,0,60,3.10,pump,.58+.108*force+.094*throttle,-.08+.14*lean,
         (75,793),(.26,1.65))
    # The actual camera motor is relatively bright. Keep fast moves under a kHz.
    servo = -63 + 25*np.sqrt(steering) + 1.8*force - 3*in_lab
    for start, end, off, bias in [(0.,6.96,.36,.95),(6.34,14.14,8.7,1),
                                 (13.47,19.52,16.49,.88),(19.19,28.67,8.9,.79),
                                 (28.23,36.25,.45,.91),(35.98,41.36,16.60,1.04),
                                 (40.93,48.11,8.75,1),(47.71,55.97,.52,.93),
                                 (55.4,60.,16.81,.81)]:
        v = bias*(.211+.171*steering+.036*force)
        send(ZOOM,start,end-start,off,servo-1.3,v,-.97*lean,(132,1350),(.34,.49))
    # Motor noise in the bracket builds and settles at different rates.
    for a,b,off in [(0,16.96,2.3),(15.44,32.1,9.15),(31.34,45.87,3.21),(44.45,59.87,7.63)]:
        db = -51 + smooth(14.2*steering+4.1*force,.2) - 4*in_lab
        send(MOTOR,a,b-a,off,db,.48+.136*steering+.065*throttle,.73*lean,
             (106,1207),(.55,.85))


def controls():
    # Audible only as transmitted through the mount. Separate valve onsets come from
    # different recorded bursts. No air trails or exterior Doppler passes.
    def correction(at, side, level, offset, span, rate, cutoff):
        send(PUFF,at,span,offset,level-4.3,rate,side,(138,cutoff*.78),(.037,.115),peak=True)
    correction(1.02,.31,-31.7,5.58,.67,.53,1115)
    correction(3.19,-.28,-29,6.52,.67,.47,1440)
    correction(4.167,-.35,-28.8,7.24,.78,.455,1630)
    correction(5.096,.21,-30,9.27,.47,.66,1310)
    correction(8.012,.41,-27.1,6.02,.735,.57,1805)
    correction(11.425,-.26,-32,8.79,.59,.52,1530)
    correction(15.472,.38,-31.2,5.55,.77,.41,1550)
    correction(16.275,-.12,-32.5,10.81,.48,.64,1190)
    correction(34.711,.25,-31.1,9.21,.73,.42,1740)
    correction(36.17,-.4,-27.7,6.45,.84,.43,1720)
    correction(42.194,-.24,-30,6.02,.84,.57,1280)
    correction(43.207,-.31,-31,10.78,.55,.47,1360)
    correction(51.013,-.38,-28.8,7.235,1.07,.39,1588)
    correction(54.407,.16,-27.8,5.52,.83,.415,1250)
    # Different wall / mount stresses. Low enough to hear as a change in texture.
    flex(1.23,5.21,-25.3,.75,.16,1.44)
    flex(4.357,.73,-19.8,.48,-.17,2.26)
    flex(7.737,13.184,-22.8,.66,.28,1.56)
    flex(11.80,19.76,-26.1,.74,-.17,1.45)
    flex(15.724,16.78,-22,.65,.02,1.62)
    flex(35.229,8.80,-24,.72,.24,1.60)
    flex(36.464,5.24,-21,.54,-.22,2.16)
    flex(43.195,16.66,-22.6,.59,.24,1.82)
    flex(51.246,13.15,-19.5,.425,-.08,2.41)
    flex(54.994,19.72,-23.2,.588,-.12,1.84)
    # Close, unpitched latch sounds. No keyboard or footstep foley.
    latch(3.765,-33.4,-.16,.65)
    latch(8.168,-29,.23,.54)
    latch(15.614,-29.9,.25,.66,.59)
    latch(34.766,-30.9,.17,.71)
    latch(51.008,-30.6,-.23,.61)
    latch(56.14,-38.1,-.15,.47)
    # Long changes in thrust. The sound radiates inside the instrument compartment.
    send(RAM,3.53,2.03,.065,-36.2,.748,-.12,(51,909),(.49,.53))
    send(GAS,15.39,1.99,.013,-31.4,.451,.1,(69,512),(.43,.62),peak=True)
    send(RAM,34.33,2.65,.05,-35.6,.6,.12,(68,1422),(.62,.85))
    send(GAS,50.635,2.18,.02,-33.8,.41,.03,(100,637),(.59,.67),peak=True)
    send(RAM,53.91,3.17,.047,-35.3,.491,-.03,(66,770),(.56,1.31))


def inside():
    # Both hatches are open. Fade in local pickups on the equipment at the sill.
    # No pressure dump, door cycle or human activity.
    room = smooth(line([(17.24,-75),(17.8,-51),(18.48,-38),(19.6,-36),
                        (21.8,-36.8),(24,-35.2),(26.5,-37),(27.55,-34.6),
                        (29.96,-34.1),(31.8,-37),(32.94,-34.4),(33.5,-38),
                        (33.84,-48),(34.13,-78)]),.092)
    send(UTILITY,17.25,16.94,7.41,room-1.4,.855,.03,(65,3380),(.19,.24),.94)
    local = smooth(line([(17.73,-71),(18.67,-37.5),(20.42,-32.4),(22.5,-34.9),
                         (24.737,-35),(26.44,-34.2),(27.4,-30.9),(28.9,-30.2),
                         (30,-31.8),(31.4,-34.1),(32.14,-38.2),(33.21,-36.7),
                         (33.648,-41),(34.067,-78)]),.124)
    send(COMPUTERS,17.66,16.51,39.94,local-1.1,.956,.07,(47,5020),(.11,.29),1.26)
    # South collar and illuminated panel at the right of the threshold.
    pickup(MOTOR,16.94,20.67,1.76,(1.1,-.64,2.65),1.35,-31.3,.65,(109,2060))
    pickup(LOGIC,17.823,19.86,24.11,(.977,.144,2.65),.89,-43,.55,(257,3750))
    latch(18.448,-25,.51,.852,.81)
    # Port-side pump assembly. Its transmission crosses the field as the camera yaws.
    pickup(COMPRESSOR,18.72,22.55,18.22,(-1.44,4.77,1.694),1.895,-30.7,.878,(68,1280))
    pickup(UTILITY,19.20,22.91,28.42,(1.41,6.04,2.74),1.83,-33.9,1.01,(215,4860),.28)
    # The EVA helmet on the bench is stationary. The grounded tester has a faint EM trace.
    pickup(LOGIC,20.435,23.51,28.62,(1.297,8.322,2.132),2.005,-39.8,.435,(417,3750))
    # Isolator circulation, and one short metering action from the valve assembly.
    pickup(MOTOR,21.454,25.43,11.65,(1.53,11.443,1.97),2.46,-30.05,.778,(56,2041))
    send(RELAY,22.97,.128,6.432,-24.6,.787,.19,(454,6760),(.008,.023),peak=True)
    send(PUFF,23.008,.58,6.447,-31.5,.726,.244,(500,5088),(.101,.174),peak=True)
    send(RAM,23.085,.979,.02,-37.1,1.145,.302,(120,3220),(.096,.24))
    # Dual displays. Enclosed computer fan and hard-disk head travel from a pickup coil.
    pickup(COMPUTERS,23.56,27.36,17.25,(1.44,14.81,2.561),2.2,-30.2,1.114,(231,5810),.32)
    pickup(HEAD,24.40,26.95,2.05,(1.46,14.96,2.32),2.13,-34.8,.933,(342,4107))
    send(RELAY,25.682,.155,7.175,-26.8,.73,.27,(370,5380),(.016,.036),peak=True)
    # Diverging perspectives in the high bay. No artificial cavern tail.
    pickup(COMPRESSOR,25.29,30.69,35.33,(.41,22.63,1.48),3.91,-30.9,.662,(61,948))
    pickup(UTILITY,26.48,31.14,45.16,(-3.39,24.74,6.53),4.11,-33.6,.699,(137,2990),.8)
    pickup(MOTOR,28.212,32.59,7.26,(5.3,26.44,6.931),2.17,-33.4,.781,(67,1872))
    # A distinct small actuator at the upper rail, then the east conduit.
    send(ZOOM,29.43,.606,4.423,-42,.711,-.52,(491,3650),(.094,.135))
    pickup(COMPRESSOR,30.913,33.95,29.94,(8.912,23.35,7.34),1.26,-32.1,1.01,(124,2198))
    pickup(UTILITY,31.355,34.06,2.27,(10.279,25.537,7.75),1.59,-30.7,1.164,(221,3720),.35)
    pickup(LOGIC,32.624,33.864,55.61,(10.87,24.91,7.31),.817,-44.7,.471,(335,3651))


def receiver():
    # Inductive pickup in the electronics, instead of sounds coming through lunar space.
    # No simulated people or spoken dialogue on the return.
    def carrier(sound, time, dur, region, strength, speed, side, band):
        send(sound,time,dur,region,strength,speed,side,band,
             (min(.35,dur*.31),min(.46,dur*.4)))
    carrier(RADIO,.481,1.42,2.94,-49.1,.675,-.12,(591,3084))
    carrier(LOGIC,3.921,1.253,23.3,-44.4,.457,.14,(241,2790))
    carrier(HEAD,7.34,1.06,2.124,-42.6,.67,.14,(415,3138))
    carrier(LOGIC,10.8,1.72,37.41,-49.2,.501,-.1,(236,2483))
    carrier(LOGIC,38.51,1.01,21.17,-46.8,.381,-.11,(387,2600))
    carrier(RADIO,42.59,.93,6.9,-47.9,.64,.11,(651,3097))
    carrier(LOGIC,44.09,1.891,41.7,-47,.48,.17,(221,2430))
    # Brief nonverbal receiver noise as R17 to R20 move past the instrument.
    carrier(HEAD,47.688,1.412,1.845,-44.3,.912,.135,(393,3678))
    carrier(RADIO,48.083,1.306,3.351,-44,.612,.083,(533,2801))
    carrier(HEAD,49.313,.803,4.781,-44,.73,-.129,(292,2686))
    carrier(LOGIC,49.82,1.587,8.961,-45.6,.598,.151,(519,3549))
    carrier(HEAD,50.565,.713,7.758,-43.1,.811,.19,(540,3340))

def meter(x):
    cmd = [FF,"-v","info","-hide_banner","-nostats","-f","f32le","-ar",str(RATE),
           "-ac","2","-i","pipe:0","-af","ebur128=peak=true:framelog=verbose","-f","null","-"]
    r = subprocess.run(cmd,input=x.astype("<f4").tobytes(),capture_output=True,check=True)
    result = r.stderr.decode(errors="replace").split("Summary:")[-1]
    fields = [float(re.search(name+r":\s+([-.0-9]+)",result)[1]) for name in ("I","LRA","Peak")]
    print("LUFS, LRA and dBTP",fields)
    return fields[0], fields[2]


def master(x):
    # One linked gain. Only very brief transients need any limiting.
    x = filter_audio(x,34,None,order=3)
    mid = x.mean(axis=1)
    side = filter_audio((x[:,0]-x[:,1])*.5,103,None)
    x = np.column_stack((mid+side,mid-side))
    seconds = np.arange(len(x))/RATE
    x *= (ramp(seconds,0,.151)*(1-ramp(seconds,58.78,59.995)))[:,None]
    target = -19.7
    loud, _ = meter(x)
    x *= amp(target-loud)
    hold = ndimage.maximum_filter1d(np.max(abs(x),axis=1),1441,origin=211)
    gain = np.minimum(1,amp(-2.05)/np.maximum(hold,.001))
    window = np.hanning(927)
    gain = signal.oaconvolve(gain-1,window/window.sum(),mode="same")+1
    print("Peak reduction dB, active %",round(-20*np.log10(gain.min()),2),round(100*np.mean(gain<.998),3))
    x *= gain[:,None]
    loud, peak = meter(x)
    x *= amp(min(target-loud,-1.9-peak))
    if not np.isfinite(x).all() or np.max(abs(x)) >= 1:
        raise ValueError("Check mix level")
    return x


def render():
    camera()
    controls()
    # Close two-channel pickup: short structural paths to the left and right mounts.
    # Delays below 8 ms colour transmitted vibrations, without an outdoor echo.
    case = filter_audio(mix.mean(axis=1),136,2260)
    for ch, delay, gain in [(0,.00161,.254),(1,.00238,.239),(0,.00453,-.13),
                             (1,.00378,-.149),(0,.00596,.082),(1,.00766,.077)]:
        samples = round(delay*RATE)
        mix[samples:,ch] += case[:-samples]*gain
    # Let the camera coast between powered changes of direction.
    ease = line([(0,-2.3),(.96,0),(1.62,-.7),(2.24,-3.1),(3.58,.1),
                 (4.53,1.15),(5.4,-.7),(6.51,-2.9),(7.78,.23),(9.31,-1.1),
                 (10.39,-2.4),(11.75,-.1),(13.5,-3.3),(15.37,.13),(16.64,-.89),
                 (17.84,-3.2),(19,-2),(32,-2.5),(33.6,-4.1),(34.18,-8.2),
                 (34.64,-3.3),(35.64,0),(36.65,.15),(38.66,-2.9),
                 (39.86,-1.3),(40.97,-3.1),(42.81,-.34),(44.84,-3.9),
                 (46.24,-2.8),(48.29,-2.3),(50,-1.35),(51.61,-.59),(52.95,-2.9),
                 (54.75,-.7),(56.37,-1.41),(58.48,-3.6),(60,-4.1)])
    mix[:] *= amp(np.interp(np.arange(frames)/RATE,t,smooth(ease,.1)))[:,None]
    inside()
    receiver()
    track = master(mix)
    print("Recording IDs",sorted(used))
    cmd = [FF,"-v","error","-y","-f","f32le","-ac","2","-ar",str(RATE),"-i","pipe:0",
           "-c:a","pcm_s24le",str(HERE/"Meridian_Field.wav")]
    subprocess.run(cmd,input=track.astype("<f4").tobytes(),check=True)


if __name__ == "__main__":
    render()
