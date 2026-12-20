"""Recessed drop lights, timber reveals and shaded interiors for the four passenger cars.

The original five-compartment spacing, six-wheel underframes and roof outlines
are retained. Interior furnishings and passenger positions are interpretations.
"""
from math import cos, pi, sin, tau
import bpy
import bmesh
from .engine import Builder, ink

PREFIX='NBR • '
CENTRES=[-13.823-i*10.258 for i in range(4)]
LENGTH=9.42
PITCH=(LENGTH-.18)/5


def remove_panels(body):
    """Open just the previous 3D window panels and their solid central backing."""
    bm=bmesh.new()
    bm.from_mesh(body.data)
    remaining=set(bm.verts)
    discard=[]
    while remaining:
        seed=remaining.pop()
        comp=[seed]
        stack=[seed]
        while stack:
            v=stack.pop()
            for e in v.link_edges:
                q=e.other_vert(v)
                if q in remaining:
                    remaining.remove(q)
                    comp.append(q)
                    stack.append(q)
        xyz=[tuple(v.co) for v in comp]
        if min(p[0] for p in xyz)>-9.:continue
        xyz=list(zip(*xyz))
        x0,y0,z0=(min(a) for a in xyz)
        x1,y1,z1=(max(a) for a in xyz)
        w=x1-x0
        y=abs((y0+y1)*.5);z=(z0+z1)*.5
        upper_wood=1.12<y<1.20 and .50<w<.70 and 2.55<z<2.60 and z1-z0>.70
        glass=1.19<y<1.25 and .39<w<.56 and 2.56<z<2.62 and y1-y0<.032
        curtain=1.18<y<1.26 and .10<w<.19 and 2.66<z<2.72
        backing=w>9 and y<.002 and 2.53<z<2.60 and 1.96<y1-y0<2.02
        raised_lower=1.175<y<1.239 and .355<w<.545 and 1.71<z<1.78 and .48<z1-z0<.65
        class_plate=.175<w<.188 and 1.245<y<1.27 and 1.42<z<1.47
        old_latch=.131<w<.142 and 1.23<y<1.249 and 2.17<z<2.20
        if upper_wood or glass or curtain or backing or raised_lower or class_plate or old_latch:discard.extend(comp)
    bmesh.ops.delete(bm,geom=discard,context='VERTS')
    bm.to_mesh(body.data)
    bm.free()
    body.data.update()


def rounded(hx,hz,r,steps=4):
    out=[]
    for j,(cx,cz) in enumerate(((hx-r,hz-r),(-hx+r,hz-r),(-hx+r,-hz+r),(hx-r,-hz+r))):
        for i in range(steps+1):
            a=(j+i/steps)*pi/2
            out.append((cx+r*cos(a),cz+r*sin(a)))
    return out


def bead(b,c,side,z0,hw,hh,levels,mat):
    layers=[]
    for delta,y,rad in levels:
        pts=rounded(hw+delta,hh+delta,rad)
        layers.append([(c+x,side*y,z0+z) for x,z in pts])
    n=len(layers[0])
    fs=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(layers)-1) for i in range(n)]
    if side<0:fs=[tuple(reversed(f)) for f in fs]
    b.patch([p for ring in layers for p in ring],fs,mat)


def occupant(b,x,side,car,seat,m):
    y=side*(.52+.025*((seat+car)%3))
    h=2.47+.025*((2*seat+car)%4)
    # A seated torso seen beyond a deep window reveal. Low diffuse values and
    # off-axis heads preserve a compartment's depth behind sunlit glass.
    pts=[(-.23,0),(-.22,.16),(-.144,.260),(-.079,.298),(.084,.300),
         (.165,.254),(.222,.154),(.227,0)]
    b.plate([(x+dx,y-.066,h-.431+z) for dx,z in pts],(0,.132,0),m['wool'])
    b.lathe((x+.017, y,0),(0,0,1),[(h-.133,.068),(h-.111,.090),(h-.081,.093),
                (h-.032,.097),(h+.009,.084),(h+.037,.060),(h+.044,.003)],m['face'],16)
    if (seat+car)%2:
        b.lathe((x+.018,y,0),(0,0,1),[(h-.007,.067),(h-.003,.109),(h+.015,.116),
            (h+.022,.087),(h+.064,.086),(h+.076,.064),(h+.077,.002)],m['wool'],18)


