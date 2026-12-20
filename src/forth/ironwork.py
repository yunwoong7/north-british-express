"""North British express: permanent way and the foundations under the central tower.

Westhofen (1890), The Permanent Way, figs. 155–156; Bedplates, figs. 89–96;
The Circular Granite Piers. Rail section and transverse sleeper construction,
crown/neck elevations, five plate thicknesses, and 48 holding-down bolt holes
are from the text. Plate layout, exposed edges, surface condition and wear
are scene-scale reconstructions. All dimensions are in metres.
"""
from math import ceil, floor, pi, sin, cos, tau, exp
from random import Random

import bpy
from train.patina import Graph


NAME='Permanent way and granite pier details'
TRACKS=(-2.8175,-1.3825,1.3825,2.8175)
SHOULDER=(12+8/12)*.3048
NECK=SHOULDER+19*.0254
TOP=18*.3048
RADIUS=49*.3048/2
CROWN=RADIUS+.28


class Mesh:
    def __init__(self):
        self.v=[];self.f=[];self.ids=[];self.smooth=[]
    def add(self,v,faces,material,smooth=False):
        i=len(self.v);self.v.extend(v)
        for face in faces:
            self.f.append(tuple(i+j for j in face));self.ids.append(material);self.smooth.append(smooth)
    def box(self,xyz,dims,material):
        x,y,z=xyz;w,d,h=(q*.5 for q in dims)
        self.add([(x+u*w,y+v*d,z+t*h) for t in (-1,1) for v in (-1,1) for u in (-1,1)],
                 [(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)],material)
    def extrusion(self,points,offset,material):
        n=len(points)
        vs=points+[(x+offset[0],y+offset[1],z+offset[2]) for x,y,z in points]
        self.add(vs,[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],material)
    def post(self,x,y,z,r,top_r,h,material,n=10,angle=0):
        v=[(x+rad*cos(angle+a*tau/n),y+rad*sin(angle+a*tau/n),z+dz)
           for dz,rad in [(0,r),(h,top_r)] for a in range(n)]
        self.add(v,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[tuple(range(n,2*n))],material)
    def stud_y(self,x,y,z,r,side,material,n=7):
        v=[(x+r*k*cos(a*tau/n),y+side*h,z+r*k*sin(a*tau/n)) for h,k in ((0,1),(.007,.94),(.015,.75),(.020,.40)) for a in range(n)]
        self.add(v,[(i+n*j,(i+1)%n+n*j,(i+1)%n+n*(j+1),i+n*(j+1)) for j in range(3) for i in range(n)]+[tuple(range(3*n,4*n))],material,True)
    def object(self,collection,name,materials,frame=None):
        if not self.f:return None
        mesh=bpy.data.meshes.new(name);mesh.from_pydata(self.v,[],self.f)
        for m in materials:mesh.materials.append(m)
        mesh.polygons.foreach_set('material_index',self.ids);mesh.polygons.foreach_set('use_smooth',self.smooth)
        mesh.update()
        obj=bpy.data.objects.new(name,mesh);collection.objects.link(obj)
        if frame is not None:
            for f,hidden in ((1,False),(56,False),(57,True),(frame-1,True),(frame,False)):
                for prop in ('hide_viewport','hide_render'):
                    setattr(obj,prop,hidden);obj.keyframe_insert(prop,frame=f)
            obj['Erection frame']=frame
        return obj


def make_material(name,low,high,rough,metal=0,field=(1,1,1),scale=4):
    m=bpy.data.materials.new('Forth fittings | '+name)
    g=Graph(m,high,rough,metal)
    n=g.noise(g.vector(g.uv,field),scale,3,'Variation at the part surface',.20)
    g.connect(g.ramp(n,[(.15,low),(.80,high)],'Local colour'),g.bs.inputs['Base Color'])
    g.connect(g.ramp(n,[(.17,max(rough-.09,.1)),(.84,min(rough+.09,.97))],'Microscopic polish variation'),g.bs.inputs['Roughness'])
    g.bump(g.noise(g.uv,310,2,'Fine texture'),.00044,.33)
    g.layout();return m


