"""Distant Fife and Lothian using the terrain and coast fields packed into the first edition."""
from math import sin,cos,tau,pi
from random import Random
from bisect import bisect_right
import bpy
import numpy as np
from mathutils import Vector
from train.patina import Graph
from .ironwork import Mesh,make_material


NAME='Firth | fields, shelter belts, waterfront details'


class Land:
    def __init__(self,bank):
        mesh=bank.data;coords=np.empty(len(mesh.vertices)*3,'f');mesh.vertices.foreach_get('co',coords)
        xyz=coords.reshape(-1,3);self.x=np.unique(xyz[:,0]);self.y=np.unique(xyz[:,1])
        nx,ny=len(self.x),len(self.y)
        self.z=xyz[:,2].reshape(ny,nx)
        self.d=np.empty(nx*ny,'f');mesh.attributes['Shore metres'].data.foreach_get('value',self.d)
        self.d=self.d.reshape(ny,nx)
        self.woods=np.empty(nx*ny,'f');mesh.attributes['Woods'].data.foreach_get('value',self.woods)
        self.woods=self.woods.reshape(ny,nx)
    def get(self,x,y):
        i=min(len(self.x)-2,max(0,bisect_right(self.x,x)-1));j=min(len(self.y)-2,max(0,bisect_right(self.y,y)-1))
        u=(x-self.x[i])/(self.x[i+1]-self.x[i]);v=(y-self.y[j])/(self.y[j+1]-self.y[j])
        def interp(a):return (1-v)*((1-u)*a[j,i]+u*a[j,i+1])+v*((1-u)*a[j+1,i]+u*a[j+1,i+1])
        return float(interp(self.z)),float(interp(self.d)),float(self.woods[j,i])


def fields(bank):
    mat=bank.data.materials[0]
    g=Graph(mat,(.091,.104,.055),.92,0)
    g.bs.inputs['Specular IOR Level'].default_value=.18
    p=g.uv
    plane=g.node('ShaderNodeVectorRotate','Drumlin-aligned holdings');plane.rotation_type='Z_AXIS'
    g.connect(p,plane.inputs['Vector']);plane.inputs['Angle'].default_value=.37
    field=g.node('ShaderNodeTexVoronoi','Broad mixed pasture and stubble')
    field.voronoi_dimensions='2D';field.distance='CHEBYCHEV'
    g.connect(g.vector(plane.outputs['Vector'],(.64,1.15,1)),field.inputs['Vector'])
    field.inputs['Scale'].default_value=.009;field.inputs['Randomness'].default_value=.63
    colour=g.ramp(field.outputs['Color'],[(.10,(.036,.052,.034)),(.36,(.068,.086,.048)),(.54,(.132,.105,.054)),
            (.64,(.097,.118,.060)),(.76,(.147,.118,.076)),(.91,(.040,.066,.044))],'Ochre stubble and damp pasture')
    woods=g.node('ShaderNodeAttribute','Mapped stand mask');woods.attribute_name='Woods'
    dc=g.noise(p,.051,3,'Uneven slopes')
    wooded=g.ramp(dc,[(.16,(.044,.057,.047)),(.61,(.070,.085,.062)),(.8,(.09,.091,.065))],'Understory')
    col=g.mix(colour,wooded,woods.outputs['Fac'],'Pasture against woodland')
    edge=g.node('ShaderNodeTexVoronoi','Dark drystone and rough hedgerow margins')
    edge.voronoi_dimensions='2D';edge.feature='DISTANCE_TO_EDGE'
    g.connect(g.vector(plane.outputs['Vector'],(.64,1.15,1)),edge.inputs['Vector'])
    edge.inputs['Scale'].default_value=.009;edge.inputs['Randomness'].default_value=.63
    boundary=g.ramp(edge.outputs['Distance'],[(0,.85),(.016,.53),(.027,0)],'Field margin')
    col=g.mix(col,(.025,.034,.024,1),boundary,'Hedgerows and stone boundaries')
    heather=g.ramp(g.noise(p,.094,3.6,'Whin and bracken beds'),[(.32,0),(.72,.42)],'Heather')
    col=g.mix(col,(.063,.061,.038,1),heather,'Heather on fallow slopes')
    shore=g.node('ShaderNodeAttribute','Signed shore distance');shore.attribute_name='Shore metres'
    beach=g.ramp(shore.outputs['Fac'],[(0,(.082,.084,.073)),(1,(.079,.073,.062))],'Sand and cobbles')
    factor=g.math('DIVIDE',shore.outputs['Fac'],52.)
    a=g.ramp(factor,[(0,0),(.29,.23),(.76,1)],'Graded shore')
    col=g.mix(beach,col,a,'Salt grass behind the tidal shelf')
    g.connect(col,g.bs.inputs['Base Color']);g.bump(dc,.46,.36)
    cam=g.node('ShaderNodeCameraData','Kilometres of estuary air')
    f=g.ramp(g.math('DIVIDE',cam.outputs['View Distance'],9000),[(.015,.014),(.21,.09),(.50,.27),(.91,.53)],'Atmospheric scattering by range')
    air=g.node('ShaderNodeEmission','Soft marine air');air.inputs[0].default_value=(.26,.308,.333,1);air.inputs[1].default_value=.75
    mm=g.node('ShaderNodeMixShader','Aerial perspective');g.connect(f,mm.inputs[0]);g.connect(g.bs.outputs[0],mm.inputs[1]);g.connect(air.outputs[0],mm.inputs[2])
    out=next(n for n in g.tree.nodes if n.type=='OUTPUT_MATERIAL');g.connect(mm.outputs[0],out.inputs[0]);g.layout()