def shade(b,c,s,z0,width,variant,m):
    height=.35+variant*.055
    base=z0+.22-height
    n=22
    vs=[]
    for row in range(4):
        local=row/3
        for i in range(n+1):
            s01=i/n
            width_now=width*(.89+.11*local)
            dx=(s01-.5)*width_now
            depth=1.036+.008*cos(tau*3.6*s01+.39)+.005*sin(tau*s01+variant)+.002*local
            zz=base+height*local+.010*(sin(tau*s01+1.6*variant)*(1-local))
            vs.append((c+dx,s*depth,zz))
    fs=[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(3) for i in range(n)]
    b.patch(vs,fs,m['linen'],True)


def bay(b,car,seat,center,side,m):
    z0=2.59
    door_w=.533;fixed_w=PITCH/2-.498
    openings=[(center-(PITCH/4+.176),fixed_w),(center,door_w),(center+(PITCH/4+.176),fixed_w)]
    previous=center-PITCH/2
    for j,(cx,w) in enumerate(openings):
        opening_left=cx-w/2
        if opening_left>previous:
            b.block(((previous+opening_left)/2,side*1.140,z0),(opening_left-previous,.094,.630),m['wood'])
        previous=cx+w/2
        bead(b,cx,side,z0,w*.5,.282,[(.041,1.182,.052),(.035,1.195,.050),
               (.023,1.201,.043),(.015,1.196,.038),(.011,1.185,.034),
               (.004,1.157,.029),(-.002,1.102,.022),(-.003,1.093,.020)],m['wood2'])
        bead(b,cx,side,z0,w*.5,.282,[(-.006,1.097,.020),(-.009,1.105,.019),
             (-.015,1.109,.016),(-.023,1.095,.015),(-.024,1.087,.014)],m['sash'])
        pts=rounded(w*.5-.020,.262,.014)
        # Closed thin glass with a narrow outer normal bevel, set 10.7 cm back.
        thin=[(cx+x,side*1.088,z0+z) for x,z in pts]
        b.plate(thin,(0,-side*.0045,0),m['glass'])
        if j!=1:
            # A fine fixed-rail top light; the central slide drops unobstructed.
            b.block((cx,side*1.115,2.762),(w-.032,.029,.018),m['sash'])
        if (car*11+seat*5+j+(1 if side>0 else 0))%8==2:
            shade(b,cx+w*.12,side,z0,w*.54,seat%3,m)
        if (car+seat*3+j+(1 if side<0 else 0))%7==3:
            occupant(b,cx-w*.10,side,car,seat,m)
        # Framed lower panels have an inset field, stepped cove and a narrow
        # varnish catchlight around the curved corners.
        hw=.271 if j==1 else (PITCH/2-.383-.079)*.5
        hz=.305 if j==1 else .267
        yface=1.215 if j==1 else 1.226
        bead(b,cx,side,1.751,hw,hz,[(0,yface-.012,.049),(-.013,yface+.002,.046),
             (-.021,yface+.012,.044),(-.029,yface+.013,.042),
             (-.041,yface+.002,.037),(-.046,yface-.006,.032)],m['wood2'])
        field=rounded(hw-.042,hz-.042,.032)
        b.patch([(cx+dx,side*(yface-.004),1.751+dz) for dx,dz in field],
                [tuple(range(len(field)))],m['wood'])
    end=center+PITCH/2
    if previous<end:
        b.block(((previous+end)/2,side*1.14,z0),(end-previous,.094,.630),m['wood'])
    # A flush steel-backed varnished door edge. A separate lock and brass latch
    # are anchored at the wood rather than floating on the glazing.
    for dx in (-.333,.333):
        b.block((center+dx,side*1.188,1.732),(.009,.006,.635),m['groove'])
        for zz in (1.567,2.008):
            if dx<0:
                b.lathe((center+dx,side*1.198,zz),(0,0,1),[(0,.010),(.062,.010),(.065,.002)],m['brass'],10)
    b.block((center+.236,side*1.208,2.174),(.053,.017,.061),m['brass'])
    b.sweep([(center+.237,side*1.210,2.190),(center+.237,side*1.232,2.190),
             (center+.212,side*1.243,2.184),(center+.176,side*1.242,2.182)],.008,m['brass'],9)
    b.head((center+.236,side*1.220,2.162),(0,side,0),.004,m['groove'])
    # A small class panel with pegged corners: generic period coach seating.
    tag=rounded(.071,.029,.016)
    b.plate([(center+x,side*1.201,1.429+z) for x,z in tag],(0,side*.010,0),m['brass'])
    tag=rounded(.063,.022,.012)
    b.plate([(center+x,side*1.211,1.429+z) for x,z in tag],(0,side*.002,0),m['sash'])
    for k in (-1,0,1):
        xx=center+k*.012
        b.block((xx,side*1.214,1.429),(.0025,.002,.016),m['brass'])


