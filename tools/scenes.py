"""The rooms behind the pictures, built and lit in Blender's Cycles renderer.

Needs   pip install bpy
        hdr/hdri-apartment.exr beside this file (from the npm package @pmndrs/assets, CC0)
        frank.ttf beside this file (Libre Franklin at weight 600, saved as TTF; only used for the small numbers on dials)
Use     VIEW=wide|tall|job OUT=folder python scenes.py WIDTH SAMPLES drip glug bang rumble hiss click silence quiet cylinder
        tall exists for drip and quiet; cylinder is a job picture only
"""
# On the site: drip=tap, glug=radiator, bang=pipes, rumble=boiler, hiss=toilet, click=thermostat, silence=fuseboard, quiet=bath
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

HDR=os.environ.get('NM_HDRI',D+'/hdr')
def node(nt,t,**k):
    n=nt.nodes.new(t)
    for a,b in k.items():setattr(n,a,b)
    return n
def inp(n,**k):
    for a,b in k.items():n.inputs[a.replace('_',' ')].default_value=b
    return n
def pbr(name,col,col2=None,rough=.4,rough2=None,metal=0,coat=0,cr=.04,trans=0,ior=1.5,nscale=3,bump=0,bscale=60,wob=0,wscale=1.5,perobj=0,emit=None,estr=0,detail=6,sheen=0,sss=0):
    """one material for everything: two-tone colour noise, uneven roughness, fine bump, slow wobble, per-object variation"""
    m=bpy.data.materials.new(name)
    try:m.use_nodes=True
    except Exception:pass
    nt=m.node_tree;b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED');L=nt.links
    tc=node(nt,'ShaderNodeTexCoord');oi=node(nt,'ShaderNodeObjectInfo');ad=node(nt,'ShaderNodeVectorMath',operation='ADD');sc=node(nt,'ShaderNodeVectorMath',operation='SCALE');sc.inputs['Scale'].default_value=37 if perobj else 0
    L.new(oi.outputs['Location'],sc.inputs[0]);L.new(tc.outputs['Object'],ad.inputs[0]);L.new(sc.outputs[0],ad.inputs[1]);V=ad.outputs[0]
    def nz(s,d=6,r=.55):
        n=node(nt,'ShaderNodeTexNoise');n.inputs['Scale'].default_value=s;n.inputs['Detail'].default_value=d;n.inputs['Roughness'].default_value=r;L.new(V,n.inputs['Vector']);return n.outputs[0]
    N=nz(nscale,detail)
    r=node(nt,'ShaderNodeValToRGB');e=r.color_ramp.elements;e[0].position=.36;e[1].position=.66;e[0].color=lin(col);e[1].color=lin(col2 or col);L.new(N,r.inputs[0]);cs=r.outputs[0]
    if perobj:
        h=node(nt,'ShaderNodeHueSaturation');mr=node(nt,'ShaderNodeMapRange');mr.inputs['To Min'].default_value=1-perobj;mr.inputs['To Max'].default_value=1+perobj*.6;L.new(oi.outputs['Random'],mr.inputs[0]);L.new(mr.outputs[0],h.inputs['Value']);L.new(cs,h.inputs['Color']);cs=h.outputs[0]
    L.new(cs,b.inputs['Base Color'])
    mr=node(nt,'ShaderNodeMapRange');mr.inputs['From Min'].default_value=.3;mr.inputs['From Max'].default_value=.7;mr.inputs['To Min'].default_value=rough;mr.inputs['To Max'].default_value=rough2 if rough2 is not None else rough*1.35;L.new(nz(nscale*2.3,8,.65),mr.inputs[0]);L.new(mr.outputs[0],b.inputs['Roughness'])
    b.inputs['Metallic'].default_value=metal;b.inputs['Coat Weight'].default_value=coat;b.inputs['Coat Roughness'].default_value=cr;b.inputs['Transmission Weight'].default_value=trans;b.inputs['IOR'].default_value=ior
    if sheen:b.inputs['Sheen Weight'].default_value=sheen
    if sss:b.inputs['Subsurface Weight'].default_value=sss;b.inputs['Subsurface Radius'].default_value=(.1,.1,.1)
    nrm=None
    for s,st,dd in((wscale,wob,2),(bscale,bump,8)):
        if st:
            bp=node(nt,'ShaderNodeBump');bp.inputs['Strength'].default_value=1;bp.inputs['Distance'].default_value=st;L.new(nz(s,dd),bp.inputs['Height'])
            if nrm:L.new(nrm,bp.inputs['Normal'])
            nrm=bp.outputs[0]
    if nrm:
        L.new(nrm,b.inputs['Normal'])
        if coat:L.new(nrm,b.inputs['Coat Normal'])
    if emit:b.inputs['Emission Color'].default_value=lin(emit);b.inputs['Emission Strength'].default_value=estr
    return m
def mats():
    M.update(
      chrome=pbr('chrome','#d9dcde','#cfd3d6',.045,.11,1,nscale=4,wob=.004,wscale=2.2),
      copper=pbr('copper','#c8764f','#9c5638',.16,.36,1,nscale=2.6),
      copperd=pbr('copperd','#b06a47','#6f4130',.24,.5,1,nscale=3.4),
      brass=pbr('brass','#c79a50','#a47a3a',.18,.36,1,nscale=5),
      steel=pbr('steel','#a7abad','#93989b',.24,.4,1,nscale=4),
      ceramic=pbr('ceramic','#f1f0ec','#eceae5',.07,.13,0,.6,wob=.006,wscale=1.1),
      enamel=pbr('enamel','#eeece7','#e8e5df',.24,.34,0,.15,wob=.003,wscale=2,bump=.0012,bscale=45),
      plastic=pbr('plastic','#ecebe7','#e6e4df',.32,.42,bump=.002,bscale=70),
      black=pbr('black','#141516','#1b1c1d',.35,.5),
      rubber=pbr('rubber','#1a1a1a',None,.6),
      water=pbr('water','#ffffff',None,0,0,trans=1,ior=1.333),
      red=pbr('red','#b3261e',None,.25,.3,coat=.4),blue=pbr('blue','#1f4f8f',None,.25,.3,coat=.4))
def paint(col,col2=None,rough=.55):return pbr('paint',col,col2 or col,rough,rough+.1,nscale=.35,bump=.012,bscale=9,wob=.02,wscale=.5)
def area(loc,to,sx,sy,power,col,spread=None,vis=True):
    l=bpy.data.lights.new('a','AREA');l.energy=power;l.color=col;l.shape='RECTANGLE';l.size=sx;l.size_y=sy
    if spread:l.spread=math.radians(spread)
    o=link(bpy.data.objects.new('a',l));o.location=loc;o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    o.visible_glossy=vis;return o
