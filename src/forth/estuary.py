"""Firth of Forth landscape for the 1890 bridge reconstruction. Units are metres.

X follows the rail north at bearing 345°, Y points eastward across the bridge.
The central tower's four mapped pier centres define the world origin. Terrain
uses Mapzen Terrarium elevation tiles. Coastlines use © OpenStreetMap contributors
(ODbL), from OpenFreeMap and OpenMapTiles.
The building stock, shore vegetation and tidal texture are artistic reconstructions.
"""
from pathlib import Path
from math import sin, cos, pi, tau, atan2, radians, sqrt
from random import Random
from functools import lru_cache
import bpy
import numpy as np
from mathutils import Vector

ASSETS=Path(__file__).resolve().parents[2] / 'assets'
SKY='kloppenheim_06_puresky_2k.hdr'
SURVEY='estuary-survey.npz'

class Surface:
    def __init__(self, name, color, rough=.8):
        self.mat=bpy.data.materials.new(name)
        self.mat.diffuse_color=(*color,1)
        self.mat.use_nodes=True
        self.tree=self.mat.node_tree
        self.bs=self.tree.nodes['Principled BSDF']
        self.out=self.tree.nodes['Material Output']
        self.bs.inputs['Base Color'].default_value=(*color,1)
        self.bs.inputs['Roughness'].default_value=rough
        self.position=self.node('ShaderNodeNewGeometry','World position').outputs['Position']
    def node(self,kind,label):
        n=self.tree.nodes.new(kind);n.label=label
        return n
    def slot(self,key,value):
        if isinstance(value,bpy.types.NodeSocket):self.tree.links.new(value,key)
        else:key.default_value=value
    def vector(self,operation,a,b,label):
        n=self.node('ShaderNodeVectorMath',label);n.operation=operation
        self.slot(n.inputs[0],a)
        self.slot(n.inputs['Scale'] if operation=='SCALE' else n.inputs[1],b)
        return n.outputs[0]
    def noise(self,coords,scale,detail,rough,label,dist=0.):
        n=self.node('ShaderNodeTexNoise',label)
        self.slot(n.inputs['Vector'],coords)
        n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail
        n.inputs['Roughness'].default_value=rough;n.inputs['Distortion'].default_value=dist
        return n.outputs['Fac']
    def ramp(self,signal,stops,label):
        n=self.node('ShaderNodeValToRGB',label)
        self.slot(n.inputs[0],signal)
        els=n.color_ramp.elements
        for i,(p,c) in enumerate(stops):
            e=els[i] if i<2 else els.new(p);e.position=p
            if isinstance(c,(int,float)):c=(c,c,c)
            e.color=(*c,1)
        return n.outputs[0]
    def mix(self,a,b,f,label,mode='MIX'):
        n=self.node('ShaderNodeMixRGB',label);n.blend_type=mode
        for idx,val in enumerate((f,a,b)):self.slot(n.inputs[idx],val)
        return n.outputs[0]
    def height(self,h,distance,strength,normal=None):
        n=self.node('ShaderNodeBump','Wavelength and slope in metres')
        self.slot(n.inputs['Height'],h);n.inputs['Distance'].default_value=distance
        n.inputs['Strength'].default_value=strength
        if normal:self.slot(n.inputs['Normal'],normal)
        return n.outputs[0]
    def haze(self,start=1050,end=11200,amount=.79):
        dist=self.node('ShaderNodeCameraData','Atmospheric path distance').outputs['View Distance']
        n=self.node('ShaderNodeMapRange','Coastal aerial perspective');n.clamp=True
        self.slot(n.inputs[0],dist)
        n.inputs['From Min'].default_value=start;n.inputs['From Max'].default_value=end
        n.inputs['To Min'].default_value=0;n.inputs['To Max'].default_value=amount
        air=self.node('ShaderNodeEmission','Sea air').outputs[0]
        air.node.inputs['Color'].default_value=(.253,.315,.36,1);air.node.inputs['Strength'].default_value=.93
        m=self.node('ShaderNodeMixShader','Distance through sea air')
        self.slot(m.inputs[0],n.outputs[0]);self.slot(m.inputs[1],self.bs.outputs[0]);self.slot(m.inputs[2],air)
        self.slot(self.out.inputs['Surface'],m.outputs[0])
    def finish(self):
        levels={self.out:0};todo=[self.out]
        while todo:
            n=todo.pop()
            for s in n.inputs:
                for edge in s.links:
                    p=edge.from_node;depth=levels[n]+1
                    if depth>levels.get(p,-1): levels[p]=depth;todo.append(p)
        yy={}
        for n in self.tree.nodes:
            d=levels.get(n,0);n.location=(1100-d*234,yy.get(d,150));yy[d]=n.location.y-(350 if n.type=='TEX_NOISE' else 235)
        return self.mat

