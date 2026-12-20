"""Thirty-two seconds across the Forth. Offsets marked train are measured from the locomotive."""
from math import radians
import bpy
from mathutils import Vector

END=768
FIRST=145
STEP=.48
ORIGIN=-109.
SHOTS=[
    (1,56,'01 · Closing the rivet'),(57,144,'02 · Balanced cantilevers'),
    (145,230,'03 · Up train, approaching'),(231,332,'04 · The engine'),
    (333,410,'05 · Two driving axles'),(411,476,'06 · The footplate'),
    (477,572,'07 · Crossing the lattice'),(573,616,'08a · The railway above the tide'),(617,666,'08b · The fixed bearing'),
    (667,768,'09 · The Firth of Forth')]

def x_at(f):
    return ORIGIN+(f-FIRST)*STEP

def retime(scene):
    train=bpy.data.objects['NBR • motion above the Forth']
    scene.frame_end=END
    scene['Train metres per frame']=STEP
    scene['Train first frame']=FIRST
    def curves(o):
        for layer in o.animation_data.action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    yield from bag.fcurves
    for ob in [train]+list(train.children):
        if not ob.animation_data or not ob.animation_data.action:
            continue
        for curve in list(curves(ob)):
            if curve.data_path not in ('rotation_euler','location'):
                continue
            keys=curve.keyframe_points
            if ob==train and curve.data_path=='location':
                for k,f in zip(keys,(1,END+5)):
                    k.co=(f,(x_at(f),-2.1,48.0)[curve.array_index])
                    k.interpolation='LINEAR'
            elif curve.data_path=='rotation_euler' and ' axle ' in ob.name:
                r=ob.location.z
                for k,f in zip(keys,(1,END+5)):
                    k.co=(f,(f-FIRST)*STEP/r)
                    k.interpolation='LINEAR'
            elif curve.data_path=='location' and 'eccentric and coupling rod' in ob.name:
                # Re-time the existing analytic path; its period changes with travel speed.
                from math import sin,cos,pi
                phase=pi/2 if ob.name.endswith('.001') else 0
                keys.clear()
                keys.add(END+6-FIRST)
                for i,k in enumerate(keys):
                    f=FIRST-1+i
                    t=(f-FIRST)*STEP/.965+phase
                    k.co=(f,(.325*sin(t),0,.965+.325*cos(t))[curve.array_index])
                    k.interpolation='LINEAR'
            curve.update()
    return train

def lens(scene,collection,name,poses,train_relative=False):
    data=bpy.data.cameras.new(name)
    cam=bpy.data.objects.new(name,data);collection.objects.link(cam)
    data.sensor_width=36;data.clip_start=.06;data.clip_end=24000
    data.dof.use_dof=True;data.dof.aperture_blades=9
    prev=None
    for f,eye,look,focal,stop in poses:
        p=Vector(eye);at=Vector(look)
        if train_relative:
            origin=Vector((x_at(f),-2.1,48))
            p+=origin;at+=origin
        cam.location=p
        q=(at-p).to_track_quat('-Z','Y')
        rot=q.to_euler('XYZ',prev) if prev is not None else q.to_euler()
        prev=rot.copy()
        cam.rotation_euler=rot
        for path in ('location','rotation_euler'):
            cam.keyframe_insert(data_path=path,frame=f)
        data.lens=focal;data.keyframe_insert(data_path='lens',frame=f)
        data.dof.aperture_fstop=stop;data.dof.keyframe_insert(data_path='aperture_fstop',frame=f)
        data.dof.focus_distance=(at-p).length
        data.dof.keyframe_insert(data_path='focus_distance',frame=f)
    for owner in (cam,data):
        for layer in owner.animation_data.action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for k in fc.keyframe_points:
                            k.interpolation='LINEAR'
    m=scene.timeline_markers.new(name,frame=poses[0][0]);m.camera=cam
    return cam