def bulb(loc,power,col,r=.4):
    l=bpy.data.lights.new('b','POINT');l.energy=power;l.color=col;l.shadow_soft_size=r;o=link(bpy.data.objects.new('b',l));o.location=loc;return o
def panes(loc,to,w,h,cols,rows,power,col,bar=.12):
    """a window: separate bright panes, so chrome picks up real glazing bars"""
    q=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y');pw=w/cols;ph=h/rows
    for i in range(cols):
        for j in range(rows):
            l=bpy.data.lights.new('p','AREA');l.shape='RECTANGLE';l.size=pw*(1-bar);l.size_y=ph*(1-bar);l.energy=power/(cols*rows);l.color=col
            o=link(bpy.data.objects.new('p',l));o.rotation_euler=q.to_euler();o.location=Vector(loc)+q@Vector(((i+.5)*pw-w/2,(j+.5)*ph-h/2,0))
WARM=(1,.66,.36);LAMP=(1,.78,.55);MOON=(.5,.68,1);DAY=(1,.93,.84)
def world(hdr,strength,rot=0,tint=(1,1,1)):
    s=C.scene;w=bpy.data.worlds.new('w');s.world=w
    try:w.use_nodes=True
    except Exception:pass
    nt=w.node_tree;bg=next(n for n in nt.nodes if n.type=='BACKGROUND');bg.inputs[1].default_value=strength
    en=node(nt,'ShaderNodeTexEnvironment');en.image=bpy.data.images.load(f'{HDR}/hdri-{hdr}.exr',check_existing=True)
    mp=node(nt,'ShaderNodeMapping');mp.inputs['Rotation'].default_value[2]=math.radians(rot);tc=node(nt,'ShaderNodeTexCoord');mx=node(nt,'ShaderNodeVectorMath',operation='MULTIPLY');mx.inputs[1].default_value=tint
    nt.links.new(tc.outputs['Generated'],mp.inputs[0]);nt.links.new(mp.outputs[0],en.inputs[0]);nt.links.new(en.outputs[0],mx.inputs[0]);nt.links.new(mx.outputs[0],bg.inputs[0])
def camera(loc,to,lens,focus,fstop,shift=(0,0),res=(16,9)):
    s=C.scene;c=bpy.data.cameras.new('c');c.lens=lens;c.sensor_fit='HORIZONTAL';c.shift_x,c.shift_y=shift;c.clip_end=500
    o=link(bpy.data.objects.new('c',c));o.location=loc;o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler();s.camera=o
    c.dof.use_dof=fstop is not None
    if fstop:
        n=o.rotation_euler.to_matrix()@Vector((0,0,-1));c.dof.focus_distance=(Vector(focus)-Vector(loc)).dot(n);c.dof.aperture_fstop=fstop;c.dof.aperture_blades=7
    s.render.resolution_x=W;s.render.resolution_y=round(W*res[1]/res[0])
def settings(ev=0):
    s=C.scene;s.render.engine='CYCLES';s.cycles.samples=SPP;s.cycles.use_denoising=True;s.cycles.device='CPU';s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.015
    s.cycles.max_bounces=10;s.cycles.caustics_reflective=False;s.cycles.caustics_refractive=False;s.cycles.sample_clamp_indirect=6;s.cycles.blur_glossy=.4
    s.view_settings.view_transform='AgX'
    try:s.view_settings.look='AgX - Medium High Contrast'
    except Exception:pass
    s.view_settings.exposure=ev;s.render.image_settings.file_format='PNG'
def grid(fn,x0,x1,nx,y0,y1,ny,m,plane='xy'):
    """a smooth sheet from a height function: used for pressed steel and glazed clay"""
    vs=[];fs=[]
    for j in range(ny+1):
        for i in range(nx+1):
            a=x0+(x1-x0)*i/nx;b=y0+(y1-y0)*j/ny;h=fn(a,b);vs.append((a,b,h) if plane=='xy' else (a,h,b))
    for j in range(ny):
        for i in range(nx):
            p=j*(nx+1)+i;q=(p,p+1,p+nx+2,p+nx+1);fs.append(q if plane=='xy' else q)
    me=bpy.data.meshes.new('g');me.from_pydata(vs,[],fs);o=link(bpy.data.objects.new('g',me),m);smooth(o);return o
def tiles(m,g,w,h,x0,x1,z0,z1,y=0,axis='x',gap=.035,bond=.5,depth=.12,bev=.03,jit=.008,sink=.05):
    """real tiles: every one a hair out of line, brick bond, sunk grout"""
    me=None;j=0;z=z0
    while z<z1:
        x=x0-(w*bond if j%2 else 0)
        while x<x1:
            if me is None:
                o=box((w-gap,depth,h-gap),(0,0,0),m,bev,3);me=o.data
            else:
                o=bpy.data.objects.new('t',me);C.scene.collection.objects.link(o);b=o.modifiers.new('v','BEVEL');b.width=bev;b.segments=3;b.limit_method='NONE'
            c=x+w/2;off=random.uniform(-jit,jit)
            if axis=='x':o.location=(c,y+depth/2+off,z+h/2);o.rotation_euler=(random.gauss(0,.006),0,random.gauss(0,.006))
            else:o.location=(y+depth/2+off,c,z+h/2);o.rotation_euler=(random.gauss(0,.006),0,math.pi/2+random.gauss(0,.006))
            x+=w
        z+=h;j+=1
    L=x1-x0+2*w
    if axis=='x':box((L,.2,z1-z0+2*h),((x0+x1)/2,y+sink+.1,(z0+z1)/2),g,0)
    else:box((.2,L,z1-z0+2*h),(y+sink+.1,(x0+x1)/2,(z0+z1)/2),g,0)
def cast(objs,m,vox=.03,it=14):
    """melt parts into one casting, the way a tap body really is"""
    dg=C.evaluated_depsgraph_get();vs=[];fs=[]
    for o in objs:
        C.view_layer.update();dg=C.evaluated_depsgraph_get();e=o.evaluated_get(dg);me=e.to_mesh();k=len(vs);vs+=[o.matrix_world@v.co for v in me.vertices];fs+=[tuple(k+i for i in p.vertices) for p in me.polygons];e.to_mesh_clear()
    for o in objs:bpy.data.objects.remove(o)
    me=bpy.data.meshes.new('cast');me.from_pydata([tuple(v) for v in vs],[],fs);me.validate();o=link(bpy.data.objects.new('cast',me),m)
    r=o.modifiers.new('r','REMESH');r.mode='VOXEL';r.voxel_size=vox;r.use_smooth_shade=True
    q=o.modifiers.new('s','SMOOTH');q.factor=.5;q.iterations=it
    return o
