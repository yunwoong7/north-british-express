"""A metre-scale North British passenger train for the Forth Bridge, circa 1890.

Period silhouette reference: Historic Environment Scotland, archive DP 108475.
The engine, livery, tender, coaches and operating movement are interpretations.
World +X is north, -Y is the side nearer the tracking camera.
"""

from math import cos, pi, sin, tau
from random import Random

import bpy
from mathutils import Vector


FIRST = 145
SPEED = 60.0 / 71.0
TRACK_Y = -2.1
RAIL_Z = 48.0
DRIVER_R = 0.965
DRIVERS = (-2.07, -0.03)


def engine_x(frame):
    return -45.0 + (frame - FIRST) * SPEED


class Parts:
    def __init__(self):
        self.v = []
        self.f = []
        self.slots = []
        self.materials = []
        self.smooth = []

    def add(self, vertices, faces, mat, smooth=False):
        base = len(self.v)
        self.v.extend(vertices)
        if mat not in self.materials:
            self.materials.append(mat)
        idx = self.materials.index(mat)
        for face in faces:
            self.f.append(tuple(base + i for i in face))
            self.slots.append(idx)
            self.smooth.append(smooth)

    def box(self, position, sizes, mat):
        x,y,z = position
        dx,dy,dz = (a * .5 for a in sizes)
        self.add([(x+i*dx,y+j*dy,z+k*dz) for k in (-1,1) for j in (-1,1) for i in (-1,1)],
                 [(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)], mat)

    def rod(self,a,b,r,mat,sides=12,r2=None):
        a,b = Vector(a),Vector(b)
        axis = (b-a).normalized()
        u = axis.cross(Vector((0,0,1)) if abs(axis.z)<.88 else Vector((0,1,0))).normalized()
        v = axis.cross(u)
        verts = []
        for center,rad in ((a,r),(b,r if r2 is None else r2)):
            for i in range(sides):
                theta = tau*i/sides
                verts.append(center + (cos(theta)*u + sin(theta)*v)*rad)
        self.add(verts, [(i,(i+1)%sides,(i+1)%sides+sides,i+sides) for i in range(sides)],mat, True)
        self.add(verts,[tuple(range(sides-1,-1,-1)),tuple(range(sides,2*sides))],mat)

    def annulus(self,x,y,z,outer,inner,depth,mat,segs=40):
        verts=[]
        for dy,r in ((-depth*.5,outer),(depth*.5,outer),(depth*.5,inner),(-depth*.5,inner)):
            verts.extend((x+r*cos(tau*i/segs),y+dy,z+r*sin(tau*i/segs)) for i in range(segs))
        self.add(verts,[(j*segs+i,j*segs+(i+1)%segs,((j+1)%4)*segs+(i+1)%segs,
                         ((j+1)%4)*segs+i) for j in range(4) for i in range(segs)],mat)

    def beam(self,a,b,width,depth,mat):
        a,b=Vector(a),Vector(b)
        t=(b-a).normalized()
        y=t.cross(Vector((0,0,1)) if abs(t.z)<.92 else Vector((1,0,0))).normalized()*width/2
        z=t.cross(y.normalized())*depth/2
        verts=[p+ey*y+ez*z for p in (a,b) for ez,ey in ((-1,-1),(-1,1),(1,1),(1,-1))]
        self.add(verts,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat)

    def lathe(self,x,y,levels,mat,sides=36):
        verts=[]
        for z,r in levels:
            verts.extend((x+r*cos(i*tau/sides),y+r*sin(i*tau/sides),z) for i in range(sides))
        self.add(verts,[(j*sides+i,j*sides+(i+1)%sides,(j+1)*sides+(i+1)%sides,(j+1)*sides+i)
                        for j in range(len(levels)-1) for i in range(sides)],mat,True)

    def mesh(self,name,group,parent):
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata(self.v,[],self.f)
        for m in self.materials:
            mesh.materials.append(m)
        mesh.polygons.foreach_set('material_index',self.slots)
        mesh.polygons.foreach_set('use_smooth',self.smooth)
        mesh.update()
        obj=bpy.data.objects.new(name,mesh)
        group.objects.link(obj)
        obj.parent=parent
        return obj


