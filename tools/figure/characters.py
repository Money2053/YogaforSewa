import sys
# One body, one set of clothes and one head of hair for each character. All share the skeleton; every posture is fitted to every body.
WHO=sys.argv[1]
CHARS=dict(
 man=dict(body='man',hair='short',tp=0,bt=0,look=dict(skin='#C48F6B',hair='#1A1513',bot='#2F5144',top='#2F5144')),
 woman=dict(body='woman',hair='bun',tp=1,bt=1,look=dict(skin='#C08B69',hair='#241814',bot='#3E5A4C',top='#B5795F')),
 teacher=dict(body='mean',hair='none',tp=0,bt=0,teach=1,look=dict(skin='#D9D4C6',hair='#D9D4C6',bot='#7E9C86',top='#7E9C86')),
 manfull=dict(body='manfull',hair='short',tp=1,bt=0,look=dict(skin='#8E5F43',hair='#15100E',bot='#3B4A5A',top='#8FA98F')),
 womanfull=dict(body='womanfull',hair='bun',tp=1,bt=1,look=dict(skin='#7A5038',hair='#130E0C',bot='#4A3A52',top='#C9A24E')),
 film=dict(body='manslim',hair='film',tp=2,bt=0,head=1.20,paint=1,ex=.0300,ew=.0125,eh=.0118,toon=.45,iris=1.30,look=dict(skin='#E0A880',hair='#4A2C1C',bot='#2F5144',top='#E3B35A')),
 anime=dict(body='womanslim',hair='anime',tp=2,bt=1,head=1.17,paint=2,ex=.0315,ew=.0150,eh=.0172,toon=1,iris=1.62,line=1,look=dict(skin='#F3CDB2',hair='#33404F',bot='#35544A',top='#CC8468')))
CF=CHARS[WHO];HS=CF.get('head',1)
import json,base64,gzip,struct,numpy as np,scipy.sparse as sp
D=json.load(open('d.json'));N,NB,T,BN=D['n'],D['nb'],D['t'],D['bones'];B=len(BN);raw=gzip.decompress(base64.b64decode(D['data']))
o=21*N*6+N*6+N*8;PQ=np.frombuffer(raw[o:o+len(D['poses'])*B*14],'<i2').reshape(-1,B,7).astype(float)
s=gzip.decompress(open('body.bin','rb').read());hl=struct.unpack('<I',s[:4])[0];H=json.loads(s[4:4+hl]);assert H['bones']==BN and H['n']==N;a=4+hl
def take(n,t):
  global a;v=np.frombuffer(s[a:a+n*np.dtype(t).itemsize],t).copy();a+=v.nbytes;return v
r0=take(N*3,'<i2');r1=take(N*3,'<i2');wi=take(N*4,'u1').reshape(-1,4);wb=take(N*4,'u1').reshape(-1,4);tri=take(T*3,'<u2');SQ=take(H['f']*B*7,'<i2')
rest,cl_=[np.load(f'c_{CF["body"]}{x}.npy') if CF['body']!='mean' else (np.load(f'c_man{x}.npy')+np.load(f'c_woman{x}.npy'))/2 for x in('','_c')]
if CF.get('teach') or CF.get('paint'): rest=cl_.copy()
lid=cl_-rest;lid[np.abs(lid).max(1)<.00015]=0;ref_=r0.reshape(-1,3)/18000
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
headw=np.zeros(N)
for j_ in range(4): headw+=np.where(ix[:,j_]==BN.index('head'),w4[:,j_],0)
if CF.get('paint'):   # drawn eyes lie on a smooth face; nose and jaw are small
  for _ in range(60):
    m_=np.clip(1.5-1.5*np.hypot((np.abs(ref_[:,0])-.030)/.026,(ref_[:,2]-1.474)/.024),0,1)*(ref_[:,1]<-.05)*(np.arange(N)<NB);rest=rest+(AD@rest/dg[:,None]-rest)*(m_*.7)[:,None]
  for _ in range(34 if WHO=='anime' else 14):
    m_=np.clip(1.3-1.3*np.hypot(ref_[:,0]/.026,(ref_[:,2]-1.442)/.034),0,1)*(ref_[:,1]<-.07)*(np.arange(N)<NB);rest=rest+(AD@rest/dg[:,None]-rest)*(m_*.6)[:,None]
  for _ in range(30 if WHO=='anime' else 6):
    m_=np.clip(1.3-1.3*np.hypot(ref_[:,0]/.036,(ref_[:,2]-1.412)/.020),0,1)*(ref_[:,1]<-.06)*(np.arange(N)<NB);rest=rest+(AD@rest/dg[:,None]-rest)*(m_*.6)[:,None]
  mk_=np.clip(2.2-1.9*np.hypot((np.abs(ref_[:,0])-.030)/.024,(ref_[:,2]-1.474)/.028),0,1)*(ref_[:,1]<-.045)*(np.arange(N)<NB)
  for k_ in(0,2): ref_[:,k_]=ref_[:,k_]*(1-mk_)+rest[:,k_]*mk_
  r0=np.round(ref_*18000).astype('<i2').reshape(-1)
  e_=np.arange(N)>=NB;rest[e_]=J[BN.index('head')]+[0,-.02,.05]+(rest[e_]-rest[e_].mean(0))*.2
  j_=np.clip((1.435-ref_[:,2])/.06,0,1)*headw*(ref_[:,2]>1.33);rest[:,0]*=1-(.20 if WHO=='anime' else .08)*j_
