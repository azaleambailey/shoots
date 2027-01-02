"""The contact sheet frames (each full photo printed in twelve edits) and the big daylight portraits.
Same working folder as isis_riso.py. usage: python isis_edits.py OUTDIR [frames] [light names...]"""
import sys,os,numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as nd
from multiprocessing import Pool
from isis_riso import load,crop,size,half,screen,key,grain,grid,ss,rz,save,BOX
OUT=sys.argv[1]; W,H=480,720
def tone(n):
    """the whole photo, wall and all, never cropped"""
    g=np.asarray(Image.open(n+'.png').convert('L').resize((W,H),Image.LANCZOS))/255.; a=rz(np.asarray(Image.open(n+'-m.png'))/255.,W,H)
    lo,hi=np.percentile(g,[1,99.3]); g=np.clip((g-lo)/(hi-lo),0,1)**.72; return np.clip(g+.5*(g-nd.gaussian_filter(g,8)),0,1),np.clip(a,0,1)
def edits(n):
    g,a=tone(n); k=key(a); t=np.clip(1.03-g,0,1); yy,xx=grid(H,W); E={}
    lines=lambda t,p,ang:np.clip((t-.5-.47*np.cos(2*np.pi*(xx*np.sin(np.deg2rad(ang))+yy*np.cos(np.deg2rad(ang)))/p))*p*.45+.5,0,1)
    E['print']=screen(t,45,4); E['negative']=1-screen(np.clip(1.02-t,0,1)*-1+1,45,4) if 0 else screen(np.clip(g*.97+.02,0,1),45,4)
    E['copy']=np.clip((.40-nd.gaussian_filter(g,.8))*9+.5,0,1); E['coarse']=screen(nd.gaussian_filter(t,2),45,9)
    E['lines']=lines(nd.gaussian_filter(t,.8),6,0); E['slant']=lines(nd.gaussian_filter(t,.8),6,38)
    E['blackout']=np.maximum(screen(t,45,4)*k,1-k); E['cutout']=half(np.where(a>.02,g,1),a,4)
    d=nd.gaussian_filter(g,1.1)-.985*nd.gaussian_filter(g,2.4); E['drawing']=np.clip((.004-d)*55,0,1)
    E['solar']=screen(np.clip(1-abs(g-.42)*2.1,0,1),45,4)
    E['ghost']=np.maximum(screen(t*.95,45,4),np.roll(screen(np.where(a>.1,t,0)*.5,75,4),(-14,52),(0,1)))
    E['ground']=np.maximum(k*screen(t*.8,45,4),(1-k)*screen(np.full((H,W),.5),20,11))
    for i,(e,p) in enumerate(E.items()): 
        p=grain(p,i); q=(np.round(np.clip(p,0,1)*5)/5*255).astype('uint8'); im=Image.new('RGBA',(W,H),(20,20,20,0)); im.putalpha(Image.fromarray(q)); im.save(f'{OUT}/f-{n}-{e}.webp',quality=60,alpha_quality=100,method=5,exact=True)
    return n
NF=16
def panes(W,H,yy,xx,i):
    """light through a window: two by three panes, leaning, drifting to the right"""
    u=(xx+.35*yy)/W-(-.55+1.75*i/NF); v=(yy-.10*xx)/H; m=ss(0,.02,u)*ss(.62,.6,u)*ss(.04,.06,v)*ss(.80,.78,v)
    m*=1-ss(.30,.305,u)*ss(.335,.33,u); m*=1-ss(.38,.385,v)*ss(.41,.405,v); return nd.gaussian_filter(m,6)
def L_day():
    g,a=size(crop('stand',(130,90,1010,1290),.5),1180); H,W=g.shape; yy,xx=grid(H,W); F=[]
    for i in range(NF):
        c=W*(.5+.6*np.sin(2*np.pi*i/NF)); l=.8+.5*np.exp(-((xx-c)**2+.5*(yy-H*.36)**2)/(2*(W*.3)**2)); F.append(grain(half(np.clip(g*l,0,1),a,4.8),i))
    save('day',F,150)