def taper(pts,rs,m):
    c=bpy.data.curves.new('t','CURVE');c.dimensions='3D';c.bevel_depth=1;c.bevel_resolution=12;c.use_fill_caps=True
    s=c.splines.new('POLY');s.points.add(len(pts)-1)
    for i,(q,p) in enumerate(zip(s.points,pts)):q.co=(*p,1);q.radius=rs(i/(len(pts)-1)) if callable(rs) else rs[i]
    s.use_smooth=True;return link(bpy.data.objects.new('t',c),m)
def bez(p0,p1,p2,p3,n=40):
    P=[Vector(p) for p in(p0,p1,p2,p3)];return [(1-t)**3*P[0]+3*(1-t)**2*t*P[1]+3*(1-t)*t*t*P[2]+t**3*P[3] for t in [i/n for i in range(n+1)]]
def pendant(loc,r,s=1.0,m=None):
    """water hanging: s stretches it from a bead to a drop about to go"""
    pr=[];n=40;H=r*(1.1+1.5*s)
    for i in range(n+1):
        t=i/n;z=-H*t;x=r*(max(0,1-(2*max(0,(t-(1-r/H)))*H/r/2)**2)**.5 if t>1-r/H else (.55+.45*((t/(1-r/H))**(1.6))) if s<.5 else (.5-.18*s*math.sin(math.pi*t/(1-r/H))+.5*(t/(1-r/H))**2.2))
        pr.append((max(.0005,x),z))
    o=lathe(pr,loc,m or M['water'],n=48);o.modifiers.clear();return o
def smin(a,b,k):
    h=max(0,min(1,.5+.5*(b-a)/k));return b*(1-h)+a*h-k*h*(1-h)
MARK={}
def mark(n,p):MARK[n]=Vector(p)

VIEW=os.environ.get('VIEW','wide')
def pillar(x,y,col,k=1.0,a0=.5,hi=True):
    """a chrome pillar tap, spout to the left"""
    ch=M['chrome'];v=.028 if hi else .06
    cyl(.52*k,.14*k,(x,y,.07*k),ch,'z',.05,96)
    col_=lathe([(a*k,b*k) for a,b in[(.4,.1),(.36,.25),(.3,.5),(.29,.9),(.34,1.25),(.42,1.5),(.44,1.75),(.42,1.95),(.36,2.08)]],(x,y,0),ch,n=96)
    sp=taper(bez((x,y,1.62*k),(x-1.1*k,y,1.95*k),(x-2.15*k,y,2.05*k),(x-2.2*k,y,1.02*k)),lambda t:(.33-.08*min(1,t*1.4))*k,ch)
    cast([col_,sp],ch,v*k,16 if hi else 8)
    cyl(.3*k,.26*k,(x-2.2*k,y,1.0*k),ch,'z',.04,96);cyl(.23*k,.06*k,(x-2.2*k,y,.86*k),M['steel'],'z',.02)
    hexnut(.42*k,.26*k,(x,y,2.18*k),ch,'z');lathe([(a*k,b*k) for a,b in[(.33,2.3),(.33,2.42),(.24,2.5),(.2,2.7),(.2,2.78)]],(x,y,0),ch,n=96)
    h=2.95*k;parts=[cyl(.3*k,.34*k,(x,y,h),ch,'z',.08,64)]
    for a in(a0,a0+math.pi/2):
        dx,dy=math.cos(a),math.sin(a)
        parts.append(taper([(x-dx*.92*k+dx*1.84*k*i/20,y-dy*.92*k+dy*1.84*k*i/20,h) for i in range(21)],lambda t:(.1+.05*abs(2*t-1)**2)*k,ch))
        for s in(-1,1):parts.append(ball(.185*k,(x+s*dx*.95*k,y+s*dy*.95*k,h),ch))
    cast(parts,ch,v*.8*k,8)
    cyl(.235*k,.1*k,(x,y,h+.19*k),M['ceramic'],'z',.04);tube([(x+.17*k*math.cos(t*math.pi/24),y+.17*k*math.sin(t*math.pi/24),h+.243*k) for t in range(48)],.018*k,col,True)
    return (x-2.2*k,y,.83*k)
def drip(drop=.9,only=False):
    # basin: one sheet of glazed clay
    def f(x,y):
        rb=((abs(x+2.6)/4.1)**2.5+(abs(y)/3.1)**2.5)**(1/2.5);ro=((abs(x+1.5)/6.9)**7+(abs(y)/4.3)**7)**(1/7)
        z=smin(0,3.0*(min(1.3,rb)**2.6-1)*1.0,.3);return smin(z,(1-ro)*9,.35)+.06*math.exp(-((rb-1.06)/.05)**2)
    grid(f,-9,6,300,-4.7,4.7,190,M['ceramic'])
    p=pillar(2.75,-.2,M['blue'],1.0,.55);mark('spout',p);pillar(2.75,2.55,M['red'],1.0,.2,False)
    if drop:pendant((p[0],p[1],p[2]+.03),.15,drop)
    t=pbr('tile','#2f4a43','#25403a',.08,.2,0,.8,wob=.02,wscale=.9,perobj=.22,nscale=1.2);g=pbr('grout','#8c8f88','#74776f',.85,bump=.01,bscale=40)
    tiles(t,g,3.0,1.5,-26,18,-6,14,7.5);tiles(t,g,3.0,1.5,1.5,8,-6,14,6.6,'y')
    world('apartment',.07,60,(.62,.8,1.15))
    panes((-9,-15,9),(1,0,1),6,8,2,3,900,(.62,.76,1))
    area((9.5,-8,4.2),(1.5,0,1.6),2.4,8,900,WARM);area((4.5,1.5,11),(1,7.5,3),3,1,260,WARM,vis=False)
    if VIEW=='tall':camera((-2.4,-24,5.0),(1.75,0,4.05),150,(p[0],p[1],p[2]),.45,(0,.1395),(860,2000))
    elif VIEW=='job':camera((-1.5,-24,5.2),(1.65,0,1.55),118,(p[0],p[1],p[2]),.9,(0,0),(4,5))
    else:camera((-3.6,-24,4.4),(.0,0,1.62),94,(p[0],p[1],p[2]),.35)
    settings(.35)

def text(t,size,loc,m,rot=(math.pi/2,0,0),ext=.003):
    c=bpy.data.curves.new('x','FONT');c.body=t;c.font=bpy.data.fonts.load(D+'/frank.ttf',check_existing=True);c.size=size;c.extrude=ext;c.align_x='CENTER';c.align_y='CENTER'
    o=link(bpy.data.objects.new('x',c),m);o.location=loc;o.rotation_euler=rot;return o
