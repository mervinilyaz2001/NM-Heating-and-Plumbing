"""The falling drop: 13 small frames laid over the hero picture. VIEW=wide|tall python drop.py WIDTH SAMPLES (writes to drops/)"""
import sys,os
W0,S0=sys.argv[1],sys.argv[2];sys.argv=[sys.argv[0],W0,S0]
__file__=os.path.join(os.path.dirname(os.path.abspath(__file__)),'scenes.py');exec(open(__file__).read())
reset();M.clear();MARK.clear();mats();drip(0);C.view_layer.update();s=C.scene;p=MARK['spout'];cam=s.camera
a=w2c(s,cam,p+Vector((-.3,0,.12)));b=w2c(s,cam,p+Vector((.3,0,-1.62)))
s.render.use_border=True;s.render.use_crop_to_border=True;s.render.border_min_x=a.x;s.render.border_max_x=b.x;s.render.border_min_y=b.y;s.render.border_max_y=a.y
print('REGION',VIEW,round(a.x,5),round(1-a.y,5),round(b.x-a.x,5),round(a.y-b.y,5),flush=True)
F=[('h',v) for v in(0,.15,.35,.55,.75,.92,1.08)]+[('f',t) for t in(.022,.05,.078,.106,.134,.162)]
for i,(k,v) in enumerate(F):
    o=None
    if k=='h' and v:o=pendant((p.x,p.y,p.z+.03),.1+.05*min(1,v),v)
    if k=='f':
        z=.32+49*v*v;st=1.05+98*v*.010/.15;o=ball(.135,(p.x,p.y,p.z-z),M['water'],(1/st**.25,1/st**.25,st))
    s.render.filepath=f'{D}/drops/{VIEW}-{i:02d}.png';bpy.ops.render.render(write_still=True)
    if o:bpy.data.objects.remove(o)
print('DROPSDONE',VIEW,flush=True)
