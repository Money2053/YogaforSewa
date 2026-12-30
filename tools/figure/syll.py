# ---------- postures named in the YCB syllabus for YPI and YWI. Built on the same skeleton from joint angles and contact points ----------
def desc(b):
  s={b}
  for x in ORD:
    if par_[x] in s: s.add(x)
  return sorted(s)
DS={n:desc(I(n)) for n in BN};SDS=('_l','_r');SG={'_l':1,'_r':-1}
class Pose:
  def __init__(s,base):
    global G,HD
    b=P_(base) if base in PN else None;G=np.concatenate([G,G[[b]]]);HD=np.concatenate([HD,HD[[b]]]);PN.append('?');s.p=len(PN)-1;p=s.p
    s.l=G[p,I('pelvis')]@np.array([1.,0,0]);s.l[2]=0;s.l/=np.linalg.norm(s.l);s.u=np.array([0,0,1.]);s.f=np.cross(s.l,s.u);s.g=G[p].copy();s.h=HD[p].copy()
  def v(s,a): return s.f*a[0]+s.l*a[1]+s.u*a[2]
  def at(s,n): h=HD[s.p,I(n)];return np.array([h@s.f,h@s.l,h[2]])
  def rot(s,b,axis,deg,skip=()):   # l: bend forward, u: turn to the left, f: lean to the right
    p=s.p;a=getattr(s,axis) if isinstance(axis,str) else axis;M=ax(a,np.radians(deg));c=HD[p,I(b)].copy()
    for d in DS[b]:
      if d in skip: continue
      G[p,d]=M@G[p,d];HD[p,d]=c+M@(HD[p,d]-c)
    return s
  def spine(s,axis,*degs):
    for b,d in zip(('spine_01','spine_02','spine_03','neck_01','head'),degs):
      if d: s.rot(b,axis,d)
    return s
  def shift(s,a): HD[s.p]+=s.v(a);return s
  def all(s,axis,deg,about): p=s.p;M=ax(getattr(s,axis),np.radians(deg));c=s.v(about);G[p]=np.einsum('ij,bjk->bik',M,G[p]);HD[p]=c+(HD[p]-c)@M.T;return s
  def chain(s,b):   # children follow their joints, directions stay
    p=s.p
    for d in ORD:
      if d in DS[b] and BN[d]!=b: HD[p,d]=HD[p,par_[d]]+G[p,par_[d]]@(J[d]-J[par_[d]])
    return s
  def aim(s,b,to,d):   # bone b points to its child in direction d
    p=s.p;a=HD[p,I(to)]-HD[p,I(b)];G[p,I(b)]=turn(a,s.v(d))@G[p,I(b)];return s.chain(b)
  def trunk(s,axis,deg):   # the trunk bends at the hips, legs stay
    p=s.p;feet=HD[p,I('foot_l')].copy();legs=[(b,G[p,b].copy()) for x in SDS for b in DS['thigh'+x]];s.rot('pelvis',axis,deg)
    for b,g in legs: G[p,b]=g
    for x in SDS: s.chain('thigh'+x)
    HD[p]+=feet-HD[p,I('foot_l')];return s
  def limb(s,sd,to,pole,leg=False,rel=None):   # hand or foot to a point, knee or elbow towards pole
    p=s.p;a,b,c=[I(x+sd) for x in(('thigh','calf','foot') if leg else ('upperarm','lowerarm','hand'))];A,K_,C=HD[p,a].copy(),HD[p,b].copy(),HD[p,c].copy();l1,l2=np.linalg.norm(J[b]-J[a]),np.linalg.norm(J[c]-J[b]);to=s.v(to)+(HD[p,I(rel)] if rel else 0);d=to-A;L=np.linalg.norm(d);d/=L;s.miss=L-(l1+l2);L=np.clip(L,abs(l1-l2)+.02,(l1+l2)*.9995);q_=s.v(pole);q_=q_-d*(q_@d);q_/=np.linalg.norm(q_);cs=np.clip((l1*l1+L*L-l2*l2)/(2*l1*L),-1,1);k=A+d*l1*cs+q_*l1*np.sqrt(1-cs*cs);e=A+d*L
    G[p,a]=turn(K_-A,k-A)@G[p,a];G[p,b]=turn(C-K_,e-k)@G[p,b];HD[p,b]=k;HD[p,c]=e
    if leg: HD[p,I('ball'+sd)]=e+G[p,c]@(J[I('ball'+sd)]-J[c])
    else: rigid(p)
    return s
  def hand(s,sd,fd,pn):   # direction of the fingers and of the palm. The forearm takes half of the turn
    p=s.p;h_=I('hand'+sd);e_=I('lowerarm'+sd);mid,ac,pr=AX[sd];fd=s.v(fd);fd/=np.linalg.norm(fd);pn=s.v(pn);pn=pn-fd*(pn@fd);pn/=np.linalg.norm(pn);R0=np.stack([mid,pr,np.cross(mid,pr)],1);new=np.stack([fd,pn,np.cross(fd,pn)],1)@R0.T;old=G[p,h_].copy()
    for b in DS['hand'+sd]: G[p,b]=new@old.T@G[p,b]
    fa=HD[p,h_]-HD[p,e_];fa/=np.linalg.norm(fa);M=new@G[p,e_].T;an=2*np.arctan2(np.array([M[2,1]-M[1,2],M[0,2]-M[2,0],M[1,0]-M[0,1]])@fa/2,(1+np.trace(M))/2+1e-9);an=(an+np.pi)%(2*np.pi)-np.pi;G[p,e_]=ax(fa,np.clip(an,-2.2,2.2)*.55)@G[p,e_];rigid(p);return s
  def foot(s,sd,toes,sole=(0,0,-1)):
    p=s.p;c,b=I('foot'+sd),I('ball'+sd);t0=J[b]-J[c];n0=np.array([0,0,-1.]);t0=t0-n0*(t0@n0);t0/=np.linalg.norm(t0);t1=s.v(toes);t1/=np.linalg.norm(t1);n1=s.v(sole);n1=n1-t1*(n1@t1);n1/=np.linalg.norm(n1);M=np.stack([t1,n1,np.cross(t1,n1)],1)@np.stack([t0,n0,np.cross(t0,n0)],1).T;G[p,c]=M;G[p,b]=M;HD[p,b]=HD[p,c]+M@(J[b]-J[c]);return s
  def tip(s,sd,deg):   # the heel lifts, the toes stay flat
    p=s.p;b=I('ball'+sd);g=G[p,b].copy();s.rot('foot'+sd,'l',deg);G[p,b]=g;return s
  def fing(s,sd,kind,only=FING+('thumb',)):
    p=s.p
    if kind in('closed','floor','spread','soft','rest','drape'): fingers(p,sd,kind,only);return s
    mid,ac,pr=AX[sd];Hh=G[p,I('hand'+sd)];curl={'fist':(1.38,1.65,1.05),'curl':(1.30,1.55,.90),'hold':(.70,.80,.50),'lace':(.02,.03,.02),'grip':(1.0,1.1,.7)}[kind]
    for f in FING:
      if f not in only: continue
      k=[I(f'{f}_0{i}'+sd) for i in(1,2,3)];s_=0 if kind!='lace' else np.sin(np.radians(dict(index=3,middle=0,ring=-3,pinky=-7)[f]));d=mid*np.sqrt(1-s_*s_)+ac*s_;ca=np.cross(d,pr);t_=0
      for i,c in enumerate(curl): t_+=c;b=k[i];rd=J[k[1]]-J[k[0]] if i==0 else J[k[2]]-J[k[1]];G[p,b]=Hh@ax(ca,t_)@turn(rd,d)
    if 'thumb' in only:
      ds={'fist':[(.80,.30,.52),(.70,-.35,.62),(.45,-.75,.48)],'hold':[(.75,.45,.48),(.80,.05,.60),(.80,-.15,.58)],'grip':[(.72,.45,.52),(.72,-.10,.68),(.60,-.45,.66)],'curl':[(.8,.5,.2)]*3,'lace':[(.72,.66,.2),(.85,.5,.16),(.9,.4,.14)]}[kind]
      if kind=='fist' and getattr(s,'inside',0): ds=[(.88,-.05,.46),(.80,-.45,.40),(.70,-.62,.34)]
      for i,d in enumerate(ds): b=I(f'thumb_0{i+1}'+sd);rd=J[I('thumb_02'+sd)]-J[I('thumb_01'+sd)] if i==0 else J[I('thumb_03'+sd)]-J[I('thumb_02'+sd)];G[p,b]=Hh@turn(rd,mid*d[0]+ac*d[1]+pr*d[2])
    rigid(p);return s
  def arms(s,to,pole,fd=None,pn=None,kind=None,rel=None):   # both sides alike; the second number is the distance to the side
    for x in SDS:
      m=lambda a:(a[0],a[1]*SG[x],a[2]);s.limb(x,m(to),m(pole),rel=rel and rel+x)
      if fd: s.hand(x,m(fd),m(pn))
      if kind: s.fing(x,kind)
    return s
  def legs(s,to,pole,toes=None,sole=(0,0,-1),rel=None):
    for x in SDS:
      m=lambda a:(a[0],a[1]*SG[x],a[2]);s.limb(x,m(to),m(pole),True,rel=rel and rel+x)
      if toes: s.foot(x,m(toes),m(sole))
    return s
  def drop(s): p=s.p;HD[p][:,2]-=np.sort(skin(p)[:NB,2])[8]-.0002;return s
  def soft(s,*sds): s.fr=[round(free(s.p,x)*1000,1) for x in sds or SDS];return s
  def touch(s,dn,*sds):
    for x in sds or SDS: settle(s.p,(x,),s.v((dn[0],dn[1]*SG[x],dn[2])));
    return s
  def flat(s,*sds):
    for x in sds or SDS: floor(s.p,x)
    return s
  def name(s,n,prop=None):
    PN[s.p]=n;SY.append((n,prop));lo=np.sort(skin(s.p)[:NB,2])[8]*1000;lo<-4 and print(WHO,'BELOW',n,round(lo,1));return s
SY=[]
def bf(): return Pose('body-front')
STAND=(-.02,.11,.066);UPZ=1.755
def armsup(s,z=0,kind='closed'):
  for x in SDS: s.rot('clavicle'+x,'f',-14*SG[x]*-1)
  return s
exec(open('syll_list.py').read())