def window(loc,to,w,h,cols,rows,power,col,src=.5,back=16,bar=.16):
    """light through a real window: throws the glazing bars on the wall. Unseen by the camera"""
    q=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y');k=pbr('blk','#000000',None,1);A=Vector(loc)
    def slab(x,y,sx,sy):
        o=box((sx,sy,.05),(0,0,0),k,0);o.rotation_mode='QUATERNION';o.rotation_quaternion=q;o.location=A+q@Vector((x,y,0));o.visible_camera=False;o.visible_glossy=False;o.visible_diffuse=False;o.visible_transmission=False
    B=30
    slab(-w/2-B/2,0,B,2*B);slab(w/2+B/2,0,B,2*B);slab(0,h/2+B/2,w,B);slab(0,-h/2-B/2,w,B)
    for i in range(1,cols):slab(-w/2+w*i/cols,0,bar,h)
    for j in range(1,rows):slab(0,-h/2+h*j/rows,w,bar)
    o=area(tuple(A+q@Vector((0,0,back))),to,src,src,power,col,vis=False);return o
def boards(m,y0,y1,w=1.4,z=0,x0=-34,x1=30):
    y=y0
    while y<y1:
        x=x0+random.uniform(-9,0)
        while x<x1:
            l=random.uniform(12,20);o=box((l-.03,w-.03,.3),(x+l/2,y+w/2,z-.15),m,.02,2);x+=l
        y+=w
def wood(name,a,b,rough=.4,sx=.35):
    m=pbr(name,a,b,rough,rough+.15,nscale=1,bump=.004,bscale=30,perobj=.2,detail=12)
    nt=m.node_tree;n=[k for k in nt.nodes if k.type=='TEX_NOISE'][0];mp=node(nt,'ShaderNodeMapping');mp.inputs['Scale'].default_value=(sx,6,6);l=n.inputs['Vector'].links[0];s=l.from_socket;nt.links.new(s,mp.inputs[0]);nt.links.new(mp.outputs[0],n.inputs['Vector']);return m
def se(a,b,z,cx,cy,e,n=120):
    r=[]
    for i in range(n):
        t=2*math.pi*i/n;c,s=math.cos(t),math.sin(t);r.append((cx+a*math.copysign(abs(c)**e,c),cy+b*math.copysign(abs(s)**e,s),z))
    return r
def loft(P,m,cx=0,cy=0,cap=(True,True),n=120):
    """stack of rounded-rectangle rings: (half width, half depth, height, squareness[, dy])"""
    vs=[];fs=[]
    for p in P:vs+=se(p[0],p[1],p[2],cx,cy+(p[4] if len(p)>4 else 0),p[3],n)
    for j in range(len(P)-1):
        for i in range(n):a,b=j*n+i,j*n+(i+1)%n;fs.append((a,b,b+n,a+n))
    if cap[0]:fs.append(tuple(range(n))[::-1])
    if cap[1]:fs.append(tuple((len(P)-1)*n+i for i in range(n)))
    me=bpy.data.meshes.new('lo');me.from_pydata(vs,[],fs);o=link(bpy.data.objects.new('lo',me),m);smooth(o);e=o.modifiers.new('e','EDGE_SPLIT');e.split_angle=math.radians(50);return o
def rim(a,b,z0,z1,e,r=.12,dy=0,k=6):
    """rounded-edge slab as loft rings"""
    P=[]
    for i in range(k+1):t=math.pi/2*i/k;P.append((a-r+r*math.sin(t),b-r+r*math.sin(t),z0+r-r*math.cos(t),e,dy))
    for i in range(k+1):t=math.pi/2*i/k;P.append((a-r+r*math.cos(t),b-r+r*math.cos(t),z1-r+r*math.sin(t),e,dy))
    return P
def sleeve(p,ax,m,r=.145,l=.34):
    cyl(r,l,p,m,ax,.02);return
def bracket(x,z,vert,y,m,y0=0,rot=None,r=.11):
    a=[cyl(.045,abs(y)-.02,(x,y/2,z),m,'y',.01),cyl(.17,.05,(x,y0-.03,z),m,'y',.02)]
    a.append(lathe([(r+.01,-.09),(r+.06,-.09),(r+.06,.09),(r+.01,.09)],(x,y,z),m,'z' if vert else 'x'))
    for s in(-1,1):a.append(cyl(.035,.12,(x+(s*(r+.09) if vert else 0),y-.02,z+(0 if vert else s*(r+.09))),M['steel'],'y',.01))
    return a

def glug():
    w=paint('#8b9a91','#84938a',.6);box((90,.4,40),(0,.2,14),w,0)
    sk=pbr('skirt','#e4e2dc','#dcdad3',.35,.45,bump=.003,bscale=20,wob=.01,wscale=.8);box((90,.28,1.5),(0,-.14,.75),sk,.07,4);box((90,.36,.18),(0,-.18,.09),sk,.05,3)
    boards(wood('oak','#7a5534','#5b3c22',.34),-30,0)
    e=M['enamel'];x0,x1,z0,z1=1.4,13.4,2.0,7.9
    def sst(a,b,v):v=max(0,min(1,(v-a)/(b-a)));return v*v*(3-2*v)
    def f(x,z):
        mk=sst(z0+.28,z0+.62,z)*(1-sst(z1-.62,z1-.28,z))*sst(x0+.2,x0+.4,x)*(1-sst(x1-.4,x1-.2,x))
        c=.5+.5*math.cos(2*math.pi*(x-x0)/.5);c=c*c*(3-2*c);ed=min(x-x0,x1-x,z-z0,z1-z);r=.12;rd=r-(r*r-max(0,r-ed)**2)**.5 if ed<r else 0
        return -1.55+.17*(1-c)*mk+rd
    grid(f,x0,x1,900,z0,z1,150,e,'xz')
    box((x1-x0-.1,.7,.05),((x0+x1)/2,-1.05,z1-.03),M['black'],0)
    for x in(x0+.03,x1-.03):box((.06,.95,z1-z0-.1),(x,-1.05,(z0+z1)/2),e,.03,3)
    n=int((x1-x0)/.22)
    for i in range(n):box((.06,.72,.05),(x0+.15+i*.22,-1.05,z1+.0),e,.012,2)
    for y in(-1.42,-.7):box((x1-x0-.05,.07,.06),((x0+x1)/2,y,z1+.0),e,.02,2)
    # valve and tail
    ch=M['chrome'];cyl(.16,.55,(x0-.28,-1.05,z0+.42),ch,'x',.02);hexnut(.2,.2,(x0-.18,-1.05,z0+.42),ch);cyl(.2,.62,(x0-.62,-1.05,z0+.42),ch,'z',.05);hexnut(.19,.22,(x0-.62,-1.05,z0+.02),ch,'z')
    p=M['plastic'];hd=lathe([(.2,.3),(.27,.38),(.31,.46),(.31,1.15),(.27,1.25),(.14,1.29),(.001,1.3)],(x0-.62,-1.05,z0+.42),p,n=96)
    for i in range(24):
        a=2*math.pi*i/24;box((.035,.035,.55),(x0-.62+.315*math.cos(a),-1.05+.315*math.sin(a),z0+1.25),p,.012,2,(0,0,a))
    tube([(x0-.62,-1.05,-.2),(x0-.62,-1.05,z0+.1)],.08,M['copperd']);cyl(.2,.05,(x0-.62,-1.05,.03),ch,'z',.02)
    world('apartment',.05,200,(.65,.8,1.1))
    window((-9,-13,13),(1.5,0,7.0),4.2,6.4,2,3,60000,(1,.62,.3),.5,20,.3)
    area((-16,-20,14),(3,0,4),8,8,1500,MOON);area((20,-9,8),(6,-1,4),3,7,900,LAMP)
    V=dict(wide=((-8,-27,7.6),(1.1,0,4.8),60),job=((-5,-27,8),(4.2,-1,4.6),76));l,t,le=V[VIEW];camera(l,t,le,(2.2,-1.5,4.6),.35,(0,0),(4,5) if VIEW=='job' else (16,9));settings(.25)

