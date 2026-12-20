"""Forth Bridge detail pass. Crew, valve gear and moving volumetric exhaust.

All dimensions are engine-local metres; the railway's train root supplies travel.
The crew pose, valve activity and plume are staged, not a simulation of the 1890 run.
"""
from math import cos, radians, sin, tau, pi
from pathlib import Path
from random import Random
from functools import lru_cache
import json
import gzip
import bpy
import bmesh
from mathutils import Vector


def linear_keys(owner):
    anim = owner.animation_data
    if anim and anim.action:
        for layer in anim.action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for curve in bag.fcurves:
                        for point in curve.keyframe_points:
                            point.interpolation = 'CONSTANT' if curve.data_path.startswith('hide_') else 'LINEAR'


def visibility(item):
    first=int(bpy.context.scene.get("Train first frame",145))
    for f, value in ((1, True), (first-1, True), (first, False)):
        for key in ('hide_render','hide_viewport'):
            setattr(item,key,value)
            item.keyframe_insert(data_path=key, frame=f)
    linear_keys(item)


class Parts:
    def __init__(self):
        self.verts=[]; self.faces=[]; self.mats=[]; self.ids=[]; self.soft=[]

    def add(self, points, faces, m, smooth=False):
        off=len(self.verts)
        self.verts.extend(tuple(v) for v in points)
        if m not in self.mats:self.mats.append(m)
        mi=self.mats.index(m)
        for face in faces:
            self.faces.append(tuple(j+off for j in face)); self.ids.append(mi);self.soft.append(smooth)

    def rings(self, rows, m, sides=20, smooth=True):
        # Elliptical horizontal contours. rows are (x,y,z,fore radius,lateral radius).
        v=[(x+a*cos(tau*i/sides),y+b*sin(tau*i/sides),z) for x,y,z,a,b in rows for i in range(sides)]
        f=[(j*sides+i,j*sides+(i+1)%sides,(j+1)*sides+(i+1)%sides,(j+1)*sides+i)
           for j in range(len(rows)-1) for i in range(sides)]
        self.add(v,f,m,smooth)
        n=len(v)
        self.add(v,[tuple(reversed(range(sides))),tuple(range(n-sides,n))],m,False)

    def ball(self,c,r,m,n=16):
        x,y,z=c; rx,ry,rz=r
        rings=[]
        for j in range(9):
            a=-1.565+j*3.13/8
            rings.append((x,y,z+rz*sin(a),rx*cos(a),ry*cos(a)))
        self.rings(rings,m,n)

    def tube(self,a,b,r,m,r2=None,n=12):
        a,b=Vector(a),Vector(b)
        tangent=(b-a).normalized()
        u=tangent.orthogonal().normalized();v=tangent.cross(u).normalized()
        vs=[c+(cos(tau*i/n)*u+sin(tau*i/n)*v)*radius for c,radius in ((a,r),(b,r if r2 is None else r2)) for i in range(n)]
        self.add(vs,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],m,True)
        self.add(vs,[tuple(reversed(range(n))),tuple(range(n,2*n))],m,False)

    def path(self,points,r,m,n=9):
        for a,b in zip(points,points[1:]):self.tube(a,b,r,m,n=n)
        for point in points[1:-1]:self.ball(point,(r,r,r),m,n)

    def patch(self,points,m):
        self.add(points,[tuple(range(len(points)))],m)

    def object(self,name,group,parent):
        me=bpy.data.meshes.new(name); me.from_pydata(self.verts,[],self.faces)
        for m in self.mats:me.materials.append(m)
        me.polygons.foreach_set('material_index',self.ids)
        me.polygons.foreach_set('use_smooth',self.soft)
        me.update()
        ob=bpy.data.objects.new(name,me);group.objects.link(ob);ob.parent=parent
        visibility(ob)
        return ob


def surface(name,rgb,rough=.7,metal=0.):
    mat=bpy.data.materials.new('Footplate | '+name);mat.diffuse_color=(*rgb,1);mat.use_nodes=True
    p=mat.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value=(*rgb,1);p.inputs['Roughness'].default_value=rough
    p.inputs['Metallic'].default_value=metal
    return mat


def fabric_and_skin(materials):
    for key in ('serge','fireman coat','folds','trousers','cap','skin','sooted skin','brows'):
        m=materials[key];t=m.node_tree.nodes;links=m.node_tree.links
        p=t['Principled BSDF'];base=tuple(p.inputs['Base Color'].default_value)[:3]
        skin=key in ('skin','sooted skin');hair=key=='brows'
        coord=t.new('ShaderNodeTexCoord')
        coarse=t.new('ShaderNodeTexNoise');coarse.inputs['Scale'].default_value=26 if skin else 18
        coarse.inputs['Detail'].default_value=3.2;coarse.inputs['Roughness'].default_value=.66
        links.new(coord.outputs['Object'],coarse.inputs['Vector'])
        ramp=t.new('ShaderNodeValToRGB')
        left,right=ramp.color_ramp.elements;left.position=.23;right.position=.79
        left.color=(*(a*(.76 if skin else .72) for a in base),1)
        right.color=(*(min(1,a*1.12) for a in base),1)
        links.new(coarse.outputs['Fac'],ramp.inputs[0]);links.new(ramp.outputs[0],p.inputs['Base Color'])
        fine=t.new('ShaderNodeTexNoise');fine.inputs['Scale'].default_value=850 if skin else 474;fine.inputs['Detail'].default_value=1.9
        links.new(coord.outputs['Object'],fine.inputs['Vector'])
        grain=t.new('ShaderNodeBump');grain.inputs['Distance'].default_value=.00021 if skin else .00048
        grain.inputs['Strength'].default_value=.22 if skin else .32
        links.new(fine.outputs['Fac'],grain.inputs['Height']);links.new(grain.outputs[0],p.inputs['Normal'])
        if not (skin or hair):
            p.inputs['Sheen Weight'].default_value=.24
            p.inputs['Sheen Roughness'].default_value=.74
        if skin:
            p.inputs['Subsurface Weight'].default_value=.14
            p.inputs['Subsurface Scale'].default_value=.0027
            p.inputs['Subsurface Radius'].default_value=(1.,.43,.25)


def clothing():
    return {k:surface(k,c,r,m) for k,c,r,m in [
        ('serge',(.022,.034,.046),.84,0),('folds',(.043,.052,.057),.76,0),
        ('fireman coat',(.07,.059,.044),.87,0),('trousers',(.029,.033,.035),.86,0),
        ('boots',(.022,.015,.012),.52,0),('linen',(.31,.294,.238),.87,0),
        ('scarf',(.139,.059,.031),.89,0),('cap',(.027,.030,.033),.84,0),
        ('visor',(.025,.022,.018),.51,0),('skin',(.32,.181,.107),.67,0),
        ('skin shade',(.213,.111,.065),.79,0),('brows',(.043,.029,.024),.80,0),
        ('sooted skin',(.243,.139,.081),.72,0),('stubble',(.214,.128,.087),.77,0),('lips',(.242,.111,.095),.69,0),
        ('eyes',(.416,.369,.322),.39,0),('brass',(.31,.192,.068),.38,.64),
        ('oily iron',(.045,.041,.036),.52,.66),('copper',(.237,.095,.032),.44,.61),
        ('chipped handle',(.159,.094,.049),.72,0)]}