def finish(name,base,rough=.49,metal=0.,wear=0.):
    mat=bpy.data.materials.new(name)
    mat.diffuse_color=(*base,1)
    mat.use_nodes=True
    nt=mat.node_tree
    bs=nt.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*base,1)
    bs.inputs['Roughness'].default_value=rough
    bs.inputs['Metallic'].default_value=metal
    if wear:
        tex=nt.nodes.new('ShaderNodeTexNoise')
        tex.inputs['Scale'].default_value=35
        tex.inputs['Detail'].default_value=3
        coord=nt.nodes.new('ShaderNodeTexCoord')
        nt.links.new(coord.outputs['Object'],tex.inputs[0])
        r=nt.nodes.new('ShaderNodeValToRGB')
        r.color_ramp.elements[0].position=.28
        r.color_ramp.elements[0].color=(*(x*(1-wear) for x in base),1)
        r.color_ramp.elements[1].position=.74
        r.color_ramp.elements[1].color=(*(min(1,x*(1+.55*wear)) for x in base),1)
        nt.links.new(tex.outputs['Fac'],r.inputs[0])
        nt.links.new(r.outputs[0],bs.inputs['Base Color'])
    return mat


def palette():
    return dict(
        green=finish('NBR • service green',(.039,.125,.081),.43,.20,.28),
        leaf=finish('NBR • varnished panels',(.059,.173,.106),.36,.20,.21),
        iron=finish('NBR • graphite and lampblack',(.029,.033,.037),.53,.37,.31),
        black=finish('NBR • soot',(.022,.024,.023),.76,.09,.46),
        steel=finish('NBR • planished tyre and rod',(.31,.315,.313),.32,.83,.12),
        moy=finish('NBR • oiled rods',(.176,.183,.174),.31,.74,.21),
        brass=finish('NBR • rubbed brass',(.47,.294,.099),.33,.77,.15),
        copper=finish('NBR • darkened copper',(.36,.132,.055),.39,.69,.19),
        red=finish('NBR • buffer vermilion',(.31,.041,.018),.57,.18,.23),
        wood=finish('NBR • oxblood carriage varnish',(.183,.055,.026),.43,.15,.25),
        wood2=finish('NBR • raised mahogany panels',(.245,.090,.036),.46,.16,.24),
        gold=finish('NBR • ochre lining',(.587,.355,.103),.43,.36),
        roof=finish('NBR • sooted carriage canvas',(.169,.167,.151),.83,.04,.52),
        glass=finish('NBR • reflecting compartment glazing',(.026,.058,.061),.15,.62,.1),
        linen=finish('NBR • travellers and linen',(.194,.151,.092),.81),
        coal=finish('NBR • wet steam coal',(.024,.025,.028),.40,.32,.80),
        coal2=finish('NBR • fresh fracture',(.045,.042,.044),.40,.34,.67),
        pearl=finish('NBR • lamp reflector',(.71,.623,.398),.30,.62),
    )


def arched_roof(p,lo,hi,half_y,eave,camber,mat):
    verts=[]
    n=16
    for x in (lo,hi):
        for i in range(n+1):
            y=-half_y+2*half_y*i/n
            verts.append((x,y,eave+camber*(1-(y/half_y)**2)))
    p.add(verts,[(i,i+n+1,i+n+2,i+1) for i in range(n)],mat)
    for x in (lo,hi):
        p.add([(x,y,eave+camber*(1-(y/half_y)**2)) for y in [-half_y+2*half_y*i/n for i in range(n+1)]],
              [tuple(range(n+1))],mat)
    for sign in (-1,1):
        p.rod((lo,sign*half_y,eave),(hi,sign*half_y,eave),.025,mat,8)


def rivet_line(p,a,b,count,r,mat,normal=(0,1,0)):
    start,end=Vector(a),Vector(b)
    n=Vector(normal)*r*.60
    for i in range(count):
        center=start.lerp(end,i/max(count-1,1))
        p.rod(center,center+n,r,mat,8,r*.81)


def buffer_pair(p,x,z,sign,pal,wide=1.51):
    for side in (-1,1):
        y=side*wide/2
        p.rod((x,y,z),(x+sign*.18,y,z),.121,pal['iron'])
        p.rod((x+sign*.1,y,z),(x+sign*.29,y,z),.079,pal['moy'])
        p.rod((x+sign*.27,y,z),(x+sign*.325,y,z),.211,pal['iron'],24,.18)
    p.box((x,0,z-.12),(.12,.105,.2),pal['steel'])
    p.rod((x+sign*.03,0,z-.07),(x+sign*.26,0,z-.21),.038,pal['iron'],8)


