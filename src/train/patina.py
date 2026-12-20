"""Service finish for the Forth locomotive, tender and carriages. Dimensions are metres.

Historic Environment Scotland DP 108475 supplies value relationships and the
location of fittings. Colour, exhaust deposition and maintenance are interpreted.
The packed mask unwraps the cylindrical boiler in train coordinates. All other
fields use coordinates on the object carrying the finish so moving parts keep
their machining marks. This module uses NumPy shipped with Blender.
"""
from math import atan2, pi
import bpy
import numpy as np


PREFIX = 'NBR • '
UV = 'Boiler • axial distance and circumference'
ATLAS = 'NBR | boiler wash, exhaust and mineral traces'


class Graph:
    def __init__(self, material, color, roughness, metallic, coat=0):
        self.mat = material
        material.use_nodes = True
        material.diffuse_color = (*color, 1)
        self.tree = material.node_tree
        self.tree.nodes.clear()
        self.bs = self.node('ShaderNodeBsdfPrincipled', 'Surface finish')
        output = self.node('ShaderNodeOutputMaterial', 'Surface')
        self.connect(self.bs.outputs[0], output.inputs['Surface'])
        self.bs.inputs['Base Color'].default_value = (*color, 1)
        self.bs.inputs['Roughness'].default_value = roughness
        self.bs.inputs['Metallic'].default_value = metallic
        self.bs.inputs['Coat Weight'].default_value = coat
        self.bs.inputs['Coat Roughness'].default_value = .23
        self.uv = self.node('ShaderNodeTexCoord', 'Coordinates fixed to the part').outputs['Object']

    def node(self, typ, label):
        item = self.tree.nodes.new(typ)
        item.label = label
        return item

    def connect(self, value, slot):
        if isinstance(value, bpy.types.NodeSocket):
            self.tree.links.new(value, slot)
        else:
            slot.default_value = value

    def vector(self, v, factor):
        node = self.node('ShaderNodeVectorMath', 'Physical length scales')
        node.operation = 'MULTIPLY'
        self.connect(v, node.inputs[0])
        node.inputs[1].default_value = factor
        return node.outputs[0]

    def noise(self, v, scale, detail, name, distortion=0):
        n = self.node('ShaderNodeTexNoise', name)
        self.connect(v,n.inputs['Vector'])
        n.inputs['Scale'].default_value = scale
        n.inputs['Detail'].default_value = detail
        n.inputs['Roughness'].default_value = .61
        n.inputs['Distortion'].default_value = distortion
        return n.outputs['Fac']

    def math(self, op, a, b=0):
        n = self.node('ShaderNodeMath', op.replace('_',' ').title())
        n.operation = op
        self.connect(a,n.inputs[0])
        self.connect(b,n.inputs[1])
        return n.outputs[0]

    def ramp(self, value, stops, label):
        r = self.node('ShaderNodeValToRGB', label)
        r.color_ramp.interpolation = 'EASE'
        self.connect(value,r.inputs[0])
        for i,(pos,color) in enumerate(stops):
            e = r.color_ramp.elements[i] if i < 2 else r.color_ramp.elements.new(pos)
            e.position = pos
            e.color = (*color,1) if isinstance(color,tuple) else (color,color,color,1)
        return r.outputs[0]

    def mix(self, a, b, fac, label):
        n = self.node('ShaderNodeMixRGB', label)
        self.connect(fac,n.inputs[0])
        self.connect(a,n.inputs[1])
        self.connect(b,n.inputs[2])
        return n.outputs[0]

    def bump(self, val, distance, strength):
        n=self.node('ShaderNodeBump','Microscopic relief in metres')
        n.inputs['Distance'].default_value=distance
        n.inputs['Strength'].default_value=strength
        self.connect(val,n.inputs['Height'])
        self.connect(n.outputs['Normal'],self.bs.inputs['Normal'])

    def layout(self):
        dest=next(n for n in self.tree.nodes if n.type=='OUTPUT_MATERIAL')
        depths={dest:0}
        stack=[dest]
        while stack:
            n=stack.pop()
            for inp in n.inputs:
                for link in inp.links:
                    m=link.from_node;level=depths[n]+1
                    if level>depths.get(m,-1):
                        depths[m]=level;stack.append(m)
        rows={}
        for n in self.tree.nodes:
            col=depths.get(n,0)
            n.location=(750-col*230,rows.get(col,0))
            rows[col]=n.location.y-(300 if n.type in ('TEX_NOISE','MIX_RGB','VALTORGB') else 222)


