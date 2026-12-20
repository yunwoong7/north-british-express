"""Stereo mix for North British Express. Run with python scripts/build_sound.py build/soundtrack.wav

Field recording: "Steam Locomotive #2", sound no. 3018, Joseph SARDIN,
BigSoundBank (CC0). Recorded from the first car of a steam train at Martel,
France. Extract 00:31–01:05 of https://bigsoundbank.com/UPLOAD/ogg/3018.ogg .
Source and license: https://bigsoundbank.com/steam-locomotive-2-s3018.html .
Estuary, hydraulic work, rail joints, cylinder drain cocks, wheel-phase exhaust,
crew foley and whistle are original synthesized sound. Film runs at 24 fps.
"""
from pathlib import Path
import argparse
import json
import re
import subprocess
import tempfile
import wave
import numpy as np


AUDIO = Path(__file__).resolve().parents[1] / "assets" / "audio"
RATE = 48000
FPS = 24
SECONDS = 32
N = SECONDS * RATE
TAU = 2 * np.pi
FIRST = 145
VEL = .48 * FPS
DRIVER_RADIUS = .965
FIELD = AUDIO / 'martel-first-car-3018.wav'
OPENING = AUDIO / 'opening.wav'


def at(frame):
    return (frame - 1) / FPS


def levels(t, pairs):
    x,y = zip(*pairs)
    return np.interp(t,x,y)


def stereo_read(path):
    with wave.open(str(path),'rb') as src:
        assert src.getnchannels()==2 and src.getframerate()==RATE and src.getsampwidth()==2
        return np.frombuffer(src.readframes(src.getnframes()),'<i2').reshape(-1,2).astype('f')/32768.


def eq(signal, lo, hi):
    f=np.fft.rfftfreq(len(signal),1/RATE)
    w=1/np.sqrt((1+(lo/np.maximum(f,.001))**8)*(1+(f/hi)**8))
    w[0]=0
    spec=np.fft.rfft(signal,axis=0)
    if signal.ndim==2:w=w[:,None]
    return np.fft.irfft(spec*w,n=len(signal),axis=0).astype('f')


def noise(rng,n,lo,hi):
    out=eq(rng.normal(0,1,n).astype('f'),lo,hi)
    return out/max(1.e-7,float(np.sqrt(np.mean(out*out))))


def place(mix, seconds, mono, pan):
    start=round(seconds*RATE)
    i=max(-start,0);j=min(len(mono),len(mix)-start)
    if i>=j:return
    phi=(np.asarray(pan)+1)*np.pi/4
    if phi.ndim:phi=phi[i:j]
    mix[start+i:start+j,0]+=mono[i:j]*np.cos(phi)
    mix[start+i:start+j,1]+=mono[i:j]*np.sin(phi)


def ring(rng,modes,decays,n=.35):
    t=np.arange(round(n*RATE))/RATE
    out=np.zeros_like(t)
    for i,(f,delay) in enumerate(zip(modes,decays)):
        out+=np.sin(TAU*f*t+.25*i)*np.exp(-t/delay)/(1+i*1.35)
    out+=.35*noise(rng,len(t),740,5800)*np.exp(-t/.0055)
    return (out*(1-np.exp(-t/.00085))).astype('f')


def camera_bus(t):
    # Gain and high-frequency presence follow the actual camera cuts. Modular
    # gains keep exhaust, contact and the off-screen background at distinct depth.
    return levels(t,[(0,0),(5.16,0),(5.72,.025),(6.37,.08),(7.66,.17),(8.8,.40),
        (9.51,.76),(9.64,1.),(13.75,.99),(13.9,1.10),(16.98,1.10),(17.19,.82),
        (19.73,.82),(19.95,.46),(23.64,.45),(23.94,.10),(25.75,.071),
        (27.62,.050),(27.90,.021),(31.1,.012),(32,.006)])


def wind_and_wave(mix,rng,t):
    sea=levels(t,[(0,0),(4.55,0),(5.20,.23),(6,.65),(9.6,.44),(13.8,.23),
                  (17.12,.3),(20,.59),(23.9,1.0),(27.8,1.26),(32,1.10)])
    rumble=noise(rng,N,48,232)*(.019+.006*np.sin(TAU*.177*t))
    place(mix,0,rumble*sea,-.13)
    for side in (-1,1):
        wind=noise(rng,N,118,1150)
        ripple=noise(rng,N,380,3450)
        swell=(.5+.5*np.sin(TAU*(.346+side*.037)*t+.3+side*1.32))**2.6
        hiss=(.5+.5*np.sin(TAU*.143*t+side))**1.3
        place(mix,0,sea*(wind*(.0065+.0084*hiss)+ripple*(.0028+.0091*swell)),side*.76)
    # A small wave licking stone under the viaduct; two staggered reflections.
    for start, duration, p in [(24.88,1.08,-.50),(26.35,1.14,.35),(28.6,1.65,-.38),(30.69,1.01,.49)]:
        u=np.arange(round(duration*RATE))/RATE
        env=(1-np.exp(-u/.23))*np.exp(-u/.42)*np.sin(np.pi*u/duration)**.62
        wash=noise(rng,len(u),280,1930)*.026*env
        place(mix,start,wash,p)


