"""Render the 32-second cut from its packed .blend, resuming finished per-cut clips.
python scripts/render_film.py /path/to/render-directory --width 3840 --height 2160
"""
import argparse,hashlib,json,os,subprocess,time
from pathlib import Path
SCRIPTS=Path(__file__).resolve().parent
ROOT=SCRIPTS.parent
RANGES=[(1,56),(57,144),(145,230),(231,332),(333,410),(411,476),(477,572),(573,616),(617,666),(667,768)]
SAMPLES=[64,48,80,96,80,96,80,56,64,64]

def valid(path,n,w,h):
    if not path.is_file():return False
    r=subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height,nb_frames,r_frame_rate','-of','json',str(path)],capture_output=True,text=True)
    if r.returncode:return False
    data=json.loads(r.stdout)['streams']
    return bool(data and (int(data[0].get('nb_frames',0)),data[0]['width'],data[0]['height'],data[0]['r_frame_rate'])==(n,w,h,'24/1'))

def render(folder,w,h,first):
    folder.mkdir(parents=True,exist_ok=True)
    packed=ROOT/'scenes'/'north-british-express.blend'
    source=hashlib.sha256(packed.read_bytes()+(SCRIPTS/'render_worker.py').read_bytes()).hexdigest()
    start=time.time();record=[]
    for idx,((lo,hi),max_samples) in enumerate(zip(RANGES,SAMPLES)):
        if hi<first:continue
        samples=max_samples if w>1920 else max(28,int(max_samples*.58))
        tag=folder/f'signature-{idx:02d}.txt'
        conf={'blend':str(packed),'output':str(folder),'index':idx,'ranges':RANGES,'size':[w,h],'samples':samples,'min_samples':8,'threshold':.035 if w>1920 else .045}
        signature=source+json.dumps(conf,sort_keys=True)
        clip=folder/f'clip-{lo:04d}-{hi:04d}.mp4'
        if not (tag.is_file() and tag.read_text()==signature and valid(clip,hi-lo+1,w,h)):
            with (folder/f'shot-{idx:02d}.log').open('w') as log:
                subprocess.run(['blender','-b','--python-exit-code','1','-P',str(SCRIPTS/'render_worker.py')],cwd=ROOT,env={**os.environ,'NBR_RENDER':json.dumps(conf)},stdout=log,stderr=log,check=True)
            if not valid(clip,hi-lo+1,w,h):raise RuntimeError(f'Frames missing from {clip}')
            tag.write_text(signature)
        record.append(json.loads((folder/f'timing-{idx:02d}.json').read_text()))
        (folder/'render-metrics.json').write_text(json.dumps({'start_unix':start,'wall_seconds':time.time()-start,'segments':record},indent=2))
        print(f'{lo}–{hi} complete',flush=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('output',type=Path)
    ap.add_argument('--width',type=int,default=3840);ap.add_argument('--height',type=int,default=2160)
    ap.add_argument('--from-frame',type=int,default=1)
    args=ap.parse_args()
    render(args.output.resolve(),args.width,args.height,args.from_frame)