def rgb(c):
    return (*c,1)


def field_noise(rng,w,h,nx,ny):
    """Bilinear value noise, including a periodic angular seam at the boiler underside."""
    low=rng.uniform(-1,1,(ny+1,nx+1)).astype('f')
    low[-1]=low[0]
    u=(np.arange(w,dtype='f')+.5)*nx/w
    v=(np.arange(h,dtype='f')+.5)*ny/h
    j=u.astype('i');i=v.astype('i');a=u-j;b=(v-i)[:,None]
    a=a*a*(3-2*a);b=b*b*(3-2*b)
    a=a[None,:]
    return ((1-b)*((1-a)*low[i[:,None],j]+a*low[i[:,None],j+1])+b*((1-a)*low[i[:,None]+1,j]+a*low[i[:,None]+1,j+1])).astype('f')


def boiler_atlas():
    old=bpy.data.images.get(ATLAS)
    if old:return old
    w,h=1536,1024
    rng=np.random.default_rng(18900304)
    x=(-1.98+(np.arange(w,dtype='f')+.5)*4.11/w)[None,:]
    theta=((np.arange(h,dtype='f')+.5)/h*2*pi-pi)[:,None]
    az=np.abs(theta)
    band_centers=(-1.69,-.93,-.12,.70,1.52,2.08)
    grain=field_noise(rng,w,h,255,185)
    haze=field_noise(rng,w,h,8,5)
    curl=field_noise(rng,w,h,48,21)
    rain=field_noise(rng,w,h,110,8)
    oxide=np.zeros((h,w),'f')
    # Deposits are deep on the lee of the chimney, safety-valve seat and the longitudinal crown.
    blanket=np.exp(-(theta/(.63+.15*haze))**2)
    oil=.085+.71*blanket*(.81+.15*haze+.09*curl)
    oil+=.24*np.clip((az-1.97)/.96,0,1)
    mineral=np.zeros_like(oxide)
    for seam in band_centers:
        oil += .20*np.exp(-((x-seam+.017)/.025)**2)*(.67+.25*rain)
        oxide+=.24*np.exp(-((x-seam-.036)/.032)**2)*(.58+.47*curl)
    # Streaks originate at jacket laps, rail stanchions, valve-seat edges and dome feet.
    # Runoff follows the curved surface under gravity, fading before the underside.
    for side in (-1,1):
        for base,angle in [(-1.57,.20),(-1.22,.22),(.043,.24),(.54,.22)]+[(a,.69) for a in band_centers]+[(a,1.31) for a in (-1.47,-.34,.78,1.82)]:
            count=4 if angle<.5 else 2
            for j in range(count):
                start=angle+rng.uniform(-.12,.10)
                length=rng.uniform(.30,1.7) if angle<.6 else rng.uniform(.17,.83)
                progress=(side*theta-start)/length
                shape=np.clip(progress*16,0,1)*np.clip((1-progress)*4.2,0,1)
                x0=base+rng.uniform(-.059,.05)
                drift=rng.uniform(-.065,.021)*np.clip(progress,0,1)
                width=rng.uniform(.0026,.0114)
                d=x-x0-drift-width*.50*np.sin(theta*rng.uniform(4,13)+rng.uniform(0,6))
                mineral += rng.uniform(.24,.76)*shape*np.exp(-(d/width)**2)*(.74+.25*grain+.12*rain)
                oil += rng.uniform(.035,.095)*shape*np.exp(-((d+1.8*width)/(width*2.7))**2)
    wipe=np.exp(-((az-1.32)/.69)**2)
    wiped=wipe*np.clip(.45+.30*haze+.17*curl,0,1)
    oil=np.clip(oil*(1-wiped*.42)+np.clip(rain-.20,0,1)*.10,0,.95)
    sheen=np.clip(.32+.42*oil+.09*haze+.06*curl+.07*rain-.135*wiped,.16,.88)
    img_data=np.empty((h,w,4),'f')
    img_data[...,0]=oil
    img_data[...,1]=np.clip(mineral+.17*oxide,0,.86)
    img_data[...,2]=sheen
    img_data[...,3]=1.
    im=bpy.data.images.new(ATLAS,width=w,height=h,alpha=False,float_buffer=False,is_data=True)
    im.colorspace_settings.name='Non-Color'
    im.pixels.foreach_set(img_data.ravel())
    im.pack()
    return im


