"""Archival silhouette candidate, based on the HES North British image DP 108475.

The wheel centres and contacts stay fixed. The upper sheet and cladding
profiles are interpretations from a single three-quarter photograph.
"""
from math import atan2, cos, pi, sin, sqrt, tau
import bpy
import bmesh
from mathutils import Vector
from .engine import Builder, ink


def components(obj, predicate, scale_dome=False):
    bm=bmesh.new()
    bm.from_mesh(obj.data)
    unseen=set(bm.verts)
    drop=[]
    while unseen:
        v=unseen.pop()
        connected=[v]
        stack=[v]
        while stack:
            v=stack.pop()
            for edge in v.link_edges:
                q=edge.other_vert(v)
                if q in unseen:
                    unseen.remove(q);connected.append(q);stack.append(q)
        if min(v.co.x for v in connected)>1.4 or max(v.co.x for v in connected)<-4.3:continue
        aa=list(zip(*(tuple(v.co) for v in connected)))
        xmin,ymin,zmin=(min(c) for c in aa)
        xmax,ymax,zmax=(max(c) for c in aa)
        if scale_dome and xmin>-.090 and xmax<.67 and ymin>-.364 and ymax<.364 and zmin>2.96 and zmax>3.49:
            for vertex in connected:
                z=vertex.co.z
                u=max(0.,z-2.99)
                vertex.co.z=z+.56*u
                factor=1.035
                vertex.co.x=.292+(vertex.co.x-.292)*factor
                vertex.co.y*=factor
            continue
        if predicate(xmin,xmax,ymin,ymax,zmin,zmax):drop.extend(connected)
    bmesh.ops.delete(bm,geom=drop,context='VERTS')
    bm.to_mesh(obj.data);bm.free();obj.data.update()


def previous_cab(a,b,c,d,e,f):
    # Identify detached former side/roof pieces by exact ranges within the body.
    if b>-1.96 or a<-3.997 or e<1.409:return False
    y=(c+d)*.5
    span=b-a
    front=abs((a+b)*.5+2.158)<.043
    woodside=abs(y)>1.016 and b<-2.005 and a>-3.78 and e>1.465 and f>1.59
    if woodside and e<=1.469 and f<1.57:return False
    if woodside:return True
    if front and e>1.62 and f>2.97:return True
    if e>3.575 and a<-2.001 and b<-2.002 and f>3.608:return True
    return False


def old_splash(a,b,c,d,e,f):
    return -3.14<a and b<1.01 and .970<abs((c+d)*.5)<1.035 and e>1.38 and f<1.980


def rolled_section(theta):
    # Rounded shoulders turn into a shallow arched crown and into the cab sides.
    # A superellipse keeps the middle broad without a flat plate overhang.
    return 1.074*sin(theta),3.125+.449*max(0.,cos(theta))**.53


def rolled_arch(b,m):
    start,end=-2.95,-1.67
    n=64
    curve=[rolled_section(-pi/2+pi*j/n) for j in range(n+1)]
    vs=[(x,y,z+lift) for lift in (-.030,0.) for x in (start,end) for y,z in curve]
    row=n+1
    fs=[]
    for j in range(n):
        fs.extend([(j,j+1,row+j+1,row+j),(2*row+j,3*row+j,3*row+j+1,2*row+j+1),
                   (j,2*row+j,2*row+j+1,j+1),(row+j,row+j+1,3*row+j+1,3*row+j)])
    fs.extend([(0,row,3*row,2*row),(n,n+2*row,n+3*row,n+row)])
    b.patch(vs,fs,m['top'],True)
    for x in (start+.014,end-.012):
        b.sweep([(x,y,z-.004) for y,z in curve],.011,m['edge'],12)
    for x in (-2.883,-1.757):
        b.sweep([(x,y*.987,z-.042) for y,z in curve],.019,m['frame'],10)


def bezier(start,c1,c2,end,steps=13):
    return [tuple((1-u)**3*a+3*(1-u)**2*u*b+3*(1-u)*u**2*c+u**3*d
            for a,b,c,d in zip(start,c1,c2,end)) for u in [i/steps for i in range(steps+1)]]


