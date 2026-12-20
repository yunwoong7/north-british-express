"""Render the North British Express reel on a local Blender or the Blender MCP worker."""
import bpy,json,os,time
from pathlib import Path
clock=time.perf_counter()
remote='INPUT_DIR' in globals()
options=PARAMS if remote else json.loads(os.environ.get('NBR_RENDER','{}'))
ind=int(INDEX) if remote else int(options.get('index',0))
here=Path(INPUT_DIR) if remote else Path(__file__).resolve().parent
out=Path(OUTPUT_DIR) if remote else Path(options.get('output',here.parent/'build'/'review'))
out.mkdir(parents=True,exist_ok=True)
path=next(here.glob('*.blend')) if remote else Path(options.get('blend',str(here.parent/'scenes'/'north-british-express.blend')))
bpy.ops.wm.open_mainfile(filepath=str(path))
s=bpy.context.scene
s.render.engine='CYCLES'
gpu='CPU'
if not options.get('cpu'):
    prefs=bpy.context.preferences.addons['cycles'].preferences
    for api in ('OPTIX','METAL','CUDA'):
        try:
            prefs.compute_device_type=api;prefs.refresh_devices()
        except (RuntimeError,TypeError,ValueError):
            continue
        active=[d for d in prefs.devices if d.type==api]
        if active:
            for d in prefs.devices:d.use=d.type==api
            s.cycles.device='GPU';gpu=active[0].name+' / '+api;break
if gpu=='CPU':s.cycles.device='CPU'
s.cycles.samples=int(options.get('samples',64))
s.cycles.use_denoising=True
s.cycles.denoising_use_gpu=gpu!='CPU'
s.cycles.denoising_prefilter='FAST'
s.cycles.use_adaptive_sampling=True
s.cycles.adaptive_min_samples=options.get('min_samples',8)
s.cycles.adaptive_threshold=options.get('threshold',.03)
s.cycles.volume_step_rate=options.get('volume_step',1.0)
s.render.use_persistent_data=True
s.render.use_sequencer=False
s.render.resolution_x,s.render.resolution_y=options.get('size',(3840,2160))
s.render.resolution_percentage=100
s.render.fps=24
records=[]
if 'frames' in options:
    for f in options['frames']:
        s.frame_set(f)
        s.render.image_settings.media_type='IMAGE'
        s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
        s.render.image_settings.compression=14
        s.render.filepath=str(out/f'plate-{f:04d}.png')
        a=time.perf_counter();bpy.ops.render.render(write_still=True)
        records.append({'frame':f,'seconds':round(time.perf_counter()-a,3),'camera':s.camera.name})
else:
    first,last=options.get('ranges', [(s.frame_start, s.frame_end)])[ind]
    s.frame_start=first;s.frame_end=last;s.frame_set(first)
    s.render.image_settings.media_type='VIDEO';s.render.image_settings.file_format='FFMPEG'
    s.render.ffmpeg.format='MPEG4';s.render.ffmpeg.codec='H264'
    s.render.ffmpeg.constant_rate_factor='PERC_LOSSLESS';s.render.ffmpeg.ffmpeg_preset='GOOD'
    s.render.ffmpeg.audio_codec='NONE';s.render.use_file_extension=False
    s.render.filepath=str(out/f'clip-{first:04d}-{last:04d}.mp4')
    a=time.perf_counter();bpy.ops.render.render(animation=True)
    records.append({'first':first,'last':last,'seconds':round(time.perf_counter()-a,3)})
result={'hardware':gpu,'blender':bpy.app.version_string,'index':ind,'samples':s.cycles.samples,'size':[s.render.resolution_x,s.render.resolution_y],'wall_seconds':round(time.perf_counter()-clock,3),'records':records}
(out/f'timing-{ind:02d}.json').write_text(json.dumps(result,indent=2))
print(result,flush=True)