def wheelset(group,root,p,x,r,driving=False,idx=0,quarter=0.):
    wheel=Parts()
    wheel.rod((0,-.90,0),(0,.90,0),.105 if driving else .083,p['iron'],14)
    for s in (-1,1):
        y=s*.7515
        wheel.annulus(0,y,0,r,r-.072,.111,p['steel'],48 if driving else 32)
        wheel.annulus(0,y-s*.065,0,r+.022,r-.095,.020,p['iron'],48 if driving else 32)
        wheel.annulus(0,y,0,r-.063,r-.128,.107,p['green'] if driving else p['iron'],48 if driving else 32)
        wheel.rod((0,y-.080,0),(0,y+.080,0),r*.20,p['green'] if driving else p['iron'],22)
        n=17 if driving else 10
        if driving:
            for i in range(n):
                ang=i*tau/n
                wheel.rod((r*.12*cos(ang),y,r*.12*sin(ang)),((r-.112)*cos(ang),y,(r-.112)*sin(ang)),
                          .046,p['green'],7,.034)
            phase = quarter + (0 if s<0 else pi/2)
            crank=(.325*sin(phase),y,.325*cos(phase))
            wheel.rod(crank,(crank[0],y+s*.228,crank[2]),.084,p['moy'],20)
            # Cast-in balancing weight opposite the crank.
            base = -pi/2 - phase
            angs=[base+(-.69+1.38*i/12) for i in range(13)]
            verts=[(rr*cos(t),y+s*.064,rr*sin(t)) for rr in (r*.64,r*.865) for t in angs]
            wheel.add(verts,[(i,i+1,14+i,13+i) for i in range(12)],p['green'])
        else:
            for i in range(n):
                ang=i*tau/n
                wheel.rod((.09*cos(ang),y,.09*sin(ang)),((r-.102)*cos(ang),y,(r-.102)*sin(ang)),.026,p['iron'],6,.031)
        wheel.rod((0,y+s*.068,0),(0,y+s*.13,0),.092,p['moy'],16)
    ob=wheel.mesh('NBR • '+('driving axle' if driving else 'carrying axle')+' %02d'%idx,group,root)
    ob.location=(x,0,r)
    for frame in (1,361):
        ob.rotation_euler.y=(frame-FIRST)*SPEED/r
        ob.keyframe_insert(data_path='rotation_euler',index=1,frame=frame)
    return ob


