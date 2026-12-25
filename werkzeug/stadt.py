import bpy, math, random, sys, json, os
from mathutils import Vector, Matrix, noise
from bpy_extras.object_utils import world_to_camera_view
args=sys.argv[1:]            # mode outdir frames list|all  scale spp
MODE,OUT,N=args[0],args[1],int(args[2]); ONLY=None if args[3]=='all' else [int(x) for x in args[3].split(',')]
SCALE=float(args[4]); SPP=int(args[5])
random.seed(11)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
BG=(.86,.88,.93)
# ---------- Materialien, alle mit Dunst nach Entfernung
def mat(name,col,rough=.8,spec=.3,build=None):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; n=nt.nodes; l=nt.links
    b=n['Principled BSDF']; b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough
    b.inputs['Specular IOR Level'].default_value=spec
    out=n['Material Output']; cam=n.new('ShaderNodeCameraData'); mr=n.new('ShaderNodeMapRange')
    mr.inputs[1].default_value=55; mr.inputs[2].default_value=135; mr.name='haze'
    mr.interpolation_type='SMOOTHSTEP'
    l.new(cam.outputs['View Distance'],mr.inputs[0])
    e=n.new('ShaderNodeEmission'); e.inputs[0].default_value=(*BG,1); e.inputs[1].default_value=1
    mx=n.new('ShaderNodeMixShader'); l.new(mr.outputs[0],mx.inputs[0]); l.new(b.outputs[0],mx.inputs[1]); l.new(e.outputs[0],mx.inputs[2]); l.new(mx.outputs[0],out.inputs[0])
    if build: build(nt,b)
    return m
def windows(nt,b):
    n,l=nt.nodes,nt.links
    uv=n.new('ShaderNodeUVMap'); sp=n.new('ShaderNodeSeparateXYZ'); l.new(uv.outputs[0],sp.inputs[0])
    def M(op,a,bv=None):
        x=n.new('ShaderNodeMath'); x.operation=op
        for i,v in enumerate((a,bv)):
            if v is None: continue
            if isinstance(v,(int,float)): x.inputs[i].default_value=v
            else: l.new(v,x.inputs[i])
        return x.outputs[0]
    def band(s,k,lo,hi):
        f=M('FRACT',M('MULTIPLY',s,k)); return M('MULTIPLY',M('GREATER_THAN',f,lo),M('LESS_THAN',f,hi))
    w=M('MULTIPLY',band(sp.outputs[0],3.4,.3,.7),band(sp.outputs[1],2.9,.3,.8))
    at=n.new('ShaderNodeAttribute'); at.attribute_name='tint'
    mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; l.new(w,mx.inputs[0]); l.new(at.outputs[0],mx.inputs[6]); mx.inputs[7].default_value=(.17,.2,.28,1)
    fu=M('FRACT',M('MULTIPLY',sp.outputs[0],3.4)); 
    inn=M('MULTIPLY',M('MULTIPLY',band(sp.outputs[0],3.4,.345,.655),band(sp.outputs[1],2.9,.35,.76)),M('GREATER_THAN',M('ABSOLUTE',M('SUBTRACT',fu,.5)),.022))
    fr=n.new('ShaderNodeMix'); fr.data_type='RGBA'; l.new(inn,fr.inputs[0]); fr.inputs[6].default_value=(.90,.90,.90,1); fr.inputs[7].default_value=(.11,.14,.21,1); l.new(fr.outputs[2],mx.inputs[7])
    l.new(mx.outputs[2],b.inputs['Base Color'])
    r=n.new('ShaderNodeMapRange'); r.inputs[3].default_value=.85; r.inputs[4].default_value=.12; l.new(inn,r.inputs[0]); l.new(r.outputs[0],b.inputs['Roughness'])
