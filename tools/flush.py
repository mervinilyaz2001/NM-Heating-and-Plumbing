"""The radiator cut open for the power flush section. Uses the helpers in scenes.py.

python flush.py 1500 40 before     half blocked with sludge -> assets/img/flush-before.webp
python flush.py 1500 40 after      flushed, hot all over    -> assets/img/flush-after.webp

It prints where the channels landed. Those numbers go in PIPE in js/main.js.
"""
import os,sys
_a=sys.argv;MODE=_a[3];sys.argv=_a[:3]
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'scenes.py')).read())
import numpy as np
AFTER=MODE=='after'
reset();M.clear();MARK.clear();mats()
# ---- sizes
N=8;CW=.96;SW=.78;HB=1.06;HT=.84;SH=4.3;T=.16
IW=N*CW+(N-1)*SW;IH=HB+SH+HT;X0=-IW/2;Z0=2.35;Y=-1.5
def rr(x0,x1,z0,z1,r,k=10):
    p=[]
    for cx,cz,a in((x1-r,z1-r,0),(x0+r,z1-r,90),(x0+r,z0+r,180),(x1-r,z0+r,270)):
        for i in range(k+1):
            t=math.radians(a+90*i/k);p.append((cx+r*math.cos(t),cz+r*math.sin(t)))
    return p
slots=[(X0+(i+1)*CW+i*SW,X0+(i+1)*(CW+SW)) for i in range(N-1)]
def flat(name,loops,y0,y1,m,bev=.0):
    cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='2D';cu.fill_mode='BOTH';cu.extrude=(y1-y0)/2-bev;cu.bevel_depth=bev;cu.bevel_resolution=3
    for L in loops:
        s=cu.splines.new('POLY');s.points.add(len(L)-1);s.use_cyclic_u=True
        for p,(a,b) in zip(s.points,L):p.co=(a,b,0,1)
    o=bpy.data.objects.new(name,cu);C.scene.collection.objects.link(o)
    dg=C.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));bpy.data.objects.remove(o)
    o=link(bpy.data.objects.new(name,me));me.materials.clear();me.materials.append(m);o.rotation_euler=(math.pi/2,0,0);o.location=(0,(y0+y1)/2,0);return o
outer=rr(X0-T,X0+IW+T,Z0-T,Z0+IH+T,.62);inner=rr(X0,X0+IW,Z0,Z0+IH,.46)
sz0,sz1=Z0+HB,Z0+HB+SH
capO=[rr(a,b,sz0,sz1,(b-a)/2-.001) for a,b in slots];capI=[rr(a+.1,b-.1,sz0+.1,sz1-.1,(b-a)/2-.101) for a,b in slots]
en=pbr('shell','#f0eee8','#e9e6df',.22,.32,0,.3,wob=.003,wscale=2)
flat('shell',[outer,inner]+capO+capI,Y,Y+.72,en,.045)
# ---- heat map painted on the water
W0,H0=1200,640;gx,gz=np.meshgrid(X0+(np.arange(W0)+.5)/W0*IW,Z0+(np.arange(H0)+.5)/H0*IH)
rng=np.random.default_rng(3)
def nz(lo,hi):
    f=np.fft.fftfreq(H0)[:,None]*H0;g=np.fft.fftfreq(W0)[None]*W0;k=np.hypot(f,g*H0/W0);s=np.fft.fft2(rng.standard_normal((H0,W0)));s[(k<lo)|(k>hi)]=0;r=np.real(np.fft.ifft2(s/np.maximum(k,1)));return r/r.std()
