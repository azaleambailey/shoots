"""Black and white riso prints of Isis, as looping WebPs with a clear background.
Needs {chair,rope,stand}.png (photos/portraiture/isis: isis_chair-3, DSC_0977-2, DSC_0664-2) and the -m.png masks here, in the working folder.
usage: python isis_riso.py OUTDIR [names...]"""
import numpy as np,sys,os
from PIL import Image
from scipy import ndimage as nd
from multiprocessing import Pool
ss=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
def grid(H,W): return np.mgrid[:H,:W].astype(np.float32)
def screen(t,ang,cell,ox=0,oy=0):
    yy,xx=grid(*t.shape); xx=xx+ox; yy=yy+oy; a=np.deg2rad(ang)
    u=(xx*np.cos(a)+yy*np.sin(a))*np.pi/cell; v=(-xx*np.sin(a)+yy*np.cos(a))*np.pi/cell
    s=.5+.25*(np.cos(2*u)+np.cos(2*v)); return np.clip((t-(1-s)*.94-.03)*cell*1.1+.5,0,1)
def rz(v,w,h): return np.asarray(Image.fromarray(v.astype(np.float32)).resize((w,h),Image.LANCZOS))
def load(n,med=.43):
    g=np.asarray(Image.open(n+'.png').convert('L'))/255.; a=np.clip((np.asarray(Image.open(n+'-m.png'))/255.-.12)/.76,0,1)
    l,k=nd.label(a>.25); z=nd.sum(a>.25,l,range(1,k+1)); a=a*nd.binary_dilation(np.isin(l,1+np.flatnonzero(z>.02*z.max())),iterations=3)
    if n=='stand': a[1925:]=0                      # the photo's own lower edge
    solid=nd.binary_erosion(a>.97,iterations=3); d,i=nd.distance_transform_edt(~solid,return_indices=True); w=np.clip(d/3,0,1); g=g*(1-w)+g[tuple(i)]*w
    s=g[a>.9]; lo,hi=np.percentile(s,[2,99]); g=np.clip((g-lo)/(hi-lo),0,1)
    m=np.median(g[(a>.9)&(g>.12)]); g=g**np.clip(np.log(med)/np.log(m),.45,1.1)
    return g,a
def crop(n,box,med=.43):
    g,a=load(n,med); x0,y0,x1,y1=box; return g[y0:y1,x0:x1],a[y0:y1,x0:x1]
def size(p,h):
    g,a=p; w=round(g.shape[1]*h/g.shape[0]); g=rz(g,w,h); a=np.clip(rz(a,w,h),0,1); g=np.where(a>.02,g,1)
    return np.clip(g+.45*(g-nd.gaussian_filter(g,h/70)),0,1),a
def pad(p,H,W,x,y):
    g,a=p; G=np.ones((H,W),np.float32); A=np.zeros((H,W),np.float32)
    y0,x0=max(y,0),max(x,0); y1,x1=min(y+g.shape[0],H),min(x+g.shape[1],W)
    G[y0:y1,x0:x1]=g[y0-y:y1-y,x0-x:x1-x]; A[y0:y1,x0:x1]=a[y0-y:y1-y,x0-x:x1-x]; return G,A
def key(a): return np.clip((a-.5)*3+.5,0,1)
def half(g,a,cell,ang=45,lo=.07,ox=0,oy=0):
    t=np.clip(1.05-g*1.08,lo,1); t=np.where(t>.88,1,t); return screen(t,ang,cell,ox,oy)*key(a)