def tint(nt,b):
    n,l=nt.nodes,nt.links; at=n.new('ShaderNodeAttribute'); at.attribute_name='tint'
    g=n.new('ShaderNodeNewGeometry'); sp=n.new('ShaderNodeSeparateXYZ'); l.new(g.outputs['Position'],sp.inputs[0])
    m=n.new('ShaderNodeMath'); m.operation='MULTIPLY'; l.new(sp.outputs[2],m.inputs[0]); m.inputs[1].default_value=24; f=n.new('ShaderNodeMath'); f.operation='FRACT'; l.new(m.outputs[0],f.inputs[0])
    st=n.new('ShaderNodeMapRange'); l.new(f.outputs[0],st.inputs[0]); st.inputs[1].default_value=0; st.inputs[2].default_value=.45; st.inputs[3].default_value=1; st.inputs[4].default_value=0
    cd_=n.new('ShaderNodeCameraData'); fd=n.new('ShaderNodeMapRange'); l.new(cd_.outputs['View Distance'],fd.inputs[0]); fd.inputs[1].default_value=26; fd.inputs[2].default_value=46; fd.inputs[3].default_value=.42; fd.inputs[4].default_value=0
    k=n.new('ShaderNodeMath'); k.operation='MULTIPLY'; l.new(st.outputs[0],k.inputs[0]); l.new(fd.outputs[0],k.inputs[1])
    mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; l.new(k.outputs[0],mx.inputs[0]); l.new(at.outputs[0],mx.inputs[6]); mx.inputs[7].default_value=(.45,.42,.42,1); l.new(mx.outputs[2],b.inputs['Base Color'])
def leaf(nt,b):
    n,l=nt.nodes,nt.links; tc=n.new('ShaderNodeTexCoord'); no=n.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=7; no.inputs['Detail'].default_value=4; l.new(tc.outputs['Object'],no.inputs['Vector'])
    cr=n.new('ShaderNodeValToRGB'); l.new(no.outputs[0],cr.inputs[0]); e=cr.color_ramp.elements; e[0].position=.36; e[0].color=(.05,.14,.05,1); e[1].position=.66; e[1].color=(.27,.44,.20,1); l.new(cr.outputs[0],b.inputs['Base Color'])
    bu=n.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.9; bu.inputs['Distance'].default_value=.12; l.new(no.outputs[0],bu.inputs['Height']); l.new(bu.outputs[0],b.inputs['Normal'])
mWall=mat('wall',(.8,.8,.8),build=windows); mRoof=mat('roof',(.6,.6,.6),.75,build=tint)
mGround=mat('street',(.56,.58,.64),.9); mBlock=mat('block',(.78,.78,.79),.9); mPark=mat('park',(.36,.55,.31),.95)
mWater=mat('water',(.30,.52,.68),.08,.7); mTree=mat('tree',(.16,.32,.15),.9,build=leaf); mCar=mat('car',(.8,.8,.82),.25,.6,build=None)
mLine=mat('line',(.86,.87,.9),.9)
def hot(nt,b): pass
mHotW=mat('hotW',(.35,.2,.85),.35,.5,build=windows)
for l_ in [l for l in mHotW.node_tree.links if l.from_node.type=='ATTRIBUTE']: mHotW.node_tree.links.remove(l_)
HOTMIX=[n for n in mHotW.node_tree.nodes if n.type=='MIX'][0].inputs[6]; mHotR=mat('hotR',(.3,.16,.8),.4,.5,build=tint)
for l_ in [l for l in mHotR.node_tree.links if l.from_node.type=='ATTRIBUTE']: mHotR.node_tree.links.remove(l_)
HOTROOF=[n for n in mHotR.node_tree.nodes if n.type=='MIX'][0].inputs[6]
# ---------- Netz-Sammler
class Mesh:
    def __init__(s): s.v=[];s.f=[];s.uv=[];s.t=[];s.m=[]
    def face(s,pts,uv=None,t=(.8,.8,.8),m=0):
        i=len(s.v); s.v+= [tuple(p) for p in pts]; s.f.append(tuple(range(i,i+len(pts)))); s.uv+= uv or [(0.05,0.05)]*len(pts); s.t+=[(*t,1)]*len(pts); s.m.append(m)
    def make(s,name,mats):
        me=bpy.data.meshes.new(name); me.from_pydata(s.v,[],s.f); 
        u=me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',[c for p in s.uv for c in p])
        a=me.color_attributes.new('tint','FLOAT_COLOR','CORNER'); a.data.foreach_set('color',[c for p in s.t for c in p])
        for m in mats: me.materials.append(m)
        me.polygons.foreach_set('material_index',s.m); me.update()
        o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); return o