def remove_old_staff(body):
    targets=set()
    for x,y in [(-2.96,-.68),(-3.37,.64)]:
        for n,rings in [(13,[(1.61,.12),(2.22,.145),(2.34,.213),(2.71,.194),(2.85,.09)]),
                        (14,[(2.83,.081),(2.88,.121),(3.045,.126),(3.10,.092)]),
                        (16,[(3.053,.158),(3.079,.154),(3.117,.117),(3.149,.086),(3.149,0)])]:
            for z,r in rings:
                for i in range(n):
                    targets.add(tuple(round(v,4) for v in (x+r*cos(tau*i/n),y+r*sin(tau*i/n),z)))
    bm=bmesh.new();bm.from_mesh(body.data)
    selected=[v for v in bm.verts if tuple(round(u,4) for u in v.co) in targets]
    if selected:
        bmesh.ops.delete(bm,geom=selected,context='VERTS')
        bm.to_mesh(body.data);body.data.update()
    bm.free()


@lru_cache(maxsize=1)
def portrait():
    source = Path(__file__).resolve().parents[2] / 'assets' / 'crew' / 'crew_head.json.gz'
    with gzip.open(source,'rt') as src:
        return json.load(src)


def barber_mesh(p,morph,m,fireman):
    # Fine contours independently follow the sculpt; the nape and temples taper continuously.
    from mathutils.bvhtree import BVHTree
    h=portrait();v=h['v'];faces=h['f']
    bvh=BVHTree.FromPolygons(v,faces)
    count=108;rows=13;vs=[];ff=[]
    for i in range(count):
        ang=tau*i/count
        front=cos(ang);side=abs(sin(ang))
        boundary=7.04+.84*front+.18*front**2
        if front>0:
            boundary-=.24*side**5
        boundary+=.038*sin(10*ang+.4)+.018*sin(25*ang+1.1)
        if fireman:boundary+=.11
        for j in range(rows):
            u=j/(rows-1);height=boundary+(8.37-boundary)*u
            # The sculpt looks towards positive OBJ Z, with OBJ X running ear-to-ear.
            source=Vector((2.4*sin(ang),height,.54+2.4*cos(ang)))
            direction=Vector((-sin(ang),0,-cos(ang)))
            pt,norm,face,dist=bvh.ray_cast(source,direction,4.)
            if pt is None:pt=Vector((.05*sin(ang),height,.60+.05*cos(ang)))
            else:pt+=norm*.009
            vs.append(morph(*pt))
    for i in range(count):
        for j in range(rows-1):
            a=i*rows+j;b=((i+1)%count)*rows+j
            ff.append((a,b,b+1,a+1))
    p.add(vs,ff,m['brows'],True)


def head_and_cap(p,x,y,z,yaw,m,fireman=False):
    # Head surface derived from MakeHuman community HM08 base.obj, CC0 (Sept 2020).
    # Original copyright holders: Data Collection AB, Joel Palmius and Jonas Hauquier.
    # https://github.com/makehumancommunity/makehuman/blob/master/makehuman/data/3dobjs/base.obj
    # Crew share the CC0 base with distinct jaw width, faces, hair and cap geometry.
    ca,sa=cos(yaw),sin(yaw)
    def point(a,b,c):
        return (x+ca*a-sa*b,y+sa*a+ca*b,z+c)
    scale=.105 if fireman else .112
    def morph(a,h,b):
        narrow=.97 if fireman else 1.05
        if not fireman and h<6.97:
            narrow+=.095*max(0,1-abs(h-6.60)/.43)
        depth=(b-.54)*scale*(1.015 if fireman else 1.055)
        if fireman:depth+=.004*max(0,1-abs(h-6.9)/.5)
        return point(depth,a*scale*narrow,(h-5.89)*.111)
    head=portrait()
    verts=[morph(*v) for v in head['v']]
    materials=[m['skin'] if not fireman else m['sooted skin'],m['brows'],m['stubble'],m['lips']]
    for i,mat in enumerate(materials):
        # All four groups share one vertex set to keep normal continuity at the hairline.
        if mat not in p.mats:p.mats.append(mat)
    off=len(p.verts);p.verts.extend(verts)
    for face,mi in zip(head['f'],head['m']):
        if mi==1 and sum(head['v'][i][2] for i in face)/len(face)<1.34:
            mi=0
        p.faces.append(tuple(i+off for i in face));p.ids.append(p.mats.index(materials[mi]));p.soft.append(True)
    for sign in (-1,1):
        q=morph(sign*.308,7.284,1.245)
        p.ball(q,(.0155,.0155,.0155),m['eyes'],18)
        c=Vector(q)+Vector((ca,sa,0))*.0142
        p.tube(c,c+Vector((ca,sa,0))*.001,.0061,m['brows'],n=14)
        if not fireman:
            # A trimmed dark moustache follows the curvature of the upper lip.
            q1=morph(sign*.025,6.72,1.54);q2=morph(sign*.13,6.715,1.535)
            q3=morph(sign*.225,6.67,1.505)
            p.tube(q1,q2,.0055,m['brows'],.0066)
            p.tube(q2,q3,.0066,m['brows'],.0038)
    barber_mesh(p,morph,m,fireman)
    capz=.202 if fireman else .209
    cx=-.006
    def caprow(h,rx,ry,shift=0):
        return [point(cx+shift+rx*cos(tau*i/36),ry*sin(tau*i/36),h+.012*cos(tau*i/36)) for i in range(36)]
    layers=[caprow(capz,.111,.087),caprow(capz+.008,.112,.088),caprow(capz+.021,.113,.090),
            caprow(capz+.037,.122,.104,-.006),caprow(capz+.056,.123,.104,-.013),
            caprow(capz+.072,.108,.095,-.021),caprow(capz+.082,.078,.073,-.022),caprow(capz+.088,.003,.003,-.023)]
    n=36;v=[q for row in layers for q in row]
    for j in range(len(layers)-1):
        # One sewn-in band, softer crown, and radial seam lines over the cap.
        p.add(v,[(j*n+k,j*n+(k+1)%n,(j+1)*n+(k+1)%n,(j+1)*n+k) for k in range(n)],
              m['visor'] if j<2 else m['cap'],True)
    for i in (1,6,12,18,24,30,35):
        p.path([layers[j][i] for j in range(3,7)],.0018,m['folds'],6)
    vs=[point(.061,.078,capz+.011),point(.121,.065,capz+.010),point(.148,.036,capz+.004),
        point(.151,0,capz+.002),point(.145,-.047,capz+.008),point(.113,-.077,capz+.010),
        point(.052,-.083,capz+.013)]
    p.patch(vs,m['visor'])


