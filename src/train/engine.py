"""Detail pass for the 4-4-0. Geometry uses the existing train's metre-scale local frame.

Historic Environment Scotland DP 108475 provides the silhouette of the spread
smokebox base, the splasher sheets, door dart, hinges, handrails and headstocks.
This is a period interpretation. No locomotive number or builder's plate is assigned.
"""
from math import pi, tau, cos, sin, sqrt
import bpy
from mathutils import Vector, geometry


class Builder:
    def __init__(self):
        self.verts, self.faces, self.smooth, self.indices, self.mats = [], [], [], [], []

    def patch(self, vs, fs, mat, smooth=False):
        if mat not in self.mats:
            self.mats.append(mat)
        slot, off = self.mats.index(mat), len(self.verts)
        self.verts.extend(tuple(p) for p in vs)
        self.faces.extend(tuple(off+i for i in f) for f in fs)
        self.indices.extend([slot]*len(fs))
        self.smooth.extend([smooth]*len(fs))

    def lathe(self, a, direction, profile, mat, sides=56):
        a = Vector(a)
        axis = Vector(direction).normalized()
        ref = Vector((0,0,1)) if abs(axis.z)<.90 else Vector((0,1,0))
        u = axis.cross(ref).normalized()
        v = axis.cross(u)
        verts = [a+axis*d+r*(u*cos(tau*i/sides)+v*sin(tau*i/sides))
                 for d,r in profile for i in range(sides)]
        faces = []
        for row in range(len(profile)-1):
            for i in range(sides):
                j=(i+1)%sides
                faces.append((row*sides+i,row*sides+j,(row+1)*sides+j,(row+1)*sides+i))
        self.patch(verts,faces,mat,True)

    def sweep(self, path, radii, mat, n=12, closed=False):
        path=[Vector(pt) for pt in path]
        rad=[radii]*len(path) if isinstance(radii,(int,float)) else list(radii)
        verts=[]
        u=None
        for i,(p,r) in enumerate(zip(path,rad)):
            if closed:
                tangent=(path[(i+1)%len(path)]-path[(i-1)%len(path)]).normalized()
            elif i==0:
                tangent=(path[1]-p).normalized()
            elif i==len(path)-1:
                tangent=(p-path[i-1]).normalized()
            else:
                tangent=(path[i+1]-path[i-1]).normalized()
            if u is None:
                u=tangent.cross((0,0,1) if abs(tangent.z)<.9 else (0,1,0)).normalized()
            else:
                u=(u-tangent*u.dot(tangent)).normalized()
            v=tangent.cross(u)
            verts.extend(p+r*(u*cos(tau*j/n)+v*sin(tau*j/n)) for j in range(n))
        faces=[]
        for i in range(len(path) if closed else len(path)-1):
            k=(i+1)%len(path)
            faces.extend((i*n+j,i*n+(j+1)%n,k*n+(j+1)%n,k*n+j) for j in range(n))
        if not closed:
            faces.extend([tuple(reversed(range(n))),tuple((len(path)-1)*n+j for j in range(n))])
        self.patch(verts,faces,mat,True)

    def plate(self, poly, offset, mat):
        pts=[Vector(p) for p in poly]
        d=Vector(offset)
        n=len(pts)
        triangles=geometry.tessellate_polygon([pts])
        fs=[tuple(reversed(tri)) for tri in triangles]
        fs += [tuple(n+i for i in tri) for tri in triangles]
        fs += [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
        self.patch(pts+[p+d for p in pts],fs,mat)

    def block(self, p, dims, mat):
        x,y,z=p
        a,b,c=(v/2 for v in dims)
        v=[(x+i*a,y+j*b,z+k*c) for k in (-1,1) for j in (-1,1) for i in (-1,1)]
        self.patch(v,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)],mat)

    def head(self, p, axis, radius, mat):
        self.lathe(p,axis,[(0,radius),(.28*radius,1.02*radius),(.55*radius,.78*radius),(.74*radius,.44*radius),(.79*radius,.001)],mat,12)

    def result(self, label, collection, root, body):
        me=bpy.data.meshes.new(label)
        me.from_pydata(self.verts,[],self.faces)
        for m in self.mats:me.materials.append(m)
        me.polygons.foreach_set('material_index',self.indices)
        me.polygons.foreach_set('use_smooth',self.smooth)
        me.update()
        ob=bpy.data.objects.new(label,me)
        collection.objects.link(ob)
        ob.parent=root
        if body.animation_data and body.animation_data.action:
            ob.animation_data_create()
            ob.animation_data.action=body.animation_data.action
            ob.animation_data.action_slot=body.animation_data.action_slot
        return ob