def granite(mat,shade,dressed=False):
    g=Graph(mat,shade,.81,.035)
    coords=g.uv
    mineral=g.noise(coords,245,2.2,'Salt-and-pepper crystals')
    clots=g.noise(coords,22,3,'Quartz and mica aggregates')
    fabric=g.math('ADD',g.math('MULTIPLY',mineral,.70),g.math('MULTIPLY',clots,.30))
    col=g.ramp(fabric,[(.28,tuple(c*.31 for c in shade)),(.48,tuple(c*.83 for c in shade)),
                       (.62,tuple(c*1.17 for c in shade)),(.73,tuple(c*1.68 for c in shade))],'Granite constituents')
    znode=g.node('ShaderNodeSeparateXYZ','Elevation above high-water datum');g.connect(coords,znode.inputs[0])
    z=znode.outputs['Z']
    breakup=g.noise(g.vector(coords,(1.7,1.7,.51)),3.2,2.8,'Wave-washed upper edge')
    wave=g.math('ADD',g.math('MULTIPLY',breakup,1.04),.18)
    tide=g.math('MULTIPLY',g.math('SUBTRACT',wave,z),2.0)
    mask=g.ramp(tide,[(0,0),(.52,.32),(.93,.76)],'Growth and wetting in tidal band')
    g.connect(g.mix(col,(.018,.030,.019,1),mask,'Dark wet footing'),g.bs.inputs['Base Color'])
    g.connect(g.mix((.80,.80,.80,1),(.42,.42,.42,1),mask,'Wetness'),g.bs.inputs['Roughness'])
    tw=g.noise(coords,95 if dressed else 46,2,'Tooled stone grain')
    g.bump(g.math('ADD',g.math('MULTIPLY',clots,.44),g.math('MULTIPLY',tw,.56)),.003 if dressed else .012,.52)
    g.layout()


def palette():
    mats=[make_material('tarred trough',(.031,.031,.028),(.072,.073,.060),.72,.13,(.9,6.1,1.4)),
          make_material('oiled teak',(.055,.032,.014),(.159,.098,.052),.74,.012,(.30,18,14),4.2),
          make_material('iron oxide on trough angles',(.075,.038,.022),(.224,.088,.044),.65,.31),
          make_material('rail flange',(.096,.062,.040),(.211,.158,.104),.59,.61),
          make_material('worn rolled rail top',(.23,.229,.220),(.39,.40,.409),.24,.89,(.06,9,38)),
          make_material('bolt hardware',(.041,.039,.034),(.144,.138,.113),.49,.73),
          make_material('working lead and grease',(.033,.035,.033),(.071,.068,.061),.55,.57),
          make_material('lampblack on cast edges',(.053,.038,.029),(.124,.089,.059),.61,.39),
          make_material('oxide on bearing webs',(.190,.049,.026),(.259,.065,.032),.61,.27),
          make_material('quarry pale',(.1,.1,.1),(.2,.2,.2),.8),
          make_material('quarry mid-grey',(.1,.1,.1),(.2,.2,.2),.8),
          make_material('quarry silver',(.1,.1,.1),(.2,.2,.2),.8),
          make_material('Cornish coping',(.1,.1,.1),(.2,.2,.2),.8),
          make_material('sharp coal fragments',(.009,.010,.012),(.030,.033,.036),.45,.22),
          make_material('discarded clinker',(.026,.027,.024),(.066,.059,.044),.74,.08)]
    for idx,col in enumerate(((.229,.224,.213),(.181,.179,.174),(.270,.270,.257),(.280,.278,.265)),9):granite(mats[idx],col,idx==12)
    return mats


def rail_section(batch,x0,x1,y):
    # Approximate section 156 with a continuous hollow along the underside; rail top Z=48.0.
    # The flange is 8 3/8 in broad, the head 2 1/4 in. Only the tire-polished top is bright.
    points=[(-.106,47.906),(-.105,47.917),(-.064,47.921),(-.037,47.926),(-.030,47.939),
        (-.0285,47.985),(-.024,47.995),(-.013,47.999),(0,48.),(.013,47.999),(.024,47.995),
        (.0285,47.985),(.030,47.939),(.037,47.926),(.064,47.921),(.105,47.917),(.106,47.906),
        (.019,47.906),(.013,47.950),(0,47.954),(-.013,47.950),(-.019,47.906)]
    n=len(points);v=[(x,y+q,z) for x in (x0,x1) for q,z in points]
    for i in range(n):
        j=(i+1)%n
        batch.add([v[i],v[j],v[n+j],v[n+i]],[(0,1,2,3)],4 if 5<=i<=10 else 3)
    batch.add(v,[tuple(range(n)),tuple(reversed(range(n,2*n)))],3)