def sleeve(p,start,elbow,wrist,coat):
    p0,p1,p2=map(Vector,(start,elbow,wrist))
    along=p2-p0
    reference=along.normalized().cross(Vector((0,0,1)))
    if reference.length<.1:reference=along.normalized().cross(Vector((0,1,0)))
    reference.normalize()
    path=[(.00,.023),(.035,.068),(.09,.097),(.17,.096),(.26,.086),(.34,.078),
          (.41,.075),(.45,.082),(.49,.077),(.52,.072),(.55,.079),(.59,.071),
          (.65,.073),(.72,.071),(.79,.067),(.86,.064),(.91,.057),(.945,.059),(1.,.050)]
    n=22;vs=[]
    for i,(t,r) in enumerate(path):
        center=p0.lerp(p1,t*2) if t<.5 else p1.lerp(p2,t*2-1)
        if t<=.34:axis=(p1-p0).normalized()
        elif t>=.65:axis=(p2-p1).normalized()
        else:axis=(p1-p0).normalized().lerp((p2-p1).normalized(),(t-.34)/.31).normalized()
        u=reference-axis*reference.dot(axis);u.normalize();v=axis.cross(u).normalized()
        for j in range(n):
            a=tau*j/n
            fold=.056*sin(3*a+t*7)+.059*cos(5*a-t*3.5)
            fold+=.09*sin(2*a+t*15)*max(0,1-abs(t-.53)*4)
            rr=r*(1+fold)
            vs.append(center+rr*(u*cos(a)+v*sin(a)))
    p.add(vs,[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j)
              for i in range(len(path)-1) for j in range(n)],coat,True)


def tailored_body(p,coat):
    rows=[(-.015,0,-.048,.145,.193),(-.008,.001,-.022,.153,.201),
          (-.007,.002,.002,.158,.203),(-.011,0,.039,.157,.196),(-.006,.005,.092,.151,.190),
          (-.007,.005,.134,.149,.177),(.002,-.002,.149,.154,.177),
          (.004,-.002,.168,.147,.174),(.011,-.004,.181,.139,.168),
          (.016,-.007,.212,.143,.179),(.020,-.015,.232,.143,.187),
          (.027,-.021,.264,.145,.198),(.033,-.028,.303,.157,.205),
          (.041,-.032,.342,.152,.213),(.045,-.036,.384,.145,.209),(.048,-.029,.411,.138,.207),
          (.049,-.022,.435,.131,.179),(.055,-.014,.456,.114,.153),
          (.061,-.018,.483,.079,.096)]
    vs=[];n=32
    for i,(x,y,z,rx,ry) in enumerate(rows):
        z01=(z+.05)/.54
        for j in range(n):
            a=tau*j/n
            drape=(.0065*cos(7*a+1.3*z01)+.004*sin(11*a-2.8*z01))*(.3+.7*(1-z01))
            drape+=.0066*sin(a*3-z01*8.)*max(0,1-abs(z01-.36)*3)
            taper=1-(abs(cos(a))*.07)
            vs.append((x+(rx+drape)*cos(a),y+(ry+drape)*sin(a),z+(.012*sin(a*2+.4)+.007*sin(a*4+z01*1.1))*taper))
    p.add(vs,[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j)
               for i in range(len(rows)-1) for j in range(n)],coat,True)


def arm(p,start,elbow,wrist,hand,coat,m):
    sleeve(p,start,elbow,wrist,coat)
    u=Vector(wrist);v=Vector(hand)
    p.tube(u,u.lerp(v,.28),.054,m['folds'],.049,16)
    p.tube(u.lerp(v,.24),v,.046,m['skin'],.038)
    p.ball(v,(.044,.033,.032),m['skin'])
    for i in range(4):
        hx,hy,hz=v.x+.02,v.y+(i-1.5)*.013,v.z-.004
        mid=(hx+.029-.003*abs(i-1),hy,hz-.006-.002*(i-1))
        tip=(hx+.035-.003*abs(i-1),hy-.002,hz-.025)
        p.tube((hx,hy,hz),mid,.0092,m['skin'],.008,9);p.tube(mid,tip,.008,m['skin'],.0065,8)
    p.tube((v.x-.007,v.y-.027,v.z+.002),(v.x+.027,v.y-.035,v.z-.012),.012,m['skin'],.009,10)


