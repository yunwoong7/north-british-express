"""Rebuild A/B on the first edition's exact frame, camera, lighting, shutter and exposure."""
import bpy,os,sys
from pathlib import Path
project=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(project/'src'))
from train.life import build_life
from train.patina import build_patina
from train.engine import build_engine
from train.archive_profile import refine_engine_profile
root=Path(os.environ.get('NBR_AB_OUT',project/'build'/'comparison'));root.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(Path(os.environ.get('NBR_BASE_BLEND', project/'scenes'/'forth-bridge-base.blend')).resolve()))
s=bpy.context.scene
s.frame_set(172)
s.render.resolution_x=2560;s.render.resolution_y=1440;s.render.resolution_percentage=100
s.cycles.samples=48;s.cycles.use_denoising=True
s.cycles.adaptive_min_samples=8;s.cycles.adaptive_threshold=.029
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
p=bpy.context.preferences.addons['cycles'].preferences
try:
    p.compute_device_type='METAL';p.refresh_devices()
    for d in p.devices:d.use=d.type=='METAL'
    s.cycles.device='GPU' if any(d.use for d in p.devices) else 'CPU'
    s.cycles.denoising_use_gpu=s.cycles.device=='GPU'
except (ValueError,RuntimeError,TypeError):s.cycles.device='CPU'
for variant in ('before','after'):
    if variant=='after':
        build_life(s);build_patina(s);build_engine(s);refine_engine_profile(s)
    s.frame_set(172)
    s.render.filepath=str(root/f'{variant}.png')
    bpy.ops.render.render(write_still=True)
    print(variant,s.camera.name,tuple(s.camera.location),s.camera.data.lens,s.view_settings.exposure,flush=True)