if HS!=1: rest=rest+(rest-J[BN.index('head')])*((HS-1)*headw)[:,None];lid=lid*(1+(HS-1)*headw)[:,None]
def hairline(x,y): return np.interp(y,[-.125,-.095,-.07,-.052,-.042,-.03,-.012,.004,.018,.045,.09],[1.543,1.541,1.524,1.492,1.468,1.462,1.445,1.428,1.413,1.392,1.39])-np.where(y<-.05,.019*(np.abs(x)/.06)**2.4,0)
hx,hy,hz=ref_.T;sst=lambda a,b,x:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1))
ear=np.where(np.abs(hx)>.034,np.hypot((hy+.041)/.024,(hz-1.46)/.034),9.);up_=hz-hairline(hx,hy);isb=(np.arange(N)<NB)&(hz>1.38)
top_=sst(1.50,1.575,hz);front_=sst(-.02,-.085,hy)*top_;wave=.5+.5*np.sin(hx*95+hy*34+.6);wave2=.5+.5*np.sin(hx*210-hy*60)
HK=dict(short=1,bun=.72,none=0,film=1.05,anime=.95)[CF['hair']]
if CF['hair']=='bun': front_=front_*0;wave=wave*0;wave2=wave2*0
vol=HK*HS*(.0042+.0062*top_+.0042*front_*(.75+.5*sst(.05,-.05,hx))+.0026*wave*top_+.0014*wave2*top_)*sst(-.001,.011,up_)*sst(1.0,1.25,ear)*isb
n0=np.zeros((N,3));f0=np.cross(rest[TR[:,1]]-rest[TR[:,0]],rest[TR[:,2]]-rest[TR[:,0]])
for k in range(3): np.add.at(n0,TR[:,k],f0)
n0/=np.linalg.norm(n0,axis=1,keepdims=True).clip(1e-12);rest=rest+(n0+np.stack([-.25*front_,-.05*front_,.1*front_],1))*vol[:,None]
ax_=np.abs(ref_[:,0]);al_=(np.stack([ax_,ref_[:,1],ref_[:,2]],1)-[.1539,-.0207,1.2532])@[.6776,-.0167,-.7353];arm_=(ax_>.165)&(al_>0)&(hz>.8);bod=np.arange(N)<NB
tm=np.zeros(N)
if CF['tp']: tm=np.where(bod&(hz>.93)&(hz<1.330+.5*hy)&(~arm_|(al_<(.118 if CF['tp']==1 else .012))),.0055,0)
if CF['bt']: tm=np.maximum(tm,np.where(bod&~arm_&(hz>.125)&(hz<.948),.0030,0))
for _ in range(2): tm=np.where(tm>0,np.minimum(tm,.5*tm+.5*(AD@tm)/dg),tm)
rest=rest+n0*tm[:,None];r1=np.round(rest*16000).astype('<i2')
# hair that stands on its own: bun, locks and fringe, fixed to the head
XV,XR,XT=[],[],[]
def add(v,t):
  o=N+sum(map(len,XV));XV.append(np.array(v));XR.append(np.array(v)*[.1,.1,.1]+[1.5,0,0]);XT.append(np.array(t)+o)