B=Mesh(); G=Mesh(); H=Mesh()
def V(x,y,z=0): return Vector((x,y,z))
def house(M,p,q,n,d,h,rh,tw,tr,flat=False,mi=(0,1)):
    a,b=p,q; c,e=q+n*d,p+n*d; w=(q-p).length; up=V(0,0,1)
    def wall(x,y,ln): M.face([x,y,y+up*h,x+up*h],[(0,0),(ln,0),(ln,h),(0,h)],tw,mi[0])
    wall(a,b,w); wall(b,c,d); wall(c,e,w); wall(e,a,d)
    if flat:
        M.face([a+up*h,b+up*h,c+up*h,e+up*h],None,tr,mi[1]); return
    r1,r2=(a+e)/2+up*(h+rh),(b+c)/2+up*(h+rh); o=n*.07
    M.face([a+up*h-o-up*.06,b+up*h-o-up*.06,r2,r1],None,tr,mi[1]); M.face([c+up*h+o-up*.06,e+up*h+o-up*.06,r1,r2],None,tr,mi[1])
    M.face([b+up*h,c+up*h,r2],None,tw,mi[0]); M.face([e+up*h,a+up*h,r1],None,tw,mi[0])
    if random.random()<.8:   # Schornstein
        t=random.uniform(.15,.85); k=r1.lerp(r2,t)-up*.12; s=.07
        x=(q-p).normalized()*s; y=n*s
        pts=[k-x-y,k+x-y,k+x+y,k-x+y]
        for i in range(4): M.face([pts[i],pts[(i+1)%4],pts[(i+1)%4]+up*.4,pts[i]+up*.4],None,(.55,.5,.5),mi[1])
        M.face([z+up*.4 for z in pts],None,(.4,.38,.38),mi[1])
    if w>1.2 and random.random()<.55: # Dachgauben
        for t in (.3,.7):
            c0=(a.lerp(b,t)+up*(h+rh*.32)+n*d*.17); x=(q-p).normalized()*.13; y=n*.3; zt=up*.24
            M.face([c0-x,c0+x,c0+x+zt,c0-x+zt],[(.09,.11),(.2,.11),(.2,.27),(.09,.27)],tw,mi[0])
            M.face([c0-x+zt-n*.03,c0+x+zt-n*.03,c0+x+zt+y,c0-x+zt+y],None,tr,mi[1])
            M.face([c0+x,c0+x+y,c0+x+zt+y,c0+x+zt],None,tw,mi[0]); M.face([c0-x+y,c0-x,c0-x+zt,c0-x+zt+y],None,tw,mi[0])
WALLS=[(.90,.89,.86),(.86,.85,.83),(.92,.90,.85),(.84,.84,.85),(.88,.84,.78),(.93,.92,.91)]
ROOFS=[(.62,.44,.38),(.58,.42,.37),(.52,.50,.53),(.46,.46,.50),(.66,.50,.43),(.56,.55,.58)]
trees=[]; cars=[]
R=15; P={}
def pt(i,j):
    x,y=i*8.2,j*7.4; k=.16
    dx=noise.noise(V(i*k*3,j*k*3,1.3))*3.2+random.Random(i*991+j*37).uniform(-.8,.8); dy=noise.noise(V(i*k*3,j*k*3,7.7))*3.2+random.Random(i*77+j*613).uniform(-.8,.8)
    return V(x+dx,y+dy)
for i in range(-R,R+1):
    for j in range(-R,R+1): P[i,j]=pt(i,j)
river=lambda y: -23+6*math.sin(y*.045+.6)+2.2*math.sin(y*.12)
def inset(q,d):
    r=[]
    for k in range(4):
        a,b,c=q[k-1],q[k],q[(k+1)%4]
        u=(b-a).normalized(); w=(c-b).normalized(); n1=V(-u.y,u.x); n2=V(-w.y,w.x)
        den=1+n1.dot(n2); r.append(b+(n1+n2)*(d/max(den,.35)))
    return r