def bang():
    b=pbr('brick','#c9c5bb','#b4afa3',.7,.85,nscale=1.6,bump=.02,bscale=14,wob=.035,wscale=1.7,perobj=.16);g=pbr('mort','#a9a498','#8f8a7e',.9,bump=.02,bscale=30)
    tiles(b,g,2.2,.76,-14,16,-7,12,0,'x',.09,.5,.3,.06,.02,.11)
    c=M['copper'];y=-.55;R=.11
    def run(pts):
        tube(rnd(pts,.26,10),R,c)
        for i in range(1,len(pts)-1):
            q=Vector(pts[i])
            for o in(pts[i-1],pts[i+1]):
                d=(Vector(o)-q).normalized();ax='x' if abs(d.x)>.5 else 'z' if abs(d.z)>.5 else 'y';sleeve(tuple(q+d*.42),ax,c);sleeve(tuple(q+d*.6),ax,M['steel'],.128,.05)
    run([(1.3,y,14),(1.3,y,1.6),(20,y,1.6)]);run([(2.05,y,14),(2.05,y,2.4),(20,y,2.4)]);run([(3.9,y-.32,-9),(3.9,y-.32,4.1),(20,y-.32,4.1)])
    # tee and a stop valve
    sleeve((5.6,y,1.6),'x',c,.145,.7);tube([(5.6,y,1.6),(5.6,y,-9)],R,c);sleeve((5.6,y,1.2),'z',c)
    br=M['brass'];cyl(.2,.62,(5.6,y,-.4),br,'z',.04);hexnut(.23,.2,(5.6,y,-.02),br,'z');hexnut(.23,.2,(5.6,y,-.78),br,'z');cyl(.1,.4,(5.6,y-.3,-.4),br,'y');cyl(.06,.3,(5.6,y-.55,-.4),br,'y');lathe([(.001,-.04),(.3,-.04),(.34,0),(.3,.04),(.001,.04)],(5.6,y-.72,-.4),M['red'],'y')
    for x,z,v in[(1.3,4.6,1),(2.05,4.6,1),(3.2,1.6,0),(7.6,1.6,0),(7.6,2.4,0)]:bracket(x,z,v,y,br)
    # the one that let go
    parts=bracket(4.7,2.4,0,y,br,y+.12);
    for o in parts[:2]:bpy.data.objects.remove(o)
    cyl(.045,.42,(4.72,y-.05,2.12),br,'z',.01,rot=(.5,.35,0));cyl(.17,.05,(4.82,y-.17,1.93),br,'y',.02,rot=(.5,.4,.3))
    cyl(.07,.1,(4.7,-.0,2.4),M['black'],'y',.01);cyl(.15,.015,(4.7,-.012,2.42),pbr('dust','#77736a',None,.9),'y',.004)
    world('apartment',.06,120,(.8,.9,1.05))
    area((9,-7,7),(3,0,2),1.2,1.2,520,WARM);area((-9,-14,5),(0,0,2),5,7,420,MOON);area((-2,-1.6,9),(3,0,2),2,.6,70,LAMP,vis=False)
    V=dict(wide=((-5.0,-17,3.2),(1.35,0,2.2),66),job=((-3,-17,2.4),(3.7,0,2.0),82));l,t,le=V[VIEW];camera(l,t,le,(4.0,-.7,2.4),.45,(0,0),(4,5) if VIEW=='job' else (16,9));settings(.3)