def boiler_material(mat, im):
    g=Graph(mat,(.023,.053,.032),.35,.07,.34)
    coord=g.node('ShaderNodeUVMap','Boiler circumference and length')
    coord.uv_map=UV
    tex=g.node('ShaderNodeTexImage','Soot, runoff from fittings, polish')
    tex.image=im;tex.interpolation='Linear';tex.extension='EXTEND'
    g.connect(coord.outputs[0],tex.inputs[0])
    sep=g.node('ShaderNodeSeparateColor','R exhaust / G water scale / B roughness')
    g.connect(tex.outputs[0],sep.inputs[0])
    broad=g.noise(g.vector(g.uv,(.8,1.8,1.9)),3.3,3,'Subtle ageing of brush varnish')
    green=g.ramp(broad,[(.08,(.018,.036,.023)),(.53,(.023,.056,.031)),(.92,(.031,.070,.037))],'Varnished bronze green')
    color=g.mix(green,(.011,.013,.011,1),sep.outputs[0],'Carbon trapped on the upper quadrant')
    color=g.mix(color,(.104,.095,.075,1),g.math('MULTIPLY',sep.outputs[1],.57),'Thin steam-scale deposits')
    g.connect(color,g.bs.inputs['Base Color'])
    g.connect(sep.outputs[2],g.bs.inputs['Roughness'])
    coat=g.math('MULTIPLY',g.math('SUBTRACT',1,sep.outputs[0]),.37)
    g.connect(coat,g.bs.inputs['Coat Weight'])
    fine=g.noise(g.uv,460,2,'Fine enamel stipple')
    g.bump(fine,.00045,.25)
    g.layout()


def lacquer(mat,base,low,high,rough,coat):
    g=Graph(mat,base,rough,.065,coat)
    grain=g.noise(g.uv,8.3,3,'Old paint under varnish')
    color=g.ramp(grain,[(.23,low),(.77,high)],'Paint ground')
    vertical=g.noise(g.vector(g.uv,(28,22,1.1)),3.5,2,'Water running from a panel margin',.15)
    sep=g.node('ShaderNodeSeparateXYZ','Local height');g.connect(g.uv,sep.inputs[0])
    z=sep.outputs[2]
    # Tender coping sits at Z=2.53; bands of damp grime end partway down the sheet.
    band=g.ramp(g.math('ABSOLUTE',g.math('SUBTRACT',z,2.54)),[(.03,.82),(.64,0)],'Deposits below coping')
    stains=g.math('MULTIPLY',band,g.ramp(vertical,[(.43,0),(.75,.48)],'Isolated drips'))
    g.connect(g.mix(color,(.013,.015,.012,1),stains,'Trace rain under coping'),g.bs.inputs['Base Color'])
    g.connect(g.ramp(vertical,[(.10,rough-.08),(.85,rough+.13)],'Hand-cleaned enamel'),g.bs.inputs['Roughness'])
    g.bump(g.noise(g.uv,400,2,'Paint stipple'),.00037,.27)
    g.layout()