def grain(p,seed):
    r=np.random.default_rng(seed); f=nd.gaussian_filter(r.normal(0,1,p.shape).astype(np.float32),.9); f/=f.std()
    b=nd.zoom(nd.gaussian_filter(r.normal(0,1,(p.shape[0]//6+1,p.shape[1]//6+1)),3),6,order=1)[:p.shape[0],:p.shape[1]]; b/=b.std()
    return p*np.clip(.95+.05*f+.03*b,0,1)*(1-.85*np.clip((f+.35*b-2.9)*3,0,1))
def edge(n,W,amp=40): return nd.gaussian_filter1d(np.random.default_rng(n).normal(0,1,W),14)*amp
OUT=sys.argv[1]
def save(name,F,ms,ink=(20,20,20),still=0):
    L=[]
    for p in F:
        q=(np.round(np.clip(p,0,1)*5)/5*255).astype('uint8'); im=Image.new('RGBA',q.shape[::-1],ink+(0,)); im.putalpha(Image.fromarray(q)); L.append(im)
    kw=dict(quality=60,alpha_quality=100,method=4,exact=True)
    L[0].save(f'{OUT}/{name}.webp',save_all=True,append_images=L[1:],duration=ms,loop=0,**kw); L[still].save(f'{OUT}/{name}-still.webp',**kw)
    print(name,L[0].size,len(L),os.path.getsize(f'{OUT}/{name}.webp')//1024,'KB',flush=True)
BOX={'chair':(170,440,1270,2000),'rope':(40,310,1120,1950),'stand':(90,110,1010,1925)}

def pose(n,h=1300,cell=5.2,N=6):
    """one pose, reprinted: every pass lands a little differently"""
    g,a=size(crop(n,BOX[n]),h); H,W=h+24,g.shape[1]+24; F=[]
    for i in range(N):
        r=np.random.default_rng(60+i); x,y=r.integers(6,19,2); G,A=pad((g,a),H,W,int(x),int(y) if n!='stand' else 24)
        F.append(grain(half(G,A,cell,45,ox=i*1.7),i))
    return F
def f_chair(): save('pose-chair',pose('chair'),150)
def f_rope(): save('pose-rope',pose('rope'),150)
def f_stand(): save('pose-stand',pose('stand'),150)

def f_three():
    """the three photos, each rolled down over the last"""
    H,W=1340,1000; P=[]
    for n in BOX:
        g,a=size(crop(n,BOX[n]),1300 if n!='rope' else 1240); P.append(pad((g,a),H,W,(W-g.shape[1])//2,H-g.shape[0]-(0 if n=='stand' else 12)))
    yy,_=grid(H,W); F=[];D=[]
    for k in range(3):
        o,n=P[k-1],P[k]
        for i in range(5):
            e=(i+1)/5; w=np.clip((e*(H+120)-60-yy+edge(k*9+i,W))/9,0,1)
            F.append(grain(half(*n,5.2)*w+half(*o,5.2)*(1-w),k*20+i)); D.append(95)
        for i in range(5): 
            j=[9,0,1,-1,0][i]; F.append(grain(np.roll(half(*n,5.2,ox=i),(j if n is not P[2] else 0,i%2*2),(0,1)),k*20+9+i)); D.append(190)
    save('three',F,D,still=7)

def f_sundial():
    """sitting still while the light goes round: her shadow swings across the floor"""
    H,W=1180,2500; h=1000; g,a=size(crop('chair',BOX['chair'],.47),h); G,A=pad((g,a),H,W,10,60); base=60+h-25
    yy,xx=grid(H,W); S=nd.gaussian_filter(A,3); F=[]; N=18; K=key(A); cx=10+g.shape[1]/2
    for i in range(N):
        t=i/(N-1); sk=.15+2.05*ss(0,1,t); sq=.34-.2*t          # how far sideways, how flat
        d=(base-yy)/sq; sh=nd.map_coordinates(S,[base-d,xx-sk*d],order=1)*(d>=0)*np.clip(1.05-d/1250,0,1)
        sh*=ss(0,.12,t+.03)*ss(0,.16,1.02-t); s=screen(np.clip(sh*.8,0,1),45,6.5)*(sh>.02)*(1-K)
        F.append(grain(np.maximum(half(G,A,4.6,ox=i*1.3),s),i))
    save('sundial',F,[170]*N,still=12)

def f_strips():
    """cut into bands that slide apart and find each other again"""
    H,W=1340,1160; g,a=size(crop('rope',BOX['rope']),1290); P=pad((g,a),H,W,(W-g.shape[1])//2,26); r=np.random.default_rng(5)
    cuts=np.cumsum([0]+list(r.integers(70,175,16))); cuts=cuts[cuts<H]; cuts=np.append(cuts,H); off=r.uniform(-1,1,len(cuts)); off=np.sign(off)*(.35+.65*abs(off))*150; off[1::2]=abs(off[1::2]); off[::2]=-abs(off[::2])
    A=half(*P,5.2); B=half(*P,10,75)*.999; F=[];D=[]
    seq=[0,0,.08,.35,.75,1,1,1,.8,.4,.1]
    for i,e in enumerate(seq):
        p=np.zeros((H,W),np.float32)
        for j in range(len(cuts)-1):
            y0,y1=cuts[j],cuts[j+1]; src=B if (j%3==1 and e>.3) else A; gap=int(5*e); s=int(off[j]*e); row=nd.shift(src[y0:y1],(0,s),order=0); p[y0:max(y1-gap,y0)]=row[:max(y1-gap,y0)-y0]
        F.append(grain(p,i)); D.append(260 if e in(0,1) else 120)
    save('strips',F,D,still=5)

def f_sway():
    """holding the rope, breathing"""
    g,a=size(crop('rope',BOX['rope']),1180); H,W=1210,g.shape[1]+60; G,A=pad((g,a),H,W,30,20); yy,xx=grid(H,W); F=[]
    for i in range(10):
        t=2*np.pi*i/10; k=ss(1150,100,yy); dx=k*9*np.sin(t); dy=k*4*np.cos(t)
        g2,a2=(nd.map_coordinates(v,[yy+dy,xx+dx],order=1,mode='nearest') for v in (G,A)); F.append(grain(half(g2,a2,4.8),i))
    save('sway',F,140)

def f_contact():
    """a contact sheet, each frame exposed in turn"""
    C=[('chair',(430,420,1010,1290)),('chair',(520,440,880,980)),('chair',(200,960,780,1830)),
       ('rope',(290,320,870,1190)),('rope',(370,330,770,930)),('rope',(430,700,1010,1570)),
       ('stand',(200,110,780,980)),('stand',(260,120,680,750)),('stand',(150,1000,730,1870)),
       ('chair',(170,440,1270,2000)),('rope',(40,310,1120,1930)),('stand',(90,110,1010,1490))]
    w,h,gp=240,360,15; H,W=4*h+5*gp,3*w+4*gp; T=[]
    for n,b in C:
        g,a=load(n); x0,y0,x1,y1=b; g=g[y0:y1,x0:x1]; a=a[y0:y1,x0:x1]; s=min(w/(x1-x0),h/(y1-y0)) if n!='x' else 1; s=max(w/(x1-x0),h/(y1-y0)) if (x1-x0)/(y1-y0)>.6 else s
        hh=round((y1-y0)*s); g,a=size((g,a),hh); T.append(pad((g,a),h,w,(w-g.shape[1])//2,(h-hh)//2 if n!='stand' else h-hh))
    F=[]
    for i in range(12):
        p=np.ones((H,W),np.float32)
        for j,(g,a) in enumerate(T):
            y=gp+j//3*(h+gp); x=gp+j%3*(w+gp); neg=j in(i,(i+5)%12,(i+6)%12)
            t=half(g,a,4,ox=i); t=(1-screen(np.clip(1-g*.95,.05,1)*a+.12*(1-a),45,4)) if neg else t; p[y:y+h,x:x+w]=t
        F.append(grain(p,i))
    save('contact',F,220)

def f_lamp():
    """white ink on black: a lamp goes slowly past her face"""
    g,a=crop('stand',(130,90,1010,1290),.5); H=1260; g,a=size((g,a),H); W=g.shape[1]; yy,xx=grid(H,W); F=[]; N=16
    foot=ss(H,H*.72,yy)
    for i in range(N):
        c=W*(.5+.55*np.sin(2*np.pi*i/N)); l=.58+.7*np.exp(-((xx-c)**2+(yy-H*.36)**2*.5)/(2*(W*.27)**2)); t=np.clip(g*1.02*l,0,1)
        t=np.where(a>.5,np.maximum(t,.05),0)*foot; F.append(grain(screen(t,45,5)*key(a),i))
    save('lamp',F,150,ink=(255,255,255),still=2)

def f_echo():
    """one print, pulled again and again a step to the side"""
    h=1000; g,a=size(crop('chair',BOX['chair'],.47),h); st=190; n=5; H,W=h+20,g.shape[1]+st*(n-1)+30; F=[];D=[]
    seq=[1,2,3,4,5,5,5,4,3,2,1,1]
    for i,m in enumerate(seq):
        p=np.zeros((H,W),np.float32)
        for k in range(m-1,-1,-1):                            # farthest first, the full print last and on top
            G,A=pad((g,a),H,W,8+k*st,14); K=key(A); lt=1-.2*k; p=p*(1-K)+screen(np.clip((1.05-G*1.08)*lt,.05,1),45+k*12,4.8)*K
        F.append(grain(p,i)); D.append(360 if m in(1,5) else 170)
    save('echo',F,D,still=5)

def f_dots():
    """dots the size of coins shrink until they turn into her"""
    g,a=size(crop('rope',(240,300,1010,1400),.47),1300); H,W=1320,g.shape[1]+20; G,A=pad((g,a),H,W,10,20); foot=ss(H,H*.86,grid(H,W)[0]); F=[];D=[]
    for i,c in enumerate([64,46,33,24,17,12,8.5,6,5,5,5,5,7.5,12,20,36]):
        s=c/3.2 if c>7 else 0; g2=nd.gaussian_filter(G,s) if s else G; a2=nd.gaussian_filter(A,s) if s else A
        t=np.clip(1.05-g2*1.08,.07,1); t=np.where((t>.88)&(c<14),1,t)*(np.clip(a2*1.1,0,1) if s else 1); k=1 if c>14 else key(A); F.append(grain(screen(t*foot,45,c)*k,i)); D.append(260 if c==5 else 120)
    save('dots',F,D,still=9)
JOBS={k[2:]:v for k,v in list(globals().items()) if k.startswith('f_')}
def run(n): JOBS[n]()
if __name__=='__main__':
    with Pool(4) as q: q.map(run,sys.argv[2:] or list(JOBS),chunksize=1)
