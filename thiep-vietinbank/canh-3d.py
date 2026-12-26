# Cảnh 3D cho thiệp, dựng bằng Blender (pip: bpy, shapely, numpy).
# python canh-3d.py out.png [scale%] [samples] [font.ttf]
import bpy, math, random, sys, numpy as np
from mathutils import Vector, noise
from shapely.geometry import Polygon, Point, LineString, box
from shapely.affinity import rotate
out=sys.argv[1]; pct=int(sys.argv[2]) if len(sys.argv)>2 else 30
spp=int(sys.argv[3]) if len(sys.argv)>3 else 24; font=sys.argv[4]
random.seed(12)
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; col=S.collection
CAMZ=150; F=1500; HOR=985            # focal length and horizon in card pixels (900x1350)

# ---------- materials ----------
HAZE=(1.0,.74,.66)
def mat(name,build,fog=True,near=650):
    m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; t.nodes.clear()
    N=t.nodes.new; L=t.links.new
    sh=build(N,L); o=N('ShaderNodeOutputMaterial')
    if fog:
        cd=N('ShaderNodeCameraData'); mr=N('ShaderNodeMapRange'); mr.interpolation_type='SMOOTHSTEP'
        mr.inputs['From Min'].default_value=near; mr.inputs['From Max'].default_value=4000; mr.inputs['To Max'].default_value=.97
        L(cd.outputs['View Distance'],mr.inputs['Value'])
        e=N('ShaderNodeEmission'); e.inputs[0].default_value=(*HAZE,1)
        lp=N('ShaderNodeLightPath'); mu=N('ShaderNodeMath'); mu.operation='MULTIPLY'
        L(mr.outputs[0],mu.inputs[0]); L(lp.outputs['Is Camera Ray'],mu.inputs[1])
        mx=N('ShaderNodeMixShader'); L(mu.outputs[0],mx.inputs[0]); L(sh,mx.inputs[1]); L(e.outputs[0],mx.inputs[2]); sh=mx.outputs[0]
    L(sh,o.inputs[0]); return m
