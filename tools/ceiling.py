"""The bare ceiling the stain grows on. python ceiling.py 1040 28  -> assets/img/ceiling.webp"""
import os,sys
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'scenes.py')).read())
reset();M.clear();mats()
w=pbr('ceil','#e9e6de','#e2ded4',.75,.85,nscale=.3,bump=.01,bscale=7,wob=.03,wscale=.4)
# ceiling seen from below, laid flat in xz, camera looking along +y
box((40,.4,40),(0,.2,0),w,0)
wall=paint('#3f6f9e','#3b6997',.7);cv=pbr('cv','#f2f0ea',None,.5,.6)
def cove(horiz,at):
    pr=[(0,-.9),(.05,-.9),(.1,-.78),(.16,-.72),(.3,-.6),(.52,-.42),(.7,-.22),(.78,-.12),(.9,-.08),(.9,0)]
    L=40;vs=[];fs=[]
    for s in(-L/2,L/2):
        for d,h in pr:vs.append((s,h,at-d) if horiz else (-at+d,h,s))
    n=len(pr)
    for i in range(n-1):fs.append((i,i+1,n+i+1,n+i))
    me=bpy.data.meshes.new('c');me.from_pydata(vs,[],fs);o=link(bpy.data.objects.new('c',me),cv);smooth(o)
cove(True,3.75);cove(False,5.2)
box((40,8,.3),(0,-4,3.9),wall,0);box((.3,8,40),(-5.35,-4,0),wall,0)
world('apartment',.14,60,(1,.98,.95))
panes((10,-3.4,-3),(-1,0,1.5),3,4,2,3,130,DAY);area((2,-14,-6),(0,0,1),10,7,110,(.93,.96,1))
shade=pbr('shade','#f3e6cf','#eadabd',.8,.9,nscale=6,bump=.01,bscale=40)
SX,SZ=-2.85,-2.2
def ylathe(prof,m,n=96):
    o=lathe(prof,(0,0,0),m,axis='y',n=n);o.location=(SX,0,SZ);return o
vs=[];fs=[];n=128;pr=[(1.0,4.9),(1.55,6.6),(1.51,6.6),(.96,4.9)]
for r,h in pr:
    for i in range(n):vs.append((SX+r*math.cos(2*math.pi*i/n),-h,SZ+r*math.sin(2*math.pi*i/n)))
for j in range(3):
    for i in range(n):fs.append((j*n+i,j*n+(i+1)%n,j*n+n+(i+1)%n,j*n+n+i))
me=bpy.data.meshes.new('s');me.from_pydata(vs,[],fs);smooth(link(bpy.data.objects.new('s',me),shade))
ylathe([(.55,.02),(.55,.18),(.42,.3),(.12,.36),(.05,.37)],cv)
cyl(.045,4.6,(SX,-2.6,SZ),cv,axis='y')
gl=pbr('gl','#ffe2b0',None,.4,emit='#ffcf8a',estr=9)
ball(.36,(SX,-5.9,SZ),gl);cyl(.16,.5,(SX,-5.4,SZ),cv,axis='y')
bulb((SX,-6.35,SZ),160,(1,.7,.4),.3);bulb((SX,-4.4,SZ),900,(1,.72,.42),.5)
camera((0,-22,0),(0,0.001,0),82,(0,0,0),8,(0,0),(13,10));settings(.75)
C.scene.render.filepath=D+'/ceiling.png';bpy.ops.render.render(write_still=True);print('DONE')
