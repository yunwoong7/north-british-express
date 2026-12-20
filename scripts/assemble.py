"""Assemble a verified 4K or 1080p edition from cut-aligned, separately rendered H.264 segments."""
import argparse
import json
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from post.finishing import GRADE,font,probe

def end_title(w,h):
    im=Image.new('RGBA',(w,h))
    d=ImageDraw.Draw(im);x=round(w*.060);y=round(h*.731)
    d.text((x,y),'North British Express',font=font(round(h*.069),True),anchor='lt',fill=(247,243,232,255))
    label=font(round(h*.0182));xx=x+2
    for char in 'THE FORTH BRIDGE    /    SCOTLAND, 1890':
        d.text((int(xx),y+h*.093),char,font=label,anchor='ls',fill=(248,244,233,255))
        xx+=d.textlength(char,font=label)+h*.0021
    d.text((w*.96,h*.967),'Shoreline © OpenStreetMap contributors',anchor='rs',font=font(round(h*.013)),fill=(235,236,226,230))
    sd=Image.new('RGBA',(w,h),(14,21,23,0))
    sd.putalpha(im.getchannel('A').filter(ImageFilter.GaussianBlur(h*.0027)).point(lambda q:int(q*.65)))
    bg=Image.new('RGBA',(w,h));bg.alpha_composite(sd,(0,round(h*.001)))
    return Image.alpha_composite(bg,im)

def stream(path,kind):
    return next(x for x in probe(path)['streams'] if x['codec_type']==kind)

def assemble(clips,audio,dst,stamp=None):
    dst.parent.mkdir(parents=True, exist_ok=True)
    t=time.perf_counter()
    rows=[];expected=1;size=None
    for path in sorted(clips,key=lambda p:p.name):
        first,last=map(int,path.stem.split('-')[1:])
        v=stream(path,'video')
        size_here=v['width'],v['height']
        if not (first==expected and int(v['nb_frames'])==last-first+1 and v['r_frame_rate']=='24/1' and (size is None or size==size_here)):
            raise ValueError(f'Wrong segment or missing frames at {path}, expected {expected}')
        size=size_here;expected=last+1
        rows.append(path)
    if expected!=769:raise ValueError(f'Incomplete reel: next frame is {expected}')
    if abs(float(stream(audio,'audio')['duration'])-32)>.0001:raise ValueError('Audio duration does not match reel')
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp);card=p/'title.png';end_title(*size).save(card)
        concat=p/'edit.ffconcat'
        concat.write_text('ffconcat version 1.0\n'+'\n'.join("file '"+str(f.resolve()).replace("'","'\\''")+"'" for f in rows)+'\n')
        graph=f"[0:v]{GRADE}[base];[1:v]format=rgba,fade=t=in:st=28.30:d=0.95:alpha=1[t];[base][t]overlay=shortest=1[v]"
        subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',str(concat),
                        '-loop','1','-framerate','24','-i',str(card),'-i',str(audio),
                        '-filter_complex',graph,'-map','[v]','-map','2:a:0','-t','32','-r','24',
                        '-c:v','libx264','-preset','slow','-crf','16','-pix_fmt','yuv420p',
                        '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv',
                        '-c:a','aac','-b:a','256k','-ar','48000','-movflags','+faststart',
                        '-metadata','title=North British Express | The Forth Bridge, 1890',
                        '-metadata','comment=Original procedural reconstruction. Shoreline © OpenStreetMap contributors, ODbL. Field recording Joseph SARDIN / BigSoundBank #3018, CC0.',
                        str(dst)],check=True)
    v=stream(dst,'video');a=stream(dst,'audio')
    assert int(v['nb_frames'])==768 and v['avg_frame_rate']=='24/1' and abs(float(v['duration'])-32)<.0001
    assert a['channels']==2 and int(a['sample_rate'])==48000
    report={'file':dst.name,'size':list(size),'frames':int(v['nb_frames']),'duration_seconds':float(v['duration']),
            'audio_hz':int(a['sample_rate']),'seconds':round(time.perf_counter()-t,2),'bytes':dst.stat().st_size}
    if stamp:stamp.write_text(json.dumps(report,indent=2))
    print(json.dumps(report),flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder',type=Path);p.add_argument('destination',type=Path);p.add_argument('--audio',type=Path,default=ROOT/'film'/'soundtrack.wav')
    p.add_argument('--stamp',type=Path)
    a=p.parse_args()
    assemble(list(a.folder.rglob('clip-*.mp4')),a.audio,a.destination,a.stamp)
