"""Continuous camera path. Positions are in metres; tracks use true elapsed seconds."""
import numpy as np

def monotone(t, positions, query):
    """Shape-preserving cubic Hermite interpolation with weighted harmonic derivatives."""
    t = np.asarray(t, dtype=float)
    points = np.asarray(positions, dtype=float)
    spans = np.diff(t)
    slope = np.diff(points, axis=0) / spans[:, None]
    deriv = np.zeros_like(points)
    a, b = slope[:-1], slope[1:]
    w1 = (2*spans[1:] + spans[:-1])[:, None]
    w2 = (2*spans[:-1] + spans[1:])[:, None]
    np.divide((w1+w2)*a*b, w1*b+w2*a, out=deriv[1:-1], where=a*b>0)
    deriv[0] = slope[0]
    deriv[-1] = slope[-1]
    i = np.clip(np.searchsorted(t, query)-1, 0, len(spans)-1)
    u = ((query-t[i]) / spans[i])[:, None]
    return (points[i] + u*u*(3-2*u)*(points[i+1]-points[i])
            + (u*(1-u)**2*deriv[i] - (1-u)*u*u*deriv[i+1])*spans[i,None])

# Each leg meets the next at one shared point, with no rescaling of the buildings.
dive = [
    (-161,-1014,120),(-129,-993,98),(-98,-961,68),(-49,-924,51),
    (20,-887,45),(80,-850,35),(118,-805,22),(139,-765,8.6),
    (145,-736,5.85),(146,-720,5.7),(144,-696,9.0),(133,-656,19),
    (107,-591,27),(91,-530,23),(80,-486,14),(74,-458,9),
    (70,-441,7.5),(67.68,-429,8),(63,-410,9),(54,-382,10),(42,-345,13),(22,-267,14)]
apron = [
    dive[-1],(-12,-218,12),(-20,-196,9),(-15,-163,5.6),(-13,-133,4.2),
    (-16,-107,8.6),(-16,-87,9.75),(-13,-66,8.5),(-9,-47,4.6),
    (-6.5,-26,.87),(-4.65,-19.7,1.21),(-2.87,-15.1,1.58),(-2.3,-11,.91),
    (-1.61,-7.08,1.26),(-.38,-4.43,2.31),(-.054,-2.7,2.66),(0,1.135,2.647)]
inside = [
    apron[-1],(0,2.48,2.63),(-.128,3.96,2.515),(-.585,6.51,2.29),(-.658,8.65,2.34),
    (-.734,11.53,2.435),(-.771,13.2,2.439),(-.719,15.84,2.454),(-.692,17.68,2.636),
    (-.351,19.22,3.072),(.136,20.68,3.97),(.754,22.26,4.979),(1.94,23.47,6.013),
    (3.75,24.13,6.893),(5.86,24.37,7.32),(7.83,24.4,7.55),(9.3,24.4,7.56),(11.56,24.4,7.56)]
east = [
    inside[-1],(15.46,24.4,7.56),(20.61,25.17,8.13),(25.64,29.22,8.93),
    (28.51,39.31,8.13),(29.92,52.84,5.16),(34.28,64,3.45),
    (41.92,71.4,3.2),(56.47,77.88,11.84),(75,86.11,26),(96,96,28),
    (126,116,26.55),(164,134,18),(206,141,24),(249,135,32),
    (302,127,36),(344,128,32),(383,123,28),(414,102,25),(435,58,21),(440,-4,17),
    (440,-94,30),(460,-187,32)]
summit = [
    east[-1],(490,-281,46),(512,-375,65),(512,-459,80),(469,-553,82),
    (417,-646,81),(365,-737,74),(309,-813,60),(244,-875,46)]