def member(group,root,m,fireman):
    bx,by=(-3.33,.49) if fireman else (-3.26,-.91)
    floor=1.598;pelvis=2.40 if fireman else 2.44
    lower=Parts()
    for s in (-1,1):
        foot=(bx+.035*s,by+.115*s,floor+.045)
        lower.ball((foot[0]+.036,foot[1],foot[2]),(.149,.071,.053),m['boots'])
        ankle=(foot[0]-.020,foot[1],floor+.106)
        knee=(bx+(.075 if fireman else .008),by+s*.104,floor+.435)
        upper=(bx-.022,by+s*.088,pelvis+.022)
        lower.tube(ankle,knee,.077,m['trousers'],.094)
        lower.tube(knee,upper,.091,m['trousers'],.111)
    lower.object('Fireman · boots and trousers' if fireman else 'Driver · boots and trousers',group,root)
    p=Parts();coat=m['fireman coat' if fireman else 'serge']
    shoulder=.425
    tailored_body(p,coat)
    # Stand collar and shoulder seam catch a narrow grazed highlight in the cab portrait.
    p.rings([(.059,-.014,.437,.099,.112),(.063,-.014,.449,.102,.113),(.074,-.012,.49,.083,.098)],m['folds'])
    for sign in (-1,1):
        p.path([(.012,sign*.112-.020,.449),(-.028,sign*.174-.024,.408),(-.048,sign*.199-.03,.363)],
               .0029,m['folds'],6)
        # Raised flap at the hip and pocket edge on the lower tunic.
        p.patch([(.105,sign*.164-.013,.108),(.133,sign*.135-.014,.102),(.129,sign*.142-.014,.087),
                 (.104,sign*.165-.014,.09)],m['folds'])
    p.patch([(.165,-.105,.381),(.145,-.098,.461),(.143,.008,.469),(.179,.012,.323)],m['folds'])
    p.patch([(.16,.093,.386),(.137,.105,.46),(.146,-.003,.468),(.179,-.013,.323)],m['folds'])
    p.patch([(.151,-.055,.455),(.153,.057,.454),(.173,.005,.38)],m['linen'])
    p.tube((.085,-.058,.454),(.096,.046,.479),.026,m['scarf'],.026,14)
    for k in range(4):p.ball((.161 if k>1 else .151,-.013,.069+.066*k),(.009,.013,.013),m['brass'],10)
    if not fireman:
        p.path([(.161,.004,.245),(.158,-.061,.214),(.142,-.117,.221),(.126,-.162,.248)],.0035,m['brass'],6)
        arm(p,(.054,-.199,shoulder),(.175,-.261,.242),(.341,-.235,.245),(.398,-.230,.247),coat,m)
        arm(p,(.055,.145,shoulder),(.242,.146,.228),(.469,.296,.173),(.531,.337,.165),coat,m)
        head_and_cap(p,.092,-.082,.441,-1.08,m)
    else:
        arm(p,(.050,-.196,shoulder),(.208,-.182,.137),(.315,-.203,.033),(.373,-.193,.009),coat,m)
        arm(p,(.045,.151,shoulder),(-.052,.167,.116),(-.144,.18,.071),(-.162,.179,.038),coat,m)
        # Shovel carried in both hands; one continuous shaft passes through their palms.
        p.tube((-.283,.249,.056),(.805,-.487,-.025),.023,m['chipped handle'],.017,14)
        p.tube((.594,-.349,-.011),(.815,-.494,-.025),.026,m['oily iron'],.021)
        blade=[(.802,-.461,-.025),(.772,-.504,-.032),(.95,-.71,-.072),
               (1.019,-.729,-.053),(1.105,-.614,-.048),(.979,-.468,-.005),(.848,-.427,-.014)]
        p.patch(blade,m['oily iron'])
        head_and_cap(p,.088,-.064,.439,-.48,m,True)
    name='Fireman · trimmed shovel and cotton jacket' if fireman else 'Driver · cap, chain and watchful pose'
    person=p.object(name,group,root)
    person.location=(bx,by,pelvis)
    states=[(145,13,.5,-8),(156,17,-1.7,-6),(168,27,-3,-1),(181,19,-1,5),
            (198,11,.4,6),(215,16,-1.1,0),(228,20,-2.2,-5),(312,13,1,-4)] if fireman else [
             (145,-2.2,12,-8),(161,-.8,15,-10),(180,1.5,13,-5),(195,-1.8,10,-4),
             (211,-2.1,13,-7),(229,.7,12,-8),(312,-1.5,13,-9)]
    last=bpy.context.scene.frame_end
    if last>361:
        if fireman:
            states.extend([(335,12,.5,-8),(380,19,1,0),(403,15,2,-2),(416,21,1,-4),
                (431,32,-3,0),(442,36,-4,7),(451,29,-2,8),(466,15,1,1),
                (483,11,2,-8),(540,18,-1,-4),(603,26,-3,4),(650,13,0,-2),
                (707,22,-2,1),(last,14,1,-6)])
        else:
            states.extend([(350,-1.8,13,-7),(390,.0,14,-5),(409,-.5,12,-4),
                (426,2,11,-3),(447,1.8,15,-8),(467,-1.8,18,-13),(486,-2.2,14,-9),
                (560,.1,10,-1),(621,-1.5,12,-3),(704,1.2,15,-8),(last,-1,12,-7)])
    for f,pitch,roll,yaw in states:
        person.rotation_euler=(radians(roll),radians(pitch),radians(yaw))
        person.keyframe_insert(data_path='rotation_euler',frame=f)
    return person