def L_window():
    g,a=size(crop('stand',(130,90,1010,1290),.5),1180); H,W=g.shape; yy,xx=grid(H,W); B=[];C=[]
    for i in range(NF):
        m=panes(W,H,yy,xx,i); B.append(grain(half(np.clip(g*(.8+.45*m),0,1),a,4.8)*1.,i)); C.append(screen(np.clip((g-.42)*1.5,0,1)*(.25+.95*m),45,4.8,ox=4.8)*key(a)*(1-B[-1]))
    L=[]
    for b,c in zip(B,C):
        al=np.maximum(b,c); v=np.where(c>b,255,20).astype('uint8'); q=(np.round(al*5)/5*255).astype('uint8'); L.append(Image.merge('RGBA',[Image.fromarray(x) for x in (v,v,v,q)]))
    for nm,x in(('window',{'save_all':True,'append_images':L[1:],'duration':170,'loop':0}),('window-still',{})): (L[0] if x else L[6]).save(f'{OUT}/{nm}.webp',quality=70,alpha_quality=100,method=4,**x)
    print('window',L[0].size,os.path.getsize(f'{OUT}/window.webp')//1024)
def L_sunprint():
    g,a=size(crop('stand',(130,90,1010,1290),.5),1180); H,W=g.shape; yy,xx=grid(H,W); F=[]; foot=ss(H,H*.8,yy)
    for i in range(NF):
        c=W*(.5+.6*np.sin(2*np.pi*i/NF)); l=.78+.42*np.exp(-((xx-c)**2+.5*(yy-H*.36)**2)/(2*(W*.3)**2)); F.append(grain(screen(np.clip((g*.92+.06)*l,0,1)*foot,45,4.8)*key(a),i))
    save('sunprint',F,150,ink=(255,255,255))
def L_three():
    """a band of light crosses and leaves the next photo behind it"""
    bx={'chair':(330,420,1130,1510),'rope':(290,290,1090,1380),'stand':(150,90,950,1180)}; P=[size(crop(n,b,.47),1180) for n,b in bx.items()]; H,W=P[0][0].shape; yy,xx=grid(H,W); F=[];D=[]
    A=[half(g,a,4.8) for g,a in P]
    for k in range(3):
        o,n=A[k-1],A[k]
        for i in range(7):
            e=(i+1)/8*(W+500)-250; x=xx+.25*(yy-H/2); w=np.clip((e-x)/6,0,1); band=np.exp(-((x-e)/70)**2); F.append(grain((n*w+o*(1-w))*(1-.9*band),k*9+i)); D.append(90)
        F.append(grain(n,k*9+7)); D.append(1500)
    save('crossing',F,D,still=7)
def L_solid():
    """the same crossing with white paper inside her outline, so that lettering can stand behind her"""
    bx={'chair':(330,420,1130,1510),'rope':(290,290,1090,1380),'stand':(150,90,950,1180)}; P=[size(crop(n,b,.47),1180) for n,b in bx.items()]; H,W=P[0][0].shape; yy,xx=grid(H,W); L=[];D=[]
    A=[half(g,a,4.8) for g,a in P]; K=[key(a) for g,a in P]
    for k in range(3):
        for i in range(8):
            if i<7: e=(i+1)/8*(W+500)-250; x=xx+.25*(yy-H/2); w=np.clip((e-x)/6,0,1); band=1-.9*np.exp(-((x-e)/70)**2)
            else: w=1; band=1
            ink=grain((A[k]*w+A[k-1]*(1-w))*band,k*9+i); m=np.maximum(K[k]*w+K[k-1]*(1-w),ink)
            v=255-235*np.clip(ink/np.maximum(m,.01),0,1); q=lambda z:(np.round(z*5)/5*255).astype('uint8'); L.append(Image.merge('LA',[Image.fromarray((np.round((v-20)/47)*47+20).clip(20,255).astype('uint8')),Image.fromarray(q(m))]).convert('RGBA')); D.append(90 if i<7 else 1500)
    o=dict(lossless=True,quality=60,method=4); L[0].save(f'{OUT}/crossing-solid.webp',save_all=True,append_images=L[1:],duration=D,loop=0,**o); L[7].save(f'{OUT}/crossing-solid-still.webp',**o); print('solid',os.path.getsize(f'{OUT}/crossing-solid.webp')//1024)
def solid(ink,m):
    v=255-235*np.clip(ink/np.maximum(m,.01),0,1); return Image.merge('LA',[Image.fromarray((np.round((v-20)/47)*47+20).clip(20,255).astype('uint8')),Image.fromarray((np.round(m*5)/5*255).astype('uint8'))]).convert('RGBA')
def one(out,photo,box,med,tall,fix=None):
    """one pose: a bar of light crosses and she is printed again with the dots at another angle"""
    g,a=size(crop(photo,box,med),tall); g=fix(g,a) if fix else g; H,W=g.shape; yy,xx=grid(H,W); K=key(a); V=[half(g,a,4.8),half(g,a,4.8,75)]; L=[];D=[]
    for k in range(2):
        for i in range(8):
            if i<7: e=(i+1)/8*(W+500)-250; x=xx+.25*(yy-H/2); w=np.clip((e-x)/6,0,1); band=1-.9*np.exp(-((x-e)/70)**2)
            else: w=band=1
            ink=grain((V[k]*w+V[k-1]*(1-w))*band,k*9+i); L.append(solid(ink,np.maximum(K,ink))); D.append(90 if i<7 else 2200)
    o=dict(lossless=True,quality=60,method=4); L[0].save(f'{OUT}/{out}.webp',save_all=True,append_images=L[1:],duration=D,loop=0,**o); L[7].save(f'{OUT}/{out}-still.webp',**o); print(out,L[0].size,os.path.getsize(f'{OUT}/{out}.webp')//1024)
def L_perch(): one('perch','perch',(150,300,1470,2400),.45,1280)  # DSC_0501, head in her hand
def blob(pts,shape,soft):
    im=Image.new('L',shape[::-1]); ImageDraw.Draw(im).polygon(pts,fill=255); return nd.gaussian_filter(np.asarray(im)/255.,soft)
def lit(g,a):
    """light on her face, and pale jeans against a solid black shirt"""
    H,W=g.shape; c=np.asarray(Image.open('perch.png').convert('RGB').crop((150,300,1470,2400)).resize((W,H),Image.LANCZOS))/255.; r,b=c[...,0],c[...,2]; L=c.mean(2); yy,xx=grid(H,W); G=nd.gaussian_filter
    skin=np.clip((G(r-b,1.5)-.035)/.05,0,1)
    face=blob([(188,178),(215,120),(270,92),(330,100),(372,150),(392,230),(388,300),(345,362),(295,380),(245,350),(205,290),(186,230)],(H,W),7)*skin
    low=G(g*face,26)/(G(face,26)+1e-3); f=np.clip(g+.62*(.80-low),0,1); f=np.clip(f+.35*(f-G(f,5)),0,1); g=g*(1-face)+f*face
    cool=(G(b-r,2)/(G(L,2)+.03)>.10)&(yy>600)&(yy<1030)&(a>.5); cool=nd.binary_closing(cool,iterations=5); l,n=nd.label(cool); z=nd.sum(cool,l,range(1,n+1)); cool=nd.binary_fill_holes(np.isin(l,1+np.flatnonzero(z>1500)))
    j=G(cool.astype(float),1.2); base=G(L,1); t=np.clip(base/.62,0,1)**.62; t=np.clip(.16+.92*t+1.6*(L-G(L,7)),0,1); g=g*(1-j)+t*j
    shirt=(G(L,1.5)<.11)&(abs(G(r-b,2))<.03)&(yy>335)&(yy<870)&~cool&(xx>270); shirt=nd.binary_opening(shirt,iterations=3); q=G(shirt.astype(float),1.2); g=g*(1-q)
    if os.environ.get('SHOW'): Image.fromarray((np.dstack([face,j,q])*255).astype('uint8')).save('masks.png')
    return g
def L_light(): one('perch-light','perch',(150,300,1470,2400),.45,1280,lit)  # DSC_0501 with a brighter face and jeans
def L_pose(): one('chair-solid','chair',(330,420,1130,1510),.47,1180)
def L_frame():
    g0=np.asarray(Image.open('stand.png').convert('L').resize((880,1320),Image.LANCZOS))/255.; lo,hi=np.percentile(g0,[1,99.3]); g=np.clip((g0-lo)/(hi-lo),0,1)**.72; g=np.clip(g+.5*(g-nd.gaussian_filter(g,14)),0,1); H,W=g.shape; yy,xx=grid(H,W); F=[]
    for i in range(12):
        c=W*(.5+.65*np.sin(2*np.pi*i/12)); l=.72+.42*np.exp(-((xx+.3*yy-.15*H-c)**2)/(2*(W*.22)**2)); F.append(grain(screen(np.clip(1.03-g*l,0,1),45,5.2),3))
    save('frame',F,190)
def go(x): return edits(x) if x in BOX else globals()['L_'+x]()
if __name__=='__main__':
    with Pool(4) as q: q.map(go,sys.argv[2:] or ['window','frame','day','sunprint','three']+list(BOX),chunksize=1)