def ink(name, color, rough, metal=0.0, transmission=0.0):
    mat=bpy.data.materials.get(name)
    if mat: return mat
    mat=bpy.data.materials.new(name)
    mat.diffuse_color=(*color,1)
    mat.use_nodes=True
    p=mat.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(*color,1)
    p.inputs['Metallic'].default_value=metal
    p.inputs['Roughness'].default_value=rough
    p.inputs['Transmission Weight'].default_value=transmission
    p.inputs['IOR'].default_value=1.52
    return mat


def palette():
    names={'green':'service green','leaf':'varnished panels','iron':'graphite and lampblack',
           'black':'soot','steel':'planished tyre and rod','oiled':'oiled rods',
           'brass':'rubbed brass','copper':'darkened copper','red':'buffer vermilion','lining':'ochre lining'}
    d={k:bpy.data.materials['NBR • '+v] for k,v in names.items()}
    d['gasket']=ink('NBR • joint packing and hose',(.018,.020,.019),.79,.02)
    d['silver']=ink('NBR • lamp silvering',(.45,.463,.428),.185,.88)
    d['glass']=ink('NBR • clear lamp glass',(.92,.963,.95),.076,.0,.88)
    d['wipe']=ink('NBR • buffer polished contact',(.145,.139,.132),.43,.76)
    d['door']=bpy.data.materials.get('NBR | black-leaded smokebox door') or d['black']
    d['dome']=bpy.data.materials.get('NBR | service darkened dome') or d['iron']
    return d


def old_hardware(body):
    """Drop only the disconnected placeholder fittings from the existing joined mesh."""
    import bmesh
    bm=bmesh.new()
    bm.from_mesh(body.data)
    unseen=set(bm.verts)
    kill=[]
    while unseen:
        seed=unseen.pop()
        connected=[seed]
        todo=[seed]
        while todo:
            v=todo.pop()
            for e in v.link_edges:
                q=e.other_vert(v)
                if q in unseen:
                    unseen.remove(q); connected.append(q);todo.append(q)
        X,Y,Z=zip(*(tuple(v.co) for v in connected))
        x0,x1,y0,y1,z0,z1=min(X),max(X),min(Y),max(Y),min(Z),max(Z)
        lamp_lower=x0>3.25 and x1<3.62 and z0>1.44 and z1<1.82
        lamp_upper=x0>2.90 and x1<3.22 and y0>-.14 and y1<.14 and z0>2.89 and z1<3.28
        door=x0>2.94 and x1<3.26 and z0>1.45 and z1<3.085
        front_buffer=x0>3.86 and x1>3.99 and x1<4.40 and z0>.70 and z1<1.25
        dome=x0>-.054 and x1<.634 and z0>2.98 and z1>3.48 and y0<-.25 and y1>.25
        copper_cap=x0>2.29 and x1<2.79 and z0>3.88 and z1>4.030
        trim=x0<-3.949 and x1>3.80 and (1.105<abs(y0)<1.17) and 1.308<z0<1.337 and 1.35<z1<1.371
        if lamp_lower or lamp_upper or door or front_buffer or dome or copper_cap or trim:
            kill.extend(connected)
    bmesh.ops.delete(bm,geom=kill,context='VERTS')
    bm.to_mesh(body.data);bm.free();body.data.update()