class Batch:
    def __init__(self):
        self.v=[];self.f=[];self.mi=[]
    def face(self,indices,mat=0):
        self.f.append(indices);self.mi.append(mat)
    def add(self,v,f,mat):
        s=len(self.v);self.v.extend(v)
        for face in f:self.face(tuple(s+i for i in face),mat)
    def box(self,c,d,mat=0,rot=0):
        x,y,z=c;dx,dy,dz=(n*.5 for n in d);co,si=cos(rot),sin(rot)
        vs=[(x+a*dx*co-b*dy*si,y+a*dx*si+b*dy*co,z+h*dz) for h in (-1,1) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
        self.add(vs,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat)
    def make(self,col,name,materials,smooth=False):
        if not self.f:return None
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata(self.v,[],self.f);mesh.update()
        for m in materials:mesh.materials.append(m)
        if len(materials)>1:mesh.polygons.foreach_set('material_index',np.asarray(self.mi,dtype='i'))
        if smooth:mesh.polygons.foreach_set('use_smooth',np.ones(len(self.f),bool))
        obj=bpy.data.objects.new(name,mesh);col.objects.link(obj);return obj

def grid(col,name,x,y,z,mat):
    nx,ny=len(x),len(y)
    gx,gy=np.meshgrid(x,y);v=np.stack((gx,gy,z),axis=2).reshape(-1,3).astype('f')
    a=(np.arange(ny-1)[:,None]*nx+np.arange(nx-1)[None,:]).reshape(-1)
    faces=np.stack((a,a+1,a+1+nx,a+nx),axis=1).astype('i')
    m=bpy.data.meshes.new(name)
    m.vertices.add(len(v));m.vertices.foreach_set('co',v.ravel())
    m.loops.add(faces.size);m.loops.foreach_set('vertex_index',faces.ravel())
    m.polygons.add(len(faces));m.polygons.foreach_set('loop_start',np.arange(0,faces.size,4,dtype='i'))
    m.polygons.foreach_set('use_smooth',np.ones(len(faces),bool))
    m.update(calc_edges=True)
    m.materials.append(mat);ob=bpy.data.objects.new(name,m);col.objects.link(ob)
    return ob

def light_sky(scene):
    # Native equirectangular proportions preserve distinct low cloud banks.
    # The western light is art-directed independently of the off-screen solar disc.
    world=bpy.data.worlds.new('Firth of Forth | late light off the estuary')
    scene.world=world;world.use_nodes=True;t=world.node_tree;t.nodes.clear()
    def node(kind,x):
        n=t.nodes.new(kind);n.location=(x,0);return n
    coords=node('ShaderNodeTexCoord',-1300)
    mapping=node('ShaderNodeMapping',-840);mapping.inputs['Rotation'].default_value[2]=radians(-40.61-(-133.4))
    t.links.new(coords.outputs['Generated'],mapping.inputs['Vector'])
    env=node('ShaderNodeTexEnvironment',-580); env.image=bpy.data.images.load(str(ASSETS/'lighting'/SKY),check_existing=True)
    if not env.image.packed_file:env.image.pack()
    t.links.new(mapping.outputs[0],env.inputs[0])
    cap=node('ShaderNodeVectorMath',-370);cap.operation='MINIMUM';cap.inputs[1].default_value=(4.35,4.35,4.35)
    t.links.new(env.outputs[0],cap.inputs[0])
    fill=node('ShaderNodeBackground',-105);fill.inputs['Strength'].default_value=.70
    t.links.new(cap.outputs[0],fill.inputs[0])
    show=node('ShaderNodeBackground',-105);show.location.y=-220;show.inputs['Strength'].default_value=1.13
    t.links.new(env.outputs[0],show.inputs[0])
    path=node('ShaderNodeLightPath',-340);path.location.y=380
    mix=node('ShaderNodeMixShader',125)
    t.links.new(path.outputs['Is Camera Ray'],mix.inputs[0]);t.links.new(fill.outputs[0],mix.inputs[1]);t.links.new(show.outputs[0],mix.inputs[2])
    out=node('ShaderNodeOutputWorld',345);t.links.new(mix.outputs[0],out.inputs[0])
    lamp=bpy.data.lights.new('March sun | western bank', 'SUN')
    lamp.energy=4.65;lamp.color=(1.,.82,.65);lamp.angle=radians(1.32)
    ob=bpy.data.objects.new(lamp.name,lamp);scene.collection.objects.link(ob)
    vector=Vector((-.655,-.692,.298)).normalized();ob.rotation_euler=vector.to_track_quat('Z','Y').to_euler()
    world['Sky attribution']='Kloppenheim 06 Pure Sky, Poly Haven (CC0). Geolocated estuary; weather is an interpretation.'
    return ob

def sea_material():
    s=Surface('Firth | long wind ripples and tidal channels',(.056,.127,.139),.17)
    adv=s.node('ShaderNodeVectorMath','Wind moving the water surface');adv.operation='ADD'
    s.slot(adv.inputs[0],s.position);adv.inputs[1].default_value=(0,0,0)
    adv.inputs[1].keyframe_insert(data_path='default_value',frame=1)
    adv.inputs[1].default_value=(-1.2,-6.1,0)
    adv.inputs[1].keyframe_insert(data_path='default_value',frame=312)
    co=adv.outputs[0]
    drift=s.vector('MULTIPLY',co,(.40,1.,1.),'Wind-aligned tidal patches')
    estuary=s.noise(drift,.012,3,.64,'Suspended silt')
    body=s.ramp(estuary,[(.18,(.016,.047,.054)),(.49,(.031,.074,.085)),(.81,(.056,.10,.113))],'Tidal water body')
    s.slot(s.bs.inputs['Base Color'],body)
    s.bs.inputs['IOR'].default_value=1.333
    # A broad dielectric reflection and an attenuated water body, including
    # bright Fresnel reflections from the scrolling sky and overhead ironwork.
    s.bs.inputs['Metallic'].default_value=.16
    long=s.noise(drift,.14,3,.58,'Long broken chop',.19)
    k=s.height(long,.79,.88)
    finecoords=s.vector('MULTIPLY',co,(.67,2.58,.76),'Capillary crest direction')
    fine=s.noise(finecoords,.93,2,.53,'Small wind wavelets',.38)
    k=s.height(fine,.095,.64,k)
    s.slot(s.bs.inputs['Normal'],k)
    s.slot(s.bs.inputs['Roughness'],s.ramp(estuary,[(.25,.090),(.72,.183)],'Sheltered and gusting water'))
    return s.finish()

def bank_material():
    s=Surface('Fife and Lothian | salt grass, fields and stone',(.16,.19,.099))
    co=s.position
    corr=s.noise(co,.0022,4,.69,'Fields and heather on the hills',.34)
    cols=s.ramp(corr,[(.15,(.039,.063,.047)),(.36,(.064,.083,.044)),(.48,(.113,.137,.067)),(.58,(.194,.185,.094)),(.79,(.122,.156,.072))],'Late-winter field tones')
    cover=s.node('ShaderNodeAttribute','Mapped woodland distribution');cover.attribute_name='Woods'
    woods=s.ramp(corr,[(.16,(.025,.039,.034)),(.8,(.08,.106,.064))],'Dark woodland')
    cols=s.mix(cols,woods,cover.outputs['Fac'],'Fields and woodland margins')
    # Oblique strip fields produce readable edges on distant slopes, even when trees fall below pixel size.
    fields=s.node('ShaderNodeTexVoronoi','Agricultural field edges')
    fields.feature='F1';fields.distance='EUCLIDEAN';fields.voronoi_dimensions='2D'
    grid=s.vector('MULTIPLY',co,(.69,1.43,1.),'Field dimensions')
    s.slot(fields.inputs['Vector'],grid);fields.inputs['Scale'].default_value=.0058;fields.inputs['Randomness'].default_value=.72
    tint=s.ramp(fields.outputs['Color'],[(.16,(.39,.45,.37)),(.8,(1.,.92,.71))],'Pasture, stubble and moor')
    cols=s.mix(cols,tint,.55,'Field strips','MULTIPLY')
    patches=s.noise(co,.048,3,.7,'Scrub patches')
    flecks=s.ramp(patches,[(.22,(.40,.43,.37)),(.80,(1.,.98,.86))],'Scrub breakup')
    cols=s.mix(cols,flecks,.59,'Heather clumps','MULTIPLY')
    shore=s.node('ShaderNodeAttribute','Signed distance to mapped shore');shore.attribute_name='Shore metres'
    mapn=s.node('ShaderNodeMapRange','Intertidal rock and cobbles');mapn.clamp=True;s.slot(mapn.inputs[0],shore.outputs['Fac'])
    mapn.inputs['From Min'].default_value=8;mapn.inputs['From Max'].default_value=42
    rocks=s.ramp(patches,[(.2,(.052,.057,.055)),(.5,(.15,.133,.098)),(.8,(.27,.24,.163))],'Tidal rocks and silt')
    cols=s.mix(rocks,cols,mapn.outputs[0],'Upper shore')
    s.slot(s.bs.inputs['Base Color'],cols)
    s.slot(s.bs.inputs['Normal'],s.height(patches,.57,.48))
    s.haze();return s.finish()

def plain(name,rgb,rough=.82):
    s=Surface(name,rgb,rough);s.haze();return s.finish()

def island_material():
    s=Surface('Inchgarvie | lichened rock and seaweed tide mark',(.16,.151,.121))
    co=s.position
    packed=ASSETS/'textures'/'rock'/'rock_face_03_Diffuse.jpg'
    vec=s.vector('SCALE',co,.115,'Rock face scan size')
    tex=s.node('ShaderNodeTexImage','Rock Face 03 | physical variation');tex.projection='BOX';tex.projection_blend=.28
    tex.image=bpy.data.images.load(str(packed),check_existing=True)
    if not tex.image.packed_file:tex.image.pack()
    s.slot(tex.inputs[0],vec)
    lum=s.node('ShaderNodeRGBToBW','Rock luminance');s.slot(lum.inputs[0],tex.outputs[0])
    rock=s.ramp(lum.outputs['Val'],[(.07,(.058,.068,.065)),(.29,(.111,.117,.107)),(.65,(.226,.224,.182))],'Dolorite, lichen and iron staining')
    sep=s.node('ShaderNodeSeparateXYZ','Tidal height');s.slot(sep.inputs[0],co)
    wet=s.node('ShaderNodeMapRange','Wet band at the waterline');wet.clamp=True
    s.slot(wet.inputs[0],sep.outputs['Z']);wet.inputs['From Min'].default_value=.65;wet.inputs['From Max'].default_value=2.10
    body=s.mix((.025,.034,.029,1.),rock,wet.outputs[0],'Spray-darkened rock')
    soil=s.noise(co,.195,4,.65,'Grass breaks on the rock shelves')
    vegetation=s.ramp(soil,[(.24,(.064,.081,.037)),(.58,(.134,.157,.071)),(.76,(.204,.196,.096))],'Salt grass')
    grass=s.node('ShaderNodeMapRange','Vegetated crown');grass.clamp=True;s.slot(grass.inputs[0],sep.outputs['Z'])
    grass.inputs['From Min'].default_value=4.5;grass.inputs['From Max'].default_value=7.7
    s.slot(s.bs.inputs['Base Color'],s.mix(body,vegetation,grass.outputs[0],'Turf on the top'))
    s.slot(s.bs.inputs['Normal'],s.height(lum.outputs[0],.19,.45))
    return s.finish()

def make_island(col,outline):
    rng=Random(78)
    center=np.mean(outline,axis=0)
    p=[]
    for a,b in zip(outline,np.roll(outline,-1,axis=0)):
        for t in np.arange(max(1,round(np.linalg.norm(b-a)/5.2)))/max(1,round(np.linalg.norm(b-a)/5.2)):
            pt=a*(1-t)+b*t
            p.append(pt+np.array([rng.uniform(-.7,.7),rng.uniform(-.6,.6)]))
    p=np.asarray(p)
    if np.sum(p[:,0]*np.roll(p[:,1],-1)-np.roll(p[:,0],-1)*p[:,1])<0:p=p[::-1]
    N=len(p)
    g=Batch()
    for j,(rad,h) in enumerate([(1.117,-2.4),(1.048,-.79),(1.003,.61),(.978,1.80),(.889,3.92),(.724,5.99),(.51,7.18),(.28,7.52),(.045,7.62)]):
        for i,(x,y) in enumerate(p):
            k=rad*(1+.021*sin(i*.613+j*.602)+.008*cos(i*.967-j))
            q=center+(np.array([x,y])-center)*k
            z=h+(.18+j*.075)*(sin(i*.423+j*.67)+.68*cos(i*.193-.57*j))
            g.v.append((q[0],q[1],z))
        if j:
            for i in range(N):
                a=(j-1)*N+i;b=(j-1)*N+(i+1)%N
                g.face((a,b,b+N));g.face((a,b+N,a+N))
    g.face(tuple(range(len(g.v)-N,len(g.v))))
    island=g.make(col,'Inchgarvie | mapped rocky shoreline', [island_material()],smooth=True)
    # Landside rubble walls recall pre-railway stone structures, without later gun emplacements.
    walls=Batch()
    for x,y,z,l,a in [(-41,132,8.3,24,.12),(-31,143,8.0,17,pi/2+.12),(-51,145,8.2,17,pi/2+.12),(-47,154,7.9,11,.12),(-19,93,7.2,39,.23),(-30,95,7.4,21,pi/2+.23)]:
        count=round(l/1.45)
        for k in range(count):
            u=(k+.5)/count*l-l/2
            walls.box((x+u*cos(a),y+u*sin(a),z+.5),(l/count+.08,1.33,3.1+rng.uniform(-.45,.4)),k%3,a)
    mats=[plain('Island masonry | '+str(i),c) for i,c in enumerate([(.171,.156,.119),(.197,.179,.135),(.146,.142,.123)])]
    walls.make(col,'Inchgarvie | low masonry and stone retaining walls',mats)
    # Irregular coastal boulders, with the lower rocks only just awash.
    boulders=Batch()
    for k in range(235):
        a=rng.randrange(N);c=center+(p[a]-center)*rng.uniform(.95,1.13)
        base=rng.uniform(-.64,.19);rx=rng.uniform(.6,3.8);ry=rx*rng.uniform(.48,1.24);h=rx*rng.uniform(.29,.74)
        n=rng.choice((5,6,7));f=[];v=[];phase=rng.random()*tau
        for ring,z in ((.88,base-.7),(.99,base+.05),(.55,base+h)):
            for j in range(n):
                theta=tau*j/n+phase
                v.append((c[0]+rx*ring*cos(theta)*rng.uniform(.88,1.13),c[1]+ry*ring*sin(theta)*rng.uniform(.83,1.19),z+(.12 if ring>.7 else .22)*h*sin(j*1.41+k)))
        for j in range(2):
            for i in range(n): f.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
        f.append(tuple(range(2*n,3*n)))
        boulders.add(v,f,rng.randrange(3))
    boulders.make(col,'Intertidal skerries | Inchgarvie',[island.data.materials[0]]*3,smooth=True)
    return island

def make_settlement(col,Z,shore,xs,ys,cover):
    rng=Random(1890)
    def sample(field,x,y):
        ix=min(len(xs)-2,max(0,np.searchsorted(xs,x)-1));iy=min(len(ys)-2,max(0,np.searchsorted(ys,y)-1))
        k=(x-xs[ix])/(xs[ix+1]-xs[ix]);t=(y-ys[iy])/(ys[iy+1]-ys[iy])
        return (1-t)*((1-k)*field[iy,ix]+k*field[iy,ix+1])+t*((1-k)*field[iy+1,ix]+k*field[iy+1,ix+1])
    houses=Batch();quays=Batch()
    wallcols=[(.35,.30,.232),(.39,.375,.322),(.23,.212,.174),(.52,.482,.389),(.307,.27,.204)]
    roofcols=[(.074,.082,.081),(.093,.096,.09),(.157,.089,.056)]
    mats=[plain('Queensferry | facade '+str(i),c) for i,c in enumerate(wallcols)]
    mats.extend(plain('Queensferry | roof '+str(i),c) for i,c in enumerate(roofcols))
    mats.extend([plain('Sash glass in deep reveal',(.042,.059,.062)),plain('Weathered sandstone chimney',(.20,.17,.13))])
    def house(x,y,w,d,h,a):
        z=float(sample(Z,x,y));c=cos(a);s=sin(a)
        def P(u,v,k):return (x+u*c-v*s,y+u*s+v*c,z+k)
        # Set the ground floor into sloping ground. The paired pitches break up the skyline.
        v=[P(u,v,k) for k in (-2,h) for u,v in ((-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2))]
        v.extend([P(-w/2,0,h+d*.43),P(w/2,0,h+d*.43)])
        off=len(houses.v);houses.v.extend(v);mi=rng.randrange(5);roof=rng.choice((5,5,6,6,6,7))
        for face in [(0,1,5,4),(1,2,6,9,5),(2,3,7,6),(3,0,4,8,7)]:
            houses.face(tuple(off+i for i in face),mi)
        for face in [(4,5,9,8),(8,9,6,7)]:houses.face(tuple(off+i for i in face),roof)
        floors=max(1,round(h/3.1));cols=max(2,round(w/3.))
        for side in (-1,1):
            for row in range(floors):
                zz=(row+.55)*h/floors
                for j in range(cols):
                    u=(j+.5)*w/cols-w/2
                    p=[P(u+du,side*(d*.5+.04),zz+dv) for du,dv in ((-.52,-.73),(.52,-.73),(.52,.73),(-.52,.73))]
                    houses.add(p,[(0,1,2,3)],8)
        for end in (-1,1):
            xx,yy,zz=P(end*(w*.5-.88),0,h+d*.43+.34)
            houses.box((xx,yy,zz),(1.22,.76,1.65),9,a)
    for side,interval in ((-1,(-1690,470)),(1,(-800,380))):
        # Continuous waterfront groups alternate with undeveloped shore. The approach corridor stays clear.
        for row in range(3):
            y=interval[0]+rng.uniform(0,11)
            while y<interval[1]:
                w=rng.uniform(7.2,17.);y+=w+rng.uniform(2.0,8.5)+row*3.3
                if abs(y)<64 or rng.random()<(0.18+.08*row):continue
                ix=np.array([sample(shore,side*q,y) for q in np.arange(450,2400,15)])>18
                if not ix.any():continue
                x=side*(450+15*int(np.argmax(ix))+row*rng.uniform(32,44)+rng.uniform(0,8))
                z=sample(Z,x,y)
                if not 1<z<64:continue
                g=np.clip((sample(shore,x,y+10)-sample(shore,x,y-10))/20,-.79,.79)
                a=pi*.5-side*.8*g+rng.uniform(-.105,.105)
                house(x,y,w,rng.uniform(5.8,9.0),rng.choice((4.7,5.6,6.1,7.3,8.3)),a)
    houses.make(col,'Queensferry waterfront | slate roofs, stone walls and sash windows',mats)
    for side,ybase in [(-1,-465),(1,-298)]:
        samples=np.arange(420,1700,5);v=[sample(shore,side*q,ybase)>1 for q in samples]
        if not any(v):continue
        x=side*samples[int(np.argmax(v))]
        for j in range(25):
            quays.box((x-side*j*2.7,ybase,1.71),(2.72,5.6,1.1),0)
            if j%2==0:
                for d in (-1,1):quays.box((x-side*j*2.7,ybase+d*2.15,-.22),(.49,.48,3.6),0)
    quays.make(col,'Timber ferry stages', [plain('Weathered piling',(.139,.116,.077))])
    # Stands of small deciduous trees. Individual field boundaries stay visible past the villages.
    groves=Batch();treecols=[(.042,.061,.036),(.058,.079,.048),(.073,.091,.051),(.099,.111,.06),(.095,.083,.050)]
    tmats=[plain('Shelter belt | '+str(i),rgb) for i,rgb in enumerate(treecols)]
    for k in range(3950):
        x=rng.uniform(-4700,5000);y=rng.uniform(-3800,5200)
        if abs(y)<98 and abs(x)<1550:continue
        d=sample(shore,x,y)
        if d<42:continue
        stripe=sin(x*.0064+.44*sin(y*.0082))+cos(y*.00716-.6*cos(x*.0069))
        if stripe>.39 and rng.uniform(0,1)>.21:continue
        z=float(sample(Z,x,y));h=rng.uniform(5.9,13.5);rad=h*rng.uniform(.25,.44);tone=rng.choice((0,1,1,2,3))
        if abs(x)<1800 and abs(y)<1700:groves.box((x,y,z+h*.22),(.63,.73,h*.47),4)
        for l in range(2):
            size=rad*(1-.27*l);cx=x+rng.uniform(-.4,.4)*rad;cy=y+rng.uniform(-.4,.4)*rad
            n=6;vs=[];fs=[];off=rng.uniform(0,tau)
            for j,(w,zh) in enumerate(((.42,.29),(.95,.47),(.86,.68),(.47,.86))):
                for i in range(n):
                    a=i*tau/n+off+j*.18
                    vs.append((cx+size*w*cos(a)*rng.uniform(.84,1.16),cy+size*w*sin(a)*rng.uniform(.79,1.15),z+h*(zh+.031*rng.uniform(-1,1))+.13*h*l))
            vs.append((cx+.1*rad,cy,z+h*(.94+.13*l)))
            for j in range(3):
                for i in range(n):fs.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
            for i in range(n):fs.append((3*n+i,3*n+(i+1)%n,4*n))
            groves.add(vs,fs,tone)
    # Dense canopies are grouped around the surveyed woodland polygons. Crown
    # silhouettes remain legible from the final low water-level telephoto view.
    for i in range(17000):
        x=rng.uniform(-4300,3700);y=rng.uniform(-2700,5700)
        if abs(y)<100 and abs(x)<1580:continue
        ix=np.clip(np.searchsorted(xs,x),0,len(xs)-1);iy=np.clip(np.searchsorted(ys,y),0,len(ys)-1)
        woodland=cover[iy,ix]==2
        grove=sin(x*.013+.8*cos(y*.011))+cos(y*.016-.4*sin(x*.012))>1.32
        if not woodland and not grove:continue
        if sample(shore,x,y)<48:continue
        z=float(sample(Z,x,y));radius=rng.uniform(4.1,9.5);ht=rng.uniform(8.0,18.0)
        # Each irregular canopy is embedded in adjacent crowns in large stands.
        for _ in range(2):
            cx=x+rng.uniform(-.8,.8)*radius;cy=y+rng.uniform(-.8,.8)*radius
            n=6;v=[];faces=[];turn=rng.uniform(0,tau);tone=rng.choice((0,0,1,1,2,3))
            for k,(a,h) in enumerate(((.54,.27),(1,.53),(.73,.80))):
                for j in range(n):
                    angle=j*tau/n+turn+.18*k
                    v.append((cx+a*radius*cos(angle)*rng.uniform(.83,1.2),cy+a*radius*sin(angle)*rng.uniform(.77,1.19),z+ht*(h+rng.uniform(-.045,.045))))
            v.append((cx+.12*radius,cy-.1*radius,z+ht))
            for k in range(2):
                for j in range(n):faces.append((k*n+j,k*n+(j+1)%n,(k+1)*n+(j+1)%n,(k+1)*n+j))
            for j in range(n):faces.append((2*n+j,2*n+(j+1)%n,3*n))
            groves.add(v,faces,tone)
    groves.make(col,'Fife and Lothian | field-edge woods',tmats,smooth=True)

def build_estuary(scene):
    col=bpy.data.collections.new('Firth of Forth | water, villages and surveyed land')
    scene.collection.children.link(col)
    sun=light_sky(scene)
    with np.load(ASSETS/'terrain'/SURVEY,allow_pickle=False) as a:
        xs,ys,z,shore,outline,cover=(a[k] for k in ('x','y','z','shore','island','cover'))
    bank=grid(col,'Surveyed land | Fife and Lothian',xs,ys,z,bank_material())
    attr=bank.data.attributes.new('Shore metres','FLOAT','POINT')
    attr.data.foreach_set('value',shore.astype('f').ravel())
    wood=bank.data.attributes.new('Woods','FLOAT','POINT')
    wood.data.foreach_set('value',(cover==2).astype('f').ravel())
    def wateraxis(a,b,mid):
        return np.unique(np.r_[np.arange(a,-2200.,240.),np.arange(-2200.,-1150.,49.), np.arange(-1150.,mid,15.),np.arange(mid,4400.,72.),np.arange(4400.,b+240.,240.)]).astype('f')
    x=wateraxis(-18000,18000,1400);y=wateraxis(-16000,24000,2200);X,Y=np.meshgrid(x,y)
    swell=.123*np.sin(Y*.123+X*.043+.67*np.sin(.068*X+.017*Y))+.157*np.sin(Y*.072-X*.032+.54*np.cos(X*.041))+.034*np.cos(.201*Y+.15*np.sin(.064*X))
    sea=grid(col,'Tidal Forth | wind chop and long swell',x,y,swell,sea_material())
    island=make_island(col,outline)
    make_settlement(col,z,shore,xs,ys,cover)
    bank['Elevation source']='Mapzen Terrain Tiles, AWS Open Data; high resolution zoom 13 blended into zoom 11. Modern relief.'
    bank['Shoreline source']='© OpenStreetMap contributors (ODbL), OpenMapTiles and OpenFreeMap; ocean polygon and land cover.'
    island['Shoreline source']='OSM way 319902276. Sea rocks and period masonry are interpreted.'
    return dict(water=sea,land=bank,island=island,sun=sun,collection=col)