def ss(a,b,v):v=np.clip((v-a)/(b-a),0,1);return v*v*(3-2*v)
wv=nz(1,7);fi=nz(5,40)
if AFTER:t=.93-.07*ss(X0,X0+IW,gx)+.03*wv+.015*fi
else:
    c1=X0+2*CW+1.5*SW;c2=X0+6*CW+5.5*SW
    cold=ss(c1-.45,c1+.45,gx+.12*wv)*(1-ss(c2-.45,c2+.45,gx+.12*wv))
    top=ss(sz1-1.1,sz1+.35,gz+.12*wv);t=.93-.88*cold*(1-top)+.02*fi+.02*wv
    t-=.12*(1-ss(Z0,Z0+1.2,gz))*(1-cold)
stops=[(0,'#0c3f8f'),(.2,'#1d6cc4'),(.4,'#5a7fae'),(.55,'#8a4a4a'),(.72,'#c22a06'),(.88,'#ea3a04'),(1,'#ff6a10')]
P=np.array([s[0] for s in stops]);Q=np.array([[int(s[1][i:i+2],16)/255 for i in(1,3,5)] for s in stops])
rgb=np.stack([np.interp(np.clip(t,0,1),P,Q[:,i]) for i in range(3)],-1)
if not AFTER:   # murky near the sludge
    mk=(1-ss(Z0+.5,Z0+2.3,gz))*ss(c1-1.8,c1+.6,gx)*(1-ss(c2-.6,c2+1.8,gx));rgb=rgb*(1-.62*mk[...,None])+np.array([.13,.09,.06])*.62*mk[...,None]
im=bpy.data.images.new('heat',W0,H0);px=np.ones((H0,W0,4),np.float32);px[...,:3]=rgb;im.pixels.foreach_set(px.ravel());im.pack()
w=pbr('fluid','#ffffff',None,.07,.12,0,.8,wob=.02,wscale=1.6);nt=w.node_tree;b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
ti=node(nt,'ShaderNodeTexImage');ti.image=im;uv=node(nt,'ShaderNodeUVMap');nt.links.new(uv.outputs[0],ti.inputs[0])
for s in('Base Color','Emission Color'):
    for l in list(b.inputs[s].links):nt.links.remove(l)
    nt.links.new(ti.outputs[0],b.inputs[s])
b.inputs['Emission Strength'].default_value=.44 if AFTER else .46
fl=flat('fluid',[inner]+capO,Y+.34,Y+.6,w);me=fl.data
u=me.uv_layers.active or me.uv_layers.new()
for lp in me.loops:
    v=me.vertices[lp.vertex_index].co;u.data[lp.index].uv=((v.x-X0)/IW,(v.y-Z0)/IH)
# ---- sludge: thousands of grains of black iron oxide
if not AFTER:
    gr=[pbr('g%d'%i,c,c2,.55,.9,0,.25,bump=.02,bscale=30) for i,(c,c2) in enumerate((('#17120f','#0d0a09'),('#2a1d14','#1a120d'),('#3d2a1b','#251a12')))]
    def top_(x):
        q=max(0,1-((x-.1)/(IW*.41))**2);h=.12+.92*q**.7+.1*math.sin(x*2.3)+.06*math.sin(x*5.1+1)
        return h
    ms=[]
    for k in range(9):
        bm=bpy.data.meshes.new('gr');import bmesh
        B=bmesh.new();bmesh.ops.create_icosphere(B,subdivisions=2,radius=1)
        for v in B.verts:v.co*=random.uniform(.72,1.15)
        B.to_mesh(bm);B.free();bm.materials.append(gr[k%3]);ms.append(bm)
    n=0
    while n<9000:
        x=random.uniform(X0+.1,X0+IW-.1);h=top_(x);z=random.uniform(0,1.25)
        r=random.choice((.035,.045,.06,.075,.1))*random.uniform(.8,1.2)
        inslot=any(a-.04<x<b_+.04 for a,b_ in slots)
        if z>h or z<r*.6 or (inslot and z>HB-r-.02) or (z>h-.12 and random.random()<.45):continue
        o=bpy.data.objects.new('g',ms[random.randrange(9)]);C.scene.collection.objects.link(o)
        o.location=(x,Y+random.uniform(.12,.36),Z0+z);o.scale=(r,r,r*random.uniform(.7,1.1));o.rotation_euler=[random.uniform(0,6) for _ in range(3)];n+=1
