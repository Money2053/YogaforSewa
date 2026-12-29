import json,base64,gzip,struct,numpy as np,scipy.sparse as sp
D=json.load(open('d.json'));N,NB,T,BN=D['n'],D['nb'],D['t'],D['bones'];B=len(BN);raw=gzip.decompress(base64.b64decode(D['data']))
o=21*N*6+N*6+N*8;PQ=np.frombuffer(raw[o:o+len(D['poses'])*B*14],'<i2').reshape(-1,B,7).astype(float)
s=gzip.decompress(open('body.bin','rb').read());hl=struct.unpack('<I',s[:4])[0];H=json.loads(s[4:4+hl]);assert H['bones']==BN and H['n']==N;a=4+hl
def take(n,t):
  global a;v=np.frombuffer(s[a:a+n*np.dtype(t).itemsize],t).copy();a+=v.nbytes;return v
r0=take(N*3,'<i2');r1=take(N*3,'<i2');wi=take(N*4,'u1').reshape(-1,4);wb=take(N*4,'u1').reshape(-1,4);tri=take(T*3,'<u2');SQ=take(H['f']*B*7,'<i2')
rest=np.load('rest.npy');lid=np.load('restc.npy')-rest;lid[np.abs(lid).max(1)<.00015]=0;ref_=r0.reshape(-1,3)/18000
def norm(P,ts): q=P[...,:4]/np.linalg.norm(P[...,:4],axis=-1,keepdims=True);return q,P[...,4:]/ts
def mat(q):
  w,x,y,z=np.moveaxis(q,-1,0);return np.stack([1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y),2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-w*x),2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y)],-1).reshape(q.shape[:-1]+(3,3))
q,t=norm(PQ,16000);R=mat(q);qs,ts=norm(SQ.reshape(-1,B,7).astype(float),32000/3);Rs=mat(qs)
par={}
for n in BN:
  b,_,sd=n.rpartition('_') if n[-2:] in('_l','_r') else (n,'','');sd='_'+sd
  p={'pelvis':None,'spine_01':'pelvis','spine_02':'spine_01','spine_03':'spine_02','neck_01':'spine_03','head':'neck_01'}.get(n,0)
  if p==0: p={'clavicle':'spine_03','upperarm':'clavicle'+sd,'lowerarm':'upperarm'+sd,'hand':'lowerarm'+sd,'thigh':'pelvis','calf':'thigh'+sd,'foot':'calf'+sd,'ball':'foot'+sd}.get(b) or ('hand'+sd if b.endswith('_01') else b[:-1]+str(int(b[-1])-1)+sd)
  par[n]=BN.index(p) if p else -1
A_=np.concatenate([R,Rs]);t_=np.concatenate([t,ts]);J=np.zeros((B,3))
rb=np.array(D['rb']).reshape(B,6);print('rb head?',BN[8],rb[8])
for i,n in enumerate(BN):
  p=par[n]
  if p<0: continue
  M=(A_[:,i]-A_[:,p]).reshape(-1,3);y=(t_[:,p]-t_[:,i]).reshape(-1);reg=.02*np.eye(3);x=np.linalg.lstsq(np.r_[M,reg],np.r_[y,reg@rb[i,:3]],rcond=None)[0];J[i]=x;e=np.abs(M@x-y).max()
  if 0 and np.linalg.norm(x-rb[i,:3])>.01: print(n,x.round(3),rb[i,:3].round(3),'err',e.round(4))
J[BN.index('pelvis')]=rb[BN.index('pelvis'),:3]
sh=np.array([.0406,-.001,-.0441])
for i,n in enumerate(BN):
  k=n.split('_')[0];sd=1 if n.endswith('_l') else -1
  J[i]=rb[i,:3]+(sh*[sd,1,1] if k in('lowerarm','hand','thumb','index','middle','ring','pinky') else 0)