def lock(a,d,ln,w,bend=(0,0,-1),k=.6,flat=.55,sg_=7,rd=8):
  d=np.array(d,float);d/=np.linalg.norm(d);bend=np.array(bend,float);V_,T_=[],[];pp_=np.array(a,float)
  for i in range(sg_+1):
    t_=i/sg_;dd=d+bend*k*t_*t_*1.6;dd/=np.linalg.norm(dd)
    if i: pp_=pp_+dd*ln/sg_
    u_=np.cross(dd,[0,0,1.]) if abs(dd[2])<.95 else np.cross(dd,[1.,0,0]);u_/=np.linalg.norm(u_);v_=np.cross(u_,dd);r_=w*(max(0,np.sin(np.pi*min(1,.30+t_*.70)))**.8)+.0002
    for j in range(rd): an=2*np.pi*j/rd;V_.append(pp_+u_*r_*np.cos(an)+v_*r_*flat*np.sin(an))
  for i in range(sg_):
    for j in range(rd): a0,b0=i*rd+j,i*rd+(j+1)%rd;T_+=[[a0,b0+rd,b0],[a0,a0+rd,b0+rd]]
  add(V_,T_)
Hc=J[BN.index('head')];hp=lambda x,y,z:Hc+(np.array([x,y,z])-Hc)*HS
def ball(c,r):
  U,W_=20,12;V_=[[c[0]+r[0]*np.cos(a)*np.cos(b),c[1]+r[1]*np.cos(a)*np.sin(b),c[2]+r[2]*np.sin(a)] for a in np.linspace(-np.pi/2,np.pi/2,W_+1) for b in np.linspace(0,2*np.pi,U,endpoint=False)];T_=[]
  for i in range(W_):
    for j in range(U): a0,b0=i*U+j,i*U+(j+1)%U;T_+=[[a0,b0,b0+U],[a0,b0+U,a0+U]]
  add(V_,T_)
if CF['hair']=='bun': ball(hp(0,.074,1.548),(.036,.032,.036))
if CF['hair']=='film':   # locks swept up and to one side
  for x_,y_,l_,w_ in[(-.052,-.080,.062,.0135),(-.034,-.094,.072,.0150),(-.014,-.099,.080,.0160),(.008,-.098,.082,.0160),(.028,-.091,.074,.0150),(.046,-.078,.060,.0135),(-.046,-.045,.062,.015),(-.018,-.055,.074,.016),(.012,-.055,.074,.016),(.038,-.045,.060,.015),(-.030,-.008,.062,.016),(.004,-.008,.066,.016),(.034,-.004,.054,.015),(-.02,.036,.056,.016),(.02,.036,.054,.016)]:
    lock(hp(x_,y_,1.572-14*x_*x_-.35*max(0,-y_-.07)-.5*max(0,y_)),(-.55-.3*(x_<0),-.28 if y_<-.06 else .10,.85),l_*HS,w_*HS,(-.9,.1,-.55),.55,.62)
if CF['hair']=='anime':   # a fringe over the forehead, two side locks and a high tail
  for x_,l_,sx_ in[(-.058,.082,-.05),(-.043,.074,.06),(-.028,.066,.12),(-.012,.060,.10),(.004,.058,-.06),(.019,.064,-.12),(.034,.070,-.08),(.048,.076,.0),(.060,.084,.06)]:
    lock(hp(x_,-.112+7.5*x_*x_,1.578-5*x_*x_),(sx_,-.62,-.60),(l_+.012)*HS,.0165*HS,(0,.55,-1),.95,.42,9)
  for s_ in(1,-1): lock(hp(s_*.074,-.040,1.520),(s_*.10,-.12,-1),.125*HS,.0100*HS,(-s_*.10,0,-1),.30,.45)
  for i in range(9):
    an=i/8*2-1;lock(hp(.012*an,.062,1.565),(an*.50,.95,.30-.25*abs(an)),(.205-.03*abs(an))*HS,.021*HS,(-an*.18,.05,-1),1.5,.7)
  ball(hp(0,.066,1.563),(.022,.020,.022))
