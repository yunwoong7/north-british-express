"""Build the packed bridge scene used as the starting point for the film."""
import os
import sys
import time
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from forth.structure import build_bridge
from train.railway import build_train

END = 312
SCENES = [(1, 56, "01 · Closing the rivet"), (57, 144, "02 · Over the Forth"),
          (145, 190, "03 · North British Railway"), (191, 228, "04 · Under the crown"),
          (229, END, "05 · The crossings")]


def shot(scene, collection, name, poses, focus=False, clip=.1):
    lens = bpy.data.cameras.new(name)
    camera = bpy.data.objects.new(name, lens)
    collection.objects.link(camera)
    lens.sensor_width = 36
    lens.clip_start = clip
    lens.clip_end = 24000
    lens.dof.use_dof = focus
    lens.dof.aperture_blades = 9
    previous = None
    for frame, eye, target, focal, stop, distance in poses:
        eye, target = Vector(eye), Vector(target)
        camera.location = eye
        quat = (target-eye).to_track_quat('-Z','Y')
        rot = quat.to_euler('XYZ', previous) if previous is not None else quat.to_euler()
        previous = rot.copy()
        camera.rotation_euler = rot
        camera.keyframe_insert(data_path='location',frame=frame)
        camera.keyframe_insert(data_path='rotation_euler',frame=frame)
        lens.lens = focal
        lens.keyframe_insert(data_path='lens',frame=frame)
        lens.dof.aperture_fstop = stop
        lens.dof.keyframe_insert(data_path='aperture_fstop',frame=frame)
        lens.dof.focus_distance = distance if distance else (target-eye).length
        lens.dof.keyframe_insert(data_path='focus_distance',frame=frame)
    marker = scene.timeline_markers.new(name,frame=poses[0][0])
    marker.camera = camera
    return camera


def configure(scene):
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 48
    scene.cycles.use_denoising = True
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = .035
    scene.cycles.adaptive_min_samples = 6
    scene.cycles.use_animated_seed = False
    scene.cycles.filter_width = 1.30
    scene.cycles.max_bounces = 5
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 3
    scene.cycles.transmission_bounces = 4
    scene.cycles.volume_bounces = 1
    scene.cycles.volume_biased = True
    scene.cycles.volume_step_rate = 1.0
    scene.cycles.sample_clamp_indirect = 4
    scene.render.resolution_x,scene.render.resolution_y = 3840, 2160
    scene.render.resolution_percentage = 100
    scene.render.fps = 24
    scene.render.fps_base = 1
    scene.frame_start,scene.frame_end = 1, END
    scene.render.film_transparent = False
    scene.render.use_sequencer = False
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGB'
    scene.view_settings.view_transform = 'AgX'
    scene.render.use_file_extension = True


def cameras(scene, origin):
    group = bpy.data.collections.new('Photography · five lenses')
    scene.collection.children.link(group)
    p=Vector(origin)
    def around(f, eye, aim, mm, stop):
        at = p+Vector(eye)
        point = p+Vector(aim)
        distance=(at-(p+Vector((0,-.013,.001)))).length
        return f,at,point,mm,stop,distance
    macro=shot(scene,group,SCENES[0][2],[
        around(1,(.15,-.263,.058),(.005,-.009,.004),67,7.1),
        around(20,(.166,-.308,.069),(.004,-.010,.006),65,7.1),
        around(56,(.239,-.574,.108),(-.012,-.005,.017),54,7.8)],True,clip=.006)
    shot(scene,group,SCENES[1][2],[
        (57,(222,-754,104),(288,0,53),34,8,None),
        (144,(259,-698,95),(288,0,54),34,8,None)])
    def travel(f, eye, target, lens, fstop=8):
        x=-45+(f-145)*60/71
        return (f,(x+eye[0],eye[1],eye[2]),(x+target[0],target[1],target[2]),lens,fstop,None)
    shot(scene,group,SCENES[2][2],[
        travel(145,(8.7,-8.1,51.55),(-1.0,-2.1,50.4),30,6.3),
        travel(190,(8.0,-8.0,51.30),(-1.45,-2.1,50.35),30,6.3)],True)
    shot(scene,group,SCENES[3][2],[
        travel(191,(18,2.9,52.3),(-12,-1.0,54.0),29),
        travel(228,(19,2.5,52.45),(-13,-1,55.1),27)])
    shot(scene,group,SCENES[4][2],[
        (229,(861,-445,26),(338,0,45),33,11,None),
        (312,(898,-503,35),(335,0,46),33,11,None)])
    scene.camera=macro


def build():
    start=time.perf_counter()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.name='The Forth Bridge · 1890'
    partial=bool(os.environ.get('FORTH_LAYOUT'))
    build_bridge(scene)
    build_train(scene)
    if not partial:
        from forth.estuary import build_estuary
        from forth.rivet import build_rivet
        build_estuary(scene)
        anchors=build_rivet(scene)
    else:
        anchors={'focus':(-745,-12,51)}
        w=bpy.data.worlds.new('Layout sky')
        scene.world=w
        w.use_nodes=True
        w.node_tree.nodes['Background'].inputs[0].default_value=(.54,.67,.85,1)
        sun=bpy.data.lights.new('Layout sun','SUN')
        sun.energy=3
        o=bpy.data.objects.new('Layout sun',sun)
        scene.collection.objects.link(o)
        o.rotation_euler=Vector((.65,.69,-.31)).to_track_quat('-Z','Y').to_euler()
    configure(scene)
    cameras(scene, anchors['focus'])
    scene['Historical basis']='W. Westhofen, The Forth Bridge (1890); Historic Environment Scotland; see README.'
    scene['Film timing']='24 fps. Erection compressed. All five shots share the same metre-scale estuary.'
    scene['Frame codes']='1 hot joint / 57 erection / 145 railhead / 191 tower / 229 estuary'
    scene.frame_set(275)
    for area in bpy.context.screen.areas if bpy.context.screen else []:
        if area.type=='VIEW_3D':
            area.spaces.active.region_3d.view_perspective='CAMERA'
            area.spaces.active.clip_end=24000
    bpy.ops.file.pack_all()
    bpy.context.preferences.filepaths.save_version=0
    dest=Path(os.environ.get('FORTH_BLEND', ROOT/'scenes'/'forth-bridge-base.blend')).resolve()
    dest.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
    print('FILM_BUILD_SECONDS',round(time.perf_counter()-start,3),flush=True)

if __name__=='__main__':
    build()