def locomotive(p,m):
    p.box((.04,0,1.10),(7.61,1.47,.36),m['iron'])
    p.box((-.07,0,1.35),(7.78,2.31,.104),m['iron'])
    for s in (-1,1):
        p.box((-.06,s*1.137,1.34),(7.8,.036,.049),m['brass'])
        p.box((-.04,s*.59,.891),(6.76,.11,.206),m['iron'])
        p.rod((.44,s*.76,.75),(1.29,s*.76,.75),.191,m['iron'],24)
        for x in (.55,.71,.96,1.18):
            p.rod((x,s*.76,.75),(x+.036,s*.76,.75),.198,m['moy'],20)
        p.beam((1.07,s*.86,.51),(2.66,s*.86,.51),.078,.118,m['iron'])
        p.rod((3.34,s*.925,.69),(3.67,s*.924,.092),.037,m['iron'],8)
    for x in (-3.95,3.88):
        p.box((x,0,1.032),(.15,2.55,.322),m['red'])
        buffer_pair(p,x+.055*(1 if x>0 else -1),1.01,1 if x>0 else -1,m)
        for s in (-1,1):
            for y in (.22,.43,.99,1.16):
                for z in (.945,1.12):
                    xx=x+.077*(1 if x>0 else -1)
                    p.rod((xx,s*y,z),(xx+.008*(1 if x>0 else -1),s*y,z),.026,m['iron'],8)
    # Boiler from firebox to forward smokebox and bolted door.
    p.box((-1.85,0,1.948),(1.24,1.47,1.07),m['green'])
    p.rod((-1.98,0,2.28),(2.13,0,2.28),.791,m['green'],54,.745)
    for i,x in enumerate((-1.69,-.93,-.12,.70,1.52,2.08)):
        r=.792-((x+1.98)/4.11)*.046
        p.rod((x,0,2.28),(x+.051,0,2.28),r+.009,m['iron'],54)
        p.rod((x+.007,0,2.28),(x+.017,0,2.28),r+.013,m['brass'],54)
    p.rod((2.08,0,2.28),(2.975,0,2.28),.768,m['black'],56)
    p.rod((2.96,0,2.28),(3.029,0,2.28),.786,m['iron'],56)
    p.rod((3.0,0,2.28),(3.098,0,2.28),.680,m['iron'],56,.626)
    p.rod((3.087,0,2.28),(3.139,0,2.28),.618,m['black'],56,.575)
    p.rod((3.138,0,2.28),(3.225,0,2.28),.086,m['steel'],20)
    p.rod((3.199,-.171,2.18),(3.199,.165,2.38),.026,m['moy'],12)
    p.rod((3.192,-.164,2.378),(3.194,.173,2.168),.025,m['moy'],12)
    for z in (2.03,2.49):
        p.box((3.106,-.447,z),(.09,.36,.051),m['moy'])
        p.rod((3.082,-.59,z-.077),(3.082,-.59,z+.089),.044,m['steel'],14)
    for i in range(42):
        th=tau*i/42
        y,z=.727*cos(th),2.28+.727*sin(th)
        p.rod((3.005,y,z),(3.041,y,z),.029,m['moy'],8)
    for s in (-1,1):
        for x in (-1.47,-.34,.78,1.82,2.63):
            p.rod((x,s*.70,2.47),(x,s*.822,2.49),.023,m['brass'],9)
        p.rod((-1.9,s*.824,2.49),(2.90,s*.824,2.49),.023,m['moy'],14)
        p.rod((-1.94,s*.741,1.89),(.72,s*.741,1.90),.027,m['copper'],12)
    p.lathe(2.54,0,[(2.946,.271),(3.059,.231),(3.151,.155),(3.83,.151),(3.961,.215),(4.013,.228)],m['black'],44)
    p.lathe(2.54,0,[(3.89,.179),(3.965,.222),(4.011,.228),(4.035,.223),(4.035,.156),(3.96,.147)],m['copper'],44)
    p.lathe(.292,0,[(2.994,.335),(3.081,.328),(3.145,.275),(3.38,.27),(3.49,.221),(3.53,.0)],m['brass'],40)
    p.lathe(-1.36,0,[(2.974,.224),(3.073,.199),(3.222,.125),(3.249,.150)],m['green'],28)
    for y in (-.102,.102):
        p.rod((-1.35,y,3.209),(-1.35,y,3.436),.034,m['brass'],12)
    p.rod((-1.57,-.083,3.159),(-1.15,.076,3.421),.024,m['moy'],10)
    # Open cab with curved shoulder sheets and spectacle window rings.
    p.box((-2.99,0,1.53),(1.83,2.28,.134),m['iron'])
    p.box((-2.16,0,2.366),(.089,2.15,1.42),m['green'])
    for s in (-1,1):
        p.box((-2.947,s*1.066,2.081),(1.61,.067,1.12),m['green'])
        p.box((-2.324,s*1.066,2.970),(.34,.073,.79),m['green'])
        p.box((-2.989,s*1.104,2.090),(1.46,.023,.864),m['gold'])
        p.box((-2.989,s*1.123,2.090),(1.424,.018,.83),m['leaf'])
        p.rod((-3.73,s*1.07,1.50),(-3.73,s*1.07,2.66),.026,m['brass'],12)
        p.rod((-3.15,s*1.072,2.63),(-3.15,s*1.072,3.616),.027,m['iron'],12)
        p.rod((-3.731,s*1.07,3.583),(-3.731,s*1.07,3.798),.022,m['brass'],12)
        p.rod((-3.67,s*1.09,1.40),(-3.67,s*1.221,.57),.039,m['iron'],8)
        for j in range(3):
            p.box((-3.50,s*(1.105+j*.03),1.19-j*.232),(.48,.248,.051),m['iron'])
    # Circular spectacle openings made from extruded polygon sectors, not painted discs.
    x=-2.158
    for s in (-1,1):
        yc=s*.537;zc=3.226
        for i in range(32):
            a,b=tau*i/32,tau*(i+1)/32
            def pt(t,r):
                return (x,yc+r*cos(t),zc+r*sin(t))
            def outside(t):
                c,ss=cos(t),sin(t)
                r=min(.542/max(abs(c),1e-5),(.534 if ss>=0 else .217)/max(abs(ss),1e-5))
                return pt(t,r)
            p.add([pt(a,.193),pt(b,.193),outside(b),outside(a)],[(0,1,2,3)],m['green'])
            p.rod(pt(a,.201),pt(b,.201),.018,m['brass'],8)
    arched_roof(p,-3.93,-2.015,1.166,3.614,.249,m['iron'])
    p.rod((-1.952,-.28,3.02),(-1.952,-.28,3.513),.025,m['brass'],12)
    p.lathe(-1.952,-.28,[(3.46,.05),(3.55,.05),(3.57,.032)],m['brass'],16)
    # Splashers cover the driving tyre only above the low running plate.
    for x in DRIVERS:
        for s in (-1,1):
            for i in range(20):
                a,b=.40+(pi-.80)*i/20,.40+(pi-.80)*(i+1)/20
                corners=[(x+.991*cos(t),s*y,DRIVER_R+.991*sin(t)) for y,t in ((.73,a),(.992,a),(.992,b),(.73,b))]
                p.add(corners,[(0,1,2,3)],m['green'])
                lip=[(x+r*cos(t),s*.994,DRIVER_R+r*sin(t)) for r,t in ((.991,a),(.991,b),(.927,b),(.927,a))]
                p.add(lip,[(0,1,2,3)],m['brass'])
    for x,y,z in ((3.41,-.886,1.58),(3.41,.886,1.58),(3.04,0,3.032)):
        p.box((x,y,z),(.213,.232,.242),m['iron'])
        p.rod((x+.097,y,z),(x+.143,y,z),.093,m['brass'],20)
        p.rod((x+.138,y,z),(x+.147,y,z),.072,m['pearl'],20)
        p.lathe(x,y,[(z+.124,.092),(z+.19,.063),(z+.204,.055)],m['iron'],14)
    # Cab backhead, regulator and visible crew silhouettes.
    p.rod((-2.56,0,2.16),(-2.22,0,2.16),.684,m['black'],34)
    p.rod((-2.571,0,2.13),(-2.78,.27,2.465),.021,m['brass'],10)
    for s in (-1,1):
        p.rod((-2.549,s*.32,1.91),(-2.549,s*.32,2.64),.031,m['brass'],10)
    for x,y in [(-2.96,-.68),(-3.37,.64)]:
        p.lathe(x,y,[(1.61,.12),(2.22,.145),(2.34,.213),(2.71,.194),(2.85,.09)],m['iron'],13)
        p.lathe(x,y,[(2.83,.081),(2.88,.121),(3.045,.126),(3.10,.092)],m['linen'],14)
        p.lathe(x,y,[(3.053,.158),(3.079,.154),(3.117,.117),(3.149,.086),(3.149,0)],m['black'],16)


