# Cây ánh sáng số 12 nhánh, dựng bằng Blender (pip: bpy).
# python cay-so-3d.py out.png scale% samples font.ttf [số nhánh]
import bpy, math, random, sys
from mathutils import Vector, noise
out,pct,spp,font=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
NB=int(sys.argv[5]) if len(sys.argv)>5 else 12
random.seed(21)
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; col=S.collection
def nodes(name):
    m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); return m,t.nodes.new,t.links.new
def fibre(name,em,rough=.25,rampx=(-2.1,2.2)):
    """logo blue on the left of the crown turning to logo red on the right"""
    m,N,L=nodes(name); g=N('ShaderNodeNewGeometry'); s=N('ShaderNodeSeparateXYZ'); L(g.outputs['Position'],s.inputs[0])
    mr=N('ShaderNodeMapRange'); mr.inputs[1].default_value,mr.inputs[2].default_value=rampx; L(s.outputs[0],mr.inputs[0])
    r=N('ShaderNodeValToRGB'); L(mr.outputs[0],r.inputs[0]); e=r.color_ramp.elements
    e[0].position=0; e[0].color=(.0,.34,.86,1); e[1].position=1; e[1].color=(.86,.01,.09,1)
    for p,c in ((.30,(.0,.20,.62)),(.55,(.02,.09,.40)),(.72,(.36,.02,.28))): q=e.new(p); q.color=(*c,1)
    p=N('ShaderNodeBsdfPrincipled'); L(r.outputs[0],p.inputs['Base Color']); L(r.outputs[0],p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=em; p.inputs['Roughness'].default_value=rough; p.inputs['Coat Weight'].default_value=.6
    o=N('ShaderNodeOutputMaterial'); L(p.outputs[0],o.inputs[0]); return m
def pbr(name,c,rough=.3,metal=0,em=0,tr=0):
    m,N,L=nodes(name); p=N('ShaderNodeBsdfPrincipled'); p.inputs['Base Color'].default_value=(*c,1); p.inputs['Roughness'].default_value=rough; p.inputs['Metallic'].default_value=metal
    p.inputs['Emission Color'].default_value=(*c,1); p.inputs['Emission Strength'].default_value=em; p.inputs['Transmission Weight'].default_value=tr
    o=N('ShaderNodeOutputMaterial'); L(p.outputs[0],o.inputs[0]); return m
FIB=fibre('fib',.12); LEAF=fibre('leaf',.22,.12)
WHITE=pbr('white',(.93,.95,.98),.22); NAVY=pbr('navy',(.0,.10,.34),.25); BLUE=pbr('blue',(.0,.18,.62),.3,em=.1); RED=pbr('red',(.84,.01,.08),.3,em=.2); SILV=pbr('silv',(.62,.70,.80),.2,.9)
def tube(pts,r,m,rad=None):
    c=bpy.data.curves.new('t','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=2; s=c.splines.new('POLY'); s.points.add(len(pts)-1)
    for i,p in enumerate(pts): s.points[i].co=(*p,1); s.points[i].radius=rad(i/(len(pts)-1)) if rad else 1
    c.materials.append(m); o=bpy.data.objects.new('t',c); col.objects.link(o); return o
def bez(a,b,c,d,n=36):
    a,b,c,d=map(Vector,(a,b,c,d)); return [a*(1-t)**3+3*b*t*(1-t)**2+3*c*t*t*(1-t)+d*t**3 for t in (i/n for i in range(n+1))]
def bevcube(sx,sy,sz,bev,m,loc):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.scale=(sx,sy,sz); bpy.ops.object.transform_apply(location=False,scale=True)
    b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=4; o.data.materials.append(m)
    o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); return o
# leaf meshes (linked instances)
o=bevcube(1,1,1,.16,LEAF,(0,0,0)); bpy.context.view_layer.update(); PIX=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
bpy.ops.mesh.primitive_uv_sphere_add(radius=.5,segments=20,ring_count=12); o=bpy.context.object; o.data.materials.append(LEAF); o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); DOT=o.data; bpy.data.objects.remove(o)
def inst(me,p,s,rot=None):
    o=bpy.data.objects.new('i',me); o.location=p; o.scale=(s,s,s); o.rotation_euler=rot or (0,0,0); col.objects.link(o)

# ---------- chip base ----------
bevcube(1.75,1.35,.10,.04,SILV,(0,0,.05)); bevcube(1.55,1.18,.34,.07,WHITE,(0,0,.25))
bevcube(.95,.72,.03,.012,NAVY,(0,0,.43))
for i in range(9):
    for sg in (-1,1): bevcube(.07,.16,.05,.015,SILV,(-.68+i*.17,sg*.72,.03))
f=bpy.data.fonts.load(font); c=bpy.data.curves.new('x','FONT'); c.body='AI  X01'; c.font=f; c.size=.27; c.extrude=.012; c.align_x='CENTER'; c.align_y='CENTER'; c.materials.append(BLUE)
o=bpy.data.objects.new('x',c); o.rotation_euler=(math.pi/2,0,0); o.location=(0,-.597,.25); col.objects.link(o)