def field_recording(mix,rng,t,gain):
    source=stereo_read(FIELD)
    # Single continuous excerpt, no cycling or soundtrack loops. Perspective
    # stems from the same take so transitions maintain transient continuity.
    src=source[round(1.0*RATE):round(1.0*RATE)+N]
    if len(src)!=N:raise ValueError('Martel source excerpt does not cover the film')
    low=eq(src,50,850)
    near=eq(src,43,3900)
    presence=levels(t,[(0,.05),(7,.18),(9.7,.80),(13.8,.82),(14.,.95),(17.12,.96),
                       (17.30,.72),(19.83,.66),(20.02,.40),(23.90,.05),(32,.025)])
    perspective=(low*(1-presence[:,None])+near*presence[:,None])
    # Prevent the recording's onboard movement from implying a second engine.
    # The field layer supplies the irregular lower running gear and underframe.
    mono=perspective.mean(axis=1)
    width=.30+.32*presence
    stereo=mono[:,None]+(perspective-mono[:,None])*width[:,None]
    mix+=stereo*(gain*1.22)[:,None]
    # A dull short return from the underside of the open truss.
    delay=round(.081*RATE)
    mix[delay:,1]+=mono[:-delay]*gain[:-delay]*.115
    mix[delay:,0]+=mono[:-delay]*gain[:-delay]*.055


def running_engine(mix,rng,t,gain):
    theta=(t-at(FIRST))*VEL/DRIVER_RADIUS
    cycle=theta*4/TAU
    frac=cycle%1
    accent=np.take([1.,.76,.89,.70],np.floor(cycle).astype(int)%4)
    pulse=(1-np.exp(-frac/.067))*np.exp(-frac/.322)*accent
    low=noise(rng,N,56,225)
    middle=noise(rng,N,202,916)
    high=noise(rng,N,760,3050)
    motion=1+.10*np.sin(theta+.67)+.064*np.cos(2*theta+.6)
    chuff=pulse*(.099*low+.112*middle+.064*high)*motion
    foot=levels(t,[(0,.70),(9.65,1),(13.85,1),(14.05,.77),(17.06,.80),
                    (17.24,.54),(19.8,.51),(20.,.81),(32,.76)])
    pan=levels(t,[(0,-.10),(6,-.03),(9.5,-.09),(13.82,-.25),(14.,.26),
                   (17.12,.29),(17.29,-.38),(19.8,-.37),(20,.04),(23.85,.10),(27.8,-.09)])
    place(mix,0,chuff*gain*foot,pan)
    body=low*.029+noise(rng,N,114,318)*.016
    place(mix,0,body*(.72+.26*np.sin(theta-.72)**2)*gain,.08)
    # Paired axles crossing the two staggered rail joints, in metre-derived timing.
    starts=np.arange(at(FIRST)-.22,28,9.12/VEL)
    for k,start in enumerate(starts):
        for j,distance in enumerate((0.,1.57,3.36,5.40)):
            time=start+distance/VEL
            g=gain[min(round(time*RATE),N-1)]
            pitch=142+13*np.sin(k*1.61+j*.59)
            tap=ring(rng,[pitch,pitch*2.57,pitch*5.11],[.058,.054,.038],.27)
            amp=(.099 if j%2==0 else .061)*g
            place(mix,time,tap*amp, -.24+.15*j)
            place(mix,time+.068,tap*amp*.087,.52-.26*j)


def drains(mix,rng):
    for f1,f2,pan,db in [(250,274,-.43,.111),(351,378,-.58,.128)]:
        n=round((at(f2)-at(f1)+.12)*RATE);u=np.arange(n)/RATE
        end=at(f2)-at(f1)
        e=levels(u,[(0,0),(.045,.53),(.103,1),(.233,.82),(end-.13,.62),(end,.12),(end+.12,0)])
        coarse=noise(rng,n,160,910)*.48
        spray=noise(rng,n,860,5090)*.70
        broken=.92+.065*np.sin(TAU*20.8*u)+.045*np.sin(TAU*13.3*u+.9)
        place(mix,at(f1),db*(spray+coarse)*e*broken,pan)