# weights: every finger follows its own bones only, evened out along the finger
DW=np.zeros((N,B))
for j in range(4): np.add.at(DW,(np.arange(N),wi[:,j]),wb[:,j]/255.)
fam=lambda n:n.split('_')[0]+n[-2:] if n.split('_')[0] in('index','middle','ring','pinky','thumb') else None
F=sorted({fam(n) for n in BN if fam(n)});FI=[[i for i,n in enumerate(BN) if fam(n)==f] for f in F];S=np.stack([DW[:,i].sum(1) for i in FI],1);dom=S.argmax(1);fv=(S.max(1)>.02)&(np.arange(N)<NB)
TR=tri.reshape(-1,3).astype(int);E=np.concatenate([TR[:,[0,1]],TR[:,[1,2]],TR[:,[2,0]]]);AD=sp.coo_matrix((np.ones(len(E)*2),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),shape=(N,N)).tocsr();AD.data[:]=1;dg=np.maximum(1,np.asarray(AD.sum(1)).ravel())
# the finger a vertex belongs to, by its nearest bone line
sg=[]
for f in F:
  k=[BN.index(f[:-2]+f'_0{i}'+f[-2:]) for i in(1,2,3)];P=[J[x] for x in k];P.append(P[2]+(P[2]-P[1])*.95);sg.append(P)
def dist(X,P):
  d=np.full(len(X),9.)
  for a_,b_ in zip(P,P[1:]): u=b_-a_;tt=np.clip((X-a_)@u/(u@u),0,1);d=np.minimum(d,np.linalg.norm(X-a_-tt[:,None]*u,axis=1))
  return d
DI=np.stack([dist(rest,P) for P in sg],1);near=DI.argmin(1)
for fi,ix in enumerate(FI):
  bad=fv&(near!=fi)&(S.max(1)>.5);mv=DW[np.ix_(bad,ix)]
  for k,col in enumerate(ix):
    for g in range(len(F)):
      m=bad&(near==g)&(np.array(F)[g][-2:]==F[fi][-2:]);DW[m,FI[g][k]]+=DW[m,col];DW[m,col]=0
hv=fv|(DW[:,[BN.index('hand_l'),BN.index('hand_r')]].sum(1)>.5)
for _ in range(3): DW[hv]=(.5*DW+.5*(AD@DW)/dg[:,None])[hv]
for fi,ix in enumerate(FI):   # after smoothing: no pull from a neighbour finger beyond the knuckles
  m=(S.max(1)>.6)&(near!=fi);DW[np.ix_(m,ix)]*=0
DW/=DW.sum(1,keepdims=True).clip(1e-9);ix=np.argsort(-DW,1)[:,:4];w4=np.take_along_axis(DW,ix,1);bad=DW.sum(1)<.01;w4/=w4.sum(1,keepdims=True).clip(1e-9);ix[bad]=wi[bad];w4[bad]=wb[bad]/255
# the little finger of the source body is rippled: even it out without making it thinner
for fi,f in enumerate(F):
  if not f.startswith('pinky'): continue
  k=[BN.index(f'pinky_0{i}'+f[-2:]) for i in(1,2,3)];u=J[k[2]]-J[k[1]];L=np.linalg.norm(u);u/=L;al=(rest-J[k[2]])@u;kn=(rest-J[k[0]])@u
  m=((near==fi)&(DI[:,fi]<.02)&(np.arange(N)<NB))*np.clip((kn+.012)/.012,0,1)*np.clip((.35*L-al)/(.25*L),0,1)
  for _ in range(14):
    for lam in(.62,-.60): rest=rest+(AD@rest/dg[:,None]-rest)*(m*lam)[:,None]