def tender(p,m):
    center=-6.34
    p.box((center,0,1.01),(4.55,1.66,.34),m['iron'])
    p.box((center,0,1.263),(4.62,2.39,.139),m['iron'])
    p.box((center,0,1.843),(4.16,2.20,1.185),m['green'])
    for sign in (-1,1):
        y=sign*1.125
        p.box((center,y,1.877),(3.96,.045,1.016),m['brass'])
        p.box((center,y+sign*.017,1.877),(3.916,.037,.976),m['leaf'])
        p.box((center,y+sign*.038,1.877),(3.56,.02,.727),m['green'])
        p.box((center,y,2.528),(4.17,.13,.212),m['green'])
        for j in (0,1):
            p.rod((-8.35,sign*(1.126+j*.017),2.642+j*.113),(-4.379,sign*(1.126+j*.017),2.642+j*.113),.024,m['moy'],10)
        for x in (-8.34,-7.49,-6.41,-5.32,-4.38):
            p.rod((x,y,2.50),(x,y,2.77),.024,m['moy'],9)
        for x in (-7.89,-6.38,-4.89):
            p.box((x,sign*.92,.699),(.42,.249,.309),m['iron'])
            p.box((x,sign*1.062,.688),(.235,.084,.191),m['moy'])
            for j in range(4):
                p.beam((x-.405+j*.05,sign*.947,.866+j*.025),(x,sign*.947,.91+j*.025),.087,.024,m['iron'])
                p.beam((x,sign*.947,.91+j*.025),(x+.405-j*.05,sign*.947,.866+j*.025),.087,.024,m['iron'])
        rivet_line(p,(-8.23,y+sign*.058,1.419),(-4.455,y+sign*.058,1.419),21,.018,m['brass'],(0,sign,0))
    for x in (-8.38,-4.292):
        p.box((x,0,2.476),(.119,2.26,.364),m['green'])
    p.box((-8.678,0,1.037),(.165,2.48,.253),m['red'])
    buffer_pair(p,-8.72,1.01,-1,m)
    p.box((center,0,2.44),(4.1,2.12,.14),m['black'])
    rng=Random(631)
    for i in range(235):
        x=center+rng.uniform(-1.97,1.97)
        y=rng.uniform(-1.02,1.02)
        dome=max(0,1-((x-center)/2.25)**2-(y/1.31)**2)
        z=2.50+.395*dome+rng.uniform(-.048,.048)
        rx,ry,rz=rng.uniform(.10,.23),rng.uniform(.09,.21),rng.uniform(.07,.155)
        twist=rng.uniform(0,tau)
        vs=[(x+cos(twist+j*tau/5)*rx,y+sin(twist+j*tau/5)*ry,z+rng.uniform(-.033,.033)) for j in range(5)]
        vs.extend([(x+rx*.15,y-ry*.18,z+rz),(x-rx*.1,y,z-rz)])
        p.add(vs,[(j,(j+1)%5,5) for j in range(5)]+[((j+1)%5,j,6) for j in range(5)],m['coal' if i%5 else 'coal2'])