def front_end(b,m):
    """A sheet-faced saddle, flanged face ring, dished door, two hinge straps and dart."""
    zc=2.28
    # West side and east side flare out from the smokebox toward the running plate.
    flare=[(.924,1.391),(.910,1.411),(.862,1.453),(.821,1.526),(.791,1.666),
           (.775,1.829),(.761,2.018),(.758,2.121),(.766,2.238),(.772,2.28)]
    outline=[(r*cos(a),zc+r*sin(a)) for r in [.772] for a in [pi*i/62 for i in range(63)]]
    outline+=[(-y,z) for y,z in reversed(flare[:-1])]
    outline += flare[:-1]
    b.plate([(2.975,y,z) for y,z in outline],(.041,0,0),m['iron'])
    for side in (-1,1):
        pts=[(x,side*y,z) for x in (2.111,2.997) for y,z in flare]
        n=len(flare)
        faces=[(i,n+i,n+i+1,i+1) if side>0 else (i,i+1,n+i+1,n+i) for i in range(n-1)]
        b.patch(pts,faces,m['black'],True)
        # Foot and skirt edge; an angle rivets through the lower face.
        lower=[(2.112,side*.919,1.388),(3.001,side*.919,1.388),
               (3.081,side*.922,1.40),(3.077,side*.960,1.403),(2.112,side*.960,1.403)]
        b.plate(lower,(0,0,.012),m['iron'])
        for j in range(7):
            x=2.16+j*.127
            b.head((x,side*.882,1.431),(0,side*.78,.63),.015,m['iron'])
        b.sweep([(3.019,side*y,z) for y,z in flare],.015,m['iron'])
        for y,z in [(.812,1.455),(.706,1.502),(.583,1.504)]:
            b.head((3.016,side*y,z),(1,0,0),.017,m['iron'])
    ax=(1,0,0); cen=(0,0,zc)
    b.lathe(cen,ax,[(2.96,.765),(2.967,.777),(2.991,.783),(3.014,.781),(3.028,.772),(3.029,.689)],m['iron'],96)
    b.lathe(cen,ax,[(3.024,.705),(3.035,.702),(3.039,.690),(3.033,.675)],m['gasket'],96)
    b.lathe(cen,ax,[(3.032,.681),(3.044,.685),(3.058,.678),(3.073,.652),
                     (3.102,.596),(3.133,.503),(3.164,.389),(3.183,.259),(3.190,.125),(3.192,.0003)],m['door'],96)
    # Subtle tangential bead on the door edge; unpolished iron flange bolts.
    b.lathe(cen,ax,[(3.044,.685),(3.050,.687),(3.055,.685),(3.057,.681)],m['iron'],96)
    for i in range(36):
        a=tau*(i+.5)/36
        y,z=.736*cos(a),zc+.736*sin(a)
        b.head((3.025,y,z),ax,.0175,m['iron'])
    for s in (-1,1):
        z=zc+s*.265
        poly=[(-.666,z-.033),(-.473,z-.036),(-.339,z-.019),(-.306,z-.002),
              (-.340,z+.017),(-.486,z+.035),(-.666,z+.032)]
        # Forged straps follow the crown rather than hovering in front.
        def face(y,z):
            r=sqrt(y*y+(z-zc)**2)
            return 3.052+.144*max(0,1-(r/.685)**1.82)
        b.plate([(face(y,zz),y,zz) for y,zz in poly],(.022,0,0),m['oiled'])
        for y in (-.476,-.36):
            b.head((face(y,z)+.023,y,z),ax,.018,m['oiled'])
        pin=(3.047,-.648,z-.069)
        b.lathe(pin,(0,0,1),[(0,.038),(.015,.042),(.099,.042),(.110,.041),(.116,.034)],m['iron'],20)
        b.lathe((pin[0],pin[1],z-.082),(0,0,1),[(0,.030),(.160,.030),(.164,.001)],m['oiled'],16)
    b.lathe(cen,ax,[(3.189,.071),(3.197,.085),(3.21,.085),(3.226,.066),(3.232,.046),
                     (3.272,.045),(3.279,.001)],m['oiled'],36)
    for x, dy,dz in ((3.244,.102,.226),(3.263,-.066,-.229)):
        path=[(x,0,zc),(x+.005,dy*.71,zc+dz*.71),(x+.011,dy*.94,zc+dz*.94),(x+.009,dy,zc+dz)]
        b.sweep(path,[.026,.019,.018,.016],m['oiled'],12)
        b.head(path[-1],(.15,dy,dz),.02,m['oiled'])
    # Rolled grab rail ends curve in to the face of the boiler casing.
    for s in (-1,1):
        b.sweep([(2.84,s*.824,2.491),(2.923,s*.820,2.492),(2.972,s*.804,2.491),
                 (3.004,s*.778,2.489),(3.009,s*.749,2.487)],.023,m['oiled'])
    # Door-top handrail continues around the front following the curved face.
    arc=[(3.043,.695*cos(a),zc+.695*sin(a)) for a in [pi*(.192+.616*j/34) for j in range(35)]]
    b.sweep(arc,.014,m['oiled'])
    for j in (0,17,34):
        x,y,z=arc[j]
        b.sweep([(3.015,y,z),(3.044,y,z)],.016,m['iron'])
    b.lathe((2.54,0,0),(0,0,1),[(3.881,.174),(3.902,.188),(3.947,.211),(3.963,.223),(3.978,.231),
                                   (4.006,.234),(4.027,.225),(4.034,.209),(4.034,.173),
                                   (4.028,.162),(4.006,.156),(3.956,.148)],m['iron'],64)
    b.lathe((2.54,0,0),(0,0,1),[(3.973,.230),(3.977,.233),(3.982,.233)],m['copper'],64)
    # A cast flange and six nuts at the base seat the chimney against the curved barrel.
    for i in range(6):
        a=tau*(i+.5)/6
        x,y=2.54+.231*cos(a),.231*sin(a)
        z=zc+sqrt(.768**2-y*y)
        b.lathe((x,y,z+.003),(0,0,1),[(0,.021),(.023,.021),(.027,.018),(.027,.001)],m['iron'],6)