r1=np.round(rest*16000).astype('<i2')
def hairline(x,y): return np.interp(y,[-.125,-.095,-.07,-.052,-.042,-.03,-.012,.004,.018,.045,.09],[1.543,1.541,1.524,1.492,1.468,1.462,1.445,1.428,1.413,1.392,1.39])-np.where(y<-.05,.019*(np.abs(x)/.06)**2.4,0)
hx,hy,hz=ref_.T;sst=lambda a,b,x:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1))
ear=np.where(np.abs(hx)>.034,np.hypot((hy+.041)/.024,(hz-1.46)/.034),9.);up_=hz-hairline(hx,hy);isb=(np.arange(N)<NB)&(hz>1.38)
top_=sst(1.50,1.575,hz);front_=sst(-.02,-.085,hy)*top_;wave=.5+.5*np.sin(hx*95+hy*34+.6);wave2=.5+.5*np.sin(hx*210-hy*60)
vol=(.0042+.0062*top_+.0042*front_*(.75+.5*sst(.05,-.05,hx))+.0026*wave*top_+.0014*wave2*top_)*sst(-.001,.011,up_)*sst(1.0,1.25,ear)*isb
n0=np.zeros((N,3));f0=np.cross(rest[TR[:,1]]-rest[TR[:,0]],rest[TR[:,2]]-rest[TR[:,0]])
for k in range(3): np.add.at(n0,TR[:,k],f0)
n0/=np.linalg.norm(n0,axis=1,keepdims=True).clip(1e-12);rest=rest+(n0+np.stack([-.25*front_,-.05*front_,.1*front_],1))*vol[:,None]
r1=np.round(rest*16000).astype('<i2')
# palm, sole and nail
n=np.zeros((N,3));fn=np.cross(rest[TR[:,1]]-rest[TR[:,0]],rest[TR[:,2]]-rest[TR[:,0]])
for k in range(3): np.add.at(n,TR[:,k],fn)
n/=np.linalg.norm(n,axis=1,keepdims=True).clip(1e-12);ss=lambda a,b,x:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1))
tone=np.zeros((N,3));axes={}
for sd in('_l','_r'):
  j=lambda x:J[BN.index(x+sd)];mid=j('middle_01')-j('hand');mid/=np.linalg.norm(mid);ac=j('index_01')-j('pinky_01');ac-=mid*(ac@mid);ac/=np.linalg.norm(ac);pr=np.cross(mid,ac)*(1 if sd=='_l' else -1);axes[sd]=pr.tolist()
  hw=DW[:,[i for i,x in enumerate(BN) if x.endswith(sd) and (x[:4]=='hand' or fam(x))]].sum(1);along=(rest-j('hand'))@mid;tone[:,0]=np.maximum(tone[:,0],ss(-.05,.5,n@pr)*ss(-.005,.02,along)*(hw>.4))
  for f in('index','middle','ring','pinky','thumb'):
    a3=j(f+'_03');d=a3-j(f+'_02');L=np.linalg.norm(d);d/=L;al=(rest-a3)@d;w=DW[:,BN.index(f+'_03'+sd)];tone[:,1]=np.maximum(tone[:,1],(w>.6)*ss(.45,.62,al/L)*ss(.35,.7,-(n@pr) if f!='thumb' else np.abs(n@ac)*0+(-(n@pr))))
  fw=DW[:,[BN.index('foot'+sd),BN.index('ball'+sd)]].sum(1);tone[:,0]=np.maximum(tone[:,0],ss(.35,.8,-n[:,2])*(fw>.6)*(rest[:,2]<.06))
for _ in range(1): tone[:,0]=(.5*tone[:,0]+.5*(AD@tone[:,0])/dg)
# breathing: how far the skin of the trunk moves with the breath
spw=DW[:,[BN.index(x) for x in('spine_01','spine_02','spine_03')]].sum(1);tone[:,2]=ss(.93,1.06,rest[:,2])*(1-ss(1.22,1.33,rest[:,2]))*spw*(.35+.65*ss(.0,.6,-n[:,1]))

# ---------- postures: rigid bones, one hand setting for every posture, measured contacts ----------
use='tadasana vrksasana tree-low tree-toe virabhadrasana-2 wide-stand wide-arms trikonasana trikonasana-block utthita-trikonasana utthita-parsvakonasana adho-mukha-svanasana dog-wall prone bhujangasana sphinx all-fours marjaryasana bitilasana balasana paschimottanasana setu-bandha setu-block supine-bent savasana savasana-bolster sukhasana anjali dhyana nadi-r nadi-l jalandhara uddiyana supine-breath body-front hinge urdhva-hastasana uttanasana ardha-uttanasana utkatasana virabhadrasana-1 dandasana navasana'.split()
names=[p['n'] for p in D['poses']];ui=[names.index(u) for u in use];I=BN.index;FING=('index','middle','ring','pinky')
G=np.concatenate([R[ui],Rs]);HD=np.einsum('pbij,bj->pbi',G,J)+np.concatenate([t[ui],ts]);PN=use+['sun%d'%k for k in range(154)]
clip=np.abs(PQ[ui][...,4:]).max(-1)>=32760;print('cut off:',sorted({BN[b].split('_')[0] for b in np.nonzero(clip.any(0))[0]}))
par_=[par[x] for x in BN];ORD=[];
while len(ORD)<B: ORD+=[b for b in range(B) if b not in ORD and (par_[b]<0 or par_[b] in ORD)]
def rigid(p):   # fingers always hang on their own joints
  for b in ORD:
    if BN[b].split('_')[0] in FING+('thumb',): HD[p,b]=HD[p,par_[b]]+G[p,par_[b]]@(J[b]-J[par_[b]])