def rails(batch,lo,hi,rng):
    for index,y in enumerate(TRACKS):
        # Practical rail stock and sleeper stock are divisible by the 2 ft 8 in cross-block pitch.
        pitch=.8128
        joints=[n*pitch*12+index*.54 for n in range(floor(lo/pitch/12)-2,ceil(hi/pitch/12)+2)]
        for edge,nxt in zip(joints,joints[1:]):
            if nxt<=lo or edge>=hi:continue
            a=max(lo,edge+.0032);b=min(hi,nxt-.0032)
            if b>a:rail_section(batch,a,b,y)
        for edge in joints:
            if lo+.29<edge<hi-.29:
                batch.box((edge,y,47.902),(.54,.194,.018),3)
                batch.box((edge,y,47.929),(.50,.022,.047),3)
                for dx in (-.18,.18):
                    for dy in (-.075,.075):
                        batch.post(edge+dx,y+dy,47.922,.018,.018,.013,5,6)
        for side in (-1,1):
            # Side lip: a vertical plate with a rolled horizontal angle edging, the slope drains outward.
            batch.box(((lo+hi)/2,y+side*.2045,47.84),(hi-lo,.014,.202),2)
            batch.box(((lo+hi)/2,y+side*.220,47.94),(hi-lo,.045,.014),2)
        for i in range(floor(lo/pitch/8)-1,ceil(hi/pitch/8)+1):
            a=max(lo,i*pitch*8+.003);b=min(hi,(i+1)*pitch*8-.003)
            if b>a:batch.box(((a+b)*.5,y,47.851),(b-a,.310,.106),1)
        for i in range(ceil(lo/pitch),ceil(hi/pitch)):
            x=i*pitch
            if x < lo+.048 or x > hi-.048:continue
            for side in (-1,1):
                batch.post(x,y+side*.079,47.922,.020,.020,.004,6,12)
                batch.post(x,y+side*.079,47.926,.017,.017,.0135,5,6,.31*i)
                if i%2==0:
                    batch.box((x,y+side*.174,47.875),(.089,.031,.048),1)
    # Sealed floor and retained cinders. Asphalt mixtures occupy the spaces between troughs.
    for a,b in ((-3.43,-3.04),(-2.60,-1.60),(-1.171,1.171),(1.60,2.60),(3.04,3.43)):
        batch.box(((lo+hi)*.5,(a+b)*.5,47.533),(hi-lo,b-a,.026),0)
    for _ in range(int((hi-lo)*19)):
        x=rng.uniform(lo,hi)
        center=rng.choice(TRACKS)
        y=center+rng.choice((-1,1))*rng.uniform(.237,.38)
        if not any(a<y<b for a,b in ((-3.43,-3.04),(-2.60,-1.60),(-1.171,1.171),(1.60,2.60),(3.04,3.43))):continue
        z=47.548;r=rng.uniform(.005,.025)
        if rng.random()<.06:r*=1.45
        ph=rng.uniform(0,tau)
        verts=[(x+r*cos(ph+t*tau/5),y+.68*r*sin(ph+t*tau/5),z+r*rng.uniform(-.07,.10)) for t in range(5)]
        verts.append((x+.22*r,y+.1*r,z+.76*r));batch.add(verts,[(i,(i+1)%5,5) for i in range(5)],rng.choice((13,13,14)))


def rebuild_rails(group,collection,mats):
    # Each original rail, clip and timber component comprised standalone polygons within its host.
    # Remove only the four bands around the original rail axes in a photographed deck span.
    # The surrounding carriageway, walkways, tubular structure and erection keys remain untouched.
    import bmesh
    bounds=[]
    for host in list(group.objects):
        if host.type!='MESH' or not ('Inchgarvie' in host.name and ('tower course 2' in host.name or 'arm · panel' in host.name)):continue
        ix=host.data.materials.find('Forth Bridge · polished rail heads')
        if ix<0:continue
        heads=[p for p in host.data.polygons if p.material_index==ix and abs(p.center.z-48)<.005]
        if not heads:continue
        xs=[host.data.vertices[v].co.x for p in heads for v in p.vertices]
        lo,hi=min(xs),max(xs)
        if hi<-155 or lo>160:continue
        bm=bmesh.new();bm.from_mesh(host.data)
        kill=[]
        editable={idx for idx,m in enumerate(host.data.materials) if m.name in (
            'Forth Bridge · polished rail heads','Forth Bridge · permanent way and walkways',
            'Forth Bridge · rail web oxide','Forth Bridge · bedplate steel')}
        for vert in bm.verts:
            x,y,z=vert.co
            if 47.50 < z <= 48.006 and min(abs(y-t) for t in TRACKS)<.220 and lo-.01<x<hi+.01:
                # Only rail/teak, clips and web mesh vertices, never the continuous deck plate.
                if all(face.material_index in editable for face in vert.link_faces):
                    kill.append(vert)
        bmesh.ops.delete(bm,geom=kill,context='VERTS');bm.to_mesh(host.data);bm.free()
        batch=Mesh();rails(batch,lo,hi,Random(round(lo*422)))
        batch.object(collection,'Longitudinal teak, bridge rails and joints | '+host.name,mats,int(host['Erection frame']))
        bounds.append((round(lo,2),round(hi,2)))
    return bounds