def sidewall(b,s,m):
    # Upper panel follows the arched front of the cab, with an entry scoop
    # opening to the rear and a rolled return down to the outer footplate.
    p=[(-3.744,1.41),(-3.744,2.270),(-3.383,2.274)]
    p+=bezier(p[-1],(-3.179,2.277),(-3.044,2.349),(-2.993,2.496))[1:]
    p+=bezier(p[-1],(-2.948,2.62),(-2.947,2.778),(-2.95,3.125))[1:]
    p += [(-1.67,3.125),(-1.647,2.744)]
    p+=bezier(p[-1],(-1.644,2.587),(-1.591,2.470),(-1.489,2.339))[1:]
    p+=bezier(p[-1],(-1.407,2.221),(-1.354,2.104),(-1.319,1.956))[1:]
    p+=[(-1.196,1.462),(-1.160,1.41)]
    Y=1.063
    b.plate([(x,s*Y,z) for x,z in p],(0,s*.015,0),m['green'])
    b.sweep([(x,s*(Y+.018),z) for x,z in p[1:-1]],.014,m['edge'],12)
    # Inner fine lining follows the border, easing around the entry rather than
    # painting a rectangular number panel around it.
    et=[(-3.693,1.490),(-3.693,2.207),(-3.376,2.216)]
    et+=bezier(et[-1],(-3.104,2.222),(-2.987,2.365),(-2.956,2.519))[1:]
    et+=bezier(et[-1],(-2.927,2.639),(-2.918,2.855),(-2.920,3.038))[1:]
    b.sweep([(x,s*(Y+.017),z) for x,z in et],.0042,m['line'],10)
    for dx in (-3.655,-3.459,-3.247,-3.035,-2.824,-2.613):
        b.head((dx,s*(Y+.016),1.446),(0,s,0),.008,m['edge'])
    # The inner and outer weatherboards make a shallow folded edge around
    # the firebox, then run into the continuous low axle-box fairing.
    front=[(-1.709,3.106),(-1.703,2.764)]
    front+=bezier(front[-1],(-1.704,2.585),(-1.655,2.441),(-1.552,2.304))[1:]
    front+=bezier(front[-1],(-1.480,2.190),(-1.425,2.081),(-1.389,1.940))[1:]
    front +=[(-1.272,1.499),(-1.633,1.499)]
    b.sweep([(x,s*(Y+.016),z) for x,z in front],.0055,m['line'],10)
    # Unlettered oval works plate; no unsupported engine number or builder.
    center=(-2.392,s*(Y+.016),1.899);normal=(0,s,0)
    b.lathe(center,normal,[(0,.091),(.009,.093),(.014,.088),(.014,.002)],m['rod'],36)
    b.lathe(center,normal,[(.014,.077),(.015,.079),(.019,.077),(.019,.002)],m['edge'],36)
    for dx in (-.071,.071):b.head((center[0]+dx,center[1]+s*.019,center[2]),normal,.005,m['rod'])
    # Entry handrails are carried on two physically inset bosses.
    rx=-3.723
    for z in (1.413,2.248):
        b.lathe((rx,s*Y,z),(0,s,0),[(0,.030),(.051,.027),(.063,.016)],m['edge'],18)
    b.sweep([(rx,s*1.105,1.39),(rx,s*1.120,1.419),(rx,s*1.122,2.219),
             (rx,s*1.113,2.247),(rx,s*1.085,2.260)],.015,m['rod'],14)


def front_sheet(b,m):
    # Build two annular plate halves between the rounded outer profile and
    # each spectacle. Ray intersections with each half-profile create real holes.
    xx=-1.674
    roof=[rolled_section(-pi/2+pi*j/96) for j in range(97)]
    halves=[[(0,2.439),(1.066,2.439),(1.074,3.125)]+list(reversed(roof[48:]))[1:]+[(0,2.439)]]
    for side in (-1,1):
        perim=halves[0][:-1]
        cy,cz=.728,3.173;rt=.225
        # Include rays to polygon corners as well as uniform circle samples.
        angles=sorted(set(round(atan2(z-cz,y-cy)%tau,7) for y,z in perim)
                     |{round(tau*i/90,7) for i in range(90)})
        vs=[]
        for band in (0,1):
            for angle in angles:
                dy,dz=cos(angle),sin(angle)
                rr=rt
                if band==1:
                    rr=100.
                    for i,(y,z) in enumerate(perim):
                        ny,nz=perim[(i+1)%len(perim)]
                        ey,ez=ny-y,nz-z
                        det=dy*ez-dz*ey
                        if abs(det)<1e-9:continue
                        d0,d1=y-cy,z-cz
                        t=(d0*ez-d1*ey)/det
                        q=(d0*dz-d1*dy)/det
                        if t>0 and -1e-5<=q<=1.00001:rr=min(rr,t)
                    if rr==100.:raise ValueError('Cab front silhouette intersection failed')
                vs.append((xx,side*(cy+rr*dy),cz+rr*dz))
        n=len(angles)
        b.patch(vs,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],m['green'])
        b.lathe((xx,side*cy,cz),(1,0,0),[(-.019,rt+.025),(.009,rt+.024),(.026,rt+.016),
                    (.034,rt+.003),(.031,rt-.010),(.020,rt-.014),(-.019,rt-.012)],m['frame'],96)
        b.lathe((xx,side*cy,cz),(1,0,0),[(.029,rt+.011),(.036,rt+.008),(.037,rt+.002),
                    (.033,rt-.001)],m['rod'],96)
        b.lathe((xx,side*cy,cz),(1,0,0),[(.014,.0002),(.014,rt-.009),
                   (.021,rt-.010),(.022,.0002)],m['glass'],72)
        for i in range(10):
            a=tau*i/10+.11
            b.head((xx+.029,side*cy+(rt+.018)*cos(a),cz+(rt+.018)*sin(a)),
                   (1,0,0),.0048,m['frame'])