all_legs = (dive,apron,inside,east,summit)
def rail():
    vertices = np.array([p for leg in all_legs for p in leg[:-1]]+[summit[-1]])
    lengths = np.linalg.norm(np.diff(vertices,axis=0),axis=1)
    knots = np.r_[0,np.cumsum(lengths)]
    sample = np.concatenate([np.linspace(a,b,240,endpoint=False)
                             for a,b in zip(knots,knots[1:])] + [knots[-1:]])
    points = monotone(knots,vertices,sample)
    travel = np.r_[0,np.cumsum(np.linalg.norm(np.diff(points,axis=0),axis=1))]
    # Ease bends in physical distance before remeasuring the rail. A long
    # open turn spans dozens of metres, hatch alignment uses a short fillet.
    # The positive weights stay inside each local convex hull.
    d0,d1,d2,d3,d4=travel[240*np.cumsum([len(leg)-1 for leg in all_legs])]
    sigma=np.interp(travel,[0,150,339,395,448,489,543,d0-249.6695,d0-159.6695,
                           d0-108.6695,d0+1.3305,d0+66,d1-119,d1-51,d1-25,d1-7,
                           d1,d1+2,d2-3,d2,d2+16,d2+35,d2+68,d2+145,d2+290,d2+505,d3,d4],
                          [10,19,23,21,21,21,19,18,11,12,24,15,9,5,2.34,.64,.04,.19,.34,.04,4.2,6.34,10.37,
                           14.93,21,26,28,18])
    sigma=np.minimum(sigma,np.minimum(travel,travel[-1]-travel)*.32)
    band=np.linspace(-3.3,3.3,79)
    kernel=np.exp(-.5*band**2)
    at=travel[:,None]+sigma[:,None]*band
    points=np.stack([np.interp(at,travel,col)@(kernel/kernel.sum()) for col in points.T],axis=1)
    travel=np.r_[0,np.cumsum(np.linalg.norm(np.diff(points,axis=0),axis=1))]
    stations = travel[::240]
    ends = np.cumsum([len(leg)-1 for leg in all_legs])
    return travel, points, stations, np.diff(np.r_[0,stations[ends]])
travel, points, stations, lengths = rail()

# A velocity schedule with continuous acceleration. Solve one cruise speed per
# leg so that the inner vestibule and the east sill are reached at 19 and 34 s.
rates = [
    [(0,89.5),(.49,89.5),(1.67,None),(2.87,None),(4.16,73),(4.59,73),
     (5.88,111.6),(6.876,87.614423257),(8.91,87.614423257),(9.79,62.7),(10,60.03)],
    [(10,60.03),(10.53,None),(15.37,None),(16.67,6.3),(18.17,2.462),(19,2.4)],
    [(19,2.4),(19.47,None),(20.42,None),(21.12,1.54),(22.24,1.54),(23.03,2.147),(24.54,2.147),(25.03,2.163),(25.81,2.163),(26.46,None),(33.61,None),(34,2.38)],
    [(34,2.38),(35.78,32.7),(36.46,40.42),(38.33,None),(48,68.4)],
    [(48,68.4),(50.07,90.6),(51.51,116.37),(52.17,124.9),(53.17,124.9),(56.46,None),(58.92,8.6),(60,0)]]
schedule = []
for span, leg in zip(lengths,rates):
    knots, speeds = np.array(leg,dtype=float).T
    weights = (np.diff(knots,prepend=knots[0]) + np.diff(knots,append=knots[-1])) * .5
    cruise = np.isnan(speeds)
    speeds[cruise] = (span-weights[~cruise]@speeds[~cruise])/weights[cruise].sum()
    schedule.extend(zip(knots[:-1],speeds[:-1]))
schedule.append((60,0))
times,speeds = np.array(schedule).T

def distance(sec):
    span = np.diff(times)
    i = np.clip(np.searchsorted(times,sec)-1,0,len(span)-1)
    u = (sec-times[i])/span[i]
    starts = np.r_[0,np.cumsum((speeds[:-1]+speeds[1:])*.5*span)]
    return starts[i] + span[i]*(speeds[i]*u + (speeds[i+1]-speeds[i])*u**3*(1-.5*u))

def position(sec):
    d = distance(sec)
    return np.stack([np.interp(d,travel,col) for col in points.T],axis=-1)