XV=np.concatenate(XV) if XV else np.zeros((0,3));XR=np.concatenate(XR) if len(XR) else np.zeros((0,3));XT=np.concatenate(XT).astype('<u2') if len(XT) else np.zeros((0,3),'<u2');XN=len(XV)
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
use='tadasana-sway warrior-lean trikonasana-drop dog-round fold-round baddha-konasana padmasana janu-sirsasana-a prasarita-a supta-padangusthasana-a halasana salamba-sarvangasana tadasana vrksasana tree-low tree-toe virabhadrasana-2 wide-stand wide-arms trikonasana trikonasana-block utthita-trikonasana utthita-parsvakonasana adho-mukha-svanasana dog-wall prone bhujangasana sphinx all-fours marjaryasana bitilasana balasana paschimottanasana setu-bandha setu-block supine-bent savasana savasana-bolster sukhasana anjali dhyana nadi-r nadi-l jalandhara uddiyana supine-breath body-front hinge urdhva-hastasana uttanasana ardha-uttanasana utkatasana virabhadrasana-1 dandasana navasana kneel'.split()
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
if CF.get('teach'):   # the teaching figure shows its joints
  jn=np.clip((1-w4.max(1))*2.4,0,1)*(np.arange(N)<NB)*(rest[:,2]<1.40)
  for _ in range(2): jn=.5*jn+.5*(AD@jn)/dg
  tone=tone.copy();tone[:,1]=jn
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
HV={sd:handv(sd) for sd in('_l','_r')};TV={sd:handv(sd,'thumb') for sd in('_l','_r')};PV=0
CHEST=np.nonzero((W4[:,[I('spine_03'),I('spine_02'),I('clavicle_l'),I('clavicle_r')]].sum(1)>.6)&(np.abs(rest[:,0])<.07)&(np.arange(N)<NB))[0]
def reach(p,sd,to,leg=False,stretch=0):   # the arm follows the hand; upper and lower arm keep their length
  a,b,c=[I(x+sd) for x in(('thigh','calf','foot') if leg else ('upperarm','lowerarm','hand'))];A,K_,C=HD[p,a].copy(),HD[p,b].copy(),HD[p,c].copy();l1,l2=np.linalg.norm(J[b]-J[a]),np.linalg.norm(J[c]-J[b]);d=to-A;q_=min(1+stretch,max(1,np.linalg.norm(d)/((l1+l2)*.9995)));l1*=q_;l2*=q_;Ln=min(np.linalg.norm(d),(l1+l2)*.9995);d/=np.linalg.norm(d);e=A+d*Ln;pole=K_-A;pole=pole-d*(pole@d);pole/=np.linalg.norm(pole);cs=np.clip((l1*l1+Ln*Ln-l2*l2)/(2*l1*Ln),-1,1);k=A+d*l1*cs+pole*l1*np.sqrt(1-cs*cs)
  G[p,a]=turn(K_-A,k-A)@G[p,a];G[p,b]=turn(C-K_,e-k)@G[p,b];HD[p,b]=k;HD[p,c]=e;rigid(p)
  if leg: HD[p,I('ball'+sd)]=e+G[p,c]@(J[I('ball'+sd)]-J[c])
  return np.linalg.norm(e-to)