def graphite(mat, base, lit, matte, cast=False):
    g=Graph(mat,base,matte,.24 if cast else .12)
    if cast:
        basev=g.vector(g.uv,(2.1,4.4,1.0))
        coarse=g.noise(basev,2.8,4,'Carbon smuts on heat-cycled iron',.22)
    else:
        coarse=g.noise(g.uv,7,4,'Oiled frame and lamp iron',.12)
    g.connect(g.ramp(coarse,[(.18,base),(.62,lit),(.86,tuple(b*1.35 for b in lit))],'Graphite and thin reflected daylight'),g.bs.inputs['Base Color'])
    fine=g.noise(g.uv,285,3,'Fine fire scale')
    g.connect(g.ramp(coarse,[(.18,matte+.09),(.80,matte-.15)],'Carried oil between graphite grains'),g.bs.inputs['Roughness'])
    g.bump(fine,.0010 if cast else .00055,.36)
    g.layout()


def door_finish(mat):
    g=Graph(mat,(.027,.027,.023),.62,.35)
    split=g.node('ShaderNodeSeparateXYZ','Local coordinates across front face')
    g.connect(g.uv,split.inputs[0])
    y,z=split.outputs[1],g.math('SUBTRACT',split.outputs[2],2.28)
    radius=g.math('SQRT',g.math('ADD',g.math('MULTIPLY',y,y),g.math('MULTIPLY',z,z)))
    base=g.noise(g.vector(g.uv,(1,1.15,1.6)),6,3,'Disturbed graphite')
    ash=g.ramp(base,[(.13,(.014,.015,.014)),(.48,(.030,.030,.025)),(.80,(.045,.041,.034))],'Heat-discoloured iron')
    wiped=g.ramp(radius,[(.11,.61),(.32,.04),(.50,.14),(.61,.65)],'Latch and door rim polish')
    optical=g.mix(ash,(.054,.052,.046,1),g.math('MULTIPLY',wiped,.64),'Polish from opening the smokebox door')
    rain=g.noise(g.vector(g.uv,(1,17,.8)),3.2,2,'Short vertical washes below fasteners')
    low=g.ramp(g.math('ABSOLUTE',g.math('SUBTRACT',z,-.36)),[(.02,.7),(.43,0)],'Lower ironwork catches ash')
    soot=g.math('MULTIPLY',low,g.ramp(rain,[(.42,0),(.76,.55)],'Broken ash streaks'))
    g.connect(g.mix(optical,(.011,.012,.012,1),soot,'Ash and rain'),g.bs.inputs['Base Color'])
    g.connect(g.mix((.67,.67,.67,1),(.31,.31,.31,1),wiped,'Polished latch and rim'),g.bs.inputs['Roughness'])
    g.bump(g.noise(g.uv,360,3,'Fine heat scale'),.00091,.37)
    g.layout()


def metal(mat, base, bright, rough, polish, style='fitting'):
    g=Graph(mat,base,rough,.87)
    n=g.noise(g.uv,12,3,'Areas rubbed in handling')
    fine=g.noise(g.vector(g.uv,(1.3,2.0,11) if style=='fitting' else (1,15,19)),85,2,'Tool and wiping marks')
    g.connect(g.ramp(n,[(.18,base),(.76,bright)],'Oxide broken by polish'),g.bs.inputs['Base Color'])
    value=g.math('ADD',g.math('MULTIPLY',n,.68),g.math('MULTIPLY',fine,.32))
    g.connect(g.ramp(value,[(.20,rough),(.76,polish)],'Satin rather than mirror finish'),g.bs.inputs['Roughness'])
    anisotropy = next((s for s in g.bs.inputs if s.name in ('Anisotropic IOR Level','Anisotropy','Anisotropic')),None)
    if anisotropy is not None:anisotropy.default_value=.28
    g.bump(fine,.00026,.32)
    g.layout()