def ax(v,a):
  v=np.array(v,float);v/=np.linalg.norm(v);K_=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]);return np.eye(3)+np.sin(a)*K_+(1-np.cos(a))*K_@K_
def turn(a,b):
  a=a/np.linalg.norm(a);b=b/np.linalg.norm(b);c=np.cross(a,b);n=np.linalg.norm(c);return np.eye(3) if n<1e-9 else ax(c,np.arctan2(n,a@b))
AX={}
for sd in('_l','_r'):
  j=lambda x:J[I(x+sd)];mid=j('middle_01')-j('hand');mid/=np.linalg.norm(mid);ac=j('index_01')-j('pinky_01');ac-=mid*(ac@mid);ac/=np.linalg.norm(ac);AX[sd]=(mid,ac,np.cross(mid,ac)*(1 if sd=='_l' else -1))
def fingers(p,sd,kind,only=FING+('thumb',)):
  mid,ac,pr=AX[sd];Hh=G[p,I('hand'+sd)];closed=kind=='closed'
  curl={'closed':(.03,.03,.02),'floor':(-.02,.03,.03),'spread':(.04,.05,.04),'soft':(.10,.14,.08),'rest':(.24,.34,.20),'drape':(.42,.52,.30)}[kind]
  for f in FING:
    if f not in only: continue
    k=[I(f'{f}_0{i}'+sd) for i in(1,2,3)];L=np.linalg.norm(J[k[1]]-J[k[0]])+np.linalg.norm(J[k[2]]-J[k[1]])+.012;at=(J[k[0]]-J[I('middle_01'+sd)])@ac
    if closed: to=dict(index=.0172,middle=0,ring=-.0165,pinky=-.0315)[f];s_=np.clip((to-at)/L,-.5,.5)
    else: s_=np.sin(np.radians(dict(floor=dict(index=9,middle=0,ring=-8,pinky=-19),spread=dict(index=7,middle=0,ring=-7,pinky=-16),soft=dict(index=4,middle=0,ring=-3,pinky=-8),rest=dict(index=3,middle=0,ring=-2,pinky=-5),drape=dict(index=3,middle=0,ring=-2,pinky=-5))[kind][f]))
    d=mid*np.sqrt(1-s_*s_)+ac*s_;ca=np.cross(d,pr);t_=0;m=dict(index=.8,middle=1,ring=1.1,pinky=1.2)[f]
    for i,c in enumerate(curl):
      t_+=c*m;b=k[i];rd=J[k[1]]-J[k[0]] if i==0 else J[k[2]]-J[k[1]];G[p,b]=Hh@ax(ca,t_)@turn(rd,d)
  if 'thumb' in only:
    ds=[(.86,.50,.10),(.99,.10,.07),(.985,-.12,.07)] if closed else [(.70,.70,.14),(.83,.54,.14),(.90,.42,.12)] if kind in('floor','spread') else [(.80,.56,.22),(.92,.32,.20),(.95,.18,.24)]
    for i,d in enumerate(ds):
      b=I(f'thumb_0{i+1}'+sd);rd=J[I('thumb_02'+sd)]-J[I('thumb_01'+sd)] if i==0 else J[I('thumb_03'+sd)]-J[I('thumb_02'+sd)];G[p,b]=Hh@turn(rd,mid*d[0]+ac*d[1]+pr*d[2])
  rigid(p)