HOT=None; pois=[]
PARK={(-1,2),(0,2),(3,-3),(5,1),(-6,-4),(-6,-3),(7,5),(-8,3),(2,6),(-2,-7),(9,-4)}; SQUARE=(0,0)
for i in range(-R,R):
    for j in range(-R,R):
        q=[P[i,j],P[i+1,j],P[i+1,j+1],P[i,j+1]]; c=sum(q,V(0,0))/4
        rx=river(c.y)
        if min(abs(p.x-river(p.y)) for p in q+[c])<2.6 or (min(p.x-river(p.y) for p in q)<0<max(p.x-river(p.y) for p in q)): 
            for _ in range(5):
                s=random.choice((-1,1)); y=random.uniform(min(p.y for p in q),max(p.y for p in q)); trees.append((V(river(y)+s*random.uniform(3.1,4),y),random.uniform(.5,.8)))
            continue
        wide=.62 if (i in(-1,3) or j in(-2,3)) else 0
        s=inset(q,.62+ (wide*.5))
        far=c.length>95
        if (i,j) in PARK:
            G.face([p+V(0,0,.05) for p in s],m=2)
            for _ in range(34):
                a,b=random.random(),random.random(); p=s[0].lerp(s[1],a).lerp(s[3].lerp(s[2],a),b)
                if (p-c).length>.9: trees.append((p,random.uniform(.45,.95)))
            continue
        G.face([p+V(0,0,.05) for p in s],m=1)
        s=inset(s,.16)
        if (i,j)==SQUARE:
            # Marktplatz mit Kirche
            ax=(s[1]-s[0]).normalized(); ay=V(-ax.y,ax.x); o=c+ax*.6+ay*1.2
            house(B,o-ax*1.9-ay*.7,o+ax*1.6-ay*.7,ay,1.5,1.9,1.5,(.9,.88,.83),(.42,.55,.52))
            t=o-ax*2.35; h=4.0; w=.44; pts=[t+ax*x*w+ay*y*w for x,y in((-1,-1),(1,-1),(1,1),(-1,1))]; up=V(0,0,1)
            for k in range(4): B.face([pts[k],pts[(k+1)%4],pts[(k+1)%4]+up*h,pts[k]+up*h],[(0,0),(.294,0),(.294,h*.45),(0,h*.45)],(.9,.88,.83),0)
            for k in range(4): B.face([pts[k]+up*h,pts[(k+1)%4]+up*h,t+up*(h+2.5)],None,(.42,.55,.52),1)
            for k in range(7): trees.append((s[0].lerp(s[1],(k+.5)/7)+ay*.35,.55))
            continue
        modern=random.random()<.10 and c.length>12
        if modern:
            for k in range(random.choice((1,2))):
                a=s[0].lerp(s[2],.12+.44*k); u=(s[1]-s[0]).normalized(); v=V(-u.y,u.x); h=random.uniform(2.2,4.6)
                house(B,a,a+u*random.uniform(2,3),v,random.uniform(1.6,2.4),h,0,(.86,.88,.92),(.8,.81,.84),flat=True)
            for _ in range(8): a,b=random.random(),random.random(); trees.append((s[0].lerp(s[1],a).lerp(s[3].lerp(s[2],a),b),random.uniform(.35,.6)))
            continue
        base=random.uniform(1.35,2.2)
        for k in range(4):
            a,b=s[k],s[(k+1)%4]; L=(b-a).length; u=(b-a).normalized(); n=V(-u.y,u.x); d=1.25; x=0 if k%2==0 else d*.9; end=L if k%2==0 else L-d*.9
            while x<end-.4:
                w=random.uniform(1.1,2.1); 
                if end-x-w<.8: w=end-x
                h=base+random.uniform(-.25,.3)
                if random.random()>.045:
                    hotp=(i,j)==(1,0) and k==3 and HOT is None and x>1
                    if hotp:
                        HOT=(a+u*(x+w/2)+n*d*.5,h); house(H,a+u*x,a+u*(x+w),n,d,h+.1,.62,(.5,.4,.9),(.4,.3,.9),mi=(0,1))
                    else: house(B,a+u*x,a+u*(x+w),n,d,h,random.uniform(.5,.72),random.choice(WALLS),random.choice(ROOFS))
                x+=w
        for _ in range(3 if far else 5):
            a,b=random.uniform(.36,.64),random.uniform(.36,.64); trees.append((s[0].lerp(s[1],a).lerp(s[3].lerp(s[2],a),b),random.uniform(.35,.65)))
        if c.length<70:
            for k in range(4):
                a,b=q[k],q[(k+1)%4]; u=(b-a).normalized(); n=V(-u.y,u.x)
                for t in range(int((b-a).length/.62)):
                    if random.random()<.42 and .1<t*.62/(b-a).length<.9: cars.append((a+u*(t*.62)+n*(.42+wide*.4),math.atan2(u.y,u.x)))
                if wide and random.random()<.8:
                    for t in range(1,int((b-a).length/1.3)): trees.append((a+u*t*1.3+n*(.72+wide*.42),random.uniform(.34,.48)))