class Field:
    """Construct advected volume density in real metre-scale engine coordinates."""
    def __init__(self,name):
        self.mat=bpy.data.materials.new(name);self.mat.use_nodes=True
        self.mat.cycles.volume_step_rate=.42
        self.t=self.mat.node_tree;self.t.nodes.clear()
        self.i=0
    def node(self,t,label=''):
        n=self.t.nodes.new(t);n.label=label
        n.location=(170*(self.i%9),-180*(self.i//9));self.i+=1
        return n
    def wire(self,dst,src):
        if isinstance(src,bpy.types.NodeSocket):self.t.links.new(src,dst)
        else:dst.default_value=src
    def scalar(self,op,a,b=0):
        n=self.node('ShaderNodeMath',op);n.operation=op
        self.wire(n.inputs[0],a);self.wire(n.inputs[1],b)
        return n.outputs[0]
    def add(self,a,b):return self.scalar('ADD',a,b)
    def sub(self,a,b):return self.scalar('SUBTRACT',a,b)
    def mul(self,a,b):return self.scalar('MULTIPLY',a,b)
    def vec(self,x,y,z):
        n=self.node('ShaderNodeCombineXYZ')
        for a,b in zip(n.inputs,(x,y,z)):self.wire(a,b)
        return n.outputs[0]
    def noise(self,v,scale,detail,distortion=0.):
        n=self.node('ShaderNodeTexNoise','Sheared, entrained eddies')
        self.wire(n.inputs['Vector'],v);n.inputs['Scale'].default_value=scale
        n.inputs['Detail'].default_value=detail;n.inputs['Roughness'].default_value=.58
        n.inputs['Distortion'].default_value=distortion
        return n.outputs['Fac']
    def ramp(self,value,points,colours=False):
        n=self.node('ShaderNodeValToRGB');self.wire(n.inputs[0],value);cr=n.color_ramp
        cr.interpolation='EASE'
        for i,(pos,c) in enumerate(points):
            e=cr.elements[i] if i<2 else cr.elements.new(pos)
            e.position=pos;e.color=(*c,1) if colours else (c,c,c,1)
        return n.outputs['Color']
    def clock(self,speed):
        n=self.node('ShaderNodeValue','Time in metres of advected gas');socket=n.outputs[0]
        scene=bpy.context.scene
        first=int(scene.get('Train first frame',145))
        for frame in (1,max(361,scene.frame_end)):
            socket.default_value=(frame-first)*speed;socket.keyframe_insert('default_value',frame=frame)
        linear_keys(self.t)
        return socket
    def gate(self,values):
        n=self.node('ShaderNodeValue','Valve opening');value=n.outputs[0]
        for f,k in values:value.default_value=k;value.keyframe_insert('default_value',frame=f)
        linear_keys(self.t)
        return value
    def shell(self,density,colour,absorption=None):
        s=self.node('ShaderNodeVolumeScatter','Light scattering by suspended moisture')
        self.wire(s.inputs['Density'],density)
        self.wire(s.inputs['Color'],colour)
        s.inputs['Anisotropy'].default_value=.27
        socket=s.outputs[0]
        if absorption is not None:
            soot=self.node('ShaderNodeVolumeAbsorption','Coal and soot extinction')
            soot.inputs['Color'].default_value=(.49,.43,.38,1)
            self.wire(soot.inputs['Density'],absorption)
            a=self.node('ShaderNodeAddShader');self.wire(a.inputs[0],socket);self.wire(a.inputs[1],soot.outputs[0]);socket=a.outputs[0]
        out=self.node('ShaderNodeOutputMaterial');self.wire(out.inputs['Volume'],socket)
        return self.mat
    def axes(self):
        n=self.node('ShaderNodeTexCoord');q=self.node('ShaderNodeSeparateXYZ')
        self.wire(q.inputs[0],n.outputs['Object']);return q.outputs[:3]


def exhaust_material():
    F=Field('Exhaust | advected condensate and coal soot')
    x,y,z=F.axes()
    speed=float(bpy.context.scene.get('Train metres per frame',60/71))
    time=F.clock(speed*.82)
    d=F.scalar('MAXIMUM',0,F.sub(2.54,x))
    age=F.mul(d,1/26)
    # One plume has a narrow pressured outlet, then entrains crosswind and ambient air.
    # The sphere at the chimney mouth is explicitly clipped to the metal rim elevation.
    moving=F.vec(F.add(x,time),F.mul(y,1.17),F.sub(z,F.mul(time,.21)))
    macro=F.sub(F.noise(moving,.44,3.5,.53),.5)
    lobe=F.sub(F.noise(moving,.94,2.5,.27),.50)
    wisps=F.sub(F.noise(moving,2.85,2.7,.32),.5)
    theta=F.mul(F.sub(d,time),4/(.965*.82))
    pulses=F.scalar('SINE',theta)
    rise=F.scalar('SQRT',d)
    # Cross-drafts make the rolling parcels peel away from the near jet.
    bend=F.scalar('SINE',F.add(F.mul(d,.40),F.mul(time,-.31)))
    bend2=F.scalar('SINE',F.add(F.mul(d,.85),F.mul(time,-.69)))
    cy=F.add(F.mul(d,.048),F.mul(macro,F.add(.29,F.mul(d,.168))))
    cy=F.add(cy,F.mul(F.mul(d,.040),bend))
    cz=F.add(4.08,F.add(F.mul(rise,.80),F.mul(d,.043)))
    cz=F.add(cz,F.mul(lobe,F.add(.29,F.mul(d,.177))))
    cz=F.add(cz,F.mul(F.mul(d,.028),bend2))
    ry=F.add(.161,F.add(F.mul(rise,.105),F.mul(d,.093)))
    rz=F.add(.156,F.add(F.mul(rise,.19),F.mul(d,.082)))
    modulation=F.add(.91,F.add(F.mul(macro,.89),F.mul(pulses,.12)))
    ry=F.mul(ry,modulation);rz=F.mul(rz,modulation)
    sy=F.scalar('DIVIDE',F.sub(y,cy),ry)
    sz=F.scalar('DIVIDE',F.sub(z,cz),rz)
    # A separate upstream distance is essential: noise cannot create a plug in front of the chimney.
    ahead=F.scalar('MAXIMUM',0,F.sub(x,2.54))
    sx=F.mul(ahead,6.4)
    radius=F.scalar('SQRT',F.add(F.mul(sx,sx),F.add(F.mul(sy,sy),F.mul(sz,sz))))
    scallop=F.add(F.mul(macro,1.70),F.add(F.mul(lobe,.82),F.mul(wisps,.36)))
    turbulent=F.add(F.sub(1.0,radius),scallop)
    edge=F.ramp(turbulent,[(0,0),(.12,.075),(.39,.65),(.79,1)])
    birth=F.ramp(F.mul(F.sub(z,4.030),3.45),[(0,0),(.037,1.)])
    death=F.ramp(age,[(0,.98),(.26,.84),(.61,.45),(.83,.18),(1.,0)])
    cut=F.noise(moving,1.52,3.12,.64)
    wrinkles=F.ramp(cut,[(.16,.019),(.35,.09),(.44,.27),(.56,.79),(.72,1)])
    breakup=F.add(.65,F.add(F.mul(macro,3.12),F.mul(lobe,1.64)))
    breakup=F.mul(F.scalar('MAXIMUM',.009,breakup),wrinkles)
    rho=F.mul(F.mul(F.mul(edge,breakup),death),birth)
    # A clean pressurised core leaves the actual bore before mixing, so low
    # frequency erosion cannot make a gap between the smoke and chimney lip.
    core=F.ramp(radius,[(0,1),(.44,.92),(.85,.11),(1.,0)])
    nozzle=F.ramp(F.mul(d,.61),[(0,1),(.30,.73),(.78,.07),(1.,0.)])
    rho=F.add(rho,F.mul(.59,F.mul(birth,F.mul(core,nozzle))))
    coal=F.ramp(age,[(0,.84),(.21,.74),(.53,.40),(.90,.09),(1.,0.)])
    colour=F.ramp(age,[(0,(.36,.345,.323)),(.26,(.46,.445,.414)),
                        (.64,(.56,.553,.536)),(1,(.66,.66,.65))],True)
    return F.shell(F.mul(rho,1.88),colour,F.mul(F.mul(rho,coal),3.33))


def vapour_material(whistle=False):
    F=Field('Whistle | fine condensed spray' if whistle else 'Drain cocks | near-rail condensed vapour')
    x,y,z=F.axes();time=F.clock(.45)
    # These dense puffs are brief valve events, separate from the hot exhaust in the chimney.
    extended=bpy.context.scene.frame_end>361
    if whistle:
        xx=-1.952;yy=-.28;zz=3.57
        events=([(1,0),(299,0),(301,.7),(305,1),(323,.75),(330,.05),(333,0),
                 (479,0),(484,.82),(489,.77),(495,.15),(499,0),(505,0),(509,.93),
                 (516,.81),(529,.16),(534,0),(768,0)] if extended else
                [(1,0),(177,0),(179,.75),(182,1),(187,.56),(192,.15),(195,0),
                 (198,0),(201,.9),(206,.75),(210,.2),(213,0),(361,0)])
        gate=F.gate(events)
        d=F.scalar('MAXIMUM',0,F.sub(xx,x))
        w=F.add(.030,F.mul(d,.115))
        cy=F.add(yy,F.mul(d,.029))
        cz=F.add(zz,F.mul(F.scalar('SQRT',d),1.0))
    else:
        xx=.70;zz=.595
        events=([(1,0),(245,0),(250,.20),(254,.72),(261,.63),(267,.21),(274,0),
                 (346,0),(351,.23),(356,.65),(362,.56),(370,.24),(378,0),(768,0)] if extended else
                [(1,0),(149,0),(152,.18),(155,.69),(160,.60),(164,.23),(170,0),
                 (203,0),(207,.12),(214,0),(361,0)])
        gate=F.gate(events)
        d=F.scalar('MAXIMUM',0,F.sub(xx,x)); w=F.add(.037,F.mul(d,.115))
        y=F.scalar('ABSOLUTE',y)
        cy=F.add(.855,F.mul(d,.34))
        # Drain down and out at the cock; dissipate by the second driving axle.
        cz=F.add(zz,F.sub(F.mul(d,.095),F.mul(.27,F.scalar('SINE',F.mul(d,.90)))))
    n=F.sub(F.noise(F.vec(F.add(x,time),y,F.sub(z,F.mul(time,.27))),1.49,3.6,.49),.5)
    sy=F.scalar('DIVIDE',F.sub(y,cy),w); sz=F.scalar('DIVIDE',F.sub(z,cz),F.mul(w,1.13))
    sx=F.mul(F.scalar('MAXIMUM',0,F.sub(x,xx)),22.)
    rr=F.scalar('SQRT',F.add(F.mul(sx,sx),F.add(F.mul(sy,sy),F.mul(sz,sz))))
    density=F.ramp(F.add(F.sub(1,rr),F.mul(n,1.75)),[(0,0),(.25,.20),(.6,.88),(1,1)])
    fade=F.ramp(F.mul(d,1/(3.3 if whistle else 3.8)),[(0,1),(.27,.85),(.67,.39),(1.,0.)])
    return F.shell(F.mul(F.mul(F.mul(density,fade),gate),2.4),(.83,.85,.87,1))


def domain(group,root,name,lo,hi,mat):
    verts=[(x,y,z) for z in (lo[2],hi[2]) for y in (lo[1],hi[1]) for x in (lo[0],hi[0])]
    p=Parts();p.add(verts,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)],mat)
    ob=p.object(name,group,root);ob.display_type='WIRE';return ob