W4=np.zeros((N,B));np.put_along_axis(W4,ix,w4,1)
def skin(p,v=slice(None)): return np.einsum('nb,nbi->ni',W4[v],np.einsum('bij,nbj->nbi',G[p],rest[v][:,None]-J[None])+HD[p][None])
def handv(sd,f=None): return np.nonzero((W4[:,[i for i,x in enumerate(BN) if x.endswith(sd) and x.split('_')[0] in((f,) if f else FING+('hand','thumb'))]].sum(1)>.6)&(np.arange(N)<NB))[0]
HV={sd:handv(sd) for sd in('_l','_r')};TV={sd:handv(sd,'thumb') for sd in('_l','_r')};PV={sd:np.array([i for i in HV[sd] if tone[i,0]>.45]) for sd in('_l','_r')}
CHEST=np.nonzero((W4[:,[I('spine_03'),I('spine_02'),I('clavicle_l'),I('clavicle_r')]].sum(1)>.6)&(np.abs(rest[:,0])<.07)&(np.arange(N)<NB))[0]
def reach(p,sd,to,leg=False,stretch=0):   # the arm follows the hand; upper and lower arm keep their length
  a,b,c=[I(x+sd) for x in(('thigh','calf','foot') if leg else ('upperarm','lowerarm','hand'))];A,K_,C=HD[p,a].copy(),HD[p,b].copy(),HD[p,c].copy();l1,l2=np.linalg.norm(J[b]-J[a]),np.linalg.norm(J[c]-J[b]);d=to-A;q_=min(1+stretch,max(1,np.linalg.norm(d)/((l1+l2)*.9995)));l1*=q_;l2*=q_;Ln=min(np.linalg.norm(d),(l1+l2)*.9995);d/=np.linalg.norm(d);e=A+d*Ln;pole=K_-A;pole=pole-d*(pole@d);pole/=np.linalg.norm(pole);cs=np.clip((l1*l1+Ln*Ln-l2*l2)/(2*l1*Ln),-1,1);k=A+d*l1*cs+pole*l1*np.sqrt(1-cs*cs)
  G[p,a]=turn(K_-A,k-A)@G[p,a];G[p,b]=turn(C-K_,e-k)@G[p,b];HD[p,b]=k;HD[p,c]=e;rigid(p)
  if leg: HD[p,I('ball'+sd)]=e+G[p,c]@(J[I('ball'+sd)]-J[c])
  return np.linalg.norm(e-to)
JOIN='vrksasana urdhva-hastasana utkatasana virabhadrasana-1 anjali tree-low tree-toe'.split();HEART='anjali tree-low tree-toe'.split()
FLOOR='adho-mukha-svanasana prone bhujangasana sphinx all-fours marjaryasana bitilasana balasana setu-bandha setu-block supine-bent dandasana uttanasana'.split()
KEEP={'sukhasana':'lr','dhyana':'lr','nadi-r':'lr','nadi-l':'lr','jalandhara':'lr'}
SOFT='tadasana wide-stand body-front hinge ardha-uttanasana trikonasana'.split()
def join(p):
  L,R_=HD[p,I('hand_l')],HD[p,I('hand_r')];pl=np.mean([G[p,I('hand_r')]@AX['_r'][2],-(G[p,I('hand_l')]@AX['_l'][2])],0);pl/=np.linalg.norm(pl);m=(HD[p,I('middle_01_l')]+HD[p,I('middle_01_r')])/2
  for sd,s_ in(('_l',1),('_r',-1)):
    g_=((skin(p,HV[sd])-m)@pl*s_);reach(p,sd,HD[p,I('hand'+sd)]-pl*s_*(np.sort(g_)[12]-.0004))
def heart(p):
  f=G[p,I('spine_03')]@np.array([0,-1.,0]);f/=np.linalg.norm(f);u=G[p,I('spine_03')]@np.array([0,0,1.]);l=np.cross(u,f)
  for sd in('_l','_r'):   # fingers point straight up, a touch forward
    h_=I('hand'+sd);m=G[p,h_]@AX[sd][0];w=u*np.cos(.05)+f*np.sin(.05);m2=m-l*(m@l);M=turn(m2,w);old=G[p,h_].copy()
    for b in range(B):
      if BN[b].endswith(sd) and BN[b].split('_')[0] in FING+('thumb','hand'): G[p,b]=M@G[p,b]
    rigid(p)
  for _ in range(4):
    c=skin(p,CHEST);tv=np.concatenate([skin(p,TV[x]) for x in TV]);best=9
    for q_ in tv:
      near_=c[(np.abs((c-q_)@l)<.022)&(np.abs((c-q_)@u)<.022)]
      if len(near_): best=min(best,(q_-near_[((near_-q_)@f).argmax()])@f)
    if best>8 or abs(best-.001)<.001: break
    for sd in('_l','_r'): reach(p,sd,HD[p,I('hand'+sd)]-f*(best-.001))
  return best
def floor(p,sd,z=.0005):
  for _ in range(3):
    g_=np.sort(skin(p,HV[sd])[:,2])[6]-z
    if abs(g_)<.0006: break
    reach(p,sd,HD[p,I('hand'+sd)]-np.array([0,0,g_]),stretch=.016)
  return np.sort(skin(p,HV[sd])[:,2])[6]