# ---- valves, tails, wall, floor
ch=M['chrome'];zv=Z0+.5;yv=Y+.5
for sd in(-1,1):
    xe=sd*(IW/2+T);xv=xe+sd*.62
    cyl(.17,.62,(xe+sd*.26,yv,zv),ch,'x',.02);hexnut(.27,.26,(xe+sd*.14,yv,zv),ch);cyl(.24,.74,(xv,yv,zv),ch,'z',.06);hexnut(.24,.24,(xv,yv,zv-.5),ch,'z')
    tube([(xv,yv,-.3),(xv,yv,zv-.5)],.12,M['copper']);cyl(.27,.06,(xv,yv,.04),ch,'z',.02)
    if sd<0:
        lathe([(.24,.36),(.33,.46),(.38,.56),(.38,1.36),(.33,1.48),(.17,1.53),(.001,1.54)],(xv,yv,zv),M['plastic'],n=96)
        for i in range(24):
            a=2*math.pi*i/24;box((.04,.04,.66),(xv+.385*math.cos(a),yv+.385*math.sin(a),zv+.98),M['plastic'],.014,2,(0,0,a))
    else:lathe([(.2,.3),(.22,.38),(.22,.72),(.18,.78),(.001,.79)],(xv,yv,zv),M['plastic'],n=64)
wl=pbr('wall','#1d4688','#193f7d',.55,.65,nscale=.35,bump=.012,bscale=9,wob=.02,wscale=.5);box((90,.4,50),(0,.2,14),wl,0)
sk=pbr('skirt','#dfe3ea','#d6dbe4',.35,.45,bump=.003,bscale=20,wob=.01,wscale=.8);box((90,.3,1.35),(0,-.15,.67),sk,.07,4)
fl2=pbr('oak','#7a5534','#5b3c22',.34,.5,nscale=1,bump=.004,bscale=30,perobj=.2,detail=12)
_n=fl2.node_tree;_k=[k for k in _n.nodes if k.type=='TEX_NOISE'][0];_m=node(_n,'ShaderNodeMapping');_m.inputs['Scale'].default_value=(.35,6,6);_l=_k.inputs['Vector'].links[0];_s=_l.from_socket;_n.links.new(_s,_m.inputs[0]);_n.links.new(_m.outputs[0],_k.inputs['Vector'])
for i in range(9):
    x=-30+random.uniform(-4,0)
    while x<30:
        L=random.uniform(9,15);box((L-.03,1.37,.2),(x+L/2,-.7-1.4*i,-.1),fl2,.02,2);x+=L
world('apartment',.05,200,(.75,.85,1.1))
area((-11,-16,17),(0,-1,4.5),7,7,4500 if AFTER else 4600,(1,.93,.84) if AFTER else (.86,.93,1));area((14,-14,9),(2,-1,4),4,8,1300,(1,.85,.7) if AFTER else (.7,.84,1))
camera((0,-40,4.75),(0,0,4.75),81,(0,Y,4.7),2.0,(0,0),(16,10));settings(.3)
s=C.scene;cam=s.camera;C.view_layer.update()
yf=Y+.34
for n,p in dict(tl=(X0,yf,Z0+IH),br=(X0+IW,yf,Z0),bot=(0,yf,Z0+HB/2),top=(0,yf,Z0+IH-HT/2),c0=(X0+CW/2,yf,5),c1=(X0+CW*1.5+SW,yf,5)).items():
    q=w2c(s,cam,Vector(p));print('MARK',n,round(q.x,5),round(1-q.y,5),flush=True)
s.render.filepath=f'{D}/flush-{MODE}.png';bpy.ops.render.render(write_still=True);print('DONE',flush=True)