def running_splash(b,side,m):
    # Continuous outside sheet carries boiler cladding and encloses both wheel
    # arcs. Inner crown clearance remains unchanged for the actual tyres.
    p=[(-3.14,1.408),(-3.14,1.584),(-2.882,1.681),(-2.455,1.855),(-2.133,1.96),
       (-1.906,1.959),(-1.685,1.900),(-1.352,1.806),(-1.184,1.820)]
    p+=bezier(p[-1],(-1.050,1.856),(-.969,1.984),(-.837,2.107))[1:]
    p+=bezier(p[-1],(-.644,2.275),(-.471,2.334),(-.214,2.339))[1:]
    p+=[(.947,2.341),(1.034,2.336),(1.059,2.311),(1.068,2.223),(1.07,1.411)]
    y=1.006
    b.plate([(x,side*y,z) for x,z in p],(0,side*.014,0),m['green'])
    b.sweep([(x,side*(y+.016),z) for x,z in p[1:-1]],.013,m['edge'],12)
    top=[(x,yy,z) for yy in (side*.751,side*(y+.009)) for x,z in p[1:-1]]
    n=len(p)-2
    b.patch(top,[(i,i+1,n+i+1,n+i) for i in range(n-1)],m['green'],True)
    # Lining is light only at grazing angles. The large circle over the wheel
    # belongs to the panelling; the outline above is intentionally continuous.
    aa=[.080+(pi-.160)*j/80 for j in range(81)]
    inner=[(-.029+.922*cos(a),1.454+.773*sin(a)) for a in aa]
    b.sweep([(x,side*(y+.017),z) for x,z in inner],.006,m['line'],10)
    p2=[(-.45,2.261),(.978,2.269),(.985,1.513),(.884,1.511),(.835,1.590)]
    b.sweep([(x,side*(y+.017),z) for x,z in p2],.006,m['line'],10)
    for xx in (-2.07,-.03):
        y2=1.088
        u=[(xx-.345,1.452)]
        u+=bezier(u[-1],(xx-.21,1.463),(xx-.192,1.642),(xx,1.646))[1:]
        u+=bezier(u[-1],(xx+.184,1.639),(xx+.205,1.463),(xx+.344,1.452))[1:]
        b.plate([(x,side*y2,z) for x,z in u+[(xx+.345,1.416),(xx-.345,1.416)]],(0,side*.016,0),m['green'])
        b.sweep([(x,side*(y2+.017),z-.005) for x,z in u],.009,m['edge'],10)
    a=[(-2.750,1.422),(-2.728,1.499),(-2.600,1.507),(-2.411,1.502),
       (-2.300,1.528),(-2.205,1.583),(-2.11,1.592),(-2.008,1.565),
       (-1.931,1.502),(-1.782,1.471),(-.39,1.471),(-.266,1.503),
       (-.170,1.554),(-.049,1.596),(.053,1.582),(.143,1.525),(.211,1.478),(.274,1.454),
       (.286,1.422)]
    b.plate([(x,side*1.104,z) for x,z in a],(0,side*.014,0),m['green'])
    b.sweep([(x,side*1.119,z) for x,z in a[1:-1]],.007,m['line'],10)
    for x in (-2.07,-.03):
        b.lathe((x,side*1.121,1.483),(0,side,0),[(0,.045),(.008,.046),(.015,.036),(.018,.002)],m['rod'],24)


def refine_engine_profile(scene):
    name='North British | archive profile study'
    if bpy.data.collections.get(name):return bpy.data.collections[name]
    body=bpy.data.objects['NBR • engine tender and four compartment carriages']
    base=bpy.data.objects['Engine | smokebox saddle, splasher sheets and firebox plumbing']
    components(body,previous_cab)
    components(base,old_splash,scale_dome=True)
    root=bpy.data.objects['NBR • motion above the Forth']
    col=bpy.data.collections.new(name);scene.collection.children.link(col)
    m={'green':bpy.data.materials['NBR • service green'],
       'line':bpy.data.materials['NBR • ochre lining'],
       'top':bpy.data.materials['NBR • graphite and lampblack'],
       'edge':bpy.data.materials['NBR • graphite and lampblack'],
       'frame':bpy.data.materials['NBR | black-leaded smokebox door'],
       'rod':bpy.data.materials['NBR • oiled rods'],
       'glass':ink('NBR | optically pale cab spectacle',(.95,.98,.96),.065,0,.965)}
    b=Builder()
    rolled_arch(b,m);front_sheet(b,m)
    for s in (-1,1):
        sidewall(b,s,m);running_splash(b,s,m)
    b.result('Cab | rolled roof, cutaway weatherboards and spectacles',col,root,body)
    col['Source']='Historic Environment Scotland DP 108475, near 1890. Silhouette interpreted from a three-quarter photograph.'
    scene.frame_set(scene.frame_current)
    return col