for p,n in enumerate(PN):
  for sd in('_l','_r'):   # shoulders that were cut off too
    b=I('upperarm'+sd)
    if p<len(use) and clip[p,b]: HD[p,b]=HD[p,par_[b]]+G[p,par_[b]]@(J[b]-J[par_[b]]);reach(p,sd,HD[p,I('hand'+sd)].copy())
  rigid(p)
  if not n.startswith('sun') and n not in('body-front',): HD[p][:,2]-=np.sort(skin(p)[:NB,2])[8]-.0002   # the body rests on the floor, not above it
  if n=='utthita-parsvakonasana':
    fv_=np.nonzero(W4[:,[I('foot_r'),I('ball_r')]].sum(1)>.6)[0];print('back foot',reach(p,'_r',HD[p,I('foot_r')]-[0,0,np.sort(skin(p,fv_)[:,2])[6]],True,.026))
  if n in KEEP: continue
  if n.startswith('sun'):
    k=int(n[3:])/14;w=1 if 2<=k<=9 else 0;w=np.clip(min(k-1.35,9.65-k)/.65,0,1)   # hands on the floor from position 3 to 10
    for sd in('_l','_r'):
      fingers(p,sd,'closed');c=G[p].copy();fingers(p,sd,'floor')
      if w<1:
        for b in range(B):
          if BN[b].endswith(sd) and BN[b].split('_')[0] in FING+('thumb',):
            M=c[b].T@G[p,b];an=np.arccos(np.clip((np.trace(M)-1)/2,-1,1));v=np.array([M[2,1]-M[1,2],M[0,2]-M[2,0],M[1,0]-M[0,1]]);G[p,b]=c[b]@(ax(v,an*w) if an>1e-5 else np.eye(3))
        rigid(p)
    continue
  for sd in('_l','_r'):
    kind='closed'
    if n in FLOOR or n=='dog-wall': kind='floor'
    if n in SOFT: kind='rest' if n!='ardha-uttanasana' else 'soft'
    if n.startswith('savasana'): kind='rest'
    if n in('uddiyana','supine-breath'): kind='spread'
    if n in('utthita-parsvakonasana','trikonasana-block') and sd=='_l': kind='floor' if n[0]=='u' else 'soft'
    if n=='utthita-trikonasana' and sd=='_l': kind='soft'
    if n=='navasana': kind='closed'
    if n=='paschimottanasana': kind='drape'
    fingers(p,sd,kind)
P_=PN.index
for n in JOIN: join(P_(n))
for n in HEART: print('sternum',n,round(heart(P_(n))*1000,1),'mm');join(P_(n))
# the greeting that opens and closes the sun salutation: thumbs to the breastbone, eased into the next movement
p0=P_('sun0');old=HD[p0].copy();join(p0);heart(p0);join(p0)
dl={sd:HD[p0,I('hand'+sd)]-old[I('hand'+sd)] for sd in('_l','_r')}
for k in range(1,154):
  e=max(0,1-min(k,154-k)/12);e=e*e*(3-2*e)
  if e>0:
    for sd in('_l','_r'): reach(p0+k,sd,HD[p0+k,I('hand'+sd)]+dl[sd]*e)
for n in FLOOR: print('floor %-24s'%n,*[round(floor(P_(n),sd)*1000,1) for sd in('_l','_r')])
for k in range(28,127):
  for sd in('_l','_r'):
    z=np.sort(skin(p0+k,HV[sd])[:,2])[6]
    if z<.03: floor(p0+k,sd)
floor(P_('utthita-parsvakonasana'),'_l');floor(P_('trikonasana-block'),'_l',.2305)
for sd in('_l','_r'):
  p=P_('dog-wall');gx=np.sort(skin(p,HV[sd])[:,0])[-7]-.8025;reach(p,sd,HD[p,I('hand'+sd)]-[gx,0,0])