def splasher(b,m,xc,s):
    """Sheeted wheel splashers have a solid cheek with concentric swept lining."""
    r=.992
    base=1.399
    zc=.965
    a0=.453
    arc=[a0+(pi-2*a0)*j/68 for j in range(69)]
    # Use the side of the real splasher outside the tyre. The wheel behind remains exposed under the running plate.
    xz=[(xc+r*cos(a),zc+r*sin(a)) for a in arc]
    xz.extend([(xz[-1][0],base),(xz[0][0],base)])
    b.plate([(x,s*.996,z) for x,z in xz],(0,s*.014,0),m['green'])
    for rr,rad,mat in ((.981,.010,m['iron']),(.930,.0039,m['lining'])):
        aa=[.501+(pi-1.002)*j/65 for j in range(66)]
        b.sweep([(xc+rr*cos(a),s*1.012,zc+rr*sin(a)) for a in aa],rad,mat,8)
    b.block((xc,s*1.011,base+.016),(1.75,.016,.034),m['iron'])
    for xx in (-.79,-.40,.40,.79):
        b.head((xc+xx,s*1.011,base+.051),(0,s,0),.013,m['iron'])


def boiler_fittings(b,m):
    # The covering is a saddle flaring down on the jacket, with a rounded
    # casing, central lifting boss and retaining nut on its crown.
    x=.292
    profile=[(2.971,.363),(3.001,.362),(3.042,.335),(3.077,.301),(3.105,.284),
             (3.149,.279),(3.284,.275),(3.362,.264),(3.416,.245),(3.466,.207),
             (3.502,.160),(3.526,.106),(3.540,.057),(3.544,.0005)]
    b.lathe((x,0,0),(0,0,1),profile,m['dome'],72)
    b.lathe((x,0,0),(0,0,1),[(3.538,.054),(3.548,.054),(3.551,.027),
             (3.567,.022),(3.579,.026),(3.584,.001)],m['oiled'],20)
    for s in (-1,1):
        # Polished sheet edges have much narrower highlights than brass trim.
        b.sweep([(-3.93,s*1.146,1.387),(3.758,s*1.146,1.387),
                 (3.796,s*1.143,1.387),(3.820,s*1.130,1.387)],.010,m['iron'])
        for x in (3.28,3.67):
            for y in (.53,.731):
                b.head((x,s*y,1.402),(0,0,1),.012,m['iron'])
        for x in (-2.07,-.03):splasher(b,m,x,s)
        # Small union-and-cock manifold behind the splashers. It descends from
        # the footplate supply and returns to the lower boiler-side line.
        path=[(-2.106,s*.950,1.414),(-2.112,s*.946,1.545),(-2.10,s*.918,1.652),
              (-2.069,s*.893,1.800),(-2.048,s*.873,1.928),(-2.044,s*.854,2.123),
              (-2.040,s*.829,2.267),(-2.047,s*.806,2.350),(-2.078,s*.786,2.391)]
        b.sweep(path,.021,m['copper'])
        b.lathe((-2.049,s*.870,1.921),(0,0,1),[(0,.027),(.057,.031),(.063,.054),
            (.142,.051),(.155,.031),(.172,.028)],m['iron'],24)
        for z in (1.908,2.079):
            b.lathe((-2.049,s*.865,z),(0,0,1),[(0,.035),(.030,.036),(.034,.030)],m['brass'],6)
        b.sweep([(-2.044,s*.868,2.042),(-2.007,s*.901,2.073),(-1.934,s*.925,2.116)],.017,m['oiled'])
        b.sweep([(-1.949,s*.922,2.103),(-1.899,s*.932,2.138)],.023,m['brass'])
        # Thin curved line terminating in clamped mechanical unions, rather than
        # repeating the existing straight horizontal rail.
        pipe=[(-2.04,s*.861,2.147),(-1.92,s*.837,2.19),(-1.66,s*.815,2.267),
              (-1.44,s*.807,2.325),(-1.04,s*.804,2.339),(-.70,s*.797,2.32),
              (-.43,s*.791,2.28),(-.237,s*.783,2.205),(-.161,s*.747,2.155)]
        b.sweep(pipe,.012,m['oiled'])
        for j in (2,4,6):
            p=Vector(pipe[j]);q=Vector(pipe[j+1]);d=(q-p).normalized()
            b.lathe(p-d*.015,d,[(0,.018),(.035,.018)],m['brass'],8)
        for x in (-1.47,-.34,.78,1.82,2.63):
            rad=.78 if x<2 else .768
            col_y=s*sqrt(rad*rad-.21*.21)
            b.lathe((x,col_y,2.49),(0,s,0),[(0,.039),(.012,.04),(.026,.033),(.031,.022)],m['iron'],20)
            b.lathe((x,s*.824,2.49),(1,0,0),[(-.037,.025),(-.022,.038),(.022,.038),(.036,.025)],m['oiled'],18)
    # Interior of the chimney, inset baffle and throat. Keep the outer lip continuous.
    b.lathe((2.54,0,0),(0,0,1),[(3.69,.101),(3.70,.137),(4.023,.152)],m['black'],56)