def refine_coaches(scene):
    root=bpy.data.objects['NBR • motion above the Forth']
    body=bpy.data.objects['NBR • engine tender and four compartment carriages']
    name='North British | teak compartment stock'
    if body.get('Fitted with recessed drop lights'):
        return bpy.data.collections[name]
    remove_panels(body)
    col=bpy.data.collections.new(name)
    scene.collection.children.link(col)
    m={k:bpy.data.materials[PREFIX+v] for k,v in [('wood','oxblood carriage varnish'),('wood2','raised mahogany panels'),
       ('brass','rubbed brass'),('iron','graphite and lampblack'),('roof','sooted carriage canvas'),('glass','reflecting compartment glazing')]}
    m['sash']=ink('Coach | dark varnished sash',(.059,.025,.013),.37,.08)
    m['linen']=ink('Coach | faded flax privacy blind',(.145,.119,.083),.84)
    m['face']=ink('Coach | skin in shaded compartment',(.071,.045,.029),.82)
    m['wool']=ink('Coach | shadowed wool and felt',(.018,.022,.023),.87)
    m['groove']=ink('Coach | lock and door reveal',(.014,.012,.009),.65)
    m['wall']=ink('Coach | interior dark oak',(.051,.031,.021),.75)
    m['seat']=ink('Coach | upholstered horsehair seat',(.052,.031,.027),.83)
    for idx,xc in enumerate(CENTRES):
        b=Builder()
        rear=xc-LENGTH/2
        c0=rear+.09
        b.block((xc,0,3.037),(LENGTH-.102,2.236,.078),m['wall'])
        for side in (-1,1):
            for j in range(5):
                c=c0+(j+.5)*PITCH
                bay(b,idx,j,c,side,m)
                if side<0:
                    for dx in (-.685,.685):
                        b.block((c+dx,0,2.001),(.268,2.030,.110),m['seat'])
                        b.block((c+dx+(1 if dx>0 else -1)*.099,0,2.255),(.069,2.030,.443),m['seat'])
                    if j>0:b.block((c-PITCH/2,0,2.651),(.050,2.136,.819),m['wall'])
            b.block((xc,side*1.144,2.301),(LENGTH-.085,.092,.075),m['wood'])
            b.block((xc,side*1.143,2.899),(LENGTH-.085,.094,.048),m['wood'])
            # Half-round gutter fixed to the eaves, with two dog-legged downpipes.
            b.sweep([(rear-.10,side*1.251,3.073),(xc,side*1.251,3.073),
                     (xc+LENGTH/2+.1,side*1.251,3.073)],.025,m['iron'],16)
            for ex in (-1,1):
                x=xc+ex*(LENGTH/2+.084)
                b.sweep([(x,side*1.251,3.072),(x+ex*.018,side*1.248,3.012),
                    (x+ex*.025,side*1.221,2.951),(x+ex*.028,side*1.172,2.870),
                    (x+ex*.028,side*1.155,2.804),(x+ex*.028,side*1.155,1.334),
                    (x+ex*.045,side*1.132,1.263)],.014,m['iron'],12)
                for z in (1.448,2.361):
                    b.block((x,side*1.154,z),(.069,.044,.025),m['iron'])
        b.result(f'Carriage {idx+1} | ten compartment doors, glazing, upholstery and fittings',col,root,body)
    body['Fitted with recessed drop lights']=True
    col['Units']='metres'
    col['Interpretation']='Period-style drop lights and upholstered compartments; occupants, blinds and colours interpreted.'
    scene.frame_set(scene.frame_current)
    return col