for n in('sukhasana','jalandhara','nadi-r','nadi-l'):
  p=P_(n)
  for sd,s_ in(('_l',1),('_r',-1)):
    if n[0]=='n' and sd=='_r': continue
    h_=I('hand'+sd);kn=HD[p,I('calf'+sd)];Q_=ax([0,0,1],s_*np.radians(34));d=Q_@G[p,h_]@AX[sd][0]
    for b in range(B):
      if BN[b].endswith(sd) and BN[b].split('_')[0] in FING+('thumb','hand'): G[p,b]=Q_@G[p,b]
    rigid(p);to=HD[p,h_].copy();to[0]=kn[0]-s_*.030-d[0]*.05;to[1]=kn[1]+.012-d[1]*.05;to[2]=kn[2]+.13;reach(p,sd,to)
ARMS=[i for i,x in enumerate(BN) if x.split('_')[0] in FING+('thumb','hand','lowerarm','upperarm')];OTH=np.nonzero((W4[:,ARMS].sum(1)<.1)&(np.arange(N)<NB))[0]
from scipy.spatial import cKDTree
def gap(p,sd,who=None):
  # smallest signed distance between the skin of the hand and the skin of the leg or body; below zero is inside
  X_=skin(p);n_=np.zeros((N,3));fn_=np.cross(X_[TR[:,1]]-X_[TR[:,0]],X_[TR[:,2]]-X_[TR[:,0]])
  for k in range(3): np.add.at(n_,TR[:,k],fn_)
  n_/=np.linalg.norm(n_,axis=1,keepdims=True).clip(1e-12);w=LEGV if who is None else who;d_,i_=cKDTree(X_[w]).query(X_[HV[sd]]);v=w[i_];sg_=((X_[HV[sd]]-X_[v])*n_[v]).sum(1);ok=d_<.05;return np.sort(sg_[ok])[2] if ok.sum()>3 else .05
def free(p,sd,tol=-.0015):   # a hand that presses into the body is moved out along the skin
  for _ in range(14):
    X_=skin(p);n_=np.zeros((N,3));fn_=np.cross(X_[TR[:,1]]-X_[TR[:,0]],X_[TR[:,2]]-X_[TR[:,0]])
    for k in range(3): np.add.at(n_,TR[:,k],fn_)
    n_/=np.linalg.norm(n_,axis=1,keepdims=True).clip(1e-12);d_,i_=cKDTree(X_[OTH]).query(X_[HV[sd]]);v=OTH[i_];g_=((X_[HV[sd]]-X_[v])*n_[v]).sum(1);g_[d_>.05]=1;o=np.argsort(g_)[2:14]
    if g_[o[0]]>tol: break
    q_=o[g_[o]<tol];m=n_[v[q_]].mean(0);m/=np.linalg.norm(m);reach(p,sd,HD[p,I('hand'+sd)]+m*min(.012,.7*-g_[o[0]]+.0005))
  return gap(p,sd,OTH)
def settle(p,sds,dn=(0,0,-1.)):   # hands sink until they touch, together
  for _ in range(40):
    g_=min(gap(p,x,OTH) for x in sds)
    if g_<.0015: break
    for x in sds: reach(p,x,HD[p,I('hand'+x)]+np.array(dn)*min(.006,max(.0008,g_*.6)))
  return g_
for n in('uddiyana','supine-breath','navasana','paschimottanasana','utthita-trikonasana'): print('freed',n,[round(free(P_(n),x)*1000,1) for x in(('_l',) if n[1]=='t' else ('_l','_r'))])
for x in('_l','_r'): print('chin mudra settles',round(settle(P_('sukhasana'),(x,))*1000,1))
for n in('jalandhara','nadi-r','nadi-l'): print(n,round(settle(P_(n),('_l',))*1000,1))
print('chin',round(settle(P_('jalandhara'),('_r',))*1000,1),'lap',round(settle(P_('dhyana'),('_l','_r'),(0,.96,-.28))*1000,1),'feet',[round(settle(P_('paschimottanasana'),(x,))*1000,1) for x in('_l','_r')])
# Jnana mudra: the same finger contact, palm turned down on the knee
KN=[I(x) for x in('thigh_l','calf_l','thigh_r','calf_r')];LEGV=np.nonzero((W4[:,KN].sum(1)>.6))[0]
G=np.concatenate([G,G[[P_('sukhasana')]]]);HD=np.concatenate([HD,HD[[P_('sukhasana')]]]);PN.append('jnana');p=len(PN)-1
for sd in('_l','_r'):
  h_,e_=I('hand'+sd),I('lowerarm'+sd);d=G[p,h_]@AX[sd][0];fa=HD[p,h_]-HD[p,e_];fa/=np.linalg.norm(fa);best=None
  for s_ in(1,-1):
    X=ax(fa,s_*np.pi*.55)@G[p,e_];M=G[p,I('upperarm'+sd)].T@X;a_=np.arccos(np.clip((np.trace(M)-1)/2,-1,1))
    if best is None or a_<best[0]: best=(a_,s_,X)
  G[p,e_]=best[2];fin=[b for b in range(B) if BN[b].endswith(sd) and BN[b].split('_')[0] in FING+('thumb',)];Q_=ax(d,best[1]*np.pi)
  old=G[p,h_].copy();new=Q_@old;pn=new@AX[sd][2];new=ax(np.cross(pn,[0,0,-1.]),min(.5,np.arccos(np.clip(-pn[2],-1,1))))@new
  for b in fin: G[p,b]=new@old.T@G[p,b]
  G[p,h_]=new;rigid(p)
  for _ in range(8):   # the hand lies on the knee
    g_=gap(p,sd);print('knee',sd,round(g_*1000,1))
    if abs(g_-.0005)<.001: break
    reach(p,sd,HD[p,h_]-[0,0,g_-.0005])