def coal_bunker(group,root,body):
    from math import exp
    from random import Random
    rng=Random(188803)
    bituminous=bpy.data.materials['NBR • wet steam coal'];fracture=bpy.data.materials['NBR • fresh fracture']
    fine=surface('coal fines in the bunker',(.009,.010,.011),.89,0)
    nt=fine.node_tree;pr=nt.nodes['Principled BSDF'];ntc=nt.nodes.new('ShaderNodeTexCoord')
    noise=nt.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=110;noise.inputs['Detail'].default_value=3.2
    nt.links.new(ntc.outputs['Object'],noise.inputs[0])
    bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.32;bump.inputs['Distance'].default_value=.009
    nt.links.new(noise.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs[0],pr.inputs['Normal'])
    coal_indices={i for i,slot in enumerate(body.material_slots) if slot.material in (bituminous,fracture)}
    bm=bmesh.new();bm.from_mesh(body.data)
    old={v for face in bm.faces if face.material_index in coal_indices for v in face.verts}
    bmesh.ops.delete(bm,geom=list(old),context='VERTS')
    bm.to_mesh(body.data);body.data.update();bm.free()
    def height(x,y):
        taper=max(0,1-abs((x+6.32)/2.0)**2.9)
        transverse=max(0,1-abs(y/1.02)**2)
        bed=.46*taper**.65*transverse**.82
        trough=.275*exp(-((x+4.82)/.69)**2-((y-.24)/.43)**2)
        return 2.517+max(.012,bed-trough)+.022*sin(3.30*x+1.4*y)*transverse+.013*sin(9*y-6.2*x)
    p=Parts(); nx=72;ny=41;v=[];f=[]
    for j in range(ny):
        for i in range(nx):
            x=-8.305+3.93*i/(nx-1);y=-1.017+2.034*j/(ny-1)
            jitterx=(rng.random()-.5)*.03 if 0<i<nx-1 else 0
            jittery=(rng.random()-.5)*.025 if 0<j<ny-1 else 0
            x+=jitterx;y+=jittery;v.append((x,y,height(x,y)+rng.uniform(-.007,.006)))
    for j in range(ny-1):
        for i in range(nx-1):
            a=j*nx+i;f.extend([(a,a+1,a+nx),(a+1,a+nx+1,a+nx)])
    p.add(v,f,fine)
    def rounded_stone(x,y,r):
        # Irregular lobed footprints, two chipped shoulders, and a broad, sheared cleat face.
        z=height(x,y)-r*rng.uniform(.19,.45)
        n=rng.choice((4,5,5,6,6,7))
        angles=sorted(tau*(j+rng.uniform(-.21,.21))/n for j in range(n))
        widths=[r*rng.uniform(.76,1.22) for _ in range(n)]
        major=rng.uniform(.86,1.23);minor=rng.uniform(.43,.93)
        azi=rng.uniform(0,tau);ca,sa=cos(azi),sin(azi)
        h=r*rng.uniform(.45,1.00); tilt_x=rng.uniform(-.27,.27);tilt_y=rng.uniform(-.32,.32)
        driftx=rng.uniform(-.20,.22)*r;drifty=rng.uniform(-.21,.23)*r
        vv=[];ff=[];ids=[]
        for k in range(3):
            for j,a in enumerate(angles):
                w=widths[j]*([rng.uniform(.73,.96),1.0,rng.uniform(.52,.89)][k])
                ex=major*w*cos(a)+(driftx if k==2 else 0)
                ey=minor*w*sin(a)+(drifty if k==2 else 0)
                zz= (-h*.06 if k==0 else rng.uniform(.34,.60)*h if k==1 else h)+tilt_x*ex+tilt_y*ey
                vv.append((x+ca*ex-sa*ey,y+sa*ex+ca*ey,z+zz))
        for k in range(2):
            for j in range(n):
                a=k*n+j;b=k*n+(j+1)%n;c=b+n;d=a+n
                if rng.random()<.29:
                    ff.extend(((a,b,c),(a,c,d)))
                    ids.extend([bituminous,fracture if rng.random()<.09 else bituminous])
                else:
                    ff.append((a,b,c,d));ids.append(fracture if rng.random()<.075 else bituminous)
        ff.append(tuple(range(n*2,n*3)));ids.append(fracture if rng.random()<.21 else bituminous)
        off=len(p.verts);p.verts.extend(vv)
        for face,mat in zip(ff,ids):
            if mat not in p.mats:p.mats.append(mat)
            p.faces.append(tuple(i+off for i in face));p.ids.append(p.mats.index(mat));p.soft.append(False)
    for count,low,high in ((550,.038,.069),(1550,.026,.046),(3900,.012,.030),(3750,.005,.017)):
        for _ in range(count):
            r=rng.uniform(low,high)
            x=rng.uniform(-8.285+1.05*r,-4.396-1.05*r);y=rng.uniform(-1.0+1.05*r,1.0-1.05*r)
            if r>.028 and rng.random()<.82*exp(-((x+4.79)/.62)**2-((y-.24)/.40)**2):continue
            rounded_stone(x,y,r)
    return p.object('Tender · graded coal, shale cleats and shovelled hollow',group,root)