def lamp(b,m,x,y,z):
    """Daylight paraffin headlamp: hollow reflector, wick, fitted glass with wire bail."""
    ax=(1,0,0)
    b.block((x,y,z-.017),(.171,.179,.199),m['iron'])
    b.block((x-.046,y,z-.140),(.095,.131,.021),m['iron'])
    b.block((x-.065,y,z-.110),(.030,.071,.074),m['iron'])
    b.block((x+.014,y,z-.12),(.168,.194,.013),m['iron'])
    # The optical assembly lies forward of the body. The slightly convex lens
    # has two faces so a pair of specular catchlights read in daylight.
    b.lathe((x,y,z),ax,[(.065,.093),(.093,.103),(.114,.103),(.120,.095),(.120,.082)],m['iron'],40)
    b.lathe((x,y,z),ax,[(.117,.094),(.122,.095),(.126,.091),(.126,.082),(.120,.079)],m['brass'],40)
    b.lathe((x,y,z),ax,[(.083,.004),(.085,.023),(.092,.040),(.103,.061),(.119,.080)],m['silver'],40)
    b.lathe((x,y,z),ax,[(.125,.0004),(.125,.044),(.122,.079),(.126,.080),
                         (.130,.045),(.131,.0004)],m['glass'],40)
    b.block((x+.098,y,z-.025),(.014,.012,.044),m['brass'])
    # Fluted chimney vent, not an electrically lit headlamp.
    b.lathe((x,y,0),(0,0,1),[(z+.083,.055),(z+.095,.055),(z+.104,.041),(z+.152,.039),
                                   (z+.159,.055),(z+.168,.055),(z+.171,.002)],m['iron'],22)
    for s in (-1,1):
        b.sweep([(x-.014,y+s*.087,z+.040),(x-.014,y+s*.102,z+.093),
                 (x-.014,y+s*.090,z+.164),(x-.014,y+s*.063,z+.204),
                 (x-.014,y+s*.037,z+.214),(x-.014,y,z+.214)],.0065,m['oiled'],8)
    for i in (0,1,2):
        a=tau*i/3+.4
        b.head((x+.124,y+.089*cos(a),z+.089*sin(a)),ax,.006,m['oiled'])


