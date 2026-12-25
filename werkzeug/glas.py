import bpy, math, sys, os, time
from mathutils import Vector, Euler
a=sys.argv[1:]; MODE,OUT,N=a[0],a[1],int(a[2]); ONLY=None if a[3]=='all' else [int(x) for x in a[3].split(',')]; SCALE=float(a[4]); SPP=int(a[5])
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
def glass(name,tint=(1,1,1),rough=0.0,ior=1.46,disp=0,mixdiff=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; n,l=nt.nodes,nt.links; n.clear()
    out=n.new('ShaderNodeOutputMaterial'); prev=None
    for i,c in (enumerate(((1,0,0),(0,1,0),(0,0,1))) if disp else ((1,(1,1,1)),)):
        g=n.new('ShaderNodeBsdfGlass'); g.inputs['Color'].default_value=(c[0]*tint[0],c[1]*tint[1],c[2]*tint[2],1); g.inputs['Roughness'].default_value=rough; g.inputs['IOR'].default_value=ior+disp*(i-1)
        if prev is None: prev=g
        else: ad=n.new('ShaderNodeAddShader'); l.new(prev.outputs[0],ad.inputs[0]); l.new(g.outputs[0],ad.inputs[1]); prev=ad
    if mixdiff:
        d=n.new('ShaderNodeBsdfPrincipled'); d.inputs['Base Color'].default_value=(*tint,1); d.inputs['Roughness'].default_value=.3; mx=n.new('ShaderNodeMixShader'); mx.inputs[0].default_value=mixdiff; l.new(prev.outputs[0],mx.inputs[1]); l.new(d.outputs[0],mx.inputs[2]); prev=mx
    lp=n.new('ShaderNodeLightPath'); tr=n.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(*(.12+.80*c for c in tint),1)
    mx=n.new('ShaderNodeMixShader'); l.new(lp.outputs['Is Shadow Ray'],mx.inputs[0]); l.new(prev.outputs[0],mx.inputs[1]); l.new(tr.outputs[0],mx.inputs[2]); l.new(mx.outputs[0],out.inputs[0]); return m
CL=glass('klar',(.985,.99,1)); CD=glass('klard',(.985,.99,1),disp=.04); FR=glass('matt',(1,1,1),.18,mixdiff=.42); VI=glass('viol',(.66,.50,1.0),0); VF=glass('violf',(.36,.17,.95),.06,mixdiff=.45); CY=glass('cyan',(.62,.95,1.0),0); CF=glass('cyf',(.05,.70,.86),.06,mixdiff=.45)
PH=bpy.data.materials.new('bild'); PH.use_nodes=True; nt=PH.node_tree; b=nt.nodes['Principled BSDF']; im=nt.nodes.new('ShaderNodeTexImage'); im.image=bpy.data.images.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../assets/stadt/w2/047.webp')); im.extension='EXTEND'
tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Location'].default_value=(.40,0,0); mp.inputs['Scale'].default_value=(.5,1,1); nt.links.new(tc.outputs['Generated'],mp.inputs[0]); nt.links.new(mp.outputs[0],im.inputs[0]); nt.links.new(im.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.25; b.inputs['Coat Weight'].default_value=1; b.inputs['Coat Roughness'].default_value=.02
nt.links.new(im.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=.25
root=bpy.data.objects.new('root',None); sc.collection.objects.link(root)
def slab(w,h,t,r,mat,loc,parent):
    c=bpy.data.curves.new('c','CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; b=min(.075,t*.42); c.extrude=t/2-b; c.bevel_depth=b; c.bevel_resolution=7
    sp=c.splines.new('POLY'); P=[]; r=min(r,h/2-.001,w/2-.001)
    for cx,cy,s in((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)):
        for k in range(15): q=math.radians(s+90*k/14); P.append((cx+r*math.cos(q),cy+r*math.sin(q)))
    sp.points.add(len(P)-1)
    for p,(x,y) in zip(sp.points,P): p.co=(x,y,0,1)
    sp.use_cyclic_u=True; o=bpy.data.objects.new('s',c); c.materials.append(mat); o.rotation_euler=(math.pi/2,0,0); o.location=loc; o.parent=parent; sc.collection.objects.link(o); return o
def grp(): 
    e=bpy.data.objects.new('g',None); e.parent=root; sc.collection.objects.link(e); return e
def ball(r,mat,loc,p):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=32,radius=r); o=bpy.context.object; o.data.shade_smooth(); o.data.materials.append(mat); o.location=loc; o.parent=p; return o
# Browser-Scheibe
A=grp(); slab(3.7,2.5,.24,.24,CL,(0,0,0),A)
for i,m in enumerate((VF,CF,FR)): ball(.055,m,(-1.62+.17*i,-.17,1.04),A)
slab(1.5,.13,.07,.065,FR,(.35,-.18,1.04),A)
slab(1.75,.2,.08,.1,FR,(-.72,-.19,.52),A); slab(1.25,.2,.08,.1,FR,(-.97,-.19,.24),A)
slab(1.45,.075,.05,.037,FR,(-.87,-.18,-.06),A); slab(1.2,.075,.05,.037,FR,(-1.0,-.18,-.2),A)
slab(.78,.26,.13,.13,VF,(-1.2,-.22,-.58),A)
slab(1.25,1.55,.12,.16,PH,(.98,-.25,-.12),A)
B=grp(); slab(2.3,3.1,.22,.24,VI,(0,0,0),B)          # hintere Scheibe
C=grp(); slab(1.5,.98,.22,.2,CD,(0,0,0),C); slab(.8,.1,.06,.05,FR,(-.14,-.16,.2),C); slab(1.05,.07,.05,.035,FR,(-.02,-.16,.0),C); slab(.6,.07,.05,.035,FR,(-.24,-.16,-.14),C); ball(.1,CF,(.5,-.19,.24),C)
D=grp(); ball(.40,CD,(0,0,0),D); E=grp(); ball(.17,VI,(0,0,0),E); F=grp(); slab(1.0,.34,.15,.17,CF,(0,0,0),F)
# Rueckwand
bpy.ops.mesh.primitive_plane_add(size=80,rotation=(math.pi/2,0,0),location=(0,2.3,0)); w=bpy.context.object
m=bpy.data.materials.new('w'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.93,.935,.955,1); b.inputs['Roughness'].default_value=.95; b.inputs['Specular IOR Level'].default_value=0; w.data.materials.append(m)
def area(loc,rot,sx,sy,e,c,shadow=True):
    L=bpy.data.lights.new('l','AREA'); L.shape='RECTANGLE'; L.size,L.size_y=sx,sy; L.energy=e; L.color=c; L.use_shadow=shadow; o=bpy.data.objects.new('l',L); o.location=loc; o.rotation_euler=[math.radians(x) for x in rot]; sc.collection.objects.link(o); return o
area((-3.5,-8,9),(46,0,-28),1.0,1.0,2700,(1,.98,.95)); area((8,.2,2.5),(90,0,90),1.2,6,260,(.50,.28,1)); area((4,.3,-6.5),(180,0,0),6,1.2,170,(.20,.78,1)); area((0,-14,7),(65,0,0),9,.6,350,(1,1,1)); area((-9,-6,0),(90,0,-60),.6,9,300,(1,1,1))
W=bpy.data.worlds.new('w'); sc.world=W; W.use_nodes=True; nt=W.node_tree; n,l=nt.nodes,nt.links; bg=n['Background']
tc=n.new('ShaderNodeTexCoord'); sp=n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['Generated'],sp.inputs[0]); cr=n.new('ShaderNodeValToRGB'); l.new(sp.outputs[0],cr.inputs[0])
wv=n.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value=.7; wv.inputs['Distortion'].default_value=2.5; l.new(tc.outputs['Generated'],wv.inputs['Vector']); l.new(wv.outputs['Fac'],cr.inputs[0])
e=cr.color_ramp.elements; e[0].position=0; e[0].color=(.10,.12,.22,1); e[1].position=1; e[1].color=(1,1,1,1); x=e.new(.45); x.color=(.55,.58,.74,1); x=e.new(.7); x.color=(.95,.96,1,1)
l.new(cr.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=.62
cd=bpy.data.cameras.new('c'); cam=bpy.data.objects.new('c',cd); sc.collection.objects.link(cam); sc.camera=cam; cd.lens=62; cam.rotation_euler=(math.pi/2,0,0)
wide=MODE=='wide'; sc.render.resolution_x,sc.render.resolution_y=(2400,1500) if wide else (1260,2362); sc.render.resolution_percentage=int(SCALE*100); cd.sensor_fit='HORIZONTAL' if wide else 'VERTICAL'
cam.location=(0,-15,0); cd.dof.use_dof=True; cd.dof.focus_distance=14.6; cd.dof.aperture_fstop=1.7
root.location=(1.95,0,.12) if wide else (.15,0,-1.05); root.scale=(1,)*3 if wide else (.68,)*3
def setf(t):
    e=t*t*(3-2*t); s=.45+e*1.0
    root.rotation_euler=Euler((math.radians(6-10*e),math.radians(-4+3*e),math.radians(-27+34*e)))
    A.location=(0,0,0); B.location=(.95,.62*s+.25,.35+.15*e); B.rotation_euler=(0,math.radians(7),0)
    C.location=(-1.55-.25*e,-.75*s-.1,-1.12-.1*e); C.rotation_euler=(0,math.radians(-5),0)
    D.location=(1.72-.1*e,-.95*s-.1,-1.15-.35*e); E.location=(-1.75-.3*e,.4*s,1.55+.3*e); F.location=(1.25-.25*e,-.9*s,1.25+.28*e)
    cam.location=(0,-15,.25*e)
sc.render.engine='CYCLES'; c=sc.cycles; c.samples=SPP; c.use_adaptive_sampling=True; c.adaptive_threshold=.02; c.max_bounces=18; c.transmission_bounces=16; c.transparent_max_bounces=16; c.glossy_bounces=6; c.diffuse_bounces=2; c.sample_clamp_indirect=12
c.use_denoising=True
try: c.denoiser='OPENIMAGEDENOISE'
except Exception as x: print(x)
c.caustics_reflective=False; c.caustics_refractive=False
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.62; sc.render.use_persistent_data=True; sc.render.filter_size=1.15
os.makedirs(OUT,exist_ok=True)
for f in (ONLY if ONLY is not None else range(N)):
    fp=f'{OUT}/{f:03d}.png'
    if ONLY is None and os.path.exists(fp): continue
    setf(f/(N-1)); sc.render.filepath=fp; t=time.time(); bpy.ops.render.render(write_still=True); print('frame',f,round(time.time()-t,1),flush=True)