def enamel_label(group,root,text,at,size,ink):
    c=bpy.data.curves.new('Dial inscription','FONT');c.body=text;c.size=size
    c.align_x='CENTER';c.align_y='CENTER';c.resolution_u=3
    obj=bpy.data.objects.new('Instrument · '+text, c);group.objects.link(obj)
    obj.location=at;obj.rotation_euler=(pi/2,0,-pi/2);obj.parent=root
    c.materials.append(ink);visibility(obj)


def cab_casting(p,group,root,m,x,fire):
    rng=Random(1847)
    iron=surface('firedoor casting under oil and dust',(.041,.036,.031),.61,.55)
    dark=surface('coked furnace recess',(.014,.011,.008),.91,.06)
    bronze=surface('aged gunmetal union',(.178,.106,.044),.47,.69)
    ink=surface('dial screen ink',(.025,.022,.022),.75,.03)
    glass=surface('water level gauge glass',(.32,.49,.45),.17,.04)
    bs=glass.node_tree.nodes['Principled BSDF'];bs.inputs['Transmission Weight'].default_value=.82;bs.inputs['IOR'].default_value=1.47
    def ellipse(cx,cy,cz,ry,rz,mat):
        n=68
        vs=[(cx,cy+ry*cos(i*tau/n),cz+rz*sin(i*tau/n)) for i in range(n)]
        p.patch(vs,mat)
    # A steel opening and raised shell with bevelled lip. The central fire slot
    # is open between independent door leaves; reflected metal stays dark around it.
    n=80;vs=[];c=2.079
    for xx,ry,rz in [(x-.001,.36,.240),(x-.008,.36,.240),(x-.025,.340,.221),
                   (x-.034,.323,.209),(x-.036,.301,.192),(x-.021,.291,.185),(x-.015,.283,.178)]:
        vs.extend((xx,ry*cos(tau*i/n),c+rz*sin(tau*i/n)) for i in range(n))
    p.add(vs,[(j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n,j*n+(i+1)%n)
              for j in range(6) for i in range(n)],iron,True)
    ellipse(x-.017,0,c,.289,.187,dark)
    # Protect the inner furnace edges behind a slightly dropped sliding door.
    for side in (-1,1):
        e=.287;outer=[]
        amin=0 if side==1 else pi
        for i in range(37):
            a=amin+pi*i/36
            outer.append((x-.042,e*cos(a),c+.177*sin(a)+side*.025))
        p.patch(outer,iron)
    # Firelit clinker has spatially broken brightness inside the opening.
    nt=fire.node_tree;t=nt.nodes;ln=nt.links
    tx=t.new('ShaderNodeTexCoord');vec=t.new('ShaderNodeVectorMath');vec.operation='MULTIPLY'
    ln.new(tx.outputs['Object'],vec.inputs[0]);vec.inputs[1].default_value=(1,1.5,4.1)
    nn=t.new('ShaderNodeTexNoise');nn.inputs['Scale'].default_value=22;nn.inputs['Detail'].default_value=3.4
    ln.new(vec.outputs[0],nn.inputs['Vector'])
    ramp=t.new('ShaderNodeValToRGB');rv=ramp.color_ramp
    rv.elements[0].position=.25;rv.elements[0].color=(.125,.009,.001,1)
    rv.elements[1].position=.68;rv.elements[1].color=(1,.245,.014,1)
    e=rv.elements.new(.80);e.color=(1,.62,.087,1)
    ln.new(nn.outputs['Fac'],ramp.inputs[0]);ln.new(ramp.outputs['Color'],t['Principled BSDF'].inputs['Emission Color'])
    p.patch([(x-.022,-.27,c-.020),(x-.022,.27,c-.020),(x-.022,.27,c+.019),(x-.022,-.27,c+.019)],fire)
    for i in range(36):
        yy=rng.uniform(-.257,.255);w=rng.uniform(.003,.021);h=rng.uniform(.004,.014)
        p.patch([(x-.024,yy-w,c-.019),(x-.0244,yy+w,c-.019),
                 (x-.0247,yy+.006,c-.019+h),(x-.025,yy-.001,c-.019+h*.78)],dark)
    for i in range(16):
        a=tau*(i+.5)/16;yy=.333*cos(a);zz=c+.215*sin(a)
        p.tube((x-.021,yy,zz),(x-.038,yy,zz),.013,iron,.010,8)
    for sy in (-.268,.268):
        for zz in (c-.075,c+.070):
            p.tube((x-.067,sy,zz-.042),(x-.067,sy,zz+.042),.020,iron,n=16)
            p.tube((x-.067,sy,zz-.054),(x-.067,sy,zz+.054),.0095,bronze,n=12)
        p.path([(x-.054,sy,c+.059),(x-.076,sy*.62,c+.110),(x-.075,sy*.50,c+.119)],.010,iron)
    # Two rows of boiler clothing seam fasteners, plus stepped plug bosses.
    for row in (0,1):
        for i in range(33 if row==0 else 15):
            a=(.07+(.86*i/(32 if row==0 else 14)))*pi+(0 if row==0 else pi)
            r=.631 if row==0 else .612
            yy=r*cos(a);zz=2.16+r*sin(a)
            p.tube((x+.017,yy,zz),(x-.006,yy,zz),.012,m['oily iron'],.009,8)
    for yy,zz in ((-.45,2.41),(.43,2.42),(-.20,1.70),(.19,1.72),(.13,2.67)):
        p.tube((x+.015,yy,zz),(x-.013,yy,zz),.034,iron,n=22)
        p.tube((x-.013,yy,zz),(x-.027,yy,zz),.022,bronze,n=6)
    # Gauge glass with visible water/steam boundary, gland nuts, protection bars and isolation cocks.
    yy=-.045;zlo=2.39;zhi=2.74;front=x-.109
    p.patch([(x-.027,yy-.054,zlo),(x-.027,yy+.054,zlo),(x-.027,yy+.054,zhi),(x-.027,yy-.054,zhi)],iron)
    p.tube((front,yy,zlo+.035),(front,yy,zhi-.036),.019,glass,n=22)
    p.tube((front,yy,zlo+.035),(front,yy,zlo+.170),.012,m['copper'],n=18)
    for side in (-1,1):
        p.tube((front-.017,yy+side*.033,zlo+.028),(front-.017,yy+side*.033,zhi-.026),.0035,bronze,n=9)
    for zz in (zlo,zhi):
        p.tube((x+.008,yy,zz),(front-.036,yy,zz),.030,bronze,n=20)
        p.tube((front,yy,zz-.024),(front,yy,zz+.024),.029,bronze,n=6)
        p.tube((front-.034,yy,zz),(front-.050,yy,zz),.012,iron,n=14)
        p.tube((front-.048,yy-.027,zz-.007),(front-.048,yy+.028,zz+.007),.0066,iron,n=10)
    p.path([(front,yy,zlo-.015),(front-.018,yy,zlo-.059),(front-.05,yy+.085,zlo-.11),
            (front-.038,yy+.125,2.31)],.012,m['copper'])
    # Hexagonal union collars and shutoff spindle under each pressure gauge.
    for yy,zz,r in ((-.285,2.675,.085),(.236,2.574,.062)):
        x0=x-.005
        for z0 in (zz-r-.006,zz-r-.055,zz-r-.105):
            p.tube((x0,yy,z0-.009),(x0,yy,z0+.009),.0194,bronze,n=6)
        p.path([(x0,yy,zz-r-.06),(x0-.008,yy+.045,zz-r-.07),(x0-.044,yy+.05,zz-r-.079)],.009,bronze)
        for v in range(0,7):
            a=radians(132-v*44);cy=yy+sin(a)*r*.477;cz=zz+cos(a)*r*.477
            enamel_label(group,root,str(v*(30 if r>.07 else 5)),(x-.0563,cy,cz),r*.138,ink)
        enamel_label(group,root,'PRESSURE' if r>.07 else 'VACUUM',(x-.0563,yy,zz-r*.22),r*.097,ink)
        # Two delicate retaining screws on the inner bezel.
        for a in (radians(115),radians(247)):
            cy=yy+r*.863*cos(a);cz=zz+r*.863*sin(a)
            p.tube((x-.052,cy,cz),(x-.056,cy,cz),r*.026,bronze,n=10)
    # Oiled knees and pinned links on the cast regulator replace a plain V-shaped silhouette.
    yc,zc=-.021,2.14
    p.tube((x-.047,yc,zc),(x-.108,yc,zc),.059,iron,n=30)
    p.tube((x-.108,yc,zc),(x-.116,yc,zc),.035,bronze,n=24)
    p.tube((x-.116,yc,zc),(x-.125,yc,zc),.022,iron,n=6)
    p.tube((x-.083,-.285,2.31),(x-.108,-.285,2.31),.029,iron,n=13)