JOIN='vrksasana urdhva-hastasana utkatasana virabhadrasana-1 anjali tree-low tree-toe'.split();HEART='anjali tree-low tree-toe'.split()
FLOOR='adho-mukha-svanasana prone bhujangasana sphinx all-fours marjaryasana bitilasana balasana setu-bandha setu-block supine-bent dandasana uttanasana dog-round prasarita-a halasana'.split()
KEEP={'baddha-konasana':'lr','padmasana':'lr','janu-sirsasana-a':'lr','supta-padangusthasana-a':'lr','salamba-sarvangasana':'lr','sukhasana':'lr','dhyana':'lr','nadi-r':'lr','nadi-l':'lr','jalandhara':'lr'}
SOFT='tadasana tadasana-sway kneel wide-stand body-front hinge ardha-uttanasana trikonasana'.split()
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
  for _ in range(9):
    g_=np.sort(skin(p,HV[sd])[:,2])[6]-z
    if abs(g_)<.0006: break
    e_=reach(p,sd,HD[p,I('hand'+sd)]-np.array([0,0,g_]),stretch=.016)
    if e_>.002: h2=HD[p,I('hand'+sd)].copy();h2[:2]+=(HD[p,I('upperarm'+sd)][:2]-h2[:2])*.55;h2[2]-=.02;reach(p,sd,h2,stretch=.016)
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
    if n in('paschimottanasana','fold-round'): kind='drape'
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
for n in FLOOR: fl_=[round(floor(P_(n),sd)*1000,1) for sd in('_l','_r')];(max(fl_)>2.5 and print(WHO,'FLOOR',n,fl_))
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
    # the owner's rules: ring of thumb and index finger, three fingers straight and together, hand on the knee and not past it, palm level or slightly down in front
    h_=I('hand'+sd);kn=HD[p,I('calf'+sd)];th=kn-HD[p,I('thigh'+sd)];th[2]=0;th/=np.linalg.norm(th);d=G[p,h_]@AX[sd][0]
    a1=np.array([d[0],d[1],0]);a1/=np.linalg.norm(a1);Q_=turn(a1,th*.8+np.array([0,-.35,0]));d2=Q_@d;Q_=turn(d2,np.array([d2[0],d2[1],0])/np.linalg.norm(d2[:2])*.985+np.array([0,0,-.17]))@Q_
    pn=Q_@G[p,h_]@AX[sd][2];d2=Q_@d;up2=np.array([0,0,1.])-d2*d2[2];Q_=turn(pn,up2)@Q_
    for b in range(B):
      if BN[b].endswith(sd) and BN[b].split('_')[0] in FING+('thumb','hand'): G[p,b]=Q_@G[p,b]
    rigid(p);fingers(p,sd,'closed',('middle','ring','pinky'));d=G[p,h_]@AX[sd][0];to=kn-d*.150;to[2]=kn[2]+.14;reach(p,sd,to)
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
if HS!=1:   # a larger head: the hand at the nose moves with the face
  for n in('nadi-r','nadi-l'): p=P_(n);c=HD[p,I('head')].copy();reach(p,'_r',c+(HD[p,I('hand_r')]-c)*(1+(HS-1)*.9))
for n in('tadasana','tadasana-sway','body-front','wide-stand','hinge','baddha-konasana','janu-sirsasana-a','kneel'):
  for x in('_l','_r'): free(P_(n),x)
p=P_('fold-round')   # the hands rest on the shins, they do not reach the feet
for sd in('_l','_r'):
  kn,an=HD[p,I('calf'+sd)],HD[p,I('foot'+sd)];a,b2,h_=I('upperarm'+sd),I('lowerarm'+sd),I('hand'+sd);A,K_,C=HD[p,a],HD[p,b2].copy(),HD[p,h_].copy();side=HD[p,I('thigh'+sd)]-HD[p,I('thigh'+('_r' if sd=='_l' else '_l'))];side[2]=0;side/=np.linalg.norm(side)
  kd=side*.75+(an-kn)/np.linalg.norm(an-kn)*.55-np.array([0,0,.45]);k2=A+kd/np.linalg.norm(kd)*np.linalg.norm(K_-A);G[p,a]=turn(K_-A,k2-A)@G[p,a];G[p,b2]=turn(C-K_,C-k2)@G[p,b2];HD[p,b2]=k2;rigid(p);reach(p,sd,kn+(an-kn)*.62+side*.02+np.array([0,0,.13]))
  print('shin',round(settle(p,(sd,))*1000,1),round(free(p,sd)*1000,1))
p=P_('kneel')   # palms rest on the thighs, fingers towards the knees
for sd in('_l','_r'):
  h_=I('hand'+sd);hp_=HD[p,I('thigh'+sd)];kn=HD[p,I('calf'+sd)];th=(kn-hp_)/np.linalg.norm(kn-hp_);Q_=turn(G[p,h_]@AX[sd][0],th);pn=Q_@G[p,h_]@AX[sd][2];dn=np.array([0,0,-1.]);dn-=th*(dn@th);Q_=turn(pn,dn/np.linalg.norm(dn))@Q_
  for b in range(B):
    if BN[b].endswith(sd) and BN[b].split('_')[0] in FING+('thumb','hand'): G[p,b]=Q_@G[p,b]
  a,b2=I('upperarm'+sd),I('lowerarm'+sd);A=HD[p,a];K_,C=HD[p,b2].copy(),HD[p,h_].copy();side=HD[p,I('thigh'+sd)]-HD[p,I('thigh'+('_r' if sd=='_l' else '_l'))];side[2]=0;side/=np.linalg.norm(side);kd=side*.40-np.array([th[0],th[1],0])*.55-np.array([0,0,.9]);k2=A+kd/np.linalg.norm(kd)*np.linalg.norm(K_-A)
  G[p,a]=turn(K_-A,k2-A)@G[p,a];G[p,b2]=turn(C-K_,C-k2)@G[p,b2];HD[p,b2]=k2
  rigid(p);reach(p,sd,hp_+(kn-hp_)*.50+np.array([0,0,.125]));print('thigh',round(settle(p,(sd,))*1000,1),round(free(p,sd)*1000,1))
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
exec(open('syll.py').read())
for n in ('sukhasana','jalandhara','nadi-r','nadi-l','navasana','uddiyana','supine-breath','paschimottanasana','utthita-trikonasana','dhyana','body-front','tadasana','anjali','utthita-parsvakonasana'):
  print('hand to body %-22s'%n,[round(gap(P_(n),x,OTH)*1000,1) for x in('_l','_r')])