# Heading clockwise from north, elevation, bank. No secondary shake on any axis.
# In the workshop the eye follows three adjacent stations on one side.
look = np.array([
    (0,19,-11.8,-4),(.81,29,-10.85,4),(1.64,37,-6.53,8),(2.56,39,-1.49,3.8),
    (3.12,32.6,4.91,-1.64),(3.66,26.45,14.42,-5.47),(3.926,24.7,15.37,-7.9),(4.31,29.1,9.6,-10.2),
    (4.57,33.8,4.3,-9.65),(5.07,17.8,-.64,-5.5),(5.94,-10.6,-6.8,-5.2),
    (6.64,-3,-10,-2.1),(7.07,4,-9.1,5.3),(7.69,25.4,-2.4,8.9),
    (8.67,-17.4,1.2,-8.7),(9.36,-16,-4.9,-4.8),(10.24,-31,-9.1,1.3),
    (11.22,-23,-5.1,11),(12.47,11,-4,5.9),(13.4,1,2.4,-3.5),
    (14.21,4,-5.2,1.1),(14.99,13,-11.2,4.1),(15.45,8,-8.1,2.7),
    (15.99,-15,-2.7,-3.9),(16.58,4.8,-16.8,2.9),(17.5,9.1,3.3,1.5),
    (18.48,4.5,.5,.3),(19,7.9,-.5,.16),(20.25,24.7,-4.16,-.41),
    (21.12,37.4,-5.56,-.681),(22.11,43.2,-5.38,-.492),(22.65,42.6,-3.118,-.21),
    (23.53,42.1,-1.23,-.07),(24.23,41.9,.08,.173),(25.61,44.1,-.64,.309),
    (26.33,44.3,-1.48,.318),(27.52,35.5,4.18,.21),(28.88,32.4,10.88,-.47),
    (29.89,38.1,5.71,-.89),(30.95,53.9,.27,-.98),(32.65,82.1,-.65,-.22),
    (34,89,-.79,.41),(34.24,83.8,-.92,-2.5),(35.62,14.8,-6.5,-9.6),
    (35.96,10.33,-3.61,-2.36),(36.44,26.7,2.8,6.7),(37.21,63.9,2.1,4.2),
    (37.78,56,-11,-5.6),(38.54,67,-5.32,2.3),(39.41,85,-3.5,6.3),
    (40.37,92.5,-12.6,-3.4),(41.76,75,-6.9,-4.8),(42.75,113,1.8,13.7),
    (43.93,169.3,-3.6,9.1),(44.91,181,3.4,1.5),(46.17,171,1.7,-6.6),
    (47.65,163,-3.6,-4.3),(49.35,168,-1.7,7.5),(50.78,218,-10.55,15.2),
    (52.28,281.5,-13.71,11.1),(53.27,308.43,-9.6,5.61),
    (53.98,322.31,-6.4,2.31),(55.99,337.5,-3.04,.93),
    (58.97,344.48,-1.29,.08),(60,344.48,-1.29,.08)
])
def exposure(t):
    gain = np.full_like(t,-6.62,dtype=float)
    # Meter the working area on entry. During the ridge turn the sensor
    # follows the dark slopes until the near-solar views leave the frame.
    for a,b,delta in [(15.69,16.55,.22),(16.64,17.86,-.12),(18.02,20.04,4.93),
                      (20.16,21.54,.34),(27.53,29.67,-.29),
                      (30.11,32.39,-1.93),(31.48,34.49,-3.20),
                      (42.25,44.19,1.49),(47.59,50.06,.58),
                      (50.81,52.53,-1.37),(52.39,54.79,-.60),(54.84,58.25,-.10)]:
        u = np.clip((t-a)/(b-a),0,1)
        gain += delta*u*u*(3-2*u)
    return gain

import bpy
from math import radians, pi
from mathutils import Quaternion
scene = bpy.context.scene
cam = scene.camera
cam.animation_data_clear()
cam.data.animation_data_clear()
scene.animation_data_clear()
cam.rotation_mode = "QUATERNION"
frames = np.arange(0,3602)
seconds = (frames-1)/60
xyz = position(seconds)
xyz[0] = 2*xyz[1]-xyz[2]
aim = monotone(look[:,0],look[:,1:],seconds)
ev = exposure(seconds)
rotations = []
for yaw,pitch,roll in aim:
    q = (Quaternion((0,0,1),-radians(yaw)) @ Quaternion((1,0,0),pi/2+radians(pitch))
         @ Quaternion((0,0,1),radians(roll)))
    rotations.append(tuple(q))