def coupling(b,m):
    x=3.954;z=1.015
    for s in (-1,1):
        y=s*.755
        # Rectangular mounting foot with corner fasteners and a shouldered guide sleeve.
        b.block((x+.018,y,z),(.046,.363,.305),m['red'])
        for dy in (-.144,.144):
            for dz in (-.117,.117):
                b.lathe((x+.040,y+dy,z+dz),(1,0,0),[(0,.019),(.020,.019),(.022,.013),(.022,.001)],m['oiled'],6)
        b.lathe((x,y,z),(1,0,0),[(.040,.138),(.052,.147),(.074,.147),(.086,.118),
                    (.196,.089),(.213,.106),(.229,.109),(.235,.101)],m['iron'],40)
        b.lathe((x,y,z),(1,0,0),[(.21,.071),(.291,.071),(.301,.094)],m['oiled'],36)
        b.lathe((x,y,z),(1,0,0),[(.296,.083),(.305,.133),(.314,.178),(.322,.194),
               (.337,.194),(.348,.186),(.358,.154)],m['iron'],48)
        b.lathe((x,y,z),(1,0,0),[(.348,.184),(.354,.166),(.361,.124),(.365,.079),(.368,.0003)],m['wipe'],48)
    b.block((x+.019,0,z-.067),(.047,.186,.204),m['iron'])
    hook=[(-.032,.014),(.214,.008),(.259,.042),(.280,.100),(.315,.096),
          (.309,.016),(.268,-.041),(.189,-.072),(-.032,-.070)]
    b.plate([(x+dx,-.025,z+dz) for dx,dz in hook],(0,.050,0),m['oiled'])
    # Two forged U-shackles, tapped collars and the screw with its loose handle.
    # Keep the hanging outer bow clear of the hook shank and beam face.
    b.sweep([(x+.22,-.022,.974),(x+.235,-.053,.938),(x+.231,-.058,.854),
             (x+.225,-.043,.825),(x+.222,-.021,.815),(x+.221,.021,.815),
             (x+.225,.043,.825),(x+.231,.058,.854),(x+.236,.053,.938),
             (x+.220,.022,.974)],.014,m['oiled'])
    b.sweep([(x+.222,-.061,.831),(x+.222,.061,.831)],.017,m['oiled'])
    b.lathe((x+.222,0,.625),(0,0,1),[(0,.022),(.025,.025),(.166,.025),(.20,.021)],m['oiled'],20)
    for l in range(7):
        zz=.674+l*.010
        b.lathe((x+.222,0,zz),(0,0,1),[(0,.024),(.004,.029),(.007,.025)],m['oiled'],16)
    for zz in (.635,.777):
        b.lathe((x+.222,0,zz),(0,0,1),[(0,.037),(.043,.037)],m['iron'],8)
    b.sweep([(x+.151,-.051,.701),(x+.254,.035,.718),(x+.265,.038,.711),
             (x+.268,.038,.651),(x+.269,.040,.621)],.009,m['oiled'],10)
    b.sweep([(x+.229,-.043,.644),(x+.240,-.074,.604),(x+.251,-.069,.548),
             (x+.256,-.049,.519),(x+.258,-.020,.506),(x+.258,.020,.506),
             (x+.256,.049,.519),(x+.251,.069,.548),(x+.240,.074,.604),
             (x+.229,.043,.644)],.015,m['oiled'])
    # Coupled brake hose on its retaining hook: compressed ribs are integral
    # profiles on the hose, not a string of disconnected rings.
    line=[(3.98,.234,1.078),(4.004,.238,1.169),(4.023,.257,1.235),(4.031,.297,1.260),
          (4.043,.333,1.245),(4.065,.363,1.195),(4.098,.386,1.099),(4.117,.389,1.009),
          (4.122,.376,.949),(4.121,.351,.912),(4.104,.312,.903),(4.08,.282,.923)]
    curve=[]
    for j in range(len(line)-1):
        a=Vector(line[j]);c=Vector(line[j+1])
        for k in range(4):curve.append(a.lerp(c,k/4))
    curve.append(Vector(line[-1]))
    rr=[.022+.0019*cos(i*pi) for i in range(len(curve))]
    b.sweep(curve,rr,m['gasket'],12)
    b.lathe((3.960,.235,1.083),(1,0,0),[(0,.048),(.027,.048),(.041,.034)],m['brass'],8)
    b.sweep([(4.081,.280,.922),(4.07,.268,.934),(4.064,.263,.960)],.030,m['oiled'])
    b.sweep([(3.962,.263,.979),(4.060,.263,.979),(4.068,.263,.953)],.012,m['iron'])