def cab_hardware(group,root,m):
    p=Parts()
    # Firehole on the rear face of the backhead: an inner incandescent slit, raised rim, latch and ash pan.
    x=-2.577
    for j in range(25):
        a,b=tau*j/25,tau*(j+1)/25
        p.tube((x,.307*cos(a),2.075+.214*sin(a)),(x,.307*cos(b),2.075+.214*sin(b)),.025,m['oily iron'],n=9)
    fire=surface('radiant coals through firehole',(.65,.11,.006),.87)
    shader=fire.node_tree.nodes['Principled BSDF']
    shader.inputs['Emission Color'].default_value=(1,.122,.006,1)
    shader.inputs['Emission Strength'].default_value=2.5
    p.patch([(x-.007,-.22,2.016),(x-.007,.215,2.017),(x-.007,.15,2.053),(x-.007,-.14,2.047)],fire)
    for y in (-.195,-.13,-.05,.02,.09,.164):
        p.tube((x-.015,y,2.013),(x-.015,y+.002,2.058),.009,m['oily iron'],n=8)
    for y in (-.373,.356):
        p.path([(x-.01,y,1.86),(x-.10,y,1.95),(x-.10,y,2.23),(x-.018,y,2.26)],.018,m['copper'])
    # Live pressure gauge lies inside the cab; its face and the needle face the crew.
    enamel=surface('cream enamel pressure dials',(.62,.556,.435),.46,.06)
    for yy,zz,r in ((-.285,2.675,.085),(.236,2.574,.062)):
        p.tube((x+.02,yy,zz),(x-.052,yy,zz),r,m['brass'],n=24)
        p.tube((x-.052,yy,zz),(x-.054,yy,zz),r*.83,enamel,n=48)
        p.tube((x-.058,yy+.003,zz),(x-.058,yy-r*.28,zz+r*.53),.0032,m['oily iron'],n=8)
        for mark in range(25):
            theta=radians(-132)+radians(264)*mark/24
            inner=r*(.58 if mark%3==0 else .67);outer=r*.76
            p.tube((x-.056,yy+sin(theta)*inner,zz+cos(theta)*inner),
                   (x-.056,yy+sin(theta)*outer,zz+cos(theta)*outer),.00095,m['oily iron'],n=6)
        p.tube((x-.058,yy,zz),(x-.062,yy,zz),r*.069,m['oily iron'],n=12)
    for sign in (-1,1):
        yy=sign*.77
        p.path([(.72,yy,.605),(.72,sign*.84,.575),(.70,sign*.854,.56)],.026,m['copper'])
        p.tube((.636,sign*.811,.616),(.776,sign*.811,.616),.021,m['oily iron'],n=12)
    p.path([(-2.583,-.021,2.14),(-2.691,-.285,2.31),(-2.745,-.46,2.42)],.022,m['oily iron'])
    p.path([(-2.745,-.46,2.42),(-2.692,-.544,2.494),(-2.625,-.630,2.597)],.019,m['oily iron'])
    p.tube((-2.692,-.544,2.494),(-2.625,-.630,2.597),.029,m['chipped handle'],.024)
    cab_casting(p,group,root,m,x,fire)
    p.object('Cab backhead · firehole, controls, drain taps',group,root)
    light=bpy.data.lights.new('Firebox crack · ember bounce','POINT')
    light.energy=13.0;light.color=(1,.21,.043);light.shadow_soft_size=.19
    bulb=bpy.data.objects.new(light.name,light);group.objects.link(bulb);bulb.parent=root
    bulb.location=(-2.80,-.012,2.076);visibility(bulb)
    return bulb


def build_life(scene):
    """Attach the crew and puffs to the train in the provided copy of the film scene."""
    group=bpy.data.collections.get('Footplate · working crew and steam')
    if group:return group
    group=bpy.data.collections.new('Footplate · working crew and steam')
    scene.collection.children.link(group)
    root=bpy.data.objects['NBR • motion above the Forth']
    body=bpy.data.objects['NBR • engine tender and four compartment carriages']
    remove_old_staff(body)
    old=bpy.data.objects['NBR • drifting chimney exhaust']
    # The old volume carries its own animated visibility. Removing the domain unambiguously
    # replaces its density across timeline changes and across standalone farm workers.
    bpy.data.objects.remove(old,do_unlink=True)
    m=clothing()
    fabric_and_skin(m)
    coal_bunker(group,root,body)
    member(group,root,m,False);member(group,root,m,True)
    cab_hardware(group,root,m)
    domain(group,root,'Blast-pipe · rolling coal exhaust',(-25,-4.,4.022),(2.82,6.,14.0),exhaust_material())
    domain(group,root,'Short release · cylinder cocks',(-3.16,-2.60,.12),(1.00,2.60,1.40),vapour_material())
    domain(group,root,'Whistle steam · two linked notes',(-5.31,-1.31,3.55),(-1.83,.88,6.11),vapour_material(True))
    scene.frame_set(scene.frame_current)
    return group