def rumble():
    w=paint('#a9a79f','#a19f96',.6);box((90,.4,60),(0,.2,10),w,0)
    t=pbr('wt','#dcdcd6','#d3d3cc',.12,.2,0,.6,wob=.012,wscale=1,perobj=.05);g=pbr('gr','#a5a49d',None,.85)
    tiles(t,g,2.0,1.0,-22,22,-4,2.0,-.02,depth=.14)
    wt=wood('top','#8a623c','#6a4627',.35);box((60,6.2,.4),(0,-3.0,-1.6),wt,.06,4)
    p=pbr('case','#e9e9e6','#e3e3df',.28,.36,bump=.0012,bscale=50,wob=.002,wscale=.6);x=3.7;W2,H=4.3,7.2;z=2.6
    box((W2-.1,1.0,H-.1),(x,-.5,z+H/2),M['steel'],.05,3);box((W2,2.2,H),(x,-2.05,z+H/2),p,.2,8)
    fp=pbr('fas','#24272a','#1f2224',.16,.24,coat=.3);box((W2-.5,.06,.95),(x,-3.16,z+.85),fp,.03,4)
    lcd=pbr('lcd','#0d1a1e',None,.15,.2,coat=.5,emit='#3f8fa8',estr=.9);box((1.15,.03,.56),(x,-3.2,z+.85),lcd,.03,3);lt=pbr('lt','#ffffff',None,.4,emit='#dff6ff',estr=5);text('0.6',.42,(x-.12,-3.222,z+.86),lt);text('bar',.15,(x+.38,-3.222,z+.78),lt)
    for dx in(-1.3,1.3):cyl(.28,.2,(x+dx,-3.24,z+.85),M['plastic'],'y',.05,96);box((.035,.03,.2),(x+dx,-3.35,z+.98),M['black'],.01,2)
    box((.09,.03,.09),(x+.82,-3.2,z+.85),pbr('led','#ff5a36',None,.3,emit='#ff4a26',estr=14),.03,4)
    cyl(.62,8,(x,-1.6,z+H+3.9),pbr('flue','#dedfdc',None,.35,.42),'z',.02,96);cyl(.75,.25,(x,-1.6,z+H+.12),M['black'],'z',.04,96)
    for i,dx in enumerate((-1.5,-.8,-.1,.6,1.3)):
        r=.11 if i%2==0 else .085;tube([(x+dx,-1.6,z+.1),(x+dx,-1.6,-1.6)],r,M['copper']);hexnut(.2,.22,(x+dx,-1.6,z-.18),M['brass'],'z');sleeve((x+dx,-1.6,z-.62),'z',M['copper'],r+.03,.3)
        if i in(0,1,4):cyl(.15,.42,(x+dx,-1.6,z-1.5),M['brass'],'z',.03);cyl(.05,.2,(x+dx,-1.82,z-1.5),M['brass'],'y');box((.09,.05,.62),(x+dx,-1.93,z-1.34),M['blue'] if i==1 else M['red'],.02,3)
    cyl(.42,.16,(x+2.7,-.55,1.6),M['black'],'y',.03,96);cyl(.37,.05,(x+2.7,-.65,1.6),M['plastic'],'y',.01,96);tube([(x+1.3,-1.0,1.6),(x+2.7,-.35,1.6)],.05,M['copper'])
    world('apartment',.07,20,(.8,.9,1.05))
    area((13,-13,9),(4,-2,5),2.6,7,1500,LAMP);area((-14,-18,9),(2,-2,5),7,9,1100,MOON);area((9,-1.2,12),(6,0,6),2,1,120,WARM,vis=False)
    V=dict(wide=((-8,-27,6.2),(-.1,0,5.1),55),job=((-3.5,-27,6.5),(3.9,-2,5.0),76));l,t,le=V[VIEW];camera(l,t,le,(x,-3.1,4.6),.35,(0,0),(4,5) if VIEW=='job' else (16,9));settings(.2)

def hiss():
    t=pbr('wt','#d9dbd6','#cfd1cb',.1,.18,0,.7,wob=.014,wscale=1,perobj=.06);g=pbr('gr','#9c9d96',None,.85)
    tiles(t,g,1.5,1.5,-30,24,0,9,0,bond=0,depth=.14);box((90,.4,20),(0,.24,19),paint('#3f5551','#394e4a'),0);box((90,.3,.36),(0,-.06,9.15),pbr('rail','#cfd1cb',None,.12,coat=.6),.12,5)
    fl=pbr('ft','#3b3d3c','#323433',.3,.42,wob=.01,wscale=.8,perobj=.12)
    for i in range(-14,14):
        for j in range(-10,1):box((1.96,1.96,.1),(i*2,j*2-1.0,-.05),fl,.02,2)
    c=M['ceramic'];x=4.1
    # cistern
    loft([(1.75,.62,3.9,.3),(1.86,.7,4.05,.3),(1.95,.78,5,.28),(2.05,.86,7.35,.26)],c,x,-.98,(True,True));loft(rim(2.2,1.0,7.35,7.85,.26,.16),c,x,-1.0)
    # bowl, seat, lid
    loft([(1.05,1.9,0,.75,1.3),(1.1,1.95,.25,.75,1.3),(1.0,1.75,.9,.78,1.2),(1.15,1.9,2.0,.8,1.0),(1.6,2.25,3.0,.85,.5),(1.85,2.5,3.65,.86,.2),(1.86,2.52,3.85,.86,.2)],c,x,-4.4)
    loft(rim(1.9,2.52,3.88,4.08,.86,.09,.15),M['plastic'],x,-4.35);loft(rim(1.93,2.56,4.13,4.4,.86,.13,.15),M['plastic'],x,-4.35);loft([(1.7,.7,3.0,.4),(1.75,.75,3.95,.35)],c,x,-1.6)
    for s in(-1,1):cyl(.12,.5,(x+s*.75,-1.95,4.2),M['chrome'],'x',.04)
    # lever
    ch=M['chrome'];cyl(.2,.16,(x-1.35,-1.9,6.75),ch,'y',.05,64);taper([(x-1.35,-2.02,6.75),(x-1.0,-2.05,6.72),(x-.6,-2.07,6.64),(x-.32,-2.07,6.56)],[.09,.075,.09,.12],ch)
    # stop valve and hose
    tube(rnd([(x-2.9,-.05,2.4),(x-2.9,-.7,2.4),(x-2.9,-.7,3.0)],.2),.075,ch);cyl(.13,.5,(x-2.9,-.7,3.0),ch,'z',.03);box((.05,.34,.09),(x-2.9,-.95,3.0),ch,.02,2);tube(bez((x-2.9,-.7,3.2),(x-2.9,-.8,4.6),(x-1.5,-.9,2.4),(x-1.45,-.95,3.9)),.085,M['steel'])
    # loo roll
    q=pbr('paper','#efece6','#e7e3dc',.85,.95,bump=.006,bscale=16,sheen=.2);X=-.35;Z=5.2;lathe([(.2,-.5),(.55,-.5),(.57,-.47),(.57,.47),(.55,.5),(.2,.5)],(X,-.95,Z),q,'x',96)
    def sheet(a,b):return -.95-.575+.02*math.sin(a*3+b)+.03*(Z-b)
    grid(sheet,X-.48,X+.48,20,Z-1.5,Z,30,q,'xz');tube(rnd([(X-.8,0,Z),(X-.8,-.95,Z),(X+.62,-.95,Z)],.2),.06,ch);cyl(.24,.08,(X-.8,-.05,Z),ch,'y',.03)
    world('apartment',.06,80,(.75,.88,1.08))
    panes((-13,-17,14),(3,-1,6),6,8,2,3,900,MOON);area((14,-10,10),(4,-2,5),2.2,7,1300,WARM);area((3,-3,17),(3,-1,4),4,2,200,LAMP,vis=False)
    V=dict(wide=((-8,-27,11.5),(.35,0,5.0),60),job=((-3,-27,11),(3.6,-1.5,5.0),74));l,t2,le=V[VIEW];camera(l,t2,le,(x-1,-1.9,6.7),.35,(0,0),(4,5) if VIEW=='job' else (16,9));settings(-.05)