bad=[x for x in PN if np.abs(HD[PN.index(x)]).max()>2.33];print('too far',bad)
for n in('tadasana','vrksasana','utthita-trikonasana','virabhadrasana-2','virabhadrasana-1','utkatasana','setu-bandha','adho-mukha-svanasana','uttanasana','dog-wall','utthita-parsvakonasana'):
  p=P_(n);print('feet %-24s'%n,*[round(np.sort(skin(p,np.nonzero(W4[:,[I('foot'+sd),I('ball'+sd)]].sum(1)>.6)[0])[:,2])[6]*1000,1) for sd in('_l','_r')])
def quat(M):
  K_=np.array([[M[0,0]-M[1,1]-M[2,2],0,0,0],[M[0,1]+M[1,0],M[1,1]-M[0,0]-M[2,2],0,0],[M[0,2]+M[2,0],M[1,2]+M[2,1],M[2,2]-M[0,0]-M[1,1],0],[M[2,1]-M[1,2],M[0,2]-M[2,0],M[1,0]-M[0,1],np.trace(M)]])/3;w,v=np.linalg.eigh(K_);x=v[:,3];return x[[3,0,1,2]]
OUT=np.array([[np.r_[np.round(quat(G[p,b])*32000),np.round(HD[p,b]*14000)] for b in range(B)] for p in range(len(PN))]);assert np.abs(OUT).max()<32767;OUT=OUT.astype('<i2')
sunq=OUT[len(use):len(use)+154];key=np.concatenate([OUT[:len(use)],OUT[len(use)+154:]]);pn=use+PN[len(use)+154:];pp=[D['poses'][i]['p'] for i in ui]+[D['poses'][names.index('sukhasana')]['p']]+[D['poses'][names.index(y)]['p'] if y else [] for _,y in SY]
pp=json.loads(json.dumps(pp).replace('#B9876A','#CDBB92').replace('#9C8C70','#DAD3C1'));head=json.dumps(dict(who=WHO,look=CF['look'],tp=CF['tp'],bt=CF['bt'],toon=CF.get('toon',0),teach=CF.get('teach',0),iris=CF.get('iris',1),line=CF.get('line',0),paint=CF.get('paint',0),pe=[CF.get('ex',0),CF.get('ew',1),CF.get('eh',1)],bald=int(CF['hair']=='none'),n=N+XN,nb=NB,t=T+len(XT),bones=BN,parent=par_,joints=J.round(5).tolist(),palm=axes,ex=D['ex'],f=H['f'],steps=14,lid=int((np.abs(lid).max(1)>0).sum()),poses=pn,props=pp),separators=(',',':')).encode();head+=b' '*(-(len(head)+4)%4)
out=len(head).to_bytes(4,'little')+head+r0.tobytes()+np.round(XR*18000).astype('<i2').tobytes()+r1.tobytes()+np.round(XV*16000).astype('<i2').tobytes()+ix.astype('u1').tobytes()+(np.zeros((XN,4),'u1')+np.array([BN.index('head'),0,0,0],'u1')).tobytes()+np.round(w4*255).astype('u1').tobytes()+(np.zeros((XN,4),'u1')+np.array([255,0,0,0],'u1')).tobytes()+np.round(tone*255).astype('u1').tobytes()+np.zeros((XN,3),'u1').tobytes()+tri.tobytes()+XT.astype('<u2').tobytes()+sunq.tobytes()+key.tobytes()+np.nonzero(np.abs(lid).max(1)>0)[0].astype('<u2').tobytes()+np.round(lid[np.abs(lid).max(1)>0]*32000).astype('<i2').tobytes()
z=gzip.compress(out,9);open(f'{WHO}.bin','wb').write(z);print(len(z))
