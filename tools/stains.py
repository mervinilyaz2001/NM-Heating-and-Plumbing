"""Water stains for a plaster ceiling, ending in the outline of Kerry. Writes RGBA PNGs through ImageMagick."""
import numpy as np,subprocess,os,sys
O=sys.argv[1];rng=np.random.default_rng(7)
KERRY=[(-9.37,52.57),(-9.67,52.51),(-9.93,52.41),(-9.83,52.38),(-9.86,52.28),(-9.77,52.25),(-9.92,52.23),(-10.03,52.31),(-10.16,52.29),(-10.25,52.28),(-10.36,52.23),(-10.46,52.17),(-10.45,52.10),(-10.27,52.12),(-9.98,52.12),(-9.76,52.15),(-9.98,52.07),(-10.10,52.03),(-10.30,51.97),(-10.40,51.91),(-10.34,51.79),(-10.17,51.82),(-10.13,51.74),(-9.90,51.81),(-9.60,51.87),(-9.90,51.76),(-9.82,51.72),(-9.62,51.77),(-9.45,51.84),(-9.30,51.90),(-9.20,51.98),(-9.12,52.05),(-9.19,52.10),(-9.25,52.20),(-9.17,52.27),(-9.30,52.36),(-9.35,52.45),(-9.33,52.54)]
N=640
K=[(100+(x+9.79)*128,100-(y-52.145)*209) for x,y in KERRY]
def blob(r,n,j,s):
    a=np.arange(n)/n*2*np.pi;q=r*(1+j*np.sin(a*3+s)+j*.6*np.sin(a*5+s*2)+j*.4*np.sin(a*2-s));return list(zip(100+q*np.cos(a),100+q*.92*np.sin(a)))
def frac(beta,seed,lo=1):
    r=np.random.default_rng(seed);f=np.fft.fftfreq(N)*N;k=np.hypot(*np.meshgrid(f,f));k[0,0]=1;s=np.fft.fft2(r.standard_normal((N,N)))/k**beta;s[k<lo]=0;s=np.real(np.fft.ifft2(s));return (s-s.mean())/s.std()
def sdf(p):
    g=(np.arange(N)+.5)*200/N;X,Y=np.meshgrid(g,g);d=np.full((N,N),1e9);ins=np.zeros((N,N),bool)
    for (x1,y1),(x2,y2) in zip(p,p[1:]+p[:1]):
        dx,dy=x2-x1,y2-y1;t=np.clip(((X-x1)*dx+(Y-y1)*dy)/(dx*dx+dy*dy+1e-9),0,1);d=np.minimum(d,np.hypot(X-x1-t*dx,Y-y1-t*dy))
        c=(y1>Y)!=(y2>Y);ins^=c&(X<(x2-x1)*(Y-y1)/((y2-y1) if y2!=y1 else 1e-9)+x1)
    return np.where(ins,d,-d)
g=lambda d,o,w:np.exp(-((d-o)/w)**2)
for i,(p,amp,size) in enumerate([(blob(5,14,.12,1),.5,5),(blob(15,18,.1,2),.9,15),(blob(33,24,.09,5.1),1.6,33),(blob(58,30,.1,.6),2.2,58),(K,1.7,46)]):
    d=sdf(p);w1=frac(1.7,10+i,2);w2=frac(1.5,30+i,2);w3=frac(1.2,50+i,4);fine=frac(.8,70+i,10)
    e=d+amp*w1+amp*.1*fine                                   # the outer tide line
    body=1/(1+np.exp(-e/.45));a=body*(.13+.05*np.clip(w3,-1.5,1.5)*.5)
    a+=g(e,.7,.75)*.62*(.72+.22*np.clip(w2,-1.5,1.5))          # dark edge
    a+=body*np.exp(-np.clip(e,0,None)/(size*.16+1))*.24          # tea pooling at the edge
    if size>12:
        for o,s,k in((.17,.42,1),(.33,.3,2),(.52,.22,3)):       # older, smaller stains inside
            q=d-size*o+amp*1.5*frac(1.8,90+i*7+k,2);b=1/(1+np.exp(-q/.6));a+=g(q,.5,.7)*s*.6*(.7+.3*np.clip(w2,-1,1))+b*np.exp(-np.clip(q,0,None)/(size*.12+1))*.1
    a=np.clip(a*(1+.05*fine),0,.86);t=np.clip(a/.7,0,1)[...,None]
    c=np.array([176,132,74])*(1-t)+np.array([116,70,28])*t
    im=np.dstack([c,a*255]).clip(0,255).astype('uint8');subprocess.run(['convert','-size',f'{N}x{N}','-depth','8','rgba:-','-quality','76','-define','webp:method=6',f'{O}/stain-{i+1}.webp'],input=im.tobytes(),check=True)