def motion_work(collection, body, m):
    """Fit fluted side rods and split crankpin bushes on the original animated carriers."""
    rods=sorted((o for o in body.parent.children if 'eccentric and coupling rod' in o.name),key=lambda o:o.name)
    if len(rods)!=2:
        raise ValueError('Two independently timed coupling-rod carriers are required')
    for carrier in rods:
        side=1 if carrier.data.vertices[0].co.y>0 else -1
        old=carrier.data
        carrier.data=bpy.data.meshes.new('Coupling rod travel carrier')
        if old.users==0:bpy.data.meshes.remove(old)
        b=Builder()
        y=side*1.012
        top=[(-2.075,.128),(-1.929,.131),(-1.828,.108),(-1.703,.081),(-1.480,.059),
             (-.740,.052),(-.528,.061),(-.352,.080),(-.241,.110),(-.163,.132),(-.030,.132)]
        poly=top+[(x,-.84*z) for x,z in reversed(top)]
        b.plate([(x,y-side*.034,z) for x,z in poly],(0,side*.074,0),m['oiled'])
        for edge in (-1,1):
            line=[(x,y+side*.039,edge*z*(.85 if edge<0 else 1)) for x,z in top]
            b.sweep(line,.007,m['steel'],8)
        # A recessed, rounded flute leaves metal above and below the web.
        fl=[(-1.764,0),(-1.677,.029),(-1.48,.032),(-.545,.028),(-.392,.018),(-.361,0)]
        flute=fl+[(x,-z) for x,z in reversed(fl[1:-1])]
        b.plate([(x,y+side*.0385,z) for x,z in flute],(0,side*.003,0),m['iron'])
        for x in (-2.07,-.03):
            cent=(x,y,0)
            axis=(0,side,0)
            b.lathe(cent,axis,[(-.060,.116),(-.053,.140),(-.030,.150),(.045,.150),
                      (.058,.141),(.060,.111)],m['oiled'],40)
            b.lathe(cent,axis,[(.058,.110),(.063,.114),(.073,.111),(.077,.079)],m['brass'],40)
            b.lathe(cent,axis,[(.061,.076),(.078,.090),(.091,.091),(.097,.080)],m['oiled'],32)
            b.lathe(cent,axis,[(.092,.071),(.098,.071),(.126,.068),(.134,.057),
                      (.134,.014)],m['steel'],6)
            b.lathe(cent,axis,[(.128,.024),(.140,.024),(.145,.020),(.145,.001)],m['oiled'],18)
            b.sweep([(x-.016,y+side*.140,-.016),(x+.016,y+side*.140,.015)],.004,m['steel'],8)
            b.lathe((x+.016,y,.127),(0,0,1),[(0,.024),(.035,.024),(.044,.018),
                      (.050,.031),(.059,.031),(.062,.001)],m['brass'],16)
        b.result('Motion | fluted side rod, bearing brass and oiling cups '+str(side),collection,carrier,body)