# ---------- 12 branches of optical fibre ----------
Z0=.43
for b in range(NB):
    t=(b+.5)/NB; ang=math.radians(172-164*t)              # fan from left to right
    lift=(1.10,.86)[b%2]; R=1.95*lift
    tip=Vector((math.cos(ang)*R*1.02,math.sin(b*1.9)*.55,2.05+math.sin(ang)*R*.92))
    fork=Vector((tip.x*.22,tip.y*.3,1.45+.35*math.sin(ang)))
    ns=15
    for k in range(ns):
        a=random.uniform(0,6.283); q=math.sqrt(random.random()); root=Vector((math.cos(a)*.17*q+(t-.5)*.16,math.sin(a)*.17*q,Z0))
        sp=Vector((random.gauss(0,.135),random.gauss(0,.2),random.gauss(0,.135)))
        end=tip+sp if k else tip
        L0=random.uniform(.80,1.08) if k else 1.0
        end=fork+(end-fork)*L0
        tw=.10*math.sin(b+k); mid=root+Vector((tw,0,.75)); c2=fork+(tip-fork)*.35+Vector((0,0,.18))+sp*.15
        P=bez(root,mid,c2,end)
        for i,p in enumerate(P):
            u=i/36; n=noise.noise_vector(p*1.3+Vector((b*3.1,k*.35,0))); P[i]=p+n*.11*u
        tube(P,.0125,FIB,lambda u:1.25-.75*u)
        e=P[-1]; s=random.uniform(.05,.115)
        if random.random()<.62: inst(PIX,e,s,(random.uniform(-.5,.5),random.uniform(-.5,.5),random.uniform(-.7,.7)))
        else: inst(DOT,e,s*1.05)
        # twigs
        for j in range(3):
            i0=random.randint(19,33); p0=P[i0]; d=(P[i0]-P[i0-3]).normalized(); v=(d+Vector((random.gauss(0,.8),random.gauss(0,.8),random.gauss(0,.8)))).normalized()
            l=random.uniform(.12,.32); p1=p0+d*l*.5; p2=p0+(d*.5+v*.7)*l
            tube(bez(p0,p0+d*l*.3,p1,p2,8),.0065,FIB,lambda u:1.2-.5*u)
            s=random.uniform(.03,.085); inst(PIX if random.random()<.6 else DOT,p2,s,(random.uniform(-.5,.5),random.uniform(-.5,.5),random.uniform(-.7,.7)))
# pixels drifting off the crown
for i in range(46):
    a=math.radians(random.uniform(20,165)); r=random.uniform(2.2,2.75); p=Vector((math.cos(a)*r,random.uniform(-.6,.6),2.0+math.sin(a)*r*.92))
    inst(PIX,p,random.uniform(.022,.06),(random.uniform(-.6,.6),random.uniform(-.6,.6),random.uniform(-.7,.7)))

# ---------- circuit roots on the floor ----------
random.seed(8)
def trace(pts,m,r=.011,node=True):
    tube([(x,y,.012) for x,y in pts],r,m)
    if node:
        x,y=pts[-1]; bpy.ops.mesh.primitive_torus_add(major_radius=.055,minor_radius=.014,location=(x,y,.014)); bpy.context.object.data.materials.append(m)
for i in range(12):
    y=-.50+i*.092; far=(i-5.5)*.30; L1=1.2+(5.5-abs(i-5.5))*.17; dy=far-y
    x2=L1+abs(dy); end=random.uniform(3.0,6.1)
    m=(BLUE,NAVY,BLUE,RED)[i%4]
    trace([(.85,y),(L1,y),(x2,far),(max(end,x2+.5),far)],m)
    end=random.uniform(2.0,3.3); trace([(-.85,y),(-L1,y),(-x2,far),(-max(end,x2+.3),far)],(BLUE,BLUE,NAVY,BLUE)[i%4])
# shadow catcher
bpy.ops.mesh.primitive_plane_add(size=60); bpy.context.object.is_shadow_catcher=True

# ---------- light / camera ----------
W=bpy.data.worlds.new('w'); S.world=W; W.use_nodes=True; W.node_tree.nodes['Background'].inputs[0].default_value=(.93,.96,1,1) if 'Background' in W.node_tree.nodes else (1,1,1,1); W.node_tree.nodes['Background'].inputs[1].default_value=.85
def area(loc,e,sz,c=(1,1,1)):
    l=bpy.data.lights.new('a','AREA'); l.energy=e; l.size=sz; l.color=c; o=bpy.data.objects.new('a',l); o.location=loc; o.rotation_euler=(Vector((0,0,1.6))-Vector(loc)).to_track_quat('-Z','Y').to_euler(); col.objects.link(o)
area((-3,-4,11),620,8); area((6,-4,6),160,5,(1,.95,.93))
FP=2560; DIST=30; PIT=math.radians(13); W0,H0=900,620; BX,BY=270,505      # base position inside the strip
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); col.objects.link(co); S.camera=co
co.location=(0,-DIST*math.cos(PIT),DIST*math.sin(PIT)); co.rotation_euler=(math.pi/2-PIT,0,0)
cam.sensor_fit='HORIZONTAL'; cam.sensor_width=36; cam.lens=36*FP/W0; cam.shift_x=(W0/2-BX)/W0; cam.shift_y=(BY-H0/2)/W0; cam.clip_end=200
S.render.resolution_x=W0*2; S.render.resolution_y=H0*2; S.render.resolution_percentage=pct; S.render.film_transparent=True
S.render.engine='CYCLES'; S.cycles.samples=spp; S.cycles.use_denoising=True; S.cycles.max_bounces=6; S.cycles.use_adaptive_sampling=True; S.cycles.adaptive_threshold=.02
S.view_settings.view_transform='Standard'; S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='RGBA'; S.render.filepath=out
bpy.ops.render.render(write_still=True)