# Linear channel interpolation between exact 60 Hz samples keeps translation
# inside each tested chord. No key simplification or Bezier handle overshoot.
def bake(obj, prop, values):
    obj.keyframe_insert(data_path=prop,frame=0)
    anim = obj.animation_data
    bag = anim.action.layers[0].strips[0].channelbag(anim.action_slot)
    for curve in bag.fcurves:
        if curve.data_path != prop:
            continue
        keys = curve.keyframe_points
        keys.add(len(frames)-1)
        keys.foreach_set('co',np.column_stack((frames,values[:,curve.array_index])).astype('f').ravel())
        for key in keys:
            key.interpolation = 'LINEAR'
        curve.update()

bake(cam,'location',xyz)
bake(cam,'rotation_quaternion',np.asarray(rotations))
bake(scene,'view_settings.exposure',ev[:,None])
scene.timeline_markers.clear()
for sec,name in [(0,'I   /   SOUTH RIDGE'),(.71,'ARRAY 01'),(3.79,'SOUTH PORT'),(4.52,'S1   /   M50-L'),(7.76,'HEAVY LIFT'),
                 (10,'II   /   ORE TRANSFER'),(15.79,'ROVER'),(16.67,'BOOTPRINTS'),
                 (19,'III   /   SOUTH LOCK'),(21,'EVA BENCH'),(23,'SAMPLES'),(25,'OPS'),
                 (27.6,'M03 ATRIUM'),(29.55,'LAMINATED PORTS'),(32.67,'UPPER LOCK'),
                 (34,'IV   /   EAST LIFT'),(36.25,'D2'),(37.4,'LOX'),(40.86,'MILL'),
                 (43.5,'SOLAR WING'),(48,'V   /   RELAY'),(53.64,'MERIDIAN')]:
    scene.timeline_markers.new(name,frame=1+round(sec*60))
lens_keys = [(0,17.8),(2.55,19.26),(3.61,15.55),(4.5,15.1),(5.82,18.47),(7.7,17.3),(11.3,18.9),
                 (15.64,18.1),(18.52,16.93),(20.44,27.4),(21.32,24.162),
                 (22.47,20.93),(23.02,20.796),(24.11,22.66),(25.12,22.2),(26.68,19.31),
                 (29.65,15.93),(33.97,17.35),(36.7,17.5),(39.4,18.64),
                 (43.2,17.17),(49.3,18.72),(53.81,14.09),(56.31,20.21),(59.05,25.45),(60,25.45)]
focal_times,focal_lengths=np.asarray(lens_keys).T
bake(cam.data,'lens',monotone(focal_times,focal_lengths[:,None],seconds))
scene.cycles.rolling_shutter_type = 'TOP'
scene.cycles.rolling_shutter_duration = .854
for sec,shutter in [(0,.363),(2.6,.247),(3.97,.157),(4.44,.088),(4.75,.117),(5.88,.235),(6.85,.246),(7.46,.092),(7.68,.077),(7.88,.106),(8.51,.209),(9.6,.264),
                    (13.57,.318),(14.61,.287),(15.77,.078),(16.17,.103),(16.64,.149),(18.6,.323),(21.2,.202),(26.87,.202),
                    (29.82,.36),(34,.314),(36.33,.172),(38.47,.284),(43.99,.221),
                    (47.23,.294),(51.68,.233),(55.74,.415),(60,.469)]:
    scene.render.motion_blur_shutter = shutter/scene.cycles.rolling_shutter_duration
    scene.keyframe_insert('render.motion_blur_shutter',frame=1+round(sec*60))
scene.frame_set(1)
print("Leg lengths (m)",lengths.round(2),"Cruise (m/s)",speeds.round(3))
