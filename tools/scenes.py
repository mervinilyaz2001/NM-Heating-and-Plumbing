"""The 3D scenes behind the pictures. Needs: pip install bpy (Blender as a module) and capra.ttf
(assets/fonts/caprasimo.woff2 converted to TTF) beside this file.
Usage: python scenes.py WIDTH SAMPLES drip glug bang rumble hiss click silence quiet   (writes to r/)"""
import bpy,sys,math,random,json,os
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c
D=os.path.dirname(os.path.abspath(__file__))
args=sys.argv[1:]; W=int(args[0]); SPP=int(args[1]); names=args[2:]
C=bpy.context
def lin(h):
    h=h.lstrip('#');v=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple((c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4) for c in v)+(1,)
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    random.seed(4)
M={}
def mat(name,col,rough=.15,metal=0,coat=0,trans=0,ior=1.45):
    m=bpy.data.materials.new(name);
    try: m.use_nodes=True
    except Exception: pass
    b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value=lin(col);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
    b.inputs['Coat Weight'].default_value=coat;b.inputs['Coat Roughness'].default_value=.04
    b.inputs['Transmission Weight'].default_value=trans;b.inputs['IOR'].default_value=ior
    return m
def link(o,m=None):
    C.scene.collection.objects.link(o)
    if m: o.data.materials.append(m)
    return o
def smooth(o):
    for p in o.data.polygons:p.use_smooth=True
def box(s,loc,m,bev=.08,seg=5,rot=(0,0,0)):
    x,y,z=[v/2 for v in s]
    me=bpy.data.meshes.new('b');me.from_pydata([(a*x,b*y,c*z) for a in(-1,1) for b in(-1,1) for c in(-1,1)],[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)])
    o=link(bpy.data.objects.new('b',me),m);o.location=loc;o.rotation_euler=rot
    if bev:
        b=o.modifiers.new('v','BEVEL');b.width=bev;b.segments=seg;b.limit_method='NONE';b.harden_normals=False
    smooth(o);return o
def lathe(prof,loc,m,axis='z',n=64,rot=None,bev=0):
    vs=[];fs=[]
    for r,h in prof:
        for i in range(n):
            a=2*math.pi*i/n;vs.append((r*math.cos(a),r*math.sin(a),h))
    k=len(prof)
    for j in range(k-1):
        for i in range(n):
            a,b=j*n+i,j*n+(i+1)%n;fs.append((a,b,b+n,a+n))
    fs.append(tuple(range(n))[::-1]);fs.append(tuple((k-1)*n+i for i in range(n)))
    me=bpy.data.meshes.new('l');me.from_pydata(vs,[],fs);me.validate()
    o=link(bpy.data.objects.new('l',me),m);o.location=loc
    o.rotation_euler=rot if rot else {'z':(0,0,0),'x':(0,math.pi/2,0),'y':(math.pi/2,0,0)}[axis]
    smooth(o);
    e=o.modifiers.new('e','EDGE_SPLIT');e.split_angle=math.radians(38)
    return o
def cyl(r,h,loc,m,axis='z',b=.03,n=64,rot=None):
    b=min(b,r*.6,h*.45);q=[(r-b+b*math.sin(t*math.pi/8),h/2-b+b*math.cos(t*math.pi/8)) for t in range(5)]
    prof=[(r2,-z2) for r2,z2 in q]+[(r2,z2) for r2,z2 in q[::-1]]
    return lathe(prof,loc,m,axis,n,rot)
def ball(r,loc,m,sc=(1,1,1)):
    n=24;o=lathe([(max(.001,r*math.sin(math.pi*i/n)),-r*math.cos(math.pi*i/n)) for i in range(n+1)],loc,m);o.scale=sc;o.modifiers.clear();return o
def hexnut(r,h,loc,m,axis='x',rot=None):
    o=cyl(r,h,loc,m,axis,b=.02,n=6,rot=rot)
    for p in o.data.polygons:p.use_smooth=False
    o.modifiers.clear();b=o.modifiers.new('v','BEVEL');b.width=.03;b.segments=3
    return o