def truck_suspension(b,m):
    """Spring leaves, hangers and keep plates add depth to the visible leading truck."""
    for s in (-1,1):
        for x in (1.337,2.91):
            y=s*.885
            b.block((x,y,.522),(.219,.084,.190),m['iron'])
            b.block((x,y+s*.050,.541),(.170,.022,.109),m['oiled'])
            b.block((x,y+s*.061,.609),(.172,.028,.021),m['iron'])
            for dx in (-.077,.077):
                b.head((x+dx,y+s*.062,.500),(0,s,0),.014,m['oiled'])
            for tier in range(5):
                half=.375-.059*tier
                xs=[-half+i*2*half/12 for i in range(13)]
                z0=.711+.014*tier
                outline=[(x+u,z0+.053*(u/.375)**2) for u in xs]
                outline += [(xx,zz+.013) for xx,zz in reversed(outline)]
                b.plate([(xx,y-.044,zz) for xx,zz in outline],(0,.088,0),m['oiled'] if tier==4 else m['iron'])
            b.block((x,y,.748),(.073,.116,.095),m['iron'])
            for dx in (-.369,.369):
                b.sweep([(x+dx,y,.756),(x+dx,y,.834),(x+dx-.031,y,.849)],
                        .017,m['oiled'],10)
        # L-shaped keeper bridges the front crossbar to the bogie plate.
        for x in (1.55,2.51):
            b.head((x,s*.911,.53),(0,s,0),.020,m['iron'])


def build_engine(scene):
    root=bpy.data.objects['NBR • motion above the Forth']
    body=bpy.data.objects['NBR • engine tender and four compartment carriages']
    if body.get('Fitted with dished smokebox and front gear'):
        return bpy.data.collections['Locomotive | fittings and running gear']
    old_hardware(body)
    collection=bpy.data.collections.new('Locomotive | fittings and running gear')
    scene.collection.children.link(collection)
    m=palette()
    fittings=Builder()
    front_end(fittings,m)
    boiler_fittings(fittings,m)
    truck_suspension(fittings,m)
    fittings.result('Engine | smokebox saddle, splasher sheets and firebox plumbing',collection,root,body)
    headstock=Builder()
    coupling(headstock,m)
    for x,y,z in ((3.41,-.885,1.545),(3.41,.885,1.545),(3.01,0,3.084)):
        lamp(headstock,m,x,y,z)
    headstock.result('Engine | oil lamps, spring buffer sleeves and screw coupling',collection,root,body)
    motion_work(collection,body,m)
    body['Fitted with dished smokebox and front gear']=True
    collection['Historical reference']='Historic Environment Scotland, DP 108475, North British Railway locomotive c. 1890. Fittings interpreted.'
    scene.frame_set(scene.frame_current)
    return collection
