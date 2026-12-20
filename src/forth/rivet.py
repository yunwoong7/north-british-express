"""A hot-driven 1 1/8-inch rivet and a portable hydraulic closing tool, in metres.

Westhofen's 1890 construction account documents the shank size and hydraulic
riveting. This is an interpreted splice detail on the railway bridge.
"""
from math import atan2, cos, pi, radians, sin, tau
from pathlib import Path
from random import Random

import bpy
import numpy as np
from mathutils import Vector

from train.railway import Parts, finish

FOCUS = (-745.,-12.,51.)
SCAN = Path(__file__).resolve().parents[2] / 'assets' / 'textures' / 'metal'


def mill_surface(kind, raw):
    """Quilt the flat valleys of the scan; its rolled panel seams are unrelated to a splice."""
    name='Rolled plate • '+kind
    found=bpy.data.images.get(name)
    if found:return found
    src=bpy.data.images.load(str(SCAN/('rusty_metal_'+kind+'.jpg')),check_existing=True)
    if raw:src.colorspace_settings.name='Non-Color'
    width,height=src.size[:]
    values=np.empty(width*height*4,dtype=np.float32)
    src.pixels.foreach_get(values)
    values=values.reshape((height,width,4))
    size=768;stride=64;reach=52
    image=np.zeros((size,size,4),np.float32)
    weight=np.zeros((size,size,1),np.float32)
    axis=np.arange(-reach,reach+1)
    fade=np.clip((reach-np.abs(axis))/(2*reach-stride),0,1)
    fade=fade*fade*(3-2*fade)
    w=(fade[:,None]*fade[None,:])[...,None].astype(np.float32)
    for row in range(size//stride):
        for col in range(size//stride):
            rng=Random(22771+87*row+173*col)
            # Ribs occur at .09 + multiples of .10, measured on this scan.
            cx=rng.uniform(.12,.88);cy=rng.randrange(10)*.10+.041
            spread=rng.uniform(.00048,.00058)
            ix=((cx+axis*spread*rng.choice((-1,1)))*width).astype(int)%width
            iy=((cy+axis*spread*rng.choice((-1,1)))*height).astype(int)%height
            ox=(col*stride+axis)%size;oy=(row*stride+axis)%size
            block=values[iy[:,None],ix[None,:]]
            image[oy[:,None],ox[None,:]]+=w*block
            weight[oy[:,None],ox[None,:]]+=w
    image/=weight
    target=bpy.data.images.new(name,width=size,height=size,alpha=False,float_buffer=False)
    target.colorspace_settings.name='Non-Color' if raw else 'sRGB'
    target.pixels.foreach_set(image.reshape(-1))
    target.pack()
    target['Source scan']='rusty_metal_'+kind+'.jpg'
    return target


def painted_iron(name,tone,scale=.25):
    m=finish(name,tone,.49,.44)
    nt=m.node_tree;bs=nt.nodes.get('Principled BSDF')
    coord=nt.nodes.new('ShaderNodeTexCoord')
    mapping=nt.nodes.new('ShaderNodeVectorMath');mapping.operation='SCALE'
    nt.links.new(coord.outputs['Object'],mapping.inputs[0])
    mapping.inputs['Scale'].default_value=1/scale
    def texture(kind,raw):
        im=mill_surface(kind,raw)
        n=nt.nodes.new('ShaderNodeTexImage');n.image=im;n.projection='BOX';n.projection_blend=.18
        nt.links.new(mapping.outputs[0],n.inputs[0]);return n.outputs[0]
    photo=texture('Diffuse',False)
    gray=nt.nodes.new('ShaderNodeRGBToBW');nt.links.new(photo,gray.inputs[0])
    variation=nt.nodes.new('ShaderNodeValToRGB');variation.label='Mill scale under the lead-oxide paint'
    variation.color_ramp.elements[0].position=.035
    variation.color_ramp.elements[0].color=(*(v*.51 for v in tone),1)
    variation.color_ramp.elements[1].position=.53
    variation.color_ramp.elements[1].color=(*(min(1,v*1.37) for v in tone),1)
    nt.links.new(gray.outputs[0],variation.inputs[0])
    weather=nt.nodes.new('ShaderNodeTexNoise');weather.inputs['Scale'].default_value=24.
    weather.inputs['Detail'].default_value=4.;nt.links.new(coord.outputs['Object'],weather.inputs[0])
    mix=nt.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.19
    nt.links.new(variation.outputs[0],mix.inputs[1]);nt.links.new(weather.outputs['Fac'],mix.inputs[2])
    nt.links.new(mix.outputs[0],bs.inputs['Base Color'])
    if 'cover plate' in name:
        # Paint discolours at the live hole; the transition follows irregular scale.
        rad=nt.nodes.new('ShaderNodeVectorMath');rad.operation='LENGTH';nt.links.new(coord.outputs['Object'],rad.inputs[0])
        coarse=nt.nodes.new('ShaderNodeTexNoise');coarse.inputs['Scale'].default_value=89.;coarse.inputs['Detail'].default_value=3.2
        nt.links.new(coord.outputs['Object'],coarse.inputs[0])
        plus=nt.nodes.new('ShaderNodeMath');plus.operation='MULTIPLY_ADD'
        nt.links.new(coarse.outputs['Fac'],plus.inputs[0]);plus.inputs[1].default_value=.015
        nt.links.new(rad.outputs['Value'],plus.inputs[2])
        fade=nt.nodes.new('ShaderNodeMapRange');fade.clamp=True;fade.inputs['From Min'].default_value=.022
        fade.inputs['From Max'].default_value=.052;fade.inputs['To Min'].default_value=.93;fade.inputs['To Max'].default_value=0
        nt.links.new(plus.outputs[0],fade.inputs[0])
        stain=nt.nodes.new('ShaderNodeMixRGB');stain.blend_type='MULTIPLY'
        nt.links.new(fade.outputs[0],stain.inputs[0]);nt.links.new(mix.outputs[0],stain.inputs[1])
        stain.inputs[2].default_value=(.25,.32,.38,1);nt.links.new(stain.outputs[0],bs.inputs['Base Color'])
    rou=nt.nodes.new('ShaderNodeMapRange');rou.inputs['To Min'].default_value=.34;rou.inputs['To Max'].default_value=.73
    nt.links.new(texture('Rough',True),rou.inputs['Value']);nt.links.new(rou.outputs[0],bs.inputs['Roughness'])
    bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Distance'].default_value=.00058;bump.inputs['Strength'].default_value=.46
    nt.links.new(texture('Displacement',True),bump.inputs['Height'])
    grains=nt.nodes.new('ShaderNodeTexNoise');grains.inputs['Scale'].default_value=2700;grains.inputs['Detail'].default_value=2.2
    nt.links.new(coord.outputs['Object'],grains.inputs[0])
    micro=nt.nodes.new('ShaderNodeBump');micro.inputs['Distance'].default_value=.000105;micro.inputs['Strength'].default_value=.26
    nt.links.new(grains.outputs['Fac'],micro.inputs['Height']);nt.links.new(bump.outputs['Normal'],micro.inputs['Normal'])
    nt.links.new(micro.outputs[0],bs.inputs['Normal'])
    # Dry mill paint, with the rougher flakes collected in islands across the coat.
    is_tool='snap and piston' in name or 'forged iron' in name
    if is_tool:
        bs.inputs['Metallic'].default_value=.88
        rou.inputs['To Min'].default_value=.17
        rou.inputs['To Max'].default_value=.48
        if 'snap and piston' in name:
            # Fine concentric turning marks on the lathe-cut snap.
            wave=nt.nodes.new('ShaderNodeTexWave');wave.wave_type='BANDS';wave.bands_direction='Y'
            wave.inputs['Scale'].default_value=1950.;wave.inputs['Distortion'].default_value=.28
            nt.links.new(coord.outputs['Object'],wave.inputs[0])
            turn=nt.nodes.new('ShaderNodeBump');turn.inputs['Distance'].default_value=.000087;turn.inputs['Strength'].default_value=.43
            nt.links.new(wave.outputs['Fac'],turn.inputs['Height']);nt.links.new(micro.outputs[0],turn.inputs['Normal'])
            nt.links.new(turn.outputs[0],bs.inputs['Normal'])
    else:
        bs.inputs['Metallic'].default_value=.27
    return m


def hot_steel():
    m=finish('Splice • incandescent steel through oxide skin',(.232,.068,.031),.60,.49)
    nt=m.node_tree;bs=nt.nodes.get('Principled BSDF');co=nt.nodes.new('ShaderNodeTexCoord').outputs['Object']
    def noise(scale,detail):
        n=nt.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=scale
        n.inputs['Detail'].default_value=detail;n.inputs['Roughness'].default_value=.68
        nt.links.new(co,n.inputs[0]);return n.outputs['Fac']
    def math_node(op,a,b):
        n=nt.nodes.new('ShaderNodeMath');n.operation=op
        for idx,val in enumerate((a,b)):
            if isinstance(val,(int,float)):n.inputs[idx].default_value=val
            else:nt.links.new(val,n.inputs[idx])
        return n.outputs[0]
    broad=noise(77.,3.4);fine=noise(790.,2.5)
    separate=nt.nodes.new('ShaderNodeSeparateXYZ');nt.links.new(co,separate.inputs[0])
    axial=nt.nodes.new('ShaderNodeMapRange');axial.clamp=True
    axial.inputs['From Min'].default_value=-.028
    axial.inputs['From Max'].default_value=.002
    axial.inputs['To Min'].default_value=.82
    axial.inputs['To Max'].default_value=.18
    nt.links.new(separate.outputs['Y'],axial.inputs[0])
    heat=math_node('ADD',math_node('MULTIPLY',axial.outputs[0],.64),math_node('MULTIPLY',broad,.41))
    scale=nt.nodes.new('ShaderNodeValToRGB');rr=scale.color_ramp
    rr.elements[0].position=.365;rr.elements[0].color=(.04,.04,.04,1)
    rr.elements[1].position=.454;rr.elements[1].color=(1,1,1,1)
    nt.links.new(math_node('ADD',math_node('MULTIPLY',broad,.79),math_node('MULTIPLY',fine,.21)),scale.inputs[0])
    heat=math_node('MULTIPLY',heat,scale.outputs[0])
    ramp=nt.nodes.new('ShaderNodeValToRGB');rr=ramp.color_ramp
    stops=[(.11,(.022,.001,.0003)),(.26,(.20,.009,.001)),(.43,(.80,.076,.002)),(.62,(1.,.214,.016)),(.84,(1.,.447,.076))]
    for i,(v,c) in enumerate(stops):
        e=rr.elements[i] if i<2 else rr.elements.new(v);e.position=v;e.color=(*c,1)
    nt.links.new(heat,ramp.inputs[0]);nt.links.new(ramp.outputs[0],bs.inputs['Emission Color'])
    bs.inputs['Base Color'].default_value=(.077,.025,.014,1)
    for f,amount in ((1,3.3),(15,3.15),(31,2.42),(42,2.0),(56,1.5)):
        bs.inputs['Emission Strength'].default_value=amount
        bs.inputs['Emission Strength'].keyframe_insert('default_value',frame=f)
    rough=nt.nodes.new('ShaderNodeBump');rough.inputs['Distance'].default_value=.00022;rough.inputs['Strength'].default_value=.33
    nt.links.new(fine,rough.inputs['Height']);nt.links.new(rough.outputs[0],bs.inputs['Normal'])
    return m


def skin(z):
    return (z*z)*.42


def tube_y(b,x,y,z,profile,mat,irregular=0.,seed=0.,segments=52):
    """Axially symmetric section: profile is (distance towards camera, radius)."""
    verts=[]
    for t,r in profile:
        for i in range(segments):
            a=tau*i/segments
            q=r*(1+irregular*(sin(3*a+seed)*.50+sin(7*a+seed*1.13)*.33+sin(15*a+.52*seed)*.17))
            verts.append((x+q*cos(a),y-t,z+q*sin(a)))
    b.add(verts,[(j*segments+i,j*segments+(i+1)%segments,(j+1)*segments+(i+1)%segments,(j+1)*segments+i)
                 for j in range(len(profile)-1) for i in range(segments)],mat,True)
    b.add(verts,[tuple(range(segments-1,-1,-1)),tuple(range(segments*(len(profile)-1),segments*len(profile)))],mat)


def plate_with_hole(name,poly,front,thick,hole,paint,edge,group,root):
    # Concentric rings connect a circular drilled bore to the polygon perimeter.
    # There are no coincident plates or hidden engraved/printed circles at the bore.
    angles=sorted(set(round(a%tau,10) for a in [tau*i/96 for i in range(96)]+[atan2(z,x) for x,z in poly]))
    n=len(angles);outer=[]
    for a in angles:
        dx,dz=cos(a),sin(a);rs=[]
        for (x1,z1),(x2,z2) in zip(poly,poly[1:]+poly[:1]):
            ex,ez=x2-x1,z2-z1;det=dx*ez-dz*ex
            if abs(det)<1e-12:continue
            r=(x1*ez-z1*ex)/det;u=(x1*dz-z1*dx)/det
            if r>0 and -.00001<=u<=1.00001:rs.append(r)
        outer.append(min(rs))
    radii=[0.,.08,.25,.49,.74,1.]
    verts=[];faces=[];indices=[]
    for d in (front,front+thick):
        for weight in radii:
            for a,rmax in zip(angles,outer):
                radius=hole+(rmax-hole)*weight;x,z=radius*cos(a),radius*sin(a)
                verts.append((x,d+skin(z),z))
    span=len(radii)*n
    for j in range(len(radii)-1):
        for i in range(n):
            k=j*n+i;l=j*n+(i+1)%n
            face=(k,k+n,l+n,l)
            faces.extend((face,tuple(v+span for v in reversed(face))));indices.extend((0,1))
    for i in range(n):
        j=(i+1)%n
        for s,reverse in ((0,False),((len(radii)-1)*n,True)):
            face=(s+i,s+j,s+j+span,s+i+span)
            faces.append(face[::-1] if reverse else face);indices.append(1)
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.materials.append(paint);mesh.materials.append(edge)
    mesh.polygons.foreach_set('material_index',indices);mesh.update()
    obj=bpy.data.objects.new(name,mesh);group.objects.link(obj);obj.parent=root
    bev=obj.modifiers.new('Sheared edges softened by handling','BEVEL');bev.width=.00064;bev.segments=2;bev.limit_method='ANGLE';bev.angle_limit=.31
    return obj


def polygon(p,profile,xlo,xhi,mat):
    n=len(profile)
    v=[(x,y,z) for x in (xlo,xhi) for y,z in profile]
    p.add(v,[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],mat)


def angled_work(p,m):
    # Longitudinal lower tubular chord and a plated web at a lattice intersection.
    p.rod((-1.95,.117,-.273),(1.95,.117,-.273),.153,m['dark'],60)
    for x in (-.862,.501):
        p.rod((x-.037,.117,-.273),(x+.036,.117,-.273),.159,m['red'],60)
    for sign in (-1,1):
        p.beam((-.87,.075,-.204),(-.46+sign*.012,.085,.24),.067,.083,m['dark'])
        p.beam((.44,.097,-.199),(.751+sign*.017,.099,.247),.066,.076,m['dark'])
    # Rolled top angle deepens the silhouette without filling the open estuary beyond it.
    p.box((0,.077,.108),(2.23,.128,.011),m['dark'])
    p.box((0,.131,.087),(2.23,.014,.048),m['dark'])


def cold_head(p,x,z,y,seed,m):
    rng=Random(seed)
    r=.0230*rng.uniform(.96,1.04);h=.0159*rng.uniform(.96,1.045)
    tube_y(p,x,y,z,[(-.0007,r*1.072),(.0002,r*1.058),(.0011,r*1.008)],m['oxide'],.012,seed,42)
    profile=[(0.,r),(.10*h,r*1.025),(.294*h,r*.98),(.548*h,r*.86),(.773*h,r*.68),(.923*h,r*.45),(h,r*.13),(h*1.002,0.)]
    tube_y(p,x,y-.0008,z,profile,m['cold'],.015,seed,44)


def hero_head(group,root,m):
    n=80
    original=[(-.007,.0140),(.0000,.0142),(.0032,.01423),(.0081,.01442),(.0151,.01425),
              (.0224,.01412),(.0281,.01395),(.0317,.0136),(.03245,.0097),(.0327,.0052),(.03255,.00017)]
    closed=[(-.007,.0140),(.0000,.0224),(.0016,.02335),(.0037,.02325),(.0064,.02182),
            (.0092,.01897),(.0117,.0155),(.0138,.0114),(.01515,.0074),(.01563,.0042),(.01583,.00017)]
    def coords(profile):
        verts=[]
        for j,(t,r) in enumerate(profile):
            for i in range(n):
                a=tau*i/n
                grain=1+.008*sin(5*a+1.3)+.007*sin(9*a+j*.18)+.006*sin(19*a+.33*j)
                verts.append((r*grain*cos(a),-t+.00015*sin(4*a+j*.66)*(j>1),r*grain*sin(a)))
        return verts
    raw=coords(original);final=coords(closed)
    count=len(original)
    faces=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(count-1) for i in range(n)]
    faces.extend([tuple(range(n-1,-1,-1)),tuple(range((count-1)*n,count*n))])
    mesh=bpy.data.meshes.new('Upset steel shank • progressive die form');mesh.from_pydata(raw,[],faces);mesh.materials.append(m['hot']);mesh.update()
    for f in mesh.polygons:f.use_smooth=True
    obj=bpy.data.objects.new('Hero rivet • 28.575 mm shank',mesh);group.objects.link(obj);obj.parent=root
    obj.shape_key_add(name='Hot projecting shank')
    key=obj.shape_key_add(name='Closed under hydraulic snap')
    for v,co in zip(key.data,final):v.co=co
    for f,k in ((1,0.),(14,0.),(18,.10),(24,.58),(29,.925),(32,1.),(56,1.)):
        key.value=k;key.keyframe_insert('value',frame=f)
    return obj


def squeeze_tool(group,root,m):
    fixed=Parts()
    # Portable yoke wraps the open edge of the splice and holds the back dolly.
    yz=[(-.580,-.027),(-.360,-.022),(-.279,.044),(-.210,.135),(-.14,.184),(.117,.184),(.157,.153),(.159,.026),
        (.119,.011),(.098,.049),(.104,.119),(-.102,.124),(-.15,.099),(-.214,.031),(-.277,-.038),(-.365,-.069),(-.570,-.067)]
    polygon(fixed,yz,-.129,-.068,m['forge'])
    fixed.rod((-.114,-.415,0),(.037,-.415,0),.050,m['forge'],26)
    fixed.rod((-.117,.114,0),(.027,.114,0),.041,m['forge'],30)
    tube_y(fixed,0,0,0,[(-.133,.044),(-.101,.042),(-.069,.035),(-.047,.03),(-.042,.018)],m['die'],0,0,40)
    tube_y(fixed,0,0,0,[(.285,.047),(.296,.058),(.326,.058),(.338,.054),(.582,.054),(.605,.066),(.641,.067),(.655,.047)],m['forge'],.005,4,52)
    for t in (.294,.314,.571,.610):
        tube_y(fixed,0,0,0,[(t,.057),(t+.0038,.059),(t+.007,.057)],m['die'],0,0,40)
    for u,t,v in [(-.105,.395,0.),(-.105,-.105,.14)]:
        fixed.rod((u-.038,-t,v),(u+.044,-t,v),.016,m['die'],20)
    fixed.mesh('Stationary throat and opposed dolly',group,root)
    ram=Parts()
    # The polished snap contains a concave forming face. Its centre never penetrates
    # the closed head during the dwell at full pressure.
    prof=[(.01565,.00015),(.0152,.0057),(.0137,.0118),(.0100,.0175),(.0059,.0214),(.0021,.0242),
          (.0000,.0250),(.0003,.0306),(.0026,.0320),(.025,.0321),(.028,.0307),(.0304,.0308),(.031,.0297),(.032,.0298),(.033,.0313),(.0355,.0308),(.040,.027)]
    tube_y(ram,0,0,0,prof,m['die'],.003,7,64)
    tube_y(ram,0,0,0,[(.032,.0276),(.046,.0289),(.101,.0287),(.111,.0246),(.298,.0239),(.385,.0239)],m['forge'],.005,1.44,48)
    for t,rad in ((.005,.03208),(.008,.03208),(.077,.0290),(.084,.0290)):
        tube_y(ram,0,0,0,[(t-.0004,rad),(t,rad+.0002),(t+.00065,rad+.00012)],m['die'],.001,0,54)
    for t in (.118,.221,.255,.289):
        tube_y(ram,0,0,0,[(t,.0240),(t+.002,.0245),(t+.0041,.0240)],m['die'],0,0,40)
    ob=ram.mesh('Moving snap • hydraulic closing stroke',group,root)
    for f,v in ((1,.201),(6,.162),(11,.074),(15,.022),(18,.0164),(24,.0088),(29,.0030),(32,.00105),(36,.00105),
                (39,.012),(44,.087),(50,.177),(56,.29)):
        ob.location.y=-v
        ob.keyframe_insert('location',index=1,frame=f)


def scale_flakes(group,root,m):
    rng=Random(189003)
    for i in range(18):
        p=Parts()
        radius=rng.uniform(.0008,.00245)
        p.add([(-radius,0,-radius*.22),(-radius*.38,-radius*.25,radius*.63),(radius*.82,0,radius*.22),
               (radius*.30,radius*.23,-radius*.63),(0,-radius*.35,0)],
              [(0,1,4),(1,2,4),(2,3,4),(3,0,4),(0,3,2,1)],m['scale'])
        ob=p.mesh('Loosened oxide flake',group,root)
        start=rng.randrange(18,33);a=rng.uniform(0,tau)
        pos=Vector((.022*cos(a),-.004,.022*sin(a)))
        vel=Vector((rng.uniform(-.08,.08),rng.uniform(-.13,-.012),rng.uniform(-.021,.087)))
        omega=Vector(tuple(rng.uniform(-24,24) for _ in range(3)))
        for f in range(start,start+9):
            t=(f-start)/24
            ob.location=pos+t*vel+Vector((0,0,-4.905*t*t));ob.rotation_euler=t*omega
            ob.keyframe_insert('location',frame=f);ob.keyframe_insert('rotation_euler',frame=f)
        for f,h in [(1,True),(start,False),(start+9,True)]:
            ob.hide_render=h;ob.keyframe_insert('hide_render',frame=f)


def build_rivet(scene):
    group=bpy.data.collections.new('1890 • hydraulic rivet close-up');scene.collection.children.link(group)
    root=bpy.data.objects.new('Rivet station • close-up only',None);group.objects.link(root)
    root.location=FOCUS;root.rotation_euler.y=radians(-11.5);root.empty_display_size=.05
    root['Shank diameter (m)']=.028575;root['Reference']='W. Westhofen, The Forth Bridge, Rivetting, 1890.'
    m={'red':painted_iron('Splice • iron oxide primer',(.286,.061,.029),.31),
       'plate':painted_iron('Splice • cover plate red lead',(.321,.076,.036),.24),
       'dark':painted_iron('Splice • lower chord and angle iron',(.193,.044,.024),.40),
       'cold':painted_iron('Splice • set and painted heads',(.241,.051,.029),.25),
       'edge':painted_iron('Splice • rubbed sheared edge',(.124,.103,.082),.17),
       'oxide':finish('Splice • dark crevice and firescale',(.039,.032,.030),.74,.49,.48),
       'scale':finish('Splice • flaky blue-black mill scale',(.042,.039,.047),.49,.71,.71),
       'forge':painted_iron('Splice • oil-black forged iron',(.082,.092,.093),.17),
       'die':painted_iron('Splice • polished snap and piston',(.269,.269,.245),.17),
       'hot':hot_steel()}
    # The back web and the cover plate have concentric through-holes.
    substrate=[(-1.13,-.297),(1.12,-.297),(1.12,.094),(-1.13,.094)]
    cover=[(-.134,-.221),(.391,-.221),(.344,.088),(-.038,.088)]
    plate_with_hole('Backing web • drilled clearance',substrate,.016,.022,.0151,m['red'],m['edge'],group,root)
    plate_with_hole('Overlapping red lead splice • bored hole',cover,0,.0154,.0152,m['plate'],m['edge'],group,root)
    detail=Parts();angled_work(detail,m)
    # Double rows on the cover. The backed web has its own parallel rows.
    for j in range(3):
        z=-.084*j
        for i in range(-2,5):
            x=.092*i+(.043 if j==1 else 0)
            if i==0 and j==0:continue
            xmin=-.038-(.088-z)*.31
            if xmin+.026<x<.347 and z>-.216:
                cold_head(detail,x,z,skin(z),i+73*j+222,m)
    for j in (0,1):
        z=.002-.087*j
        for i in range(-11,13):
            x=.094*i+(.035 if j else 0)
            if -.14<x<.402:continue
            cold_head(detail,x,z,.016+skin(z),i+37*j+1882,m)
    rng=Random(719)
    # Perimeter instead of a painted circle: an exposed, irregular annular burr
    # left by the drill. The true bore and glowing shank are behind the rim.
    n=96;vs=[]
    for ring in (0,1):
        for i in range(n):
            a=tau*i/n
            radius=(.0172+.0006*sin(4*a+.3)+.0003*sin(17*a)) if ring else .01525
            x,z=radius*cos(a),radius*sin(a)
            vs.append((x,skin(z)-.00021,z))
    detail.add(vs,[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],m['oxide'])
    # Short striations and a few hand-tool scrapes follow the holes, with
    # brighter exposed steel appearing only on a subset of the bruises.
    for i in range(80):
        a=rng.random()*tau;r=rng.uniform(.023,.042);x,z=cos(a)*r,sin(a)*r
        l=rng.uniform(.00033,.00141);w=rng.uniform(.000065,.00019)
        dh=a+rng.uniform(-.81,.81)
        vs=[(x+cos(dh)*s-sin(dh)*u,skin(z)-.00025,z+sin(dh)*s+cos(dh)*u) for s,u in ((-l,0),(0,w),(l*.66,0),(.03*l,-w*.56))]
        detail.add(vs,[(0,1,2,3)],m['edge' if i%4 else 'die'])
    for i in range(37):
        z=rng.uniform(-.194,.083);x=-.038-(.088-z)*.31+rng.uniform(.0004,.0018)
        l=rng.uniform(.0006,.0056);w=rng.uniform(.00028,.0012)
        detail.add([(x-w,skin(z)-.00013,z-l),(x+w,skin(z)-.00013,z-l*.11),(x+.24*w,skin(z)-.00013,z+l)],
                   [(0,1,2)],m['edge'])
    detail.mesh('Riveted curved chord, seam and cold heads',group,root)
    hero_head(group,root,m)
    squeeze_tool(group,root,m)
    scale_flakes(group,root,m)
    for ob in group.objects:
        if not ob.name.startswith('Loosened oxide flake'):
            ob.hide_render=False;ob.keyframe_insert('hide_render',frame=1)
        ob.hide_render=True;ob.keyframe_insert('hide_render',frame=57)
        ob.hide_viewport=False;ob.keyframe_insert('hide_viewport',frame=1)
        ob.hide_viewport=True;ob.keyframe_insert('hide_viewport',frame=57)
    scene.frame_set(scene.frame_current)
    return {'focus':FOCUS,'outward':(0.,-1.,0.),'plate':FOCUS,'root':root}