def coach(p,m,x0,index):
    length=9.42
    front=x0+length*.5
    rear=x0-length*.5
    p.box((x0,0,1.062),(length+.16,1.775,.27),m['iron'])
    p.box((x0,0,1.269),(length,2.36,.132),m['iron'])
    p.box((x0,0,1.80),(length,2.285,.969),m['wood'])
    p.box((x0,0,2.56),(length-.21,1.99,.85),m['black'])
    arched_roof(p,rear-.104,front+.104,1.258,3.077,.288,m['roof'])
    for end in (rear,front):
        s=-1 if end==rear else 1
        p.box((end,0,2.18),(.087,2.292,1.804),m['wood'])
        p.box((end+s*.043,0,2.923),(.032,2.17,.226),m['wood2'])
        p.box((end+s*.072,0,1.047),(.119,2.36,.289),m['iron'])
        buffer_pair(p,end+s*.085,1.014,s,m)
    nc=5
    step=(length-.18)/nc
    for side in (-1,1):
        y=side*1.166
        p.box((x0,side*1.237,.860),(length-.19,.226,.073),m['iron'])
        p.box((x0,side*1.09,1.17),(length-.12,.361,.047),m['wood2'])
        p.box((x0,y,2.98),(length,.086,.169),m['wood2'])
        for z in (1.38,2.169,2.922):
            p.box((x0,y+side*.044,z),(length-.105,.020,.018),m['gold'])
        for j in range(nc):
            c=rear+.09+step*(j+.5)
            p.box((c,y,1.774),(.646,.066,.874),m['wood2'])
            p.box((c,y+side*.039,1.747),(.522,.021,.588),m['wood'])
            p.box((c,y+side*.026,2.582),(.664,.071,.721),m['wood2'])
            p.box((c,y+side*.071,2.595),(.53,.012,.565),m['glass'])
            p.box((c+.242,y+side*.075,2.185),(.135,.055,.021),m['brass'])
            p.rod((c+.364,y+side*.062,1.906),(c+.364,y+side*.062,2.293),.012,m['brass'],8)
            for s in (-1,1):
                q=c+s*(step/4+.176)
                w=step/2-.383
                p.box((q,y,2.574),(w,.070,.73),m['wood2'])
                p.box((q,y+side*.043,2.59),(w-.114,.021,.569),m['glass'])
                p.box((q,y+side*.022,1.744),(w-.06,.062,.605),m['wood2'])
                p.box((q,y+side*.059,1.744),(w-.13,.02,.512),m['wood'])
                if (j+index+(s>0))%4==0:
                    p.box((q+s*w*.20,y+side*.060,2.69),(w*.26,.012,.362),m['linen'])
            p.box((c,y+side*.086,1.441),(.181,.012,.083),m['gold'])
        for x in (x0-2.81,x0,x0+2.81):
            p.box((x,side*.919,.637),(.30,.20,.26),m['iron'])
            for j in range(3):
                p.beam((x-.46+j*.062,side*.985,.81+j*.023),(x,side*.985,.86+j*.023),.071,.022,m['moy'])
                p.beam((x,side*.985,.86+j*.023),(x+.46-j*.062,side*.985,.81+j*.023),.071,.022,m['moy'])
        p.beam((front-.65,side*.74,1.035),(x0,side*.74,.77),.041,.041,m['moy'])
        p.beam((x0,side*.74,.77),(rear+.65,side*.74,1.035),.041,.041,m['moy'])
    for j in range(5):
        x=rear+.85+j*(length-1.7)/4
        p.lathe(x,0,[(3.342,.104),(3.401,.103),(3.449,.148),(3.479,.109),(3.485,0)],m['black'],14)