for i in range(-R,R):
    for j in range(-R,R):
        for a,b,ok in((P[i,j],P[i,j+1],i in(-1,3)),(P[i,j],P[i+1,j],j in(-2,3))):
            if not ok or min(abs(a.x-river(a.y)),abs(b.x-river(b.y)))<4: continue
            u=(b-a).normalized(); n=V(-u.y,u.x)*.018; t=.9; ln=(b-a).length
            while t<ln-.9: G.face([a+u*t-n+V(0,0,.012),a+u*(t+.3)-n+V(0,0,.012),a+u*(t+.3)+n+V(0,0,.012),a+u*t+n+V(0,0,.012)],m=4); t+=.62
# Boden, Fluss, Bruecken
G.face([V(-260,-260),V(260,-260),V(260,260),V(-260,260)],m=0)
ys=[y*1.5 for y in range(-110,111)]
for a,b in zip(ys,ys[1:]):
    G.face([V(river(a)-2.9,a,.035),V(river(a)+2.9,a,.035),V(river(b)+2.9,b,.035),V(river(b)-2.9,b,.035)],m=2)
    G.face([V(river(a)-2.1,a,.06),V(river(a)+2.1,a,.06),V(river(b)+2.1,b,.06),V(river(b)-2.1,b,.06)],m=3)
for y in (-34,-15,2,16,37):
    x=river(y); G.face([V(x-3.2,y-.55,.2),V(x+3.2,y-.55,.2),V(x+3.2,y+.55,.2),V(x-3.2,y+.55,.2)],m=0)
    for s in(-.55,.55): G.face([V(x-3.2,y+s,.05),V(x+3.2,y+s,.05),V(x+3.2,y+s,.34),V(x-3.2,y+s,.34)],m=1)
B.make('bau',[mWall,mRoof]); G.make('boden',[mGround,mBlock,mPark,mWater,mLine]); H.make('hot',[mHotW,mHotR])
# Baeume / Autos als Instanzen
tm=[]
for k in range(4):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5,radius=1); o=bpy.context.object
    for v in o.data.vertices:
        f=1+.28*noise.noise(v.co*2.1+V(k*9,0,0))+.14*noise.noise(v.co*5+V(k*4,3,0))+.13*noise.noise(v.co*11+V(3,k*7,1)); v.co=v.co*f; v.co.z=v.co.z*.95+1.0
    o.data.materials.append(mTree); o.data.shade_smooth(); tm.append(o.data); bpy.data.objects.remove(o)
for p,s in trees:
    o=bpy.data.objects.new('t',random.choice(tm)); o.location=p+V(0,0,.05); o.scale=(s*.72,s*.72,s*random.uniform(.75,1.0)); o.rotation_euler[2]=random.uniform(0,6); sc.collection.objects.link(o)
cm=[]
for col in((.9,.9,.92),(.2,.22,.26),(.55,.58,.62),(.35,.42,.6),(.6,.2,.2)):
    m=mat('c',col,.25,.6); C=Mesh()
    def box(x0,x1,y,z0,z1,t):
        p=[V(x0,-y,z0),V(x1,-y,z0),V(x1,y,z0),V(x0,y,z0)]; qx=[V(x0+t,-y*.86,z1),V(x1-t,-y*.86,z1),V(x1-t,y*.86,z1),V(x0+t,y*.86,z1)]
        for i in range(4): C.face([p[i],p[(i+1)%4],qx[(i+1)%4],qx[i]])
        C.face(qx)
    box(-.21,.21,.09,.02,.08,.01); box(-.14,.1,.08,.08,.145,.05); o=C.make('car',[m]); cm.append(o.data); bpy.data.objects.remove(o)
