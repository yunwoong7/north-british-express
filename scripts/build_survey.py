"""Rebuild the metric Forth landscape. Run using uv run --with numpy --with pillow
--with scipy --with mapbox-vector-tile python scripts/build_survey.py. OSM water and
land cover via OpenFreeMap/OpenMapTiles, ODbL. Elevation via Mapzen Terrain
Tiles; source terms at https://github.com/tilezen/joerd/blob/master/docs/attribution.md.
"""
import argparse, gzip, json, subprocess
from concurrent.futures import ThreadPoolExecutor
from tempfile import gettempdir, TemporaryDirectory
from scipy.ndimage import distance_transform_edt, median_filter, binary_closing
from PIL import ImageDraw
import mapbox_vector_tile
from xml.etree import ElementTree as ET
from pathlib import Path
from functools import lru_cache
import numpy as np
from PIL import Image
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--cache',type=Path,default=Path(gettempdir())/'forth-estuary')
parser.add_argument('--output',type=Path,default=Path(__file__).resolve().parents[1] / 'assets' / 'terrain' / 'estuary-survey.npz')
args=parser.parse_args()
r=args.cache
r.mkdir(parents=True,exist_ok=True)
out=args.output
out.parent.mkdir(parents=True, exist_ok=True)
def fetch(job):
    name,url=job
    dest=r/name
    if dest.exists():
        return
    with TemporaryDirectory(dir=r) as tmp:
        download=Path(tmp)/name
        subprocess.run(['curl','-fLsS','--retry','2',url,'-o',str(download)],check=True)
        download.replace(dest)