def ashlar(batch,x,y,rng):
    # Fixed backing and original joints are hidden by the new cut borders only on outer surfaces.
    # Each block has a smooth dressed margin, then a recessed offset and a rock-faced boss.
    base=-18*.3048;weights=[21-5*i/18 for i in range(19)];z=base
    for row,w in enumerate(weights):
        low=z;z+=(SHOULDER-base)*w/sum(weights)
        if z < -.48:continue
        cnt=24 if row%2==0 else 30
        start=(row%4)*.037
        for i in range(cnt):
            mat=rng.choice((9,10,9,11,9,10))
            a=start+tau*i/cnt+.00040;b=start+tau*(i+1)/cnt-.00040
            v=[];faces=[]
            for k in range(7):
                ht=low+.003+(z-low-.006)*k/6
                R=RADIUS+(SHOULDER-ht)/10.5
                for j in range(12):
                    t=a+(b-a)*j/11
                    is_edge=k in (0,6) or j in (0,11)
                    rand=rng.random()
                    proj=.034 if is_edge else .055+.021*rand+.012*sin(j*.67+k*.9)+.013*cos(k*.77+j*.32)
                    v.append((x+(R+proj)*cos(t),y+(R+proj)*sin(t),ht))
            for k in range(6):
                for j in range(11):
                    n=k*12+j
                    faces.extend([(n,n+1,n+13),(n,n+13,n+12)])
            batch.add(v,faces,mat)
    # Rounded coping cut from individually bedded stone with staggered radial joints.
    for z0,z1,r0,r1,rows in [(SHOULDER,NECK,RADIUS+.128,RADIUS+.10,23),(NECK,TOP,RADIUS+.30,RADIUS+.132,27)]:
        for j in range(rows):
            knots=[(0,r0),(.06,r0+.019),(.85,max(r0,r1)+.018),(1,r1)]
            for n,(a,b) in enumerate(zip(knots,knots[1:])):
                v=[];faces=[];ac=(j+.5*(rows%2))*(tau/rows)
                for t,rad in (a,b):
                    for q in range(7):
                        an=ac+.00045+(tau/rows-.0009)*q/6
                        v.append((x+rad*cos(an),y+rad*sin(an),z0+.002+(z1-z0-.004)*t))
                for q in range(6):faces.append((q,q+1,q+8,q+7))
                batch.add(v,faces,12)
    # Dress the visible sloping pier crown with angular header stones surrounding the steelwork.
    for j in range(32):
        a=tau*j/32+.00052;b=tau*(j+1)/32-.00052
        for r1,r2 in ((3.18,5.58),(5.59,RADIUS+.105)):
            v=[];faces=[]
            for r in (r1,r2):
                for k in range(5):
                    ang=a+(b-a)*k/4
                    v.append((x+r*cos(ang),y+r*sin(ang),TOP+.026+.013*(1-r/7.8)))
            batch.add(v,[(i,i+5,i+6,i+1) for i in range(4)],12)