def rnd(pts,r=.5,k=10):
    out=[Vector(pts[0])]
    for i in range(1,len(pts)-1):
        p=Vector(pts[i]);a=(Vector(pts[i-1])-p).normalized();b=(Vector(pts[i+1])-p).normalized()
        s,e=p+a*r,p+b*r
        for t in range(k+1):
            t/=k;out.append((1-t)**2*s+2*t*(1-t)*p+t*t*e)
    return out+[Vector(pts[-1])]
def tube(pts,r,m,cyc=False,cap=True):
    c=bpy.data.curves.new('t','CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=10;c.use_fill_caps=cap
    s=c.splines.new('POLY');s.points.add(len(pts)-1)
    for q,p in zip(s.points,pts):q.co=(*p,1)
    s.use_cyclic_u=cyc;s.use_smooth=True
    return link(bpy.data.objects.new('t',c),m)
FONT=None
def letter(t,size,loc,m,rot=0,tilt=(0,0),ext=.16):
    c=bpy.data.curves.new('x','FONT');c.body=t;c.font=bpy.data.fonts.load(D+'/capra.ttf',check_existing=True);c.size=size;c.extrude=ext;c.bevel_depth=.055;c.bevel_resolution=5;c.resolution_u=20
    c.align_x='CENTER';c.align_y='CENTER';c.offset=-.02
    o=link(bpy.data.objects.new('x',c),m);o.location=loc;o.rotation_euler=(math.pi/2+tilt[0],-rot,tilt[1]);return o
def wall(col,grout,tile=1.0):
    m=mat('tile',col,.13,0,.6);g=mat('grout',grout,.8)
    me=None
    for i in range(-13,14):
        for j in range(-8,9):
            if me is None:
                o=box((tile-.045,.16,tile-.045),(0,0,0),m,.035,4);me=o
            else:
                o=bpy.data.objects.new('t',me.data);C.scene.collection.objects.link(o);b=o.modifiers.new('v','BEVEL');b.width=.035;b.segments=4;b.limit_method='NONE'
            o.location=(i*tile+.5,.08+random.uniform(-.006,.006),j*tile+.5);o.rotation_euler=(random.gauss(0,.006),0,random.gauss(0,.006))
    box((40,.1,30),(0,.1,0),g,0)
def light(loc,to,size,power,col=(1,1,1),sy=None):
    l=bpy.data.lights.new('a','AREA');l.energy=power;l.color=col;l.size=size
    if sy:l.shape='RECTANGLE';l.size_y=sy
    o=link(bpy.data.objects.new('a',l));o.location=loc;o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler();return o
def stage(cam=(0,-26,1.2),to=(0,0,0),lens=49):
    s=C.scene;w=bpy.data.worlds.new('w');s.world=w
    try:w.use_nodes=True
    except Exception:pass
    bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND');bg.inputs[1].default_value=.62
    N=w.node_tree.nodes;K=w.node_tree.links;tc=N.new('ShaderNodeTexCoord');sp=N.new('ShaderNodeSeparateXYZ');cr=N.new('ShaderNodeValToRGB');mp=N.new('ShaderNodeMapRange');mp.inputs['From Min'].default_value=-1
    K.new(tc.outputs['Generated'],sp.inputs[0]);K.new(sp.outputs['Z'],mp.inputs['Value']);K.new(mp.outputs[0],cr.inputs[0]);K.new(cr.outputs[0],bg.inputs[0])
    e=cr.color_ramp.elements;e[0].position=0;e[0].color=(.75,.72,.7,1);e[1].position=1;e[1].color=(1,.98,.95,1)
    for p,v in((.36,.55),(.44,.12),(.52,.2),(.58,1.25),(.75,1.0)):q=e.new(p);q.color=(v,v*.98,v*.97,1)
    light((-9,-11,11),(1,0,-1),6,2300,(1,.96,.9),4.5)
    light((11,-14,3),(2,0,0),5,420,(.9,.95,1))
    c=bpy.data.cameras.new('c');c.lens=lens;o=link(bpy.data.objects.new('c',c));o.location=cam;o.rotation_euler=(Vector(to)-Vector(cam)).to_track_quat('-Z','Y').to_euler();s.camera=o
    s.render.engine='CYCLES';s.cycles.samples=SPP;s.cycles.use_denoising=True;s.cycles.device='CPU';s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.02
    s.cycles.max_bounces=8;s.cycles.caustics_reflective=False;s.cycles.caustics_refractive=False
    s.render.resolution_x=W;s.render.resolution_y=W*9//16;s.render.film_transparent=False
    for v in ('Khronos PBR Neutral','AgX'):
        try:s.view_settings.view_transform=v;break
        except Exception:pass
    s.view_settings.exposure=.38;s.render.image_settings.file_format='PNG'
def mats():
    M.update(chrome=mat('chrome','#eef1f4',.05,1),copper=mat('copper','#e8906a',.16,1),brass=mat('brass','#e3b45c',.16,1),white=mat('white','#fbf8f3',.12,0,.7),black=mat('black','#241018',.3,0,.3),red=mat('red','#e2412f',.2,0,.6),blue=mat('blue','#2b67c9',.2,0,.6),steel=mat('steel','#b9c0c6',.3,1),water=mat('water','#ffffff',0,0,0,1,1.33))
def clip(x,z,m,y=-.45,vert=False):
    cyl(.09,.5,(x,y/2,z),m,'y')
    lathe([(.27,-.09),(.34,-.09),(.34,.09),(.27,.09)],(x,y,z),m,'z' if vert else 'x')
def drop(loc,r=.17):
    pr=[];n=22
    for i in range(n+1):
        t=i/n;a=math.pi*t;pr.append((max(.001,r*math.sin(a)*(1-.45*t if t>.5 else 1-.0*t)*(1 if t<.5 else (1-(t-.5)*1.1))),-r*math.cos(a)*(1 if t<.5 else 1.9)))
    o=lathe(pr,loc,M['water']);o.modifiers.clear();return o
def tap(x,z,y=-1.0,k=1.0):
    ch=M['chrome']
    tube([(14,y,z),(x+1.3*k,y,z)],.2*k,M['copper']);clip(x+3.6*k,z,M['brass'],y)
    hexnut(.42*k,.42*k,(x+1.25*k,y,z),M['brass']);cyl(.36*k,.16*k,(x+.98*k,y,z),ch,'x')
    lathe([(a*k,b*k) for a,b in[(.3,-1),(.36,-.9),(.4,-.6),(.52,-.4),(.6,-.1),(.6,.15),(.5,.45),(.4,.7),(.36,.95)]],(x+.05*k,y,z),ch,'x')
    tube(rnd([(x-.3*k,y,z),(x-2.05*k,y,z),(x-2.05*k,y,z-1.75*k)],1.35*k,24),.34*k,ch)
    cyl(.42*k,.34*k,(x-2.05*k,y,z-1.72*k),ch,'z',.06);cyl(.33*k,.1*k,(x-2.05*k,y,z-1.93*k),M['black'],'z')
    lathe([(a*k,b*k) for a,b in[(.44,.3),(.44,.62),(.36,.7),(.3,.78)]],(x,y,z),ch);hexnut(.4*k,.3*k,(x,y,z+.92*k),ch,'z');cyl(.17*k,.6*k,(x,y,z+1.3*k),ch)
    h=z+1.72*k;cyl(.34*k,.36*k,(x,y,h),ch,'z',.08)
    for a in (.35,.35+math.pi/2):
        dx,dy=math.cos(a),math.sin(a)
        tube([(x-dx*.98*k,y-dy*.98*k,h),(x+dx*.98*k,y+dy*.98*k,h)],.13*k,ch)
        for s in(-1,1):ball(.24*k,(x+s*dx*1.0*k,y+s*dy*1.0*k,h),ch)
    cyl(.24*k,.12*k,(x,y,h+.2*k),M['blue'],'z',.05)
    return (x-2.05*k,y,z-2.0*k)
MARK={}
def mark(n,p):MARK[n]=p
# ---- scenes: object lives in the right-hand 9x9 square (x from -1 to 8) ----
def drip():
    wall('#f4a6b4','#fbd9dd');L=mat('L','#2b67c9',.08,0,1)
    p=tap(5.4,2.3,-1.1,1.12);mark('spout',p);drop((p[0],p[1],p[2]-.12),.17)
    for t,x,z,r,ti in[('d',2.75,-1.2,.22,(.15,.2)),('r',3.85,-2.05,-.3,(-.2,-.15)),('i',2.7,-3.15,.12,(.1,.3)),('p',3.95,-3.95,-.18,(-.1,-.2))]:letter(t,2.5,(x,-1.0,z),L,r,ti)
def glug():
    wall('#86c5e3','#cfe8f3');L=mat('L','#fff3e2',.08,0,1);w=M['white'];y=-.95
    for i in range(8):
        x=1.15+i*.72
        for yy in(-.3,.3):tube(rnd([(x,y+yy,-2.6),(x,y+yy,.35)],.1),.235,w)
        ball(.235,(x,y-.3,.35),w);ball(.235,(x,y+.3,.35),w);ball(.235,(x,y-.3,-2.6),w);ball(.235,(x,y+.3,-2.6),w)
        box((.66,.95,.42),(x,y,.22),w,.18,6);box((.66,.95,.42),(x,y,-2.45),w,.18,6)
        if i in(0,7):box((.34,.7,.75),(x,y,-2.95),w,.14,5)
    tube(rnd([(6.3,y,-2.45),(7.35,y,-2.45),(7.35,y,-6)],.35),.15,M['copper']);tube(rnd([(1,y,-2.45),(.15,y,-2.45),(.15,y,-6)],.35),.15,M['copper'])
    hexnut(.3,.34,(6.72,y,-2.45),M['brass']);cyl(.27,.5,(7.35,y,-2.35),M['chrome']);cyl(.33,.75,(7.35,y,-1.72),w,'z',.12);cyl(.335,.1,(7.35,y,-1.75),M['red'],'z',.02);hexnut(.3,.34,(.62,y,-2.45),M['brass']);cyl(.25,.55,(.15,y,-2.3),M['chrome'])
    cyl(.13,.3,(.72,y,.22),M['brass'],'x')
    for t,x,z,r,s in[('g',1.0,1.75,.2,1.9),('l',2.35,2.5,-.12,2.2),('u',3.85,2.35,.15,2.2),('g',5.6,2.95,-.2,2.7)]:letter(t,s,(x,-1,z),L,r,(.05,.1))
    for x,z,r in[(1.7,3.35,.16),(3.05,3.9,.22),(4.75,3.7,.14),(6.95,1.7,.24),(7.3,3.9,.17),(.2,2.9,.12),(6.4,1.25,.12)]:ball(r,(x,-1,z),L)
def bang():
    wall('#f7cf4f','#fdeeb9');L=mat('L','#dd3a26',.08,0,1);c=M['copper'];b=M['brass']
    tube(rnd([(-.2,-.5,7),(-.2,-.5,-2.7),(12,-.5,-2.7)],.6),.2,c);tube(rnd([(.65,-.5,7),(.65,-.5,-1.75),(4.6,-.5,-1.75),(4.6,-.98,-1.9),(4.6,-.98,-7)],.6 if 0 else .3),.2,c)
    tube(rnd([(7.4,-.5,7),(7.4,-.5,2.7),(12,-.5,2.7)],.6),.2,c);tube(rnd([(6.5,-.5,7),(6.5,-.5,3.05),(1.9,-.5,3.05),(1.9,-.5,7)],.6),.2,c);tube(rnd([(12,-.98,-1.75),(5.7,-.98,-1.75),(5.7,-.98,-7)],.6),.2,c)
    for x,z,v in[(-.2,1.8,1),(.65,1.8,1),(3,-2.7,0),(3,-1.75,0),(6.9,-2.7,0),(3.4,3.05,0),(7.4,3.7,1)]:clip(x,z,b,-.5,v)
    for x,z,a in[(-.2,-.6,'z'),(4.9,3.05,'x'),(1.6,-2.7,'x')]:
        for d in(-.32,.32):hexnut(.33,.26,(x+(d if a=='x' else 0),-.5,z+(d if a=='z' else 0)),b,a)
        cyl(.26,.5,(x,-.5,z),b,a);cyl(.1,.3,(x,-.85,z),M['steel'],'y')
    for t,x,z,r,s in[('B',1.75,.75,.14,3.9),('A',3.75,.3,-.06,3.9),('N',5.85,.85,.08,3.9),('G',7.85,.3,-.14,3.9)]:letter(t,s*.8,(x,-1.35,z),L,r,(.05,random.uniform(-.2,.2)),.24)
def rumble():
    wall('#a9b457','#dfe3b4');L=mat('L','#f26b3a',.08,0,1);w=M['white'];c=M['copper']
    box((3.9,1.5,5.0),(4.1,-.95,.55),w,.22,6);box((3.5,.1,3.15),(4.1,-1.73,1.2),w,.05,4);box((3.5,.1,1.05),(4.1,-1.73,-1.15),mat('pan','#33272c',.25,0,.5),.05,4)
    cyl(.62,.16,(4.1,-1.86,1.35),M['chrome'],'y',.06);cyl(.5,.1,(4.1,-1.93,1.35),mat('glass','#3a1410',.05,0,1),'y')
    f=mat('fl','#ffb02e',.3);
    b=next(n for n in f.node_tree.nodes if n.type=='BSDF_PRINCIPLED');b.inputs['Emission Color'].default_value=lin('#ff8a1e');b.inputs['Emission Strength'].default_value=2.2
    o=lathe([(.001,-.24),(.13,-.2),(.19,-.08),(.17,.06),(.09,.2),(.001,.36)],(4.1,-2.0,1.3),f);o.scale=(1,.3,1);o.modifiers.clear()
    for x in(2.95,3.75):
        cyl(.3,.24,(x,-1.88,-1.15),M['chrome'],'y',.06);box((.07,.05,.24),(x,-2.02,-1.05),M['black'],.02,2)
    cyl(.4,.12,(5.15,-1.84,-1.15),M['chrome'],'y',.05);cyl(.34,.05,(5.15,-1.91,-1.15),w,'y',.01)
    for i in range(9):
        a=math.radians(220-i*32.5);box((.025,.02,.08),(5.15+.26*math.cos(a),-1.945,-1.15+.26*math.sin(a)),M['black'] if i<6 else M['red'],0,1,(0,-a+math.pi/2,0))
    a=math.radians(60);tube([(5.15,-1.97,-1.15),(5.15+.24*math.cos(a),-1.97,-1.15+.24*math.sin(a))],.018,M['red'])
    for i,x in enumerate((2.7,3.6,4.5,5.4)):
        tube([(x,-.9,-1.8),(x,-.9,-7)],.15,c);hexnut(.27,.25,(x,-.9,-2.15),M['brass'],'z')
        if i%3==0:cyl(.22,.45,(x,-.9,-2.9),M['brass'],'z');cyl(.08,.3,(x,-1.2,-2.9),M['brass'],'y');box((.12,.1,.6),(x,-1.4,-2.9),M['red'] if i else M['blue'],.04,3)
    cyl(.52,3,(4.1,-.95,4.4),M['steel']);cyl(.6,.2,(4.1,-.95,3.2),M['steel'])
    for t,x,z,r in[('r',.35,1.9,.3),('u',.05,.15,-.2),('m',.55,-1.65,.22),('b',7.35,2.3,-.25),('l',7.0,.35,.25),('e',7.5,-1.4,-.2)]:letter(t,2.35,(x,-1,z),L,r,(.1,random.uniform(-.25,.25)))
def hiss():
    wall('#78cdb6','#c9ece2');L=mat('L','#f7a3b6',.08,0,1);w=M['white']
    box((4.6,1.7,1.9),(4.7,-1.0,2.4),w,.22,6);box((4.95,1.95,.34),(4.7,-1.0,3.5),w,.13,5)
    for x in(3.2,6.2):tube(rnd([(x,-.05,.55),(x,-.05,1.35),(x,-1.75,1.35)],.25),.09,M['brass']);
    tube([(4.7,-.95,1.5),(4.7,-.95,-7)],.27,M['chrome']);hexnut(.42,.3,(4.7,-.95,1.25),M['brass'],'z');clip(4.7,-2.6,M['brass'],-.95,True)
    cyl(.09,.9,(7.15,-1.0,3.0),M['brass'],'x');tube([(7.1,-1,3.02),(7.7,-1,2.75)],.07,M['brass'])
    for i in range(30):
        z=2.62-i*.135;o=lathe([(.05,-.012),(.062,0),(.05,.012)],(7.68,-1,z),M['brass']);tor=o;o.scale=(1,1,5);o.rotation_euler=(0,0,i%2*math.pi/2)
    for i in range(30):ball(.052,(7.68,-1,2.62-i*.135),M['brass'],(1,1,1.4))
    lathe([(.001,-.62),(.12,-.6),(.2,-.45),(.16,-.1),(.1,.2),(.15,.42),(.1,.55),(.001,.6)],(7.68,-1,-2.0),w)
    for t,x,z,r,s in[('h',-.1,-.35,.1,2.7),('i',1.15,-.75,-.08,2.6),('s',2.15,-1.35,.12,2.45),('s',3.2,-2.0,-.05,2.2),('s',5.95,-2.75,.1,1.9),('s',6.7,-3.25,.2,1.5)]:letter(t,s,(x,-1.35,z),L,r,(.05,.15))
def click():
    wall('#f0714f','#fbc7b6');L=mat('L','#ffd45c',.08,0,1);w=M['white'];x,z=4.4,.75
    cyl(2.75,.35,(x,-.2,z),w,'y',.12,128);cyl(2.45,.4,(x,-.45,z),mat('ring','#f1ebe2',.2,0,.5),'y',.1,128);cyl(1.42,.75,(x,-.8,z),M['chrome'],'y',.14,128);cyl(1.2,.2,(x,-1.15,z),w,'y',.08,128)
    for i in range(41):
        a=math.radians(225-i*6.75);R=2.26;big=i%8==0;l=.3 if big else .16;box((.05 if big else .025,.03,l),(x+(R-l/2)*math.cos(a),-.665,z+(R-l/2)*math.sin(a)),M['black'],0,1,(0,-a+math.pi/2,0))
        if big:letter(str(5+i//8*5),.42,(x+1.69*math.cos(a),-.66,z+1.69*math.sin(a)),M['black'],0,(0,0),.005).data.bevel_depth=.0
    a=math.radians(100);box((.16,.12,.9),(x+.72*math.cos(a),-1.28,z+.72*math.sin(a)),M['red'],.05,4,(0,-a+math.pi/2,0))
    for t,x2,z2,r,s in[('click',2.3,-3.3,.09,2.3),('click',6.9,-3.6,-.07,1.7)]:letter(t,s,(x2,-1.0,z2),L,r,(0,0))
def silence():
    wall('#ece6df','#fbf8f4');L=mat('L','#33101b',.08,0,1)
    for i in range(3):ball(.34,(3.2+i*1.15,-.5,-.35),L)
def quiet():
    wall('#b9a5d6','#e3d9f0');w=M['white'];S=mat('S','#efe4d6',.35)
    # bath: lofted rounded tub on feet, seen side on
    def tub(prof,m,cx,cy):
        n=96;vs=[];fs=[]
        for a,b,z in prof:
            for i in range(n):
                t=2*math.pi*i/n;c,s=math.cos(t),math.sin(t);e=.62;vs.append((cx+a*math.copysign(abs(c)**e,c),cy+b*math.copysign(abs(s)**e,s),z+(.22*(c**2)*max(0,(z+1.6)/1.6) if z>-1.6 else 0)))
        for j in range(len(prof)-1):
            for i in range(n):p,q=j*n+i,j*n+(i+1)%n;fs.append((p,q,q+n,p+n))
        fs.append(tuple(range(n)));me=bpy.data.meshes.new('tub');me.from_pydata(vs,[],fs);o=link(bpy.data.objects.new('tub',me),m);smooth(o);return o
    P=[(2.2,.8,-3.3),(2.75,1.0,-3.2),(3.05,1.15,-2.8),(3.3,1.25,-2),(3.5,1.35,-1.1),(3.62,1.42,-.75),(3.8,1.6,-.7),(3.9,1.7,-.58),(3.85,1.65,-.46),(3.65,1.45,-.42),(3.45,1.3,-.5),(3.3,1.2,-.9),(3.1,1.1,-1.6)]
    tub(P,w,3.9,-2.0)
    for x in(1.9,5.9):
        for y in(-2.9,-1.2):lathe([(.12,-4.1),(.26,-4.05),(.3,-3.9),(.2,-3.65),(.3,-3.3),(.42,-2.95)],(x,y,0),M['brass'])
    box((40,12,.3),(0,-5,-4.25),mat('floor','#6d4f9a',.25,0,.4),0)
    random.seed(9)
    fo=mat('foam','#ffffff',.35,0,.2)
    for i in range(150):
        x=random.uniform(.75,5.6);r=random.uniform(.12,.34);ball(r,(x,random.uniform(-3.0,-1.1),-.62+random.uniform(0,.38)*math.sin((x-.75)/4.85*math.pi)),fo)
    y=mat('duck','#ffcf3a',.12,0,.8);dx,dy,dz=5.75,-2.6,-.12
    ball(.5,(dx,dy,dz+.12),y,(1.25,.95,.78));ball(.34,(dx-.38,dy,dz+.72),y);o=ball(.2,(dx+.6,dy,dz+.36),y,(1,.7,.8));o.rotation_euler=(0,-.6,0);ball(.14,(dx-.74,dy,dz+.68),mat('beak','#f26b2a',.2,0,.6),(1.3,1,.5));ball(.055,(dx-.55,dy-.25,dz+.84),M['black']);ball(.055,(dx-.62,dy+.2,dz+.84),M['black'])
    # riser + taps on the wall
    tube([(7.0,-.5,-7),(7.0,-.5,-.2)],.13,M['chrome']);tube(rnd([(7.0,-.5,-.4),(7.0,-.5,3.6),(5.1,-.5,3.6),(5.1,-1.0,3.6),(5.1,-1.0,3.1)],.6),.13,M['chrome']);lathe([(.12,.35),(.2,.2),(.75,-.02),(.8,-.1),(.76,-.16),(.001,-.16)],(5.1,-1.0,2.85),M['chrome']);clip(7.0,2.2,M['brass'],-.5,True)
    cyl(.3,.5,(7.0,-.6,.45),M['chrome'],'x');
    for s in(-1,1):cyl(.24,.34,(7.0+s*.5,-.6,.45),w,'x',.08)
for n in names:
    reset();M.clear();MARK.clear();mats();globals()[n]();stage()
    C.view_layer.update();s=C.scene
    s.render.filepath=f'{D}/r/{n}.png';bpy.ops.render.render(write_still=True)
    print('DONE',n,{k:tuple(round(v,4) for v in w2c(s,s.camera,Vector(p)))[:2] for k,p in MARK.items()},flush=True)