for p,a in cars:
    o=bpy.data.objects.new('c',random.choices(cm,(4,3,4,1,1))[0]); o.location=p+V(0,0,.01); o.rotation_euler[2]=a; sc.collection.objects.link(o)
# ---------- Licht
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.80,.87,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=.6
L=bpy.data.lights.new('s','SUN'); L.energy=4.6; L.angle=math.radians(2.2); L.color=(1,.94,.86); o=bpy.data.objects.new('s',L); o.rotation_euler=(math.radians(50),0,math.radians(-52)); sc.collection.objects.link(o)
# ---------- Kamera
cd=bpy.data.cameras.new('c'); cam=bpy.data.objects.new('c',cd); sc.collection.objects.link(cam); sc.camera=cam; cd.clip_end=600; cd.sensor_fit='VERTICAL'
wide=MODE=='wide'; sc.render.resolution_x,sc.render.resolution_y=(2240,1400) if wide else (1260,2380); sc.render.resolution_percentage=int(SCALE*100)
tgt,hh=HOT
def ease(t): return t*t*t*(t*(6*t-15)+10)
def setcam(t):
    e=ease(t); fov=math.radians(30); cd.angle_y=fov
    dist=(1-e)*96+e*(21 if wide else 27); tilt=math.radians((1-e)*0.01+e*65); yaw=math.radians((1-e)*0+e*-38)
    look=V(0,0).lerp(V(tgt.x,tgt.y,1.4),min(1,e*1.15) if e<1 else 1)
    if t==0: look=V(2,0)
    d=V(math.sin(yaw)*math.sin(tilt),-math.cos(yaw)*math.sin(tilt),math.cos(tilt)); cam.location=look+d*dist
    f=-d; r=V(math.cos(yaw),math.sin(yaw),0); u=r.cross(f); cam.matrix_world=Matrix.Translation(cam.location)@Matrix((r,u,-f)).transposed().to_4x4()
    cd.shift_x,cd.shift_y=((-.30*e,-.02*e) if wide else (0,-.13*e))
    for m in bpy.data.materials:
        h=m.node_tree.nodes.get('haze') if m.node_tree else None
        if h: h.inputs[1].default_value=(1-e)*150+e*48; h.inputs[2].default_value=(1-e)*260+e*135
    k=min(1,max(0,(t-.25)/.45)); a=(.88,.86,.84); 
    HOTMIX.default_value=tuple(a[i]*(1-k)+(.27,.13,.80)[i]*k for i in range(3))+(1,)
    HOTROOF.default_value=tuple((.6,.45,.4)[i]*(1-k)+(.22,.10,.72)[i]*k for i in range(3))+(1,)
    bpy.context.view_layer.update()
rr=random.Random(5); P2=[tgt+V(0,0,hh+.7)]
for dx,dy in((-7,5.5),(6.5,7.5),(8,-4.5),(-6.5,-7),(1.5,14),(16,3)): P2.append(tgt+V(dx,dy,2.6))
sc.render.engine='CYCLES'; cy=sc.cycles; cy.samples=SPP; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.03; cy.max_bounces=5; cy.diffuse_bounces=3; cy.glossy_bounces=2
try: cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'
except Exception as x: print('denoise',x)
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.12
sc.render.image_settings.file_format='PNG'; sc.render.use_persistent_data=True; sc.render.filter_size=1.15
os.makedirs(OUT,exist_ok=True); trk=[]
for f in range(N):
    setcam(f/(N-1)); trk.append([[round(c,4) for c in (lambda s:(s.x,1-s.y,s.z))(world_to_camera_view(sc,cam,p))][:2] for p in P2])
json.dump(trk,open(f'{OUT}/track.json','w'))
print('faces',len(B.f),'trees',len(trees),'cars',len(cars))
import time
for f in (ONLY if ONLY is not None else range(N)):
    fp=f'{OUT}/{f:03d}.png'
    if ONLY is None and os.path.exists(fp): continue
    setcam(f/(N-1)); sc.render.filepath=fp; t=time.time(); bpy.ops.render.render(write_still=True); print('frame',f,round(time.time()-t,1),flush=True)