def photography(scene,change_light=True):
    col=bpy.data.collections.new('Photography · North British express')
    scene.collection.children.link(col)
    for m in list(scene.timeline_markers):
        if m.frame>=145:scene.timeline_markers.remove(m)
    # Camera fixed to the foot of a portal; the train grows naturally in the frame.
    lens(scene,col,SHOTS[2][2],[(145,(-52.0,1.40,50.06),(-107.0,-2.1,50.38),42,8.0),
         (230,(-51.5,1.64,50.30),(x_at(230)+.7,-2.1,50.40),39,7.1)])
    lens(scene,col,SHOTS[3][2],[(231,(8.55,-5.40,2.31),(.16,-.08,1.98),30,5.6),
         (332,(8.28,-5.20,2.38),(.03,-.16,1.99),30,5.6)],True)
    lens(scene,col,SHOTS[4][2],[(333,(1.80,-1.89,1.30),(-.84,-.85,1.10),27,6.3),
         (410,(1.30,-1.935,1.29),(-.82,-.85,1.10),27,6.3)],True)
    lens(scene,col,SHOTS[5][2],[(411,(-4.68,-.39,2.96),(-2.62,-.045,2.39),38,6.3),
         (476,(-4.62,-.22,3.10),(-2.61,-.01,2.40),36,6.3)],True)
    lens(scene,col,SHOTS[6][2],[(477,(18.1,3.94,4.55),(-11.9,.55,6.02),30,8.0),
         (572,(20.45,3.48,4.68),(-12.0,.15,6.23),31,8.0)],True)
    lens(scene,col,SHOTS[7][2],[(573,(125,-184,17),(85,0,48),58,10),
         (616,(129,-189,18),(100,0,47),57,10)])
    lens(scene,col,SHOTS[8][2],[(617,(-60.0,-47.5,9.8),(-38.5,-17.7,5.25),40,8),
         (666,(-56.3,-43.2,6.33),(-38.85,-18.3,4.66),38,8)])
    lens(scene,col,SHOTS[9][2],[(667,(868,-451,27),(337,0,45),33,11),
         (768,(902,-507,35),(332,0,45),33,11)])
    # One restrained coastal daylight for the new shots; shots 1/2 use first-edition lighting.
    if change_light:
        s=next(o for o in scene.objects if o.type=='LIGHT' and o.data.type=='SUN')
        ld=s.data
        orig=(ld.energy,tuple(ld.color),ld.angle,s.rotation_euler.copy())
        w=scene.world.node_tree
        fill=next(n for n in w.nodes if n.type=='BACKGROUND' and n.inputs[1].default_value<1)
        for f,ed,colr,angle,rot,strength in [
          (144,orig[0],orig[1],orig[2],orig[3],.70),
          (145,3.35,(1.,.856,.715),radians(2.3),Vector((-.77,-.47,.39)).normalized().to_track_quat('Z','Y').to_euler(),.84)]:
            ld.energy=ed;ld.color=colr;ld.angle=angle;s.rotation_euler=rot
            for k in ('energy','color','angle'):ld.keyframe_insert(data_path=k,frame=f)
            s.keyframe_insert(data_path='rotation_euler',frame=f)
            fill.inputs[1].default_value=strength;fill.inputs[1].keyframe_insert(data_path='default_value',frame=f)
    scene.render.use_motion_blur=True
    # Seconds per frame remain 1/24. 130 degrees softens wheel motion and passing steel.
    for f,val in [(1,.001),(144,.001),(145,.36),(END,.36)]:
        scene.render.motion_blur_shutter=val
        scene.render.keyframe_insert(data_path='motion_blur_shutter',frame=f)
    scene.cycles.samples=72
    scene.cycles.adaptive_threshold=.026
    scene.cycles.adaptive_min_samples=8
    scene.frame_start=1;scene.frame_end=END
    scene.frame_set(274)