for n in ('sukhasana','jalandhara','nadi-r','nadi-l','navasana','uddiyana','supine-breath','paschimottanasana','utthita-trikonasana','dhyana','body-front','tadasana','anjali','utthita-parsvakonasana'):
  print('hand to body %-22s'%n,[round(gap(P_(n),x,OTH)*1000,1) for x in('_l','_r')])
bad=[x for x in PN if np.abs(HD[PN.index(x)]).max()>2.33];print('too far',bad)
for n in('tadasana','vrksasana','utthita-trikonasana','virabhadrasana-2','virabhadrasana-1','utkatasana','setu-bandha','adho-mukha-svanasana','uttanasana','dog-wall','utthita-parsvakonasana'):
  p=P_(n);print('feet %-24s'%n,*[round(np.sort(skin(p,np.nonzero(W4[:,[I('foot'+sd),I('ball'+sd)]].sum(1)>.6)[0])[:,2])[6]*1000,1) for sd in('_l','_r')])
def quat(M):
  K_=np.array([[M[0,0]-M[1,1]-M[2,2],0,0,0],[M[0,1]+M[1,0],M[1,1]-M[0,0]-M[2,2],0,0],[M[0,2]+M[2,0],M[1,2]+M[2,1],M[2,2]-M[0,0]-M[1,1],0],[M[2,1]-M[1,2],M[0,2]-M[2,0],M[1,0]-M[0,1],np.trace(M)]])/3;w,v=np.linalg.eigh(K_);x=v[:,3];return x[[3,0,1,2]]
OUT=np.array([[np.r_[np.round(quat(G[p,b])*32000),np.round(HD[p,b]*14000)] for b in range(B)] for p in range(len(PN))]);assert np.abs(OUT).max()<32767;OUT=OUT.astype('<i2')
sunq=OUT[len(use):len(use)+154];key=np.concatenate([OUT[:len(use)],OUT[-1:]]);pn=use+['jnana'];pp=[D['poses'][i]['p'] for i in ui]+[D['poses'][names.index('sukhasana')]['p']]
pp=json.loads(json.dumps(pp).replace('#B9876A','#8FB5D8').replace('#9C8C70','#C3D3E0'));head=json.dumps(dict(n=N,nb=NB,t=T,bones=BN,parent=par_,joints=J.round(5).tolist(),palm=axes,ex=D['ex'],f=H['f'],steps=14,lid=int((np.abs(lid).max(1)>0).sum()),poses=pn,props=pp),separators=(',',':')).encode();head+=b' '*(-(len(head)+4)%4)
out=len(head).to_bytes(4,'little')+head+r0.tobytes()+r1.tobytes()+ix.astype('u1').tobytes()+np.round(w4*255).astype('u1').tobytes()+np.round(tone*255).astype('u1').tobytes()+tri.tobytes()+sunq.tobytes()+key.tobytes()+np.nonzero(np.abs(lid).max(1)>0)[0].astype('<u2').tobytes()+np.round(lid[np.abs(lid).max(1)>0]*32000).astype('<i2').tobytes()
z=gzip.compress(out,9);open('figure.bin','wb').write(z);print(len(z))