def pipe_whistle(mix,rng,f0,f1,level,pan,tune=1.):
    dur=at(f1)-at(f0)+.085
    u=np.arange(round(dur*RATE))/RATE
    g=levels(u,[(0,0),(.023,.18),(.075,.64),(.14,.98),(.21,.94),
                 (max(.24,dur-.26),.96),(dur-.14,.69),(dur-.071,.25),(dur,0)])
    flutter=.78*np.sin(TAU*4.13*u)+.46*np.sin(TAU*6.23*u+.51)
    freq=tune*(513.5+66.0*g+flutter)
    ph=TAU*np.cumsum(freq)/RATE
    sound=(.80*np.sin(ph)+.167*np.sin(2*ph+.32)+.115*np.sin(3*ph+.51)
           +.064*np.sin(4*ph+.18)+.023*np.sin(5*ph+.8))
    air=.124*noise(rng,len(u),760,4520)
    sound=(sound+air)*g**1.18*level
    place(mix,at(f0),sound,pan)
    place(mix,at(f0)+.085,sound*.19,-.15-pan*.75)
    place(mix,at(f0)+.207,eq(sound,110,1840)*.091,.54)
    # Late, over-water return corresponding to the last whistle only.
    if f0>470:
        far=eq(sound,180,1250)
        place(mix,at(f0)+2.73,far*.12,-.36)
        place(mix,at(f0)+3.04,far*.053,.29)


def footplate(mix,rng):
    # Muted coal and shovel contacts come into the microphone at the cab cut.
    for start,level,pitch in [(at(409),.032,427),(at(423),.078,562),(at(453),.060,396),
                                (at(474),.042,539),(at(485),.023,428)]:
        r=ring(rng,[pitch,1.59*pitch,2.83*pitch],[.071,.060,.035],.42)
        place(mix,start,r*level,-.47)
    dur=.67;u=np.arange(round(dur*RATE))/RATE
    grit=noise(rng,len(u),400,3500)*np.sin(np.pi*u/dur)**1.44
    place(mix,at(431),grit*.042,-.52)


def loudness(path):
    r=subprocess.run(['ffmpeg','-nostats','-hide_banner','-i',str(path),'-af',
        'loudnorm=I=-18:TP=-1.4:LRA=12:print_format=json','-f','null','-'],
        check=True,capture_output=True,text=True)
    return json.loads(re.search(r'\{[^{}]+"input_i"[^{}]+\}',r.stderr).group(0))


def pcm(out,samples):
    with wave.open(str(out),'wb') as f:
        f.setnchannels(2);f.setsampwidth(2);f.setframerate(RATE)
        f.writeframes(np.rint(np.clip(samples,-.99996,.99996)*32767).astype('<i2').tobytes())


def render(out):
    out=Path(out)
    out.parent.mkdir(parents=True,exist_ok=True)
    rng=np.random.default_rng(18900304)
    t=np.arange(N)/RATE
    mix=np.zeros((N,2),dtype='f')
    gain=camera_bus(t)
    wind_and_wave(mix,rng,t)
    field_recording(mix,rng,t,gain)
    running_engine(mix,rng,t,gain)
    drains(mix,rng)
    footplate(mix,rng)
    pipe_whistle(mix,rng,301,333,.164,-.14)
    pipe_whistle(mix,rng,484,499,.124,-.06,1.004)
    pipe_whistle(mix,rng,509,534,.132,-.025,.997)
    original=stereo_read(OPENING)
    k=round(5.99*RATE)
    mix[:k] += original[:k]*levels(t[:k],[(0,1),(5.50,1),(5.99,0)])[:,None]
    mix*=levels(t,[(0,1),(31.32,1),(31.87,.43),(32,0)])[:,None]
    with tempfile.TemporaryDirectory() as tmp:
        premix=Path(tmp)/'premix.wav'
        pcm(premix,mix)
        stats=loudness(premix)
        correction=10**((-18.5-float(stats['input_i']))/20)
        mix*=correction
        # Softly retain the contact transients within a delivery-safe ceiling.
        knee=.63;ceiling=.848
        excess=np.maximum(abs(mix)-knee,0)
        sample=np.minimum(abs(mix),knee)+(ceiling-knee)*np.tanh(excess/(ceiling-knee))
        pcm(out,np.sign(mix)*sample)
    result=loudness(out)
    print(f'{out}: {RATE} Hz stereo, {N} samples / {SECONDS}.000 s, '
          f'integrated {result["input_i"]} LUFS, true peak {result["input_tp"]} dBTP, LRA {result["input_lra"]} LU')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path)
    render(p.parse_args().output)