def crown(mesh,rng,x,y,z,r,depth,idx,tip=False):
    n=7
    verts=[];faces=[];a0=rng.random()*tau
    for k,(rscale,height) in enumerate(((.43,-.79),(.91,-.36),(.99,.13),(.70,.57),(.29,.85))):
        for q in range(n):
            a=a0+q*tau/n+(.29 if k%2 else 0)
            vs=r*rscale*rng.uniform(.85,1.16)
            verts.append((x+vs*cos(a),y+vs*sin(a)*.92,z+depth*(height+rng.uniform(-.10,.10))))
    verts.append((x+r*.07,y-r*.13,z+depth))
    for k in range(4):
        for j in range(n):
            w=k*n+j;q=k*n+(j+1)%n
            faces.extend([(w,q,q+n),(w,q+n,w+n)])
    faces.extend([(4*n+j,4*n+(j+1)%n,5*n) for j in range(n)])
    mesh.add(verts,faces,idx,True)


def new_woods(collection,land,housecentres):
    rng=Random(228182)
    leaves=[make_material('late winter crown '+str(i),tuple(c*.81 for c in col),col,.89,0,(1,1,1),.24) for i,col in enumerate(
       ((.040,.051,.042),(.056,.070,.050),(.070,.074,.055),(.070,.064,.046),(.082,.081,.067),(.056,.059,.047)))]
    leaves.append(make_material('bare branch bark',(.052,.045,.034),(.100,.085,.059),.93))
    mesh=Mesh();n=0
    # Existing surveyed mainland is immovable. Only occupy dry land, and clear the viaduct and roofs.
    def tree(x,y,h,r,treecolor):
        nonlocal n
        z,d,wood=land.get(x,y)
        if d<26 or z<1.3 or (abs(y)<37 and abs(x)<1650):return
        cell=(floorcell(x),floorcell(y))
        for i in (-1,0,1):
            for j in (-1,0,1):
                for hx,hy,rad in housecentres.get((cell[0]+i,cell[1]+j),()):
                    if (x-hx)**2+(y-hy)**2<(rad+.57*r)**2:return
        n+=1
        mat=max(0,min(5,treecolor+rng.choice((-1,0,0,0,1))))
        # Winding trunk with four asymmetric forks is visible between coarse branches in thin crowns.
        mesh.post(x,y,z,.15+.015*h,.068,h*.66,6,6,.82)
        for k in range(rng.choice((3,4,4,5))):
            ang=k*2.399+rng.uniform(-.61,.61)
            dx=r*rng.uniform(.25,.68)*cos(ang);dy=r*rng.uniform(.25,.68)*sin(ang)
            dz=h*rng.uniform(.53,.76)
            csz=r*rng.uniform(.55,.85)
            if k==0:dx*=.42;dy*=.42;dz+=h*.11
            crown(mesh,rng,x+dx,y+dy,z+dz,csz,h*rng.uniform(.22,.34),mat)
            if k<2:
                p1=Vector((x,y,z+h*.34));p2=Vector((x+dx,y+dy,z+dz));v=(p2-p1).normalized();u=v.orthogonal().normalized()*.085;w=v.cross(u)
                verts=[tuple(p+fac*(u*cos(j*tau/5)+w*sin(j*tau/5))) for p,fac in ((p1,1),(p2,.55)) for j in range(5)]
                mesh.add(verts,[(j,(j+1)%5,(j+1)%5+5,j+5) for j in range(5)],6)
    for _ in range(5100):
        x=rng.uniform(-3700,3100);y=rng.uniform(-1300,3900)
        if x>0 and y< -650:continue
        z,d,wood=land.get(x,y)
        if d<38 or z<1.4:continue
        close=abs(x)<2100 and abs(y)<2300
        wave=sin(x*.0109+.52*cos(y*.008))+cos(y*.0122+.63*sin(x*.0121))
        if rng.random() > (.53 if wood>.5 else .19 if wave>1.18 else .028):continue
        base=rng.randrange(6);h=rng.uniform(5.6,13.8);sp=rng.uniform(4.7,11)
        # Groups follow the landward edge of pastures rather than a scatter over water.
        length=rng.randint(3,12) if close else rng.randint(2,7);direction=rng.uniform(-.8,1.5)
        for j in range(length):
            v=j*sp;t=rng.gauss(0,sp*.61)
            dx=v*cos(direction)-t*sin(direction);dy=v*sin(direction)+t*cos(direction)
            hh=h*rng.uniform(.66,1.18);tree(x+dx,y+dy,hh,hh*rng.uniform(.32,.51),base)
    # Woods in adjoining field boundaries form long, connected silhouettes at eye level.
    # Bias these bands toward the facing southern slopes visible through the running rails.
    for _ in range(320):
        x=rng.uniform(-2350,-560) if rng.random()<.79 else rng.uniform(590,1800)
        y=rng.uniform(-1300,2150)
        z,d,wood=land.get(x,y)
        if not 48<d<920 or z<2.2:continue
        dx,dy=rng.choice(((.35,.88),(.42,.76),(.82,-.32),(.74,-.26)))
        count=rng.randint(14,35);step=rng.uniform(4.4,7.6)
        bend=rng.uniform(.01,.045);h=rng.uniform(6.6,13.1)
        for j in range(count):
            xx=x+j*step*dx;yy=y+j*step*dy+9*sin(j*bend)
            xx+=rng.uniform(-2.3,2.4);yy+=rng.uniform(-2.1,2.1)
            local_h=h*rng.uniform(.70,1.2)
            tree(xx,yy,local_h,local_h*rng.uniform(.36,.49),rng.choice((1,2,2,3)))
    ob=mesh.object(collection,'Mature hedges and shelter belts | grouped deciduous crowns',leaves)
    ob['Trees']=n
    return n