def embossed_tender(group,root,m):
    for sign in (-1,1):
        font=bpy.data.curves.new('N.B.R. tender lettering','FONT')
        font.body='N.     B.     R.'
        font.align_x='CENTER'
        font.align_y='CENTER'
        font.size=.324
        font.extrude=.002
        font.materials.append(m['gold'])
        ob=bpy.data.objects.new('NBR • tender lettering',font)
        group.objects.link(ob);ob.parent=root
        ob.location=(-6.34,sign*1.183,1.90)
        ob.rotation_euler=(pi/2,0,0 if sign<0 else pi)


def rods(group,root,m):
    result=[]
    for side in (-1,1):
        piece=Parts()
        y=side*1.015
        x0,x1=DRIVERS
        piece.beam((x0,y,0),(x1,y,0),.074,.100,m['steel'])
        piece.beam((x0+.163,y+side*.037,.003),(x1-.162,y+side*.037,.003),.027,.044,m['moy'])
        for x in DRIVERS:
            piece.rod((x,y-.085,0),(x,y+.085,0),.146,m['steel'],26)
            piece.rod((x,y+side*.057,0),(x,y+side*.109,0),.086,m['moy'],20)
            piece.rod((x,y+side*.101,0),(x,y+side*.123,0),.064,m['steel'],6)
            piece.box((x,y,.148),(.061,.07,.049),m['brass'])
        obj=piece.mesh('NBR • eccentric and coupling rod',group,root)
        phase=0 if side<0 else pi/2
        for f in range(143,362):
            theta=(f-FIRST)*SPEED/DRIVER_R+phase
            obj.location=(.325*sin(theta),0,DRIVER_R+.325*cos(theta))
            obj.keyframe_insert('location',frame=f)
        result.append(obj)
    return result


def steam_plume(group,root):
    """Continuous metre-scale turbulent volume leaving the moving chimney."""
    mat=bpy.data.materials.new('NBR • drifting coal exhaust and steam')
    mat.use_nodes=True
    tree=mat.node_tree
    tree.nodes.clear()
    def node(kind,label):
        n=tree.nodes.new(kind);n.label=label;return n
    def connect(source,dest):
        if isinstance(source,bpy.types.NodeSocket):
            tree.links.new(source,dest)
        else:dest.default_value=source
    def op(kind,a,b):
        n=node('ShaderNodeMath',kind);n.operation=kind
        connect(a,n.inputs[0]);connect(b,n.inputs[1])
        return n.outputs[0]
    def ramp(source,values):
        n=node('ShaderNodeValToRGB','Density falloff');connect(source,n.inputs[0])
        for i,(v,c) in enumerate(values):
            item=n.color_ramp.elements[i] if i<2 else n.color_ramp.elements.new(v)
            item.position=v;item.color=(c,c,c,1)
        return n.outputs[0]
    co=node('ShaderNodeTexCoord','Train-local metres').outputs['Object']
    sep=node('ShaderNodeSeparateXYZ','Trailing distance');connect(co,sep.inputs[0])
    x,y,z=sep.outputs
    dist=op('MAXIMUM',.001,op('SUBTRACT',2.55,x))
    t=node('ShaderNodeValue','Convected field')
    for f in (1,361):
        t.outputs[0].default_value=(f-FIRST)*.115
        t.outputs[0].keyframe_insert(data_path='default_value',frame=f)
    tv=t.outputs[0]
    drift=node('ShaderNodeCombineXYZ','Rearward plume transport')
    connect(tv,drift.inputs['X']);connect(op('MULTIPLY',tv,-.14),drift.inputs['Z'])
    moving=node('ShaderNodeVectorMath','Moving plume texture');moving.operation='ADD'
    connect(co,moving.inputs[0]);connect(drift.outputs[0],moving.inputs[1])
    turb=node('ShaderNodeTexNoise','Breaking wisps')
    connect(moving.outputs[0],turb.inputs['Vector'])
    turb.inputs['Scale'].default_value=.55;turb.inputs['Detail'].default_value=3.5
    turb.inputs['Roughness'].default_value=.67;turb.inputs['Distortion'].default_value=.48
    d0=op('SUBTRACT',turb.outputs['Fac'],.50)
    cy=op('ADD',op('MULTIPLY',dist,.145),op('MULTIPLY',d0,op('ADD',.61,op('MULTIPLY',dist,.084))))
    cz=op('ADD',3.499,op('MULTIPLY',1.551,op('SQRT',op('ADD',dist,.127),0)))
    cz=op('ADD',cz,op('MULTIPLY',d0,op('ADD',.58,op('MULTIPLY',dist,.075))))
    ry=op('ADD',.208,op('MULTIPLY',dist,.116))
    rz=op('ADD',.263,op('MULTIPLY',dist,.120))
    ey=op('DIVIDE',op('SUBTRACT',y,cy),ry)
    ez=op('DIVIDE',op('SUBTRACT',z,cz),rz)
    ell=op('ADD',op('MULTIPLY',ey,ey),op('MULTIPLY',ez,ez))
    envelope=op('MAXIMUM',0,op('SUBTRACT',1.22,ell))
    rough=op('MAXIMUM',.022,op('MULTIPLY',3.6,op('SUBTRACT',turb.outputs['Fac'],.268)))
    lifetime=ramp(op('DIVIDE',dist,29),[(0,.97),(.49,.72),(.91,.13),(1.,0.)])
    rhythm=op('ADD',.81,op('MULTIPLY',.205,op('SINE',op('ADD',op('MULTIPLY',dist,2.10),op('MULTIPLY',tv,-2.8)),0)))
    density=op('MULTIPLY',1.08,op('MULTIPLY',envelope,op('MULTIPLY',rough,op('MULTIPLY',rhythm,lifetime))))
    vol=node('ShaderNodeVolumePrincipled','Damp steam and soot')
    connect(density,vol.inputs['Density'])
    vol.inputs['Anisotropy'].default_value=.20
    colour=node('ShaderNodeValToRGB','Hot smoke cooling in sea air')
    connect(op('DIVIDE',dist,18),colour.inputs[0])
    for e,(position,c) in zip(colour.color_ramp.elements,[(0,(.30,.29,.28,1)),(.67,(.71,.73,.74,1))]):
        e.position=position;e.color=c
    connect(colour.outputs[0],vol.inputs['Color'])
    out=node('ShaderNodeOutputMaterial','Steam');connect(vol.outputs['Volume'],out.inputs['Volume'])
    b=Parts()
    b.box((-11.865,1.9,8.71),(28.92,10.,10.4),mat)
    plume=b.mesh('NBR • drifting chimney exhaust',group,root)
    plume.display_type='WIRE'
    return plume