def tyre(mat):
    g=Graph(mat,(.11,.105,.086),.49,.89)
    normal=g.node('ShaderNodeVectorTransform','Object-space running band')
    normal.vector_type='NORMAL';normal.convert_from='WORLD';normal.convert_to='OBJECT'
    g.connect(g.node('ShaderNodeNewGeometry','Face orientation').outputs['Normal'],normal.inputs['Vector'])
    sep=g.node('ShaderNodeSeparateXYZ','Axle direction is Y');g.connect(normal.outputs[0],sep.inputs[0])
    side=g.math('ABSOLUTE',sep.outputs['Y'])
    chips=g.noise(g.uv,19,3,'Oxide flecks on the recessed wheel face')
    face=g.ramp(chips,[(.16,(.052,.048,.040)),(.76,(.164,.150,.128))],'Brown-grey side of the tyre')
    g.connect(g.mix((.37,.387,.387,1),face,side,'Rail-contact tread and sidewall'),g.bs.inputs['Base Color'])
    g.connect(g.mix((.235,.235,.235,1),(.45,.45,.45,1),side,'Rolled polished contact band'),g.bs.inputs['Roughness'])
    g.bump(g.noise(g.uv,385,2,'Close tool marks'),.00028,.25)
    g.layout()


def timber(mat,base,high):
    g=Graph(mat,base,.37,0,.32)
    # Long grain in the panelwork and separate narrow, darker latewood pores.
    grain=g.noise(g.vector(g.uv,(.85,18,34)),3.8,3.5,'Mahogany fibres',.33)
    g.connect(g.ramp(grain,[(.16,tuple(a*.75 for a in base)),(.45,base),(.83,high)],'Oxidised shellac over wood'),g.bs.inputs['Base Color'])
    rough=g.noise(g.vector(g.uv,(2.1,5.5,1.3)),3.8,2,'Panel-by-panel polish')
    g.connect(g.ramp(rough,[(.20,.30),(.77,.52)],'Uneven varnish'),g.bs.inputs['Roughness'])
    g.bump(grain,.00050,.26)
    g.layout()


def glazing(mat):
    # Original glazing is a thin slab backed by a dark compartment.
    g=Graph(mat,(.095,.123,.113),.085,0,.06)
    n=g.noise(g.vector(g.uv,(5,1,2)),1.6,2,'Slight bubble in historic plate glass')
    g.bs.inputs['Transmission Weight'].default_value=.86
    g.bs.inputs['IOR'].default_value=1.51
    g.connect(g.ramp(n,[(.20,.065),(.83,.14)],'Wiped compartment windows'),g.bs.inputs['Roughness'])
    g.bump(n,.0016,.45)
    g.layout()


def dedicated(name):
    fullname='NBR | '+name
    return bpy.data.materials.get(fullname) or bpy.data.materials.new(fullname)