def pbr(name,c,rough=.5,metal=0,var=0,scale=.1):
    def b(N,L):
        p=N('ShaderNodeBsdfPrincipled'); p.inputs['Base Color'].default_value=(*c,1); p.inputs['Roughness'].default_value=rough; p.inputs['Metallic'].default_value=metal
        if var:
            g=N('ShaderNodeNewGeometry'); n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; L(g.outputs['Position'],n.inputs['Vector'])
            r=N('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.3; r.color_ramp.elements[1].position=.7
            r.color_ramp.elements[0].color=(*[x*(1-var) for x in c],1); r.color_ramp.elements[1].color=(*[min(1,x*(1+var)) for x in c],1)
            L(n.outputs[0],r.inputs[0]); L(r.outputs[0],p.inputs['Base Color'])
        return p.outputs[0]
    return mat(name,b)
def emit(name,c,s,fog=False):
    def b(N,L):
        e=N('ShaderNodeEmission'); e.inputs[0].default_value=(*c,1); e.inputs[1].default_value=s; return e.outputs[0]
    return mat(name,b,fog,1200)
def glass(name,a,b2,lit=.03):
    """curtain wall: UV in metres -> panes with varied tint, some lit, thin pale mullions"""
    def b(N,L):
        uv=N('ShaderNodeUVMap'); sx=N('ShaderNodeSeparateXYZ'); L(uv.outputs[0],sx.inputs[0])
        def M(op,x,y=None):
            n=N('ShaderNodeMath'); n.operation=op
            for i,v in enumerate((x,y)):
                if v is None: continue
                if isinstance(v,(int,float)): n.inputs[i].default_value=v
                else: L(v,n.inputs[i])
            return n.outputs[0]
        u=M('DIVIDE',sx.outputs[0],3.0); v=M('DIVIDE',sx.outputs[1],4.0)
        cb=N('ShaderNodeCombineXYZ'); L(M('FLOOR',u),cb.inputs[0]); L(M('FLOOR',v),cb.inputs[1]); 
        oi=N('ShaderNodeObjectInfo'); L(oi.outputs['Random'],cb.inputs[2])
        wn=N('ShaderNodeTexWhiteNoise'); L(cb.outputs[0],wn.inputs[0])
        r=N('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(*a,1); r.color_ramp.elements[1].color=(*b2,1); L(wn.outputs['Value'],r.inputs[0])
        p=N('ShaderNodeBsdfPrincipled'); L(r.outputs[0],p.inputs['Base Color']); p.inputs['Metallic'].default_value=.82; p.inputs['Roughness'].default_value=.09
        p.inputs['Emission Color'].default_value=(1,.72,.42,1); L(M('MULTIPLY',M('GREATER_THAN',wn.outputs['Value'],1-lit),1.1),p.inputs['Emission Strength'])
        w=N('ShaderNodeBsdfPrincipled'); w.inputs['Base Color'].default_value=(.82,.87,.92,1); w.inputs['Roughness'].default_value=.35
        mx=N('ShaderNodeMixShader'); L(M('LESS_THAN',M('FRACT',u),.09),mx.inputs[0]); L(p.outputs[0],mx.inputs[1]); L(w.outputs[0],mx.inputs[2]); return mx.outputs[0]
    return mat(name,b)
WHITE=pbr('white',(.86,.88,.90),.35); CONC=pbr('conc',(.62,.63,.64),.7,var=.15); ROAD=pbr('road',(.12,.135,.16),.6)
SAND=pbr('sand',(.80,.70,.54),.9,var=.1,scale=.2); GRASS=pbr('grass',(.10,.24,.05),.9,var=.45,scale=.05); TREE=pbr('tree',(.055,.17,.035),.8,var=.6,scale=.09)
G=[glass('g0',(.10,.30,.56),(.17,.42,.70)),glass('g1',(.05,.19,.40),(.10,.29,.54)),glass('g2',(.28,.48,.66),(.38,.60,.78)),glass('g3',(.05,.27,.42),(.10,.40,.56))]
GH=glass('gh',(.00,.10,.36),(.02,.22,.60),.02)
BLUE=emit('blue',(.0,.16,1),1.6,True); CY=emit('cy',(.06,.50,1),1.7); RED=emit('red',(1,.012,.09),1.6,True); WH=emit('wh',(1,.95,.92),1.6,True); WARM=emit('warm',(1,.5,.2),2)
SBLUE=pbr('sblue',(.0,.10,.33),.3)

def rock_mat(N,L):
    p=N('ShaderNodeBsdfPrincipled'); p.inputs['Roughness'].default_value=.9
    g=N('ShaderNodeNewGeometry'); n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=.035; n.inputs['Detail'].default_value=8; L(g.outputs['Position'],n.inputs['Vector'])
    s=N('ShaderNodeSeparateXYZ'); L(g.outputs['Normal'],s.inputs[0])
    a=N('ShaderNodeMath'); a.operation='ADD'; L(s.outputs[2],a.inputs[0]); L(n.outputs[0],a.inputs[1])
    r=N('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=.62; e[0].color=(.36,.36,.38,1); e[1].position=.80; e[1].color=(.07,.17,.04,1)
    m=N('ShaderNodeMapRange'); m.inputs['From Max'].default_value=1.6; L(a.outputs[0],m.inputs[0]); 
    r2=N('ShaderNodeMath'); r2.operation='MULTIPLY'; r2.inputs[1].default_value=1.35; L(m.outputs[0],r2.inputs[0])
    L(r2.outputs[0],r.inputs[0]); L(r.outputs[0],p.inputs['Base Color'])
    bm=N('ShaderNodeBump'); bm.inputs['Distance'].default_value=6; L(n.outputs[0],bm.inputs['Height']); L(bm.outputs[0],p.inputs['Normal']); return p.outputs[0]
ROCK=mat('rock',rock_mat)
def sea_mat(N,L):
    p=N('ShaderNodeBsdfPrincipled'); p.inputs['Roughness'].default_value=.16; p.inputs['IOR'].default_value=1.33
    g=N('ShaderNodeNewGeometry'); mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,.55,1); L(g.outputs['Position'],mp.inputs[0])
    big=N('ShaderNodeTexNoise'); big.inputs['Scale'].default_value=.006; big.inputs['Detail'].default_value=4; L(mp.outputs[0],big.inputs['Vector'])
    r=N('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=.35; e[0].color=(.0,.20,.40,1); e[1].position=.68; e[1].color=(.0,.46,.56,1); L(big.outputs[0],r.inputs[0]); L(r.outputs[0],p.inputs['Base Color'])
    n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=.11; n.inputs['Detail'].default_value=6; n.inputs['Roughness'].default_value=.6; L(mp.outputs[0],n.inputs['Vector'])
    b=N('ShaderNodeBump'); b.inputs['Strength'].default_value=.45; b.inputs['Distance'].default_value=1.6; L(n.outputs[0],b.inputs['Height']); L(b.outputs[0],p.inputs['Normal']); return p.outputs[0]
SEA=mat('sea',sea_mat,True,1100)

# ---------- geometry helpers ----------
def obj(name,v,f,mats,mi=None,uv=None,smooth=False):
    me=bpy.data.meshes.new(name); me.from_pydata(v,[],f)
    for m in (mats if isinstance(mats,list) else [mats]): me.materials.append(m)
    if mi: me.polygons.foreach_set('material_index',mi)
    if uv:
        l=me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv',np.array(uv,dtype='f').ravel())
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(f))
    me.update(); o=bpy.data.objects.new(name,me); col.objects.link(o); return o
def prism(poly,z0,z1,m,name='p'):
    """extrude shapely polygon (holes allowed) through a filled curve"""
    if poly.geom_type!='Polygon':
        for g in poly.geoms: prism(g,z0,z1,m,name)
        return
    c=bpy.data.curves.new(name,'CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=(z1-z0)/2
    for ring in [poly.exterior,*poly.interiors]:
        pts=list(ring.coords)[:-1]; s=c.splines.new('POLY'); s.points.add(len(pts)-1); s.use_cyclic_u=True
        for i,p in enumerate(pts): s.points[i].co=(p[0],p[1],0,1)
    c.materials.append(m); o=bpy.data.objects.new(name,c); o.location.z=(z0+z1)/2; col.objects.link(o); return o
def tube(pts,r,m,taper=None,name='t'):
    c=bpy.data.curves.new(name,'CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=2
    s=c.splines.new('POLY'); s.points.add(len(pts)-1)
    for i,p in enumerate(pts): s.points[i].co=(*p,1); s.points[i].radius=taper(i/(len(pts)-1)) if taper else 1
    c.materials.append(m); o=bpy.data.objects.new(name,c); col.objects.link(o); return o
def cr(P,n=24,closed=False):
    P=[Vector(p) for p in P]; k=len(P); R=[]
    for i in range(k if closed else k-1):
        a,b,c,d=(P[(i-1)%k],P[i],P[(i+1)%k],P[(i+2)%k]) if closed else (P[max(i-1,0)],P[i],P[i+1],P[min(i+2,k-1)])
        for j in range(n):
            t=j/n; R.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    if not closed: R.append(P[-1])
    return R
def superell(w,d,p,n=28):
    R=[]
    for i in range(n):
        a=2*math.pi*(i+.5)/n; c,s=math.cos(a),math.sin(a); R.append((math.copysign(abs(c)**(2/p),c)*w/2,math.copysign(abs(s)**(2/p),s)*d/2))
    return R
def tower(x,y,w,d,h,gm,p=6,twist=0,taper=0,yaw=0,z0=4,crown=True,fins=False):
    nf=max(3,int(h/4)); base=superell(w,d,p); n=len(base); V=[];Fc=[];MI=[];UV=[]
    def ring(z,off,t):
        k=1-taper*t**1.6; a=yaw+twist*t; c,s=math.cos(a),math.sin(a); i0=len(V)
        for bx,by in base:
            l=math.hypot(bx,by); bx2,by2=bx*k*(1+off/l),by*k*(1+off/l); V.append((x+bx2*c-by2*s,y+bx2*s+by2*c,z0+z))
        return i0
    per=[0]
    for i in range(n): a,b=base[i],base[(i+1)%n]; per.append(per[-1]+math.hypot(a[0]-b[0],a[1]-b[1]))
    def side(a,b,m,za=0,zb=0):
        for i in range(n):
            j=(i+1)%n; Fc.append((a+i,a+j,b+j,b+i)); MI.append(m); UV.extend([(per[i],za),(per[i+1],za),(per[i+1],zb),(per[i],zb)])
    def cap(a,m): Fc.append(tuple(range(a,a+n))); MI.append(m); UV.extend([(0,0)]*n)
    for f in range(nf):
        z=f*h/nf; t=f/nf; t2=(f+1)/nf; hh=h/nf
        a=ring(z,0,t); b=ring(z+hh,0,t2); side(a,b,0,f*4+.01,f*4+3.99)
        a=ring(z+hh-.6,.45,t2); b=ring(z+hh,.55,t2); side(a,b,1); cap(b,1)
    if crown:
        a=ring(h,-2,1); b=ring(h+5,-2.5,1); side(a,b,0,0,4); cap(b,1)
    o=obj('tower',V,Fc,[gm,WHITE],MI,UV)
    if fins:
        for i in range(0,n,2):
            tube([V[k*n+i] for k in range(0,len(V)//n,4)],.55,WHITE)
    return o

# ---------- sea and land ----------
obj('sea',[(-9000,-200,0),(9000,-200,0),(9000,16000,0),(-9000,16000,0)],[(0,1,2,3)],SEA)
coast=Polygon([(p.x,p.y) for p in cr([(-520,560,0),(-300,628,0),(-170,652,0),(-60,668,0),(35,700,0),(92,765,0),(96,850,0),(70,930,0),(84,1020,0),(40,1150,0),(-60,1330,0),(-300,1500,0),(-700,1500,0),(-800,900,0)],16,True)]).buffer(0)
prism(coast.buffer(9),-3,1.0,SAND); prism(coast,-3,3.2,CONC); prism(coast.buffer(-7),-3,4,GRASS)
prism(coast.buffer(-1.0).difference(coast.buffer(-1.8)),3,4.4,WHITE)
XC,YC=-98,800
plaza=Point(XC,YC-6).buffer(1,64); from shapely.affinity import scale as sc
plaza=sc(plaza,128,52); 
ringroad=coast.buffer(-17).difference(coast.buffer(-26))
roads=[LineString([(-500,884),(-40,884),(94,800)]),LineString([(-215,620),(-232,1400)]),LineString([(-30,884),(-60,1300)]),LineString([(-500,1010),(80,1000)]),LineString([(-130,884),(-150,1400)]),LineString([(-500,735),(-228,735)])]
R=ringroad
for r in roads: R=R.union(r.buffer(6).intersection(coast.buffer(-17)))
R=R.difference(plaza)
prism(R,4,4.35,ROAD); prism(plaza,4,4.7,WHITE); prism(sc(plaza,.93,.90),4.7,4.9,CONC)
for k,m in ((.98,BLUE),(.72,CY)):
    pl=sc(plaza,k,k); tube([(a,b,5.1) for a,b in pl.exterior.coords],.45,m)

# ---------- hero: "12" as a glass building ----------
fnt=bpy.data.fonts.load(font)
def text(s,size,ext,bev=0,offset=0):
    c=bpy.data.curves.new(s,'FONT'); c.body=s; c.font=fnt; c.size=size; c.extrude=ext; c.bevel_depth=bev; c.bevel_resolution=2; c.offset=offset; c.align_x='CENTER'; c.resolution_u=10; return c
def tomesh(c):
    o=bpy.data.objects.new('tmp',c); col.objects.link(o); bpy.context.view_layer.update()
    me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); col.objects.unlink(o); return me
H12=188; size=H12/.70; dep=17
rot=(math.pi/2,0,math.radians(9))
def place(me,m,z=9):
    me.materials.clear(); me.materials.append(m); o=bpy.data.objects.new('12',me); o.rotation_euler=rot; o.location=(XC,YC,z); col.objects.link(o); return o
me=tomesh(text('12',size,dep))
uvl=me.uv_layers[0] if me.uv_layers else me.uv_layers.new(name='UVMap'); uvl.name='UVMap'
for p in me.polygons:                       # facade UV in metres: horizontal run x height
    for li in p.loop_indices:
        c=me.vertices[me.loops[li].vertex_index].co
        uvl.data[li].uv=((c.x if abs(p.normal.z)>.5 else c.z+c.x*.0)+500,c.y+400)
place(me,GH)
# floor slabs: slice the digit outlines at every storey
hm=me.copy(); front=[p for p in hm.polygons if p.normal.z>.9]
from shapely.ops import unary_union
sil=unary_union([Polygon([hm.vertices[v].co[:2] for v in p.vertices]).buffer(.01) for p in front])
c9,s9=math.cos(rot[2]),math.sin(rot[2])
zmin,zmax=sil.bounds[1],sil.bounds[3]
V=[];Fc=[]
z=zmin
while z<=zmax+.1:
    seg=sil.intersection(LineString([(-999,min(max(z,zmin+.05),zmax-.05)),(999,min(max(z,zmin+.05),zmax-.05))]))
    for g in (seg.geoms if hasattr(seg,'geoms') else [seg]):
        if g.length<6: continue
        x0,_,x1,_=g.bounds; x0+=2.2; x1-=2.2; i=len(V); D2=dep+.5
        for zz in (z-.45,z+.45):
            for (lx,ly) in ((x0,-D2),(x1,-D2),(x1,D2),(x0,D2)): V.append((XC+lx*c9-ly*s9,YC+lx*s9+ly*c9,9+zz))
        Fc+=[(i,i+3,i+2,i+1),(i+4,i+5,i+6,i+7)]+[(i+a,i+(a+1)%4,i+4+(a+1)%4,i+4+a) for a in range(4)]
    z+=4.7
obj('slabs',V,Fc,WHITE)
# white structural frame and light line around the front edge
for off,r,m,dy in ((.8,2.5,WHITE,-dep-.6),(-3.2,.55,CY,-dep-1.2),(.6,1.6,WHITE,dep+.6)):
    s2=sil.buffer(off)
    for g in (s2.geoms if hasattr(s2,'geoms') else [s2]):
        for rg in [g.exterior,*g.interiors]:
            tube([(XC+a*c9-dy*s9,YC+a*s9+dy*c9,9+b) for a,b in rg.simplify(.12).coords],r,m)
prism(sc(Point(XC,YC).buffer(1,64),112,34),4.9,9,WHITE)

# ---------- city ----------
used=[plaza.buffer(5),R.buffer(4)]
occ=unary_union(used)
tops=[]
def put(x,y,w,d,h,**k):
    global occ
    fp=box(x-w/2,y-d/2,x+w/2,y+d/2).buffer(3)
    if not coast.buffer(-28).contains(fp) or occ.intersects(fp): return False
    occ=occ.union(fp); tower(x,y,w,d,h,**k); tops.append((x,y,h+9)); return True
def force(x,y,w,d,h,**k):
    global occ; occ=occ.union(box(x-w/2,y-d/2,x+w/2,y+d/2).buffer(4)); tower(x,y,w,d,h,**k); tops.append((x,y,h+9))
force(-96,930,46,42,262,gm=G[0],p=3.2,taper=.42,fins=True,crown=False)          # AI tower
force(34,850,36,34,146,gm=G[2],p=4,twist=.0,taper=.10)                            # X01 tower
force(-262,850,40,38,205,gm=G[3],p=3,twist=1.5,taper=.18)
force(-190,960,38,38,196,gm=G[1],p=4,twist=-.9,taper=.12)
force(-12,960,34,34,186,gm=G[0],p=2.2,taper=.25,fins=True)
force(-262,960,36,34,170,gm=G[2],p=8)
for i in range(1500):
    x=random.uniform(-520,70); y=random.uniform(690,1420); w=random.uniform(20,34); d=random.uniform(20,32)
    if y<880 and -235<x<70: h=random.uniform(10,20); w=random.uniform(16,26); d=16
    elif y<900: h=random.uniform(40,130)
    else: h=random.choice([random.uniform(50,95),random.uniform(80,150)])
    if y<705 or (y<800 and -235<x<60): continue
    put(x,y,w,d,h,gm=random.choice(G),p=random.choice([2.2,4,8,14]),twist=random.choice([0,0,0,.5,-.6]),taper=random.choice([0,0,.1,.2]),fins=random.random()<.2)
# waterfront pavilion
def dome(x,y,r):
    for i,(k,z) in enumerate(((1,5),(.93,9),(.8,13),(.6,16.5))):
        pl=Point(x,y).buffer(r*k,48); prism(pl,z,z+.9,WHITE); prism(pl.buffer(-2.2),z-4 if i else 4,z,G[1]) 
    prism(Point(x,y).buffer(r*.4,32),17,17.8,CY)
dome(30,752,21); occ=occ.union(Point(30,752).buffer(26))
# trees
def tree(seed):
    random.seed(seed); V=[];Fc=[]
    for b in range(5):
        cx,cy,cz=random.uniform(-1.6,1.6),random.uniform(-1.6,1.6),random.uniform(3.2,5.6); r=random.uniform(1.5,2.4)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1); o=bpy.context.object; i0=len(V)
        for v in o.data.vertices:
            q=v.co*(r*(1+.35*noise.noise(v.co*2.3+Vector((seed,b,0))))); V.append((cx+q.x,cy+q.y,cz+q.z*.85))
        Fc+=[tuple(i0+k for k in p.vertices) for p in o.data.polygons]; bpy.data.objects.remove(o)
    o=obj('tree',V,Fc,TREE); m=o.data; bpy.data.objects.remove(o); return m
TM=[tree(i) for i in range(5)]; random.seed(5)
from shapely.prepared import prep
free=prep(coast.buffer(-8).difference(occ).difference(R.buffer(1)))
n=0
for i in range(60000):
    x=random.uniform(-420,96); y=random.uniform(575,1150)
    if noise.noise(Vector((x*.03,y*.03,3)))<-.12 or not free.contains(Point(x,y)): continue
    o=bpy.data.objects.new('t',random.choice(TM)); s=random.uniform(.75,1.5); o.scale=(s,s,s*random.uniform(.9,1.2)); o.rotation_euler.z=random.uniform(0,6.3); o.location=(x,y,3.8); col.objects.link(o); n+=1
    if n>5200: break

# ---------- rooftop signs ----------
def sign(s,x,y,z,size,yaw=0):
    a=bpy.data.objects.new(s,text(s,size,2.2,.25)); a.data.materials.append(SBLUE)
    b=bpy.data.objects.new(s+'glow',text(s,size,.2,.0,offset=-.35)); b.data.materials.append(emit('sg',(.0,.22,.95),1.1))
    for o,dy in ((a,0),(b,-2.75)): o.rotation_euler=(math.pi/2,0,yaw); o.location=(x-dy*math.sin(yaw)*-1,y+dy*math.cos(yaw),z); col.objects.link(o)
sign('AI',-96,930,268,62); sign('X01',34,846,157,34)
tube([(-96,930,262),(-96,930,268)],8,WHITE)

# ---------- bridge ----------
A=Vector((80,806,15)); B=Vector((760,1010,15)); dr=(B-A).normalized(); pr=Vector((-dr.y,dr.x,0))
def deck(z0,z1,w,m,name='d'): prism(LineString([A[:2],B[:2]]).buffer(w,cap_style=2),z0,z1,m,name)
deck(12,14.4,8,WHITE); deck(14.4,14.7,6.6,ROAD)
for dist in (125,330):
    c=A+dr*dist; top=Vector((c.x,c.y,92))
    for sg in (-1,1):
        tube([tuple(c+pr*sg*11+Vector((0,0,-15))),tuple(c+pr*sg*9+Vector((0,0,2))),tuple(c+pr*sg*2+Vector((0,0,46))),tuple(top)],2.0,WHITE)
        for k in range(1,12):
            for d in (-1,1):
                e=c+dr*d*k*8.4+pr*sg*7.3; tube([tuple(e),(c.x,c.y,92-k*2.6 if k<12 else 60)],.17,WHITE)
for dist in range(30,520,50):
    c=A+dr*dist; tube([(c.x,c.y,-3),(c.x,c.y,13)],2.2,CONC)

# ---------- rocks ----------
def rock(x,y,sx,sy,h,seed,lean=0,sub=6,pw=.55):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub,radius=1); o=bpy.context.object; o.data.materials.append(ROCK)
    for v in o.data.vertices:
        p=v.co.copy(); q=p*1.7+Vector((seed*7.1,seed*3.3,0)); d=1+.42*noise.fractal(q,1,2,6)+.10*noise.fractal(q*5,1,2,3)
        z=max(p.z,-.15); zz=math.copysign(abs(z)**pw,z)
        v.co=(p.x*d*sx+lean*max(z,0)*h,p.y*d*sy,zz*h*(.8+.45*noise.noise(q*.9)+.0))
    o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); o.location=(x,y,0)
    return o
# twin leaning rocks: a nod to Hòn Phụ Tử
rock(262,1480,64,46,14,3); rock(240,1480,17,17,92,4,.12,pw=.42); rock(292,1476,13,14,56,6,-.10,pw=.42)
rock(840,2300,150,90,120,8); rock(330,2900,120,80,95,9); rock(850,2900,230,120,190,11); rock(60,3300,150,90,120,12); rock(520,3700,260,140,200,13); rock(-260,3000,260,140,210,14); rock(-720,2700,330,150,260,15); rock(1150,4000,320,160,280,17); rock(150,4600,330,160,250,18)

# ---------- boats ----------
def boat(x,y,l,a):
    w=l*.24; pts=[(-.5,-.42),(-.5,.42),(.1,.5),(.5,0),(.1,-.5)]; f=lambda u,v:(x+u*l*math.cos(a)-v*w*math.sin(a),y+u*l*math.sin(a)+v*w*math.cos(a))
    prism(Polygon([f(*p) for p in pts]),0,l*.10,WHITE); prism(Polygon([f(u*.5-.08,v*.6) for u,v in pts]),l*.10,l*.18,G[1]); prism(Polygon([f(u*.42-.10,v*.6) for u,v in pts]),l*.18,l*.20,WHITE)
for b in ((150,690,16,.5),(118,742,13,1.9),(205,745,20,2.7),(128,905,14,.3),(250,960,18,2.9),(175,1050,16,.2),(60,655,14,.9),(310,1200,22,2.6)): boat(*b)

# ---------- light trails ----------
random.seed(3)
main=[(-330,592,16),(-190,622,13),(-60,636,11),(70,650,10),(180,700,11),(243,790,14),(236,900,20),(190,1040,24),(170,1260,24),(300,1720,26),(455,2350,30),(640,3300,34),(1000,5200,34)]
for i in range(34):
    t=i/33; sp=(t-.5)*2; pts=[]
    P=cr(main,18); ph=random.uniform(0,6.3); am=random.uniform(.4,1.6)
    for k,p in enumerate(P):
        q=P[min(k+1,len(P)-1)]-P[max(k-1,0)]; q.normalize(); nrm=Vector((-q.y,q.x,0)); s=k/(len(P)-1)
        w=13*(1-.45*s)*sp; pts.append(tuple(p+nrm*w+Vector((0,0,2.6*math.sin(ph+s*14)*am+sp*3))))
    m=(BLUE,BLUE,CY,WH,RED,RED)[min(5,int(t*6))]
    if random.random()<.12: m=WH
    tube(pts,random.choice([.10,.14,.2,.34]),m,lambda s:.5+2.4*s)
# traffic light on the ring road and bridge
for k,m in ((4.2,WARM),(-3.4,RED)):
    a=A+pr*k*.8; b=B+pr*k*.8; tube([(a.x,a.y,15.4),(b.x,b.y,15.4)],.22,m)
rr=coast.buffer(-21.5)
for off,m in ((2,WARM),(-2,RED)):
    tube([(a,b,5.0) for a,b in rr.buffer(off).exterior.coords],.2,m)

# ---------- AI network between towers ----------
hub=[(-96,930,318),(34,846,186),(-262,850,222),(-190,960,216),(-12,960,206),(-262,960,186),(150,1000,150),(255,1100,175)]
for p in hub:
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.7,location=p); bpy.context.object.data.materials.append(CY)
for a,b in ((0,1),(0,2),(0,3),(0,4),(1,4),(2,5),(3,5),(1,6),(4,6),(6,7),(2,3)):
    a,b=Vector(hub[a]),Vector(hub[b]); l=(a-b).length
    tube([tuple(a.lerp(b,t/20)+Vector((0,0,l*.10*math.sin(math.pi*t/20)))) for t in range(21)],.26,CY)

# ---------- light, sky, camera ----------
sun=bpy.data.lights.new('sun','SUN'); sun.energy=2.3; sun.angle=.02; sun.color=(1,.86,.70); so=bpy.data.objects.new('sun',sun); so.rotation_euler=Vector((-.62,.62,-.52)).to_track_quat('-Z','Y').to_euler(); col.objects.link(so)
W=bpy.data.worlds.new('w'); S.world=W; W.use_nodes=True; T=W.node_tree; T.nodes.clear(); N=T.nodes.new; L=T.links.new
tc=N('ShaderNodeTexCoord'); sp=N('ShaderNodeSeparateXYZ'); L(tc.outputs['Generated'],sp.inputs[0]); r=N('ShaderNodeValToRGB'); L(sp.outputs[2],r.inputs[0])
e=r.color_ramp.elements; e[0].position=0; e[0].color=(*HAZE,1); e[1].position=1; e[1].color=(.14,.38,.80,1)
for p,c in ((.035,(1,.84,.80)),(.10,(.93,.92,.98)),(.18,(.80,.90,1.0)),(.45,(.38,.64,.96))): q=e.new(p); q.color=(*c,1)
sd=Vector((.185,1,.012)).normalized(); dt=N('ShaderNodeVectorMath'); dt.operation='DOT_PRODUCT'; L(tc.outputs['Generated'],dt.inputs[0]); dt.inputs[1].default_value=sd
def glow(pw,s,c):
    m=N('ShaderNodeMath'); m.operation='POWER'; m.use_clamp=True; L(dt.outputs['Value'],m.inputs[0]); m.inputs[1].default_value=pw
    b=N('ShaderNodeBackground'); b.inputs[0].default_value=(*c,1); k=N('ShaderNodeMath'); k.operation='MULTIPLY'; k.inputs[1].default_value=s; L(m.outputs[0],k.inputs[0]); L(k.outputs[0],b.inputs[1]); return b.outputs[0]
r2=N('ShaderNodeValToRGB'); L(sp.outputs[2],r2.inputs[0]); e=r2.color_ramp.elements   # bluer sky for reflections
e[0].position=0; e[0].color=(.74,.88,1,1); e[1].position=1; e[1].color=(.16,.42,.90,1); q=e.new(.35); q.color=(.42,.70,1,1)
lp0=N('ShaderNodeLightPath'); mc=N('ShaderNodeMix'); mc.data_type='RGBA'; L(lp0.outputs['Is Camera Ray'],mc.inputs[0]); L(r2.outputs[0],mc.inputs[6]); L(r.outputs[0],mc.inputs[7])
bg=N('ShaderNodeBackground'); L(mc.outputs[2],bg.inputs[0]); lp=N('ShaderNodeLightPath'); mr=N('ShaderNodeMapRange'); mr.inputs['To Min'].default_value=1.0; mr.inputs['To Max'].default_value=1; L(lp.outputs['Is Camera Ray'],mr.inputs[0]); L(mr.outputs[0],bg.inputs[1]); cur=bg.outputs[0]
for g in (glow(130,.16,(1,.55,.25)),glow(2500,.35,(1,.72,.35)),glow(60000,6,(1,.9,.7))):
    ad=N('ShaderNodeAddShader'); L(cur,ad.inputs[0]); L(g,ad.inputs[1]); cur=ad.outputs[0]
wo=N('ShaderNodeOutputWorld'); L(cur,wo.inputs[0])
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); col.objects.link(co); S.camera=co
co.location=(0,0,CAMZ); co.rotation_euler=(math.pi/2,0,0); cam.sensor_fit='VERTICAL'; cam.sensor_height=36; cam.lens=36*F/1350; cam.shift_y=(HOR-675)/1350; cam.clip_end=30000
S.render.resolution_x=1800; S.render.resolution_y=2700; S.render.resolution_percentage=pct
S.render.use_border=True; S.render.use_crop_to_border=True; S.render.border_min_x=0; S.render.border_max_x=1; S.render.border_min_y=0; S.render.border_max_y=1-690/1350
S.render.engine='CYCLES'; S.cycles.samples=spp; S.cycles.use_denoising=True; S.cycles.max_bounces=5; S.cycles.sample_clamp_indirect=4; S.cycles.use_adaptive_sampling=True; S.cycles.adaptive_threshold=.02
S.view_settings.view_transform='Standard'; S.view_settings.exposure=0
S.render.image_settings.file_format='PNG'; S.render.filepath=out
print('built',len(bpy.data.objects)); bpy.ops.render.render(write_still=True)