def interpolate(owner):
    anim=owner.animation_data
    if anim is None or anim.action is None:return
    for layer in anim.action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for curve in bag.fcurves:
                    mode='CONSTANT' if curve.data_path in ('hide_render','hide_viewport') else 'LINEAR'
                    for key in curve.keyframe_points:key.interpolation=mode


def build_train(scene):
    group=bpy.data.collections.new('1890 • North British passenger train')
    scene.collection.children.link(group)
    root=bpy.data.objects.new('NBR • motion above the Forth',None)
    group.objects.link(root)
    root.empty_display_size=1.
    root['Reference']='Historic Environment Scotland, archive DP 108475, circa 1890. Interpreted consist.'
    root['Railhead Z']=RAIL_Z
    root['Local chimney']=(2.54,0.,4.03)
    m=palette()
    body=Parts()
    locomotive(body,m)
    tender(body,m)
    coaches=[-13.823-i*10.258 for i in range(4)]
    for i,x in enumerate(coaches):coach(body,m,x,i)
    body.mesh('NBR • engine tender and four compartment carriages',group,root)
    embossed_tender(group,root,m)
    for i,x in enumerate(DRIVERS):wheelset(group,root,m,x,DRIVER_R,True,idx=i)
    for i,x in enumerate((1.337,2.91)):wheelset(group,root,m,x,.487,idx=i+2)
    for i,x in enumerate((-7.89,-6.38,-4.89)):wheelset(group,root,m,x,.539,idx=i+4)
    for c,x in enumerate(coaches):
        for j,dx in enumerate((-2.81,0,2.81)):wheelset(group,root,m,x+dx,.514,idx=7+c*3+j)
    rods(group,root,m)
    plume=steam_plume(group,root)
    interpolate(plume.data.materials[0].node_tree)
    for f in (1,361):
        root.location=(engine_x(f),TRACK_Y,RAIL_Z)
        root.keyframe_insert(data_path='location',frame=f)
    for ob in group.objects:
        for f,hidden in [(1,True),(144,True),(145,False)]:
            ob.hide_render=hidden;ob.keyframe_insert('hide_render',frame=f)
            ob.hide_viewport=hidden;ob.keyframe_insert('hide_viewport',frame=f)
        interpolate(ob)
    scene.frame_set(scene.frame_current)
    return root