def floorcell(a):return int(a//32)


def houses(collection,obj):
    # Existing blocks have real roofs. Find their orthogonal facade plane in the packed mesh,
    # cut through that face and recess glass about 18cm; group light and shadow at gable and eaves.
    import bmesh
    mesh=obj.data
    source=list(mesh.materials)
    rim=make_material('weathered timber sashes',(.070,.071,.066),(.163,.159,.143),.77)
    sill=make_material('weathered stone sill',(.17,.16,.14),(.293,.277,.236),.91)
    soot=make_material('chimney pot',(.126,.071,.049),(.273,.158,.102),.86)
    shadowmat=make_material('window reveal',(.044,.047,.041),(.10,.101,.086),.91)
    allm=source+[rim,sill,soot,shadowmat]
    # Connected face groups can be recognized by a five-vertex gable + two roof quads.
    # Every house starts at the four-sided face in (+u,-v) order. Faces following the roof carry glass.
    faces=mesh.polygons;locs=[v.co.copy() for v in mesh.vertices];batch=Mesh();centres={};gone=[]
    ids=[p.index for p in faces if 0<=p.material_index<5 and len(p.vertices)==4 and p.index+5<len(faces) and faces[p.index+4].material_index in (5,6,7) and faces[p.index+5].material_index in (5,6,7) and len(faces[p.index+1].vertices)==5]
    for k,i in enumerate(ids):
        p=faces[i]
        a,b,_,d=[locs[v] for v in p.vertices]
        u=(b-a).normalized()
        v=Vector((-u.y,u.x,0));w=(b-a).length;d0=(locs[faces[i+2].vertices[1]]-a).dot(v)
        eave=d.z-a.z
        if d0<0:v=-v;d0=-d0
        if d0<3:continue
        c=a+u*w*.5+v*d0*.5
        centres.setdefault((floorcell(c.x),floorcell(c.y)),[]).append((c.x,c.y,max(w*.5,d0*.5)+.6))
        if not (-1830<c.x<1500 and -1700<c.y<860):continue
        # Remove exactly the old two large facade faces and their applied glass polys.
        gone.extend((i,i+2))
        last=ids[k+1] if k+1<len(ids) else len(faces)
        oldglass=[f for f in list(faces[i+6:last]) if f.material_index==8]
        gone.extend(f.index for f in oldglass)
        for sign in (-1,1):
            vv=-v if sign<0 else v
            origin=a if sign<0 else a+v*d0
            def pt(t,n,h):return tuple(origin+u*t+vv*n+Vector((0,0,h)))
            def rect(ua,ub,ha,hb,depth,m):
                batch.add([pt(ua,depth,ha),pt(ub,depth,ha),pt(ub,depth,hb),pt(ua,depth,hb)],[(0,1,2,3)],m)
            count=max(2,round(w/3));h=eave-2
            floors=max(1,round(h/3.1))
            rows=sorted([(2+(r+.55)*h/floors-.73,2+(r+.55)*h/floors+.73) for r in range(floors)])
            lefts=[(j+.5)*w/count-.52 for j in range(count)]
            z0=0
            for lo,hi in rows:
                rect(0,w,z0,lo,0,p.material_index);x0=0
                for ll in lefts:
                    rr=ll+1.04;rect(x0,ll,lo,hi,0,p.material_index)
                    rect(ll,rr,lo,hi,-.18,8)
                    corners=[(ll,lo),(rr,lo),(rr,hi),(ll,hi)]
                    for j,(uu,zz) in enumerate(corners):
                        uu2,zz2=corners[(j+1)%4]
                        batch.add([pt(uu,0,zz),pt(uu2,0,zz2),pt(uu2,-.18,zz2),pt(uu,-.18,zz)],[(0,1,2,3)],13)
                    rect(ll+.47,ll+.53,lo,hi,-.12,10);rect(ll,rr,lo+.71,lo+.77,-.13,10)
                    rect(ll-.09,rr+.09,lo-.105,lo+.025,.055,11)
                    x0=rr
                rect(x0,w,lo,hi,0,p.material_index);z0=hi
            rect(0,w,z0,eave,0,p.material_index)
            rect(-.16,w+.16,eave-.081,eave+.12,.14,5)
        for end in (-1,1):
            center=c+u*(w*.5-.88)*end
            zz=a.z+eave+d0*.43+.34+.825
            for n in (-1,1):
                pp=center+u*n*.27
                batch.post(pp.x,pp.y,zz,.141,.121,.58,12,9,.15)
                batch.post(pp.x,pp.y,zz+.51,.156,.155,.064,12,9)
    bm=bmesh.new();bm.from_mesh(mesh);bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm,geom=[bm.faces[i] for i in set(gone)],context='FACES');bm.to_mesh(mesh);bm.free()
    batch.object(collection,'Queensferry | recessed sash casements, eaves and chimney pots',allm)
    return centres


def refine_distant_banks(scene):
    group=bpy.data.collections.get(NAME)
    if group:return group
    group=bpy.data.collections.new(NAME);scene.collection.children.link(group)
    bank=bpy.data.objects['Surveyed land | Fife and Lothian']
    bank['Field study']='Reconstruction of near-view pasture and shelter belts on the retained surveyed Forth coast'
    fields(bank)
    # Replace the original pointy crowns with grouped, uneven foliage silhouettes.
    original=bpy.data.objects['Fife and Lothian | field-edge woods']
    original.hide_render=True;original.hide_viewport=True
    centres=houses(group,bpy.data.objects['Queensferry waterfront | slate roofs, stone walls and sash windows'])
    new_woods(group,Land(bank),centres)
    return group