def bearings(batch,x,y,e):
    center=x+e*.48
    z=TOP+.052
    for i,(thick,m) in enumerate(((.019,7),(.03175,6),(.0254,7),(.0254,6),(.0127,7))):
        batch.box((center,y,z+thick/2),(11.28-.010*(i%2),5.182-.008*(i%2),thick),m);z+=thick
    z+=.014
    batch.box((center,y,z+.0375),(10.94,4.94,.075),6)
    for band in range(11):
        xx=center-5+band
        for side in (-1,1):
            batch.box((xx,y+side*1.87,z+.218),(.041,.99,.285),8)
    for yy in (-2.08,-1.61,-1.12,1.12,1.61,2.08):
        batch.box((center,y+yy,z+.245),(10.69,.027,.39),8)
        batch.box((center,y+yy,z+.411),(10.69,.122,.071),7)
    # Profile follows the box-skewback into each bottom chord, including the 5 ft eccentricity.
    # Its sloping ends finish embedded in the original rounded members.
    outline=[(-5.03,.44),(5.12,.44),(5.32,.60),(5.00,.82),(3.40,1.22),
             (2.32,1.75),(1.80,2.37),(-1.50,2.37),(-1.96,1.84),(-2.85,1.29),(-4.88,.93)]
    for side in (-1,1):
        yy=y+side*2.49
        points=[(center+e*dx,yy,z+dz) for dx,dz in outline]
        batch.extrusion(points,(0,side*.035,0),8)
        for dx in (-4.24,-3.30,-2.40,-1.55,-.67,.20,1.09,1.94,2.82,3.70,4.57):
            ht= .86 if abs(dx)>3.3 else 1.17 if abs(dx)>2.35 else 1.62 if abs(dx)>1.7 else 2.18
            sx=center+dx*e
            batch.box((sx,yy+side*.059,z+(.52+ht)/2),(.058,.086,ht-.52),8)
            batch.box((sx,yy+side*.102,z+(.52+ht)/2),(.098,.034,ht-.52),8)
        for i in range(54):
            xx=-4.84+i*.179
            batch.stud_y(center+e*xx,yy+side*.036,z+.516,.033,side,7)
            if abs(xx-.16)<2.02:
                batch.stud_y(center+e*xx,yy+side*.036,z+.80,.031,side,8)
        for xx in [-4.52,-3.73,-2.92,-2.15,-1.38,-.64,.11,.89,1.71,2.52,3.30,4.10,4.83]:
            height=1.1 if abs(xx)>3.25 else 1.46 if abs(xx)>2.32 else 2.1
            for j in range(ceil((height-.59)/.156)):
                batch.stud_y(center+e*xx,yy+side*.042,z+.62+j*.156,.030,side,7)
    for yy in [-2.36,-1.28,1.28,2.36]:
        for i in range(12):
            xx=center-4.975+i*.897
            # Square washers and heavy holding-down nuts around three-inch shanks.
            zz=z+.084
            batch.box((xx,y+yy,zz),(.241,.233,.028),6)
            batch.post(xx,y+yy,zz+.014,.096,.095,.072,5,6,.3)
            batch.post(xx,y+yy,zz+.086,.043,.043,.021,6,16)



def clear_first_edition_base(group):
    # The old grey rectangle and conical pedestal stand well beyond the bolted
    # bed. Remove those disconnected components from the batched course, retaining
    # everything used by the actual circular members and their temporary staging.
    import bmesh
    host=group.objects.get('Inchgarvie · tower course 1')
    bm=bmesh.new();bm.from_mesh(host.data)
    kill=set()
    for v in bm.verts:
        x,y,z=v.co
        if 5.47<z<6.55 and abs(abs(x)-39.624)<3.32 and abs(abs(y)-18.288)<2.92:
            for face in v.link_faces:
                mat=host.data.materials[face.material_index].name
                if mat in ('Forth Bridge · cut masonry coping','Forth Bridge · bedplate steel'):
                    kill.update(face.verts)
                elif mat=='Forth Bridge · iron-oxide topcoat' and abs(z-6.22)<.015:
                    kill.update(face.verts)
    bmesh.ops.delete(bm,geom=list(kill),context='VERTS')
    bm.to_mesh(host.data);bm.free()

def build_ironwork(scene):
    existing=bpy.data.collections.get(NAME)
    if existing:return existing
    group=bpy.data.collections['Forth Bridge · steelwork and permanent way']
    detail=bpy.data.collections.new(NAME);scene.collection.children.link(detail)
    mats=palette()
    clear_first_edition_base(group)
    bounds=rebuild_rails(group,detail,mats)
    if not bounds:raise ValueError('Missing permanent way')
    detail['Photo track intervals']=str(sorted(bounds))
    masonry=Mesh();shoe=Mesh()
    for e in (-1,1):
        for side in (-1,1):
            x,y=e*(39.624+1.524),side*18.288
            ashlar(masonry,x,y,Random(108+e*2+side))
            bearings(shoe,e*39.624,y,e)
    masonry.object(detail,'Inchgarvie | rock-faced Aberdeen ashlar and dressed Cornish coping',mats)
    shoe.object(detail,'Inchgarvie | lower bearing bed, ribbed skewback and holding-down bolts',mats,60)
    detail['Sources']='Westhofen (1890), The Permanent Way, figs. 155–156; Bedplates, figs. 89–96; The Circular Granite Piers.'
    scene.frame_set(scene.frame_current)
    return detail