fetch(('tilestore.json','https://tiles.openfreemap.org/planet'))
template=json.loads((r/'tilestore.json').read_text())['tiles'][0]
jobs=[('forth-map.osm','https://api.openstreetmap.org/api/0.6/map?bbox=-3.418,55.982,-3.361,56.018')]
for zoom,cols,rows in [(11,range(1003,1007),range(636,640)),(13,range(4017,4021),range(2549,2553))]:
    for tx in cols:
        for ty in rows:
            jobs.append((f'dem-{zoom}-{tx}-{ty}.png',f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{zoom}/{tx}/{ty}.png'))
            if zoom==11:jobs.append((f'map-11-{tx}-{ty}.pbf',template.format(z=11,x=tx,y=ty)))
with ThreadPoolExecutor(6) as pool:list(pool.map(fetch,jobs))
lat0,lon0=56.000981,-3.388839
az=np.radians(-14.995);ca,sa=np.cos(az),np.sin(az);dx=111620*np.cos(np.radians(lat0));dy=111341
def local(lon,lat):
 n=(lat-lat0)*dy;e=(lon-lon0)*dx
 return n*ca+e*sa,e*ca-n*sa
def geog(x,y):
 return (sa*x+ca*y)/dx+lon0,(ca*x-sa*y)/dy+lat0
def axis(lo,hi,step=22):
 return np.unique(np.concatenate((np.arange(lo,-4500,120),np.arange(-4500,-1950,58),np.arange(-1950,2200,step),np.arange(2200,4500,58),np.arange(4500,hi+120,120)))).astype('f')
xs=axis(-10000,10400);ys=axis(-6900,15000,21);X,Y=np.meshgrid(xs,ys)
lon,lat=geog(X,Y)
def sample(z):
 u=(lon+180)/360*2**z*256-.5;v=(1-np.arcsinh(np.tan(np.radians(lat)))/np.pi)/2*2**z*256-.5
 i=np.floor(u).astype(int);j=np.floor(v).astype(int);a=u-i;b=v-j
 @lru_cache
 def tile(tx,ty):
  f=r/f'dem-{z}-{tx}-{ty}.png'
  if not f.exists():return None
  p=np.asarray(Image.open(f)).astype('f');return p[:,:,0]*256+p[:,:,1]+p[:,:,2]/256-32768
 def interp(i,j):
  v=np.full(X.shape,np.nan,dtype='f');tx=i//256;ty=j//256
  for cx,cy in np.unique(np.stack((tx.ravel(),ty.ravel()),1),axis=0):
   g=tile(cx,cy)
   if g is not None:
    m=(tx==cx)&(ty==cy);v[m]=g[j[m]%256,i[m]%256]
  return v
 return (1-b)*((1-a)*interp(i,j)+a*interp(i+1,j))+b*((1-a)*interp(i,j+1)+a*interp(i+1,j+1))
Z=sample(11);hi=sample(13);Z=np.where(np.isfinite(hi),hi,Z);Z=np.nan_to_num(Z)
# Remove isolated remote DSM returns, including a 536 m spike on a 26 m bank.
local_med=median_filter(Z,size=5)
Z=np.where(Z>local_med+30,local_med,Z)
xmin,ymin=float(xs.min()-300),float(ys.min()-300)
step=9
W=int((xs.max()-xmin+300)/step)+1;H=int((ys.max()-ymin+300)/step)+1
ocean=Image.new('L',(W,H),0);cover=Image.new('L',(W,H),0)
draw=ImageDraw.Draw(ocean);classes=ImageDraw.Draw(cover)
def local_ring(coords,tx,ty,extent):
    p=np.asarray(coords,dtype='f8')/extent
    lon=(tx+p[:,0])/2048*360-180
    lat=np.degrees(np.arctan(np.sinh(np.pi*(1-2*(ty+p[:,1])/2048))))
    x,y=local(lon,lat)
    return [tuple(a) for a in np.rint(np.column_stack(((x-xmin)/step,(y-ymin)/step))).astype(int)]
for tx in range(1003,1007):
 for ty in range(636,640):
    raw=(r/f'map-11-{tx}-{ty}.pbf').read_bytes()
    layers=mapbox_vector_tile.decode(gzip.decompress(raw) if raw.startswith(b'\x1f\x8b') else raw,default_options={'y_coord_down':True})
    for layer in ('water','landcover','landuse'):
     for f in layers.get(layer,{}).get('features',[]):
        label=f['properties'].get('class');geo=f['geometry']
        if layer=='water':
            if label!='ocean':continue
            painter=draw;fill=1
        else:
            fill={'farmland':1,'wood':2,'forest':2,'grass':3,'scrub':3,'residential':4}.get(label)
            if not fill:continue
            painter=classes
        if geo['type'] not in ('Polygon','MultiPolygon'):continue
        parts=[geo['coordinates']] if geo['type']=='Polygon' else geo['coordinates']
        for rings in parts:
            rings=[local_ring(c,tx,ty,layers[layer]['extent']) for c in rings]
            painter.polygon(rings[0],fill=fill)
            for ring in rings[1:]:painter.polygon(ring,fill=0)
osm=ET.parse(r/'forth-map.osm').getroot()
nodes={v.get('id'):local(float(v.get('lon')),float(v.get('lat'))) for v in osm.findall('node')}
island=next(np.array([nodes[k.get('ref')] for k in way.findall('nd')][:-1]) for way in osm.findall('way') if way.get('id')=='319902276')
# The main island has its own closely spaced surveyed mesh.
draw.polygon([tuple(q) for q in np.rint((island-(xmin,ymin))/step).astype(int)],fill=1)
# Closed ocean polygons touching along tile and dock boundaries occasionally
# leave one raster cell unfilled. Close sub-grid seams before measuring distance.
water=binary_closing(np.asarray(ocean,dtype=bool),structure=np.ones((5,5),bool),border_value=1)
cellx=np.clip(np.rint((X-xmin)/step).astype(int),0,W-1)
celly=np.clip(np.rint((Y-ymin)/step).astype(int),0,H-1)
shore=(distance_transform_edt(~water)-distance_transform_edt(water))[celly,cellx]*step
landcover=np.asarray(cover)[celly,cellx]
p=np.clip(shore/95,0,1);p=p*p*(3-2*p)
beach=np.maximum(.05,shore*.073)
land=(1-p)*beach+p*np.maximum(1.45,Z)
land+=np.clip(shore/33,0,1)*(.48*np.sin(X*.068+np.cos(Y*.072))+.36*np.sin(.087*Y+.9*np.sin(X*.054)))
z=np.where(shore>0,land,-1.3-np.minimum(50,np.maximum(1,-shore*.20)))
np.savez_compressed(out,x=xs,y=ys,z=z.astype('f'),shore=shore.astype('f'),island=island.astype('f'),cover=landcover)
print(out, np.round(np.quantile(z,[0,.5,.99,1]),1), np.unique(landcover,return_counts=True))
