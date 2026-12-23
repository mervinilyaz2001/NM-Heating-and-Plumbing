"""The stopcock, gauge and pipes at the top of the page. Uses the helpers in scenes.py.

python stop.py 2200 40 wide        the wall and pipes          -> assets/img/stop-wide.webp
python stop.py 1100 36 frames 15   the handle, a quarter turn  -> joined side by side as assets/img/stop-turn.webp

It prints where the leak, handle and gauge landed. Those numbers go in AT in js/main.js.
"""
import os,sys
_a=sys.argv;MODE=_a[3];N=int(_a[4]) if len(_a)>4 else 12;sys.argv=[_a[0],_a[1],_a[2]]
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'scenes.py')).read())
def sleeve(p,ax,m,r=.33,h=.5):return cyl(r,h,p,m,ax,.03)
reset();M.clear();MARK.clear();mats()
w=pbr('wall','#2a63bd','#2459ae',.5,.62,nscale=.35,bump=.012,bscale=9,wob=.02,wscale=.5)
box((60,.4,60),(0,.2,0),w,0)
c=M['copper'];br=M['brass'];y=-1.05;R=.27;X=-1.0;Z=-1.15;top=2.55;GX=2.15
# mains up, stopcock, then across to the gauge
tube([(X,y,-14),(X,y,Z-1)],R,c);tube(rnd([(X,y,Z+1),(X,y,top),(GX+9,y,top)],.6,14),R,c)
for d,ax in(((0,0,-.95),'z'),((.95,0,0),'x')):sleeve((X+d[0],y,top+d[2]),ax,c,.33,.55)
for d,ax in(((0,0,-1.27),'z'),((1.27,0,0),'x')):sleeve((X+d[0],y,top+d[2]),ax,M['steel'],.30,.1)
# compression joint where it lets go
JX=.95
hexnut(.47,.42,(JX-.42,y,top),br,'x');hexnut(.47,.42,(JX+.42,y,top),br,'x');cyl(.36,.5,(JX,y,top),br,'x',.03)
MARK['leak']=Vector((JX-.17,y-.36,top+.12))
# gauge on a tee
sleeve((GX+.35,y,top),'x',c,.35,1.2);cyl(.2,.9,(GX+.35,y,top+.55),br,'z');hexnut(.33,.3,(GX+.35,y,top+.85),br,'z')
# stopcock body, cast in one piece
body=cast([cyl(.44,1.5,(X,y,Z),br,'z',.12),ball(.62,(X,y-.02,Z),br,(1,1,.92)),cyl(.42,.9,(X,y-.6,Z),br,'y',.06)],br,.035,10)
for s in(-1,1):hexnut(.52,.42,(X,y,Z+s*.95),br,'z');cyl(.36,.12,(X,y,Z+s*1.2),br,'z')
hexnut(.5,.36,(X,y-1.02,Z),br,'y');hexnut(.3,.3,(X,y-1.34,Z),br,'y');cyl(.12,.7,(X,y-1.6,Z),br,'y')
# crosshead handle
hy=y-1.98
parts=[cyl(.34,.44,(0,0,0),br,'y',.08)]
for k in range(4):
    a=k*math.pi/2;d=Vector((math.cos(a),0,math.sin(a)))
    parts.append(taper([d*.15,d*.65,d*1.15,d*1.42],[.22,.17,.185,.22],br));parts.append(ball(.26,tuple(d*1.46),br))
C.view_layer.update();H=cast(parts,br,.03,8)
cap=cyl(.2,.08,(0,-.24,0),M['blue'],'y',.03);cap.parent=H;H.location=(X,hy,Z)
MARK['hub']=Vector((X,hy,Z));MARK['rim']=Vector((X+1.72,hy,Z))
# gauge
G=Vector((GX+.35,y-.18,top+2.3));face=pbr('face','#f7f6f1',None,.35,.4);k=pbr('ink','#20262e',None,.5)
cyl(1.5,.62,(G.x,G.y+.1,G.z),br,'y',.08,128);cyl(1.36,.06,(G.x,G.y-.215,G.z),face,'y',.01,128)
tube([(G.x+1.43*math.cos(a),G.y-.24,G.z+1.43*math.sin(a)) for a in [2*math.pi*i/160 for i in range(160)]],.1,br,True)
FY=G.y-.25
def text(s,size,loc,m):
    cu=bpy.data.curves.new('x','FONT');cu.body=s;cu.size=size;cu.align_x='CENTER';cu.align_y='CENTER';cu.extrude=.001
    try:cu.font=bpy.data.fonts.load(os.path.join(D,'frank.ttf'),check_existing=True)
    except Exception:pass
    o=link(bpy.data.objects.new('x',cu),m);o.location=loc;o.rotation_euler=(math.pi/2,0,0);return o
for i in range(31):
    a=math.radians(225-i*9);big=i%5==0;l=.2 if big else .1;r=1.2
    box((.045 if big else .02,.006,l),(G.x+(r-l/2)*math.cos(a),FY,G.z+(r-l/2)*math.sin(a)),k,0,1,(0,-a+math.pi/2,0))
    if big:text(str(i//5),.27,(G.x+.8*math.cos(a),FY,G.z+.8*math.sin(a)),k)
text('bar',.2,(G.x,FY,G.z-.62),k)
MARK['gauge']=Vector((G.x,FY-.03,G.z));MARK['grim']=Vector((G.x+1.0,FY-.03,G.z))
# clips
for z in(-5.2,):
    cyl(.4,.16,(X,y,z),br,'z',.03);cyl(.14,1,(X,y+.5,z),br,'y')
cyl(.4,.16,(5.6,y,top),br,'x',.03)
world('apartment',.07,120,(.8,.9,1.1))
area((8,-9,8),(0,0,1),2.0,2.0,900,LAMP);area((-9,-13,5),(0,0,0),5,8,620,(.62,.78,1));area((1,-15,-7),(0,0,0),6,3,160,(1,.86,.7));area((-2,-1.2,9),(1,0,2),3,.6,90,LAMP,vis=False)
camera((-2.1,-24,3.6),(.72,0,1.28),40 if MODE=='wide' else 80,(X,hy+.7,Z),.9,(-.25,0) if MODE=='wide' else (0,0),(20,11) if MODE=='wide' else (10,11));settings(.55)
C.view_layer.update();s=C.scene;cam=s.camera
for n in MARK:
    q=w2c(s,cam,MARK[n]);print('MARK',n,round(q.x,5),round(1-q.y,5),flush=True)
OUT=os.environ.get('OUT','stop');os.makedirs(os.path.join(D,OUT),exist_ok=True)
if MODE!='frames':
    s.render.filepath=f'{D}/{OUT}/{MODE}.png';bpy.ops.render.render(write_still=True)
else:
    a=w2c(s,cam,MARK['hub']+Vector((-2.05,0,1.95)));b=w2c(s,cam,MARK['hub']+Vector((2.05,0,-2.3)))
    s.render.use_border=True;s.render.use_crop_to_border=True;s.render.border_min_x=a.x;s.render.border_max_x=b.x;s.render.border_min_y=b.y;s.render.border_max_y=a.y
    print('REGION',round(a.x,5),round(1-a.y,5),round(b.x-a.x,5),round(a.y-b.y,5),flush=True)
    for i in range(N):
        H.rotation_euler=(0,math.radians(90*i/N),0);s.render.filepath=f'{D}/{OUT}/f{i:02d}.png';bpy.ops.render.render(write_still=True)
print('STOPDONE',flush=True)