def assign_component_finishes(body, boiler, door, dome):
    mesh=body.data
    uv=mesh.uv_layers.get(UV) or mesh.uv_layers.new(name=UV)
    slots={}
    for m in (boiler,door,dome):
        if m.name not in mesh.materials:mesh.materials.append(m)
        slots[m.name]=mesh.materials.find(m.name)
    assigned=[0,0,0]
    for p in mesh.polygons:
        old=mesh.materials[p.material_index].name
        if old not in (PREFIX+'service green', PREFIX+'graphite and lampblack',PREFIX+'soot',PREFIX+'rubbed brass'):
            continue
        x,y,z=p.center
        if old==PREFIX+'service green' and -1.96 < x < 2.129 and len(p.vertices)==4:
            verts=[mesh.vertices[i].co for i in p.vertices]
            if min(v.x for v in verts)<-1.97 and max(v.x for v in verts)>2.12:
                vals=[(atan2(v.y,v.z-2.28)/(2*pi)+.5) for v in verts]
                if max(vals)-min(vals)>.5:
                    vals=[v+1 if v<.5 else v for v in vals]
                for li,pt,v in zip(p.loop_indices,verts,vals):
                    uv.data[li].uv=((pt.x+1.98)/4.11,v)
                p.material_index=slots[boiler.name];assigned[0]+=1
        elif 3.038<x<3.145 and 1.57<z<2.99 and old in (PREFIX+'soot',PREFIX+'graphite and lampblack'):
            p.material_index=slots[door.name];assigned[1]+=1
        elif old==PREFIX+'rubbed brass' and -.047<x<.634 and z>2.991:
            p.material_index=slots[dome.name];assigned[2]+=1
    if not all(assigned):
        raise ValueError(f'Boiler atlas assignment inconsistent: {assigned}')
    body['Dedicated boiler, smokebox door and dome faces']=assigned


def build_patina(scene):
    """Rebuild NBR materials in place and assign distinct working surfaces to components."""
    root=scene.objects.get(PREFIX+'motion above the Forth')
    body=scene.objects.get(PREFIX+'engine tender and four compartment carriages')
    if not root or not body:raise ValueError('North British train missing')
    if body.get('Service finish edition')==2:return body
    m=lambda key:bpy.data.materials[PREFIX+key]
    lacquer(m('service green'),(.024,.053,.032),(.018,.042,.025),(.034,.066,.037),.405,.26)
    lacquer(m('varnished panels'),(.027,.056,.034),(.020,.044,.027),(.039,.070,.042),.34,.38)
    graphite(m('graphite and lampblack'),(.010,.012,.012),(.032,.031,.027),.51)
    graphite(m('soot'),(.014,.015,.015),(.025,.026,.024),.77,True)
    metal(m('rubbed brass'),(.171,.116,.058),(.44,.318,.152),.51,.285)
    metal(m('darkened copper'),(.092,.049,.035),(.216,.095,.057),.52,.34)
    metal(m('planished tyre and rod'),(.24,.245,.235),(.44,.454,.441),.39,.235,'rod')
    metal(m('oiled rods'),(.085,.086,.080),(.211,.208,.187),.42,.23,'rod')
    metal(m('ochre lining'),(.174,.110,.041),(.394,.255,.093),.52,.33)
    lacquer(m('buffer vermilion'),(.146,.025,.012),(.106,.017,.009),(.185,.035,.018),.49,.17)
    timber(m('oxblood carriage varnish'),(.078,.024,.014),(.159,.050,.024))
    timber(m('raised mahogany panels'),(.102,.033,.015),(.196,.071,.035))
    graphite(m('sooted carriage canvas'),(.055,.056,.053),(.114,.115,.102),.87,True)
    glazing(m('reflecting compartment glazing'))
    g=Graph(m('lamp reflector'),(.39,.354,.235),.17,.69,.17);g.layout()
    graphite(m('wet steam coal'),(.009,.012,.013),(.025,.033,.033),.52,True)
    graphite(m('fresh fracture'),(.017,.021,.024),(.044,.052,.055),.48,True)
    boiler=dedicated('brushed jacket with crown exhaust')
    door=dedicated('black-leaded smokebox door')
    dome=dedicated('service darkened dome')
    wheel=dedicated('wheel tyre with rolled running tread')
    boiler_material(boiler,boiler_atlas())
    door_finish(door)
    metal(dome,(.049,.045,.027),(.127,.109,.060),.48,.28)
    tyre(wheel)
    assign_component_finishes(body,boiler,door,dome)
    for obj in root.children:
        if ' axle ' not in obj.name or obj.type!='MESH':continue
        idx=obj.data.materials.find(PREFIX+'planished tyre and rod')
        if idx>=0:obj.data.materials[idx]=wheel
    body['Service finish edition']=2
    return body