def click():
    w=paint('#55605a','#4e5953',.6);box((60,.4,40),(0,.2,0),w,0)
    box((60,.25,.22),(0,-.1,-3.3),pbr('dado','#d9d7cf',None,.35,.42),.07,5);box((60,.16,.5),(0,-.06,-3.62),pbr('dado2','#d9d7cf',None,.35,.42),.06,5)
    p=M['plastic'];x,z=2.35,.75;cyl(1.18,.22,(x,-.11,z),p,'y',.05,160);cyl(1.1,.3,(x,-.3,z),p,'y',.09,160)
    cyl(.52,.26,(x,-.54,z),M['steel'],'y',.045,160);cyl(.465,.04,(x,-.68,z),pbr('brushed','#c5c8c9','#b7babc',.3,.36,1,nscale=8),'y',.01,160)
    k=pbr('ink','#2b2d2e',None,.5)
    for i in range(41):
        a=math.radians(225-i*6.75);R=1.0;big=i%8==0;l=.11 if big else .06;box((.018 if big else .01,.006,l),(x+(R-l/2)*math.cos(a),-.4515,z+(R-l/2)*math.sin(a)),k,0,1,(0,-a+math.pi/2,0))
        if big:text(str(5+i//8*5),.145,(x+.79*math.cos(a),-.453,z+.79*math.sin(a)),k)
    a=math.radians(112);box((.045,.03,.27),(x+.3*math.cos(a),-.705,z+.3*math.sin(a)),M['red'],.012,3,(0,-a+math.pi/2,0))
    # light switch below
    zz=-1.65;box((.88,.09,.88),(x,-.045,zz),p,.035,5);box((.3,.09,.5),(x,-.1,zz),p,.02,3,(.09,0,0))
    for s in(-1,1):cyl(.045,.02,(x+s*.32,-.093,zz),M['steel'],'y',.005)
    world('apartment',.05,150,(.8,.9,1.05))
    area((9,-5.5,5.5),(1.5,0,0),1.3,1.3,520,WARM);area((-10,-14,4),(1,0,0),5,8,330,MOON);area((1,-16,8),(2.3,0,.7),7,5,170,LAMP)
    V=dict(wide=((-3.4,-15,1.1),(.55,0,.12),66),job=((-1.6,-15,1.2),(2.3,0,.2),104));l,t,le=V[VIEW];camera(l,t,le,(x,-.45,z),.5,(0,0),(4,5) if VIEW=='job' else (16,9));settings(.45)

def silence():
    w=paint('#9b978c','#908c81',.7);box((60,.4,40),(0,.2,0),w,0)
    p=M['plastic'];x0=.75;n=7;bw=.8;L=n*bw+1.5;cx=x0+L/2;box((L+.7,1.0,3.5),(cx,-.5,.55),p,.14,6);box((L+.1,.1,1.55),(cx,-1.0,.75),pbr('well','#2b2c2d',None,.6),.03,3)
    k=pbr('ink','#23262b',None,.6);body=pbr('mcb','#d9dad7','#d1d2cf',.35,.42);tog=pbr('tog','#1f2226',None,.35,.4)
    N=['Lights','Sockets','Sockets','Cooker','Shower','Immersion','Boiler']
    paper=pbr('lab','#eeebe2','#e6e2d8',.8);box((n*bw,.015,.36),(x0+.1+n*bw/2,-1.008,-.42),paper,0)
    for i in range(n):
        x=x0+.1+(i+.5)*bw;dn=i==6;box((bw-.03,.36,1.45),(x,-1.12,.75),body,.03,3);box((.4,.1,.62),(x,-1.31,.75),pbr('slot','#b9bab7',None,.5),.02,2)
        box((.3,.3,.26),(x,-1.42,.75+(-.17 if dn else .17)),tog,.04,4,(.35 if dn else -.35,0,0));box((.16,.012,.07),(x,-1.306,1.24),M['blue'],0);text(N[i],.15,(x,-1.018,-.42),k)
    x=x0+.1+n*bw+.65;box((1.2,.36,1.45),(x,-1.12,.75),body,.03,3);box((.62,.32,.3),(x,-1.42,.95),M['red'],.04,4,(-.35,0,0))
    for dx in(.9,1.35,1.8,2.6,3.05):tube(bez((x0+dx,-.5,2.2),(x0+dx,-.45,3.4),(x0+dx+random.uniform(-.4,.4),-.25,4.4),(x0+dx+random.uniform(-.3,.3),-.2,7)),.085,pbr('cab','#c9c8c3',None,.45))
    world('apartment',.018,150,(.7,.85,1.15))
    l=bpy.data.lights.new('s','SPOT');l.energy=5200;l.color=(1,.95,.86);l.spot_size=math.radians(24);l.spot_blend=.45;l.shadow_soft_size=.18;o=link(bpy.data.objects.new('s',l));o.location=(-4,-15,-3.2);o.rotation_euler=(Vector((5.4,-1,.5))-Vector(o.location)).to_track_quat('-Z','Y').to_euler()
    area((-9,-16,7),(2,0,0),6,6,260,MOON)
    camera((-3.8,-20,2.2),(2.0,0,.6),62,(5.9,-1.3,.7),.4);settings(.25)

def quiet():
    pn=pbr('panel','#dfe0da','#d7d8d1',.4,.5,bump=.003,bscale=18,wob=.012,wscale=.6,perobj=.02)
    for i in range(-24,24):box((1.46,.3,14),(i*1.5,.1,7),pn,.06,4)
    box((90,.4,26),(0,.28,26),paint('#c6cbc4','#bfc4bd'),0);box((90,.55,.3),(0,-.1,14.1),pn,.1,5);box((90,.45,1.9),(0,-.1,.95),pn,.09,5)
    boards(wood('oak','#a37b50','#85603a',.36),-34,0,1.7)
    c=M['ceramic'];K=2.0;cx,cy=6.2,-5.2
    P=[(2.2,.8,-3.3),(2.6,.95,-3.24),(2.9,1.08,-3.0),(3.1,1.17,-2.6),(3.3,1.25,-2),(3.45,1.32,-1.2),(3.52,1.38,-.8),(3.58,1.44,-.66),(3.7,1.55,-.62),(3.8,1.64,-.56),(3.82,1.66,-.48),(3.78,1.62,-.41),(3.66,1.5,-.39),(3.52,1.38,-.44),(3.44,1.31,-.58),(3.36,1.25,-.9),(3.24,1.18,-1.6)]
    loft([(a*K,b*K,(z+4.05)*K,.62) for a,b,z in P],c,cx,cy,(True,False),160)
    loft([(3.38*K,1.27*K,3.12*K,.62)]+[(3.38*K*s,1.27*K*s,3.12*K,.62) for s in(.7,.4,.1)],pbr('bathw','#dfe9e6',None,.02,.03,coat=.2,ior=1.33,wob=.02,wscale=.7),cx,cy,(False,True),160)
    for x in(-4.3,4.3):
        for y in(-1.6,1.6):lathe([(.2,.0),(.42,.05),(.5,.25),(.42,.5),(.3,.75),(.42,1.2),(.62,1.7)],(cx+x,cy+y,0),M['chrome'])
    # taps on a stand pipe at the far end
    ch=M['chrome'];X=cx+3.2;Y=-1.35
    for d in(-.7,.7):tube([(X+d,Y,0),(X+d,Y,8.6)],.13,ch);cyl(.3,.5,(X+d,Y,8.7),ch,'z',.08);cyl(.26,.2,(X+d,Y,9.2),M['ceramic'],'z',.06);
    for d in(-.7,.7):
        for a in(.4,.4+math.pi/2):tube([(X+d-.42*math.cos(a),Y-.42*math.sin(a),9.05),(X+d+.42*math.cos(a),Y+.42*math.sin(a),9.05)],.07,ch)
    cyl(.24,1.7,(X,Y,8.4),ch,'x',.05);taper(bez((X,Y,8.4),(X,Y-.9,8.6),(X,Y-1.7,8.7),(X,Y-1.75,7.7)),lambda t:.2-.04*t,ch)
    # towel over the side
    tw=pbr('towel','#8c9f98','#80938c',.95,1,bump=.03,bscale=26,sheen=.6);vs=[];fs=[];nu,nv=90,44;zr=(4.05-.39)*K;yr=cy-1.56*K
    for i in range(nu+1):
        s=i/nu*7.6
        for j in range(nv+1):
            v=j/nv;x=cx-3.6+v*2.7;fold=.07*math.sin(v*17+.6)+.05*math.sin(v*31)
            if s<4.6:y=yr-.32-fold*(1.2-s/6)-.12*(4.6-s)/4.6;z=zr-(4.6-s)+.06
            elif s<5.5:a=(s-4.6)/.9*math.pi;y=yr+.0-.32*math.cos(a);z=zr+.06+.32*math.sin(a)*.8
            else:y=yr+.36+(s-5.5)*.12;z=zr+.06-(s-5.5)
            vs.append((x+.05*math.sin(s*2+v*5),y,z))
    for i in range(nu):
        for j in range(nv):a=i*(nv+1)+j;fs.append((a,a+1,a+nv+2,a+nv+1))
    me=bpy.data.meshes.new('tw');me.from_pydata(vs,[],fs);o=link(bpy.data.objects.new('tw',me),tw);smooth(o);so=o.modifiers.new('s','SOLIDIFY');so.thickness=.09
    world('apartment',.5,40,(1,.98,.94))
    window((-14,-16,21),(-1.5,0,9.5),7,11,2,3,260000,(1,.86,.66),.6,26,.35);area((-20,-16,16),(5,-3,5),10,12,3200,(.86,.93,1))
    if VIEW=='tall':camera((-1,-46,11),(7.4,0,10.6),104,(cx,-8,7),.6,(0,.0),(860,1400))
    elif VIEW=='job':camera((-3,-46,11),(6.4,0,6.8),94,(cx,-8,7),.6,(0,0),(4,5))
    else:camera((-9,-46,10.5),(2.0,0,7.6),61,(cx,-8,7),.6)
    settings(-.45)

def cylinder():
    w=paint('#cfccc2','#c4c1b6',.7);box((40,.4,60),(0,.2,10),w,0);box((.4,16,60),(5.6,-7,10),w,0);box((.4,16,60),(-4.6,-7,10),w,0)
    cu=pbr('cyl','#b8683f','#8a4b2e',.22,.42,1,nscale=.8,wob=.03,wscale=.7,bump=.004,bscale=20);x,y=.6,-3.2
    lathe([(2.2,-6),(2.25,-5.8),(2.25,6.2)]+[(2.25*math.cos(t*math.pi/2/14),6.2+1.15*math.sin(t*math.pi/2/14)) for t in range(1,14)]+[(.05,7.35)],(x,y,0),cu,n=160)
    for z in(-1.4,2.4):lathe([(2.25,-.07),(2.3,-.05),(2.3,.05),(2.25,.07)],(x,y,z),cu,n=160)
    hexnut(.6,.3,(x-.7,y-.5,7.3),M['brass'],'z');cyl(.52,.7,(x-.7,y-.5,7.8),M['black'],'z',.08);tube(bez((x-.7,y-1.0,7.9),(x-1.5,y-2.4,8.1),(x-3.6,y-1.8,6.0),(-4.3,y-1,4.5)),.09,M['plastic'])
    tube(rnd([(x+.4,y,7.2),(x+.4,y,8.9),(x+2.9,y,8.9),(x+2.9,y,-9)],.4),.14,M['copper']);hexnut(.26,.3,(x+.4,y,7.6),M['brass'],'z');tube(rnd([(x+2.1,y,4.6),(x+3.4,y,4.6),(x+3.4,y,-9)],.4),.14,M['copper']);hexnut(.26,.3,(x+2.35,y,4.6),M['brass'],'x')
    cyl(.17,.5,(x+2.9,y,2.4),M['brass'],'z');lathe([(.001,-.05),(.36,-.05),(.4,0),(.36,.05),(.001,.05)],(x+2.9,y-.55,2.4),M['red'],'y');cyl(.07,.5,(x+2.9,y-.3,2.4),M['brass'],'y')
    wd=wood('slat','#b98f60','#a17848',.55,.5)
    for i in range(8):box((10.2,.62,.26),(.5,-.8-i*.86,10.6),wd,.04,3)
    cols=['#dcd8ce','#7f948c','#c7cfca','#b06a55'];z=10.75
    for i in range(4):
        m=pbr('tw%d'%i,cols[i],None,.95,1,bump=.03,bscale=24,sheen=.6);h=.62;box((4.6-.1*i,4.2,h),(.2+random.uniform(-.15,.15),-3.4,z+h/2),m,.28,7,(0,0,random.uniform(-.03,.03)));box((4.5-.1*i,.1,.03),(.2,-5.52,z+h/2),M['rubber'],0);z+=h+.02
    world('apartment',.07,30,(1,.95,.88));area((-5,-20,14),(.5,-3,4),4,7,3400,LAMP);area((7,-18,2),(1,-3,2),2,8,700,WARM)
    camera((-4.5,-32,6.8),(.55,-2,5.0),76,(x,y-2.2,5),.5,(0,0),(4,5));settings(.1)

for n in names:
    reset();M.clear();MARK.clear();mats();globals()[n]()
    C.view_layer.update();s=C.scene
    s.render.filepath=f'{D}/{os.environ.get('OUT','rr')}/{n}{"" if VIEW=="wide" else "_"+VIEW}{os.environ.get("TAG","")}.png';bpy.ops.render.render(write_still=True)
    print('DONE',n,{k:tuple(round(v,4) for v in w2c(s,s.camera,p))[:2] for k,p in MARK.items()},flush=True)
