# standing
def up(s,w=.012):   # both arms beside the ears, palms joined
  for x in SDS: s.rot('clavicle'+x,'f',16*SG[x])
  h=(s.at('upperarm_l')+s.at('upperarm_r'))/2;s.arms((h[0]+.02,w,h[2]+.505),(.1,1,0),(0,0,1),(0,-1,0),'closed');join(s.p);return s
def lace_up(s):
  for x in SDS: s.rot('clavicle'+x,'f',18*SG[x])
  h=(s.at('upperarm_l')+s.at('upperarm_r'))/2
  for x,o in(('_l',.010),('_r',-.010)): m=SG[x];s.limb(x,(h[0]+.02+o,m*.085,h[2]+.495),(0,m,0)).hand(x,(0,-m,.10),(0,0,1)).fing(x,'lace')
  return s
s=bf()
for x in SDS: s.tip(x,38)
s.legs((0,.0,0),(1,0,0),rel='foot') if 0 else None;lace_up(s).drop().name('tada-toes')
lace_up(bf()).name('tada-up')
s=up(bf()).spine('l',-8,-9,-10,-8,-4).name('hastottana')
s=bf();f0={x:s.at('foot'+x) for x in SDS};s.shift((.055,0,-.004));[s.limb(x,f0[x],(1,0,0),True).foot(x,(1,SG[x]*.18,0)) for x in SDS];s.spine('l',-13,-14,-14,-14,-8)
for x in SDS: m=SG[x];s.limb(x,(-.03,m*.155,.955),(-1,m*.55,0)).hand(x,(.45,-m*.25,-.85),(.25,-m,-.1)).fing(x,'rest')
s.touch((0,-1,0)).soft().drop().name('ardha-chakrasana')
def wide(s,w=.24):
  p=s.p;d=w-.11;z=.752-np.sqrt(.752**2-d*d);s.shift((0,0,-z));[s.limb(x,(-.02,SG[x]*w,.066),(1,0,0),True).foot(x,(1,SG[x]*.12,0)) for x in SDS];return s
def kati(sg):
  s=bf();s.rot('pelvis','u',14*sg);s.spine('u',15*sg,16*sg,18*sg,14*sg,18*sg);wide(s);a=np.radians(63*sg);d=np.array([np.cos(a),np.sin(a),0])
  for x in SDS: h=s.at('upperarm'+x);s.limb(x,h+d*.522,(0,0,-1)).hand(x,d,np.cross([0,0,1],d)*-SG[x]).fing(x,'closed')
  return s
kati(-1).name('kati-r');kati(1).name('kati-l')
s=wide(bf())
for x in SDS: h=s.at('upperarm'+x);s.limb(x,h+np.array([.522,0,0]),(0,0,-1)).hand(x,(1,0,0),(0,-SG[x],0)).fing(x,'closed')
s.name('kati-front')
# loosening: neck, shoulders, trunk, knees, ankles
for n,ax_,a,b in(('neck-l','u',22,42),('neck-r','u',-22,-42),('neck-f','l',26,20),('neck-b','l',-24,-22),('neck-sl','f',-16,-20),('neck-sr','f',16,20)): bf().spine(ax_,0,0,0,a,b).name(n)
def level(s,d,pn,kind='closed'):
  for x in SDS: m=SG[x];h=s.at('upperarm'+x);dd=np.array([d[0],d[1]*m,d[2]]);s.limb(x,h+dd*.522,(-.3,0,-1)).hand(x,dd,(pn[0],pn[1]*m,pn[2])).fing(x,kind)
  return s
level(bf(),(0,1,0),(0,0,-1)).name('arms-side');level(bf(),(1,0,0),(0,-1,0)).name('arms-front');up(bf()).name('arms-up');level(bf(),(-.62,.16,-.77),(0,-1,0)).name('arms-back')
def side(sg): s=level(wide(bf(),.2),(0,1,0),(0,0,-1));return s.spine('f',11*sg,12*sg,13*sg,5*sg,4*sg)
side(1).name('side-r');side(-1).name('side-l');level(wide(bf(),.2),(0,1,0),(0,0,-1)).name('side-0')
def squat(z,knee,tip=0,lean=0,back=.0):
  s=bf();f0={x:s.at('foot'+x) for x in SDS};s.shift((-back,0,-z));s.trunk('l',lean) if lean else None
  h=.055*(tip>0)
  for x in SDS: s.limb(x,f0[x]+np.array([0,0,h]),(1,SG[x]*knee,0),True).foot(x,(1,SG[x]*(.15+knee*.5),0));tip and s.tip(x,tip)
  return s
level(squat(.27,.05,0,28,.20),(1,0,0),(0,0,-1)).drop().name('squat-front')
level(squat(.34,.95,34,0,.02),(1,0,0),(0,0,-1)).drop().name('squat-toes')
s=bf()
for x in SDS: s.tip(x,38)
s.drop().name('toes')
def oneleg(foot,pole,toes,sole=(0,0,-1)): s=bf();s.limb('_r',foot,pole,True).foot('_r',toes,sole);return s
oneleg((-.42,-.11,.42),(1,0,-.4),(-.35,0,-1),(-1,0,.35)).name('knee-back');oneleg((.36,-.10,.17),(1,0,.6),(.9,0,.45),(.45,0,-.9)).name('knee-front')
oneleg((.20,-.11,.155),(1,0,.3),(.75,0,-.66),(-.66,0,-.75)).name('ankle-point');oneleg((.20,-.11,.14),(1,0,.3),(.72,0,.70),(.70,0,-.72)).name('ankle-flex')
def run(k):
  o='_l' if k=='_r' else '_r';s=bf();m=SG[k];s.limb(k,(.10,m*.10,.50),(1,0,.6),True).foot(k,(.85,0,-.5),(-.5,0,-.85));s.tip(o,16)
  for x in SDS:
    q=SG[x];h=s.at('upperarm'+x);fw=x==o
    s.limb(x,h+np.array([.30,-q*.02,-.10] if fw else [.02,q*.06,-.33]),(-1,q*.3,-.6) if fw else (-1,q*.3,.1)).hand(x,(.55,-q*.2,.8) if fw else (.9,-q*.1,-.1),(0,-1*q,0)).fing(x,'fist')
  return s.drop()
run('_r').name('run-r');run('_l').name('run-l')
def pushti(sg):   # fists beside one foot, then over the head to the other side
  s=wide(bf(),.42);
  if sg: s.trunk('l',62);s.rot('spine_01','u',12*sg);s.rot('spine_02','u',12*sg);s.spine('l',12,12,10,6,0);t=s.at('foot_l' if sg>0 else 'foot_r');[s.limb(x,(t[0]+.13,t[1]-sg*.04+SG[x]*.045,.36),(-.2,SG[x],0)).hand(x,(.2,0,-1),(0,-SG[x],0)).fing(x,'fist') for x in SDS]
  else:
    for x in SDS: s.rot('clavicle'+x,'f',14*SG[x])
    h=(s.at('upperarm_l')+s.at('upperarm_r'))/2;s.spine('l',-5,-5,-5,-5,0);s.arms((h[0]-.04,.045,h[2]+.47),(.1,1,0),(0,0,1),(0,-1,0),'fist')
  return s
pushti(1).drop().name('pushti-l');pushti(0).drop().name('pushti-up');pushti(-1).drop().name('pushti-r')
# kneeling
s=Pose('kneel');s.inside=1;s.arms((-.115,.095,.375),(-.35,1,-.1),(.1,-1,0),(-1,0,0),'fist');s.touch((-1,0,0)).soft();s.trunk('l',50).spine('l',12,12,10,-8,-14).drop().name('mandukasana')
s=Pose('kneel');s.aim('thigh_l','calf_l',(0,0,-1)).aim('thigh_r','calf_r',(0,0,-1));s.drop();g0,h0=G[s.p].copy(),HD[s.p].copy()
for a in range(0,40,2):   # the hips stay over the knees, the back bends until the hands reach the heels
  G[s.p],HD[s.p]=g0.copy(),h0.copy();[s.aim('thigh'+x,'calf'+x,(-.02-a*.004,0,-1)) for x in SDS];s.trunk('l',-4-a*.35).spine('l',-20-a*.35,-22-a*.35,-22-a*.35,-20,-12);ms=[]
  for x in SDS: t=s.at('foot'+x);s.limb(x,(t[0]+.01,t[1]+SG[x]*.012,t[2]+.075),(-1,SG[x]*.2,0));ms.append(s.miss)
  if max(ms)<.004: break
print('ushtrasana',a,ms);[s.hand(x,(-1,0,-.25),(0,0,-1)).fing(x,'drape') for x in SDS];s.touch((0,0,-1)).drop().name('ushtrasana')
def frog(): s=Pose('kneel');[s.limb(x,(-.27,SG[x]*.055,.035),(.75,SG[x]*.85,-.55),True).foot(x,(-1,-SG[x]*.12,0),(0,0,1)) for x in SDS];return s.drop()
s=frog()
for x in SDS: m=SG[x];s.rot('clavicle'+x,'f',14*m);s.limb(x,(-.37,-m*.035,.60),(.2,m*.35,1)).hand(x,(-.05,-m*.55,-1),(1,0,0)).fing(x,'closed')
s.touch((1,0,0)).soft();print('knees',[round(np.sort(skin(s.p,np.nonzero(W4[:,I('calf'+x)]>.4)[0])[:,2])[5],3) for x in SDS]);s.name('uttana-mandukasana')
s=Pose('balasana');s.name('shashankasana')
# sitting
def kneeup(s,sd,to): return s.limb(sd,to,(.2,0,1),True).foot(sd,(1,0,0))
s=Pose('dandasana');kneeup(s,'_r',(-.03,-.045,.066));s.spine('u',-20,-20,-20,-16,-16);s.limb('_l',(.045,-.155,.13),(.6,.6,.3)).hand('_l',(.75,-.05,-.65),(0,1,0)).fing('_l','drape');s.limb('_r',(-.66,-.10,.03),(-.4,-1,0)).hand('_r',(-1,-.25,0),(0,0,-1)).fing('_r','floor');s.flat('_r').soft('_l');s.drop().name('vakrasana')
s=Pose('dandasana');s.limb('_l',(-.40,-.20,.055),(1,.55,-.25),True).foot('_l',(-.8,-.6,0),(.2,-.3,.9));s.limb('_r',(-.13,.225,.066),(.15,-.25,1),True).foot('_r',(1,.1,0));s.spine('u',-22,-22,-22,-16,-16);s.limb('_l',(-.05,.02,.24),(.7,.5,.2)).hand('_l',(.5,.55,-.65),(-.6,.8,0)).fing('_l','drape');s.limb('_r',(-.66,-.08,.03),(-.4,-1,0)).hand('_r',(-1,-.25,0),(0,0,-1)).fing('_r','floor');s.flat('_r').soft('_l');s.drop().name('ardha-matsyendrasana')
s=Pose('dandasana');s.limb('_l',(-.37,-.27,.055),(1,.25,-.45),True).foot('_l',(-.75,-.65,0),(.1,-.2,.95));s.limb('_r',(-.36,.29,.075),(1,-.25,.25),True).foot('_r',(-.75,.65,0),(.1,.2,.95))
s.rot('clavicle_r','f',-18).limb('_r',(-.560,.0,.470),(.1,-.25,1)).hand('_r',(-.05,.12,-1),(1,0,0)).fing('_r','hold');s.limb('_l',(-.525,.0,.330),(-.2,1,-.6)).hand('_l',(-.05,-.10,1),(-1,0,0)).fing('_l','hold');s.soft('_l').drop().name('gomukhasana')
s=Pose('padmasana');up(s).name('parvatasana')
s=Pose('padmasana')
for x in SDS: m=SG[x];s.limb(x,(-.215,m*.045,.23+.02*m),(-.5,m,0)).hand(x,(-.1,-m,.12),(-1,0,0)).fing(x,'grip' if m>0 else 'rest')
base=s
g0,h0=G[s.p].copy(),HD[s.p].copy()
for a in range(70,30,-2):
  G[s.p],HD[s.p]=g0.copy(),h0.copy();s.trunk('l',a).spine('l',12,12,10,2,-8);z=skin(s.p)[:NB];hd=W4[:NB,I('head')]>.5
  if z[hd,2].min()>.004+np.sort(z[~hd,2])[8]: break
print('yogamudra',a);s.drop().name('yogamudrasana')
s=Pose('janu-sirsasana-a');t={x:s.at('hand'+x) for x in SDS};g0,h0=G[s.p].copy(),HD[s.p].copy()
for a in range(-46,0,2):
  G[s.p],HD[s.p]=g0.copy(),h0.copy();s.trunk('l',a).spine('l',-6,-6,-6,14,12);ms=[]
  for x in SDS: s.limb(x,t[x],(0,SG[x],-.3));ms.append(s.miss)
  if max(ms)<0: break
print('mahamudra',a,ms);s.drop().name('mahamudra')
# lying on the belly
def pr(): return Pose('prone')
s=pr()
for x in SDS: m=SG[x];s.limb(x,(-.12,m*.17,.05),(0,m,.2)).hand(x,(-1,0,0),(0,0,-1)).fing(x,'closed')
s.flat();s.name('prone-arms')
s=Pose('prone-arms')
for x in SDS: s.rot('thigh'+x,'l',20);s.foot(x,(-1,0,.30),(-.30,0,-1) if 0 else (.30,0,1))
s.name('shalabhasana')
s=pr()
for x in SDS: m=SG[x];s.rot('thigh'+x,'u',-13*m)
s.spine('l',-6,-7,-5,4,4);h=s.at('head');s.drop()
for x,z,q in(('_l',.030,.085),('_r',.056,.105)): m=SG[x];s.limb(x,(h[0]+.045,m*.095,z),(.1,m*.6,-1)).hand(x,(.05,-m,0),(0,0,-1)).fing(x,'closed')
hv=np.nonzero((W4[:,I('head')]>.5)&(np.arange(N)<NB))[0]
for _ in range(25):   # the forehead rests on the hands
  z=np.sort(skin(s.p,hv)[:,2])[8]
  if z<.080: break
  s.rot('neck_01','l',1.5)
print('forehead',round(z,3))
s.flat('_l').drop().name('makarasana')
s=pr()
for x in SDS: s.rot('thigh'+x,'l',24);s.rot('calf'+x,'l',92);s.foot(x,(-.45,0,1),(-1,0,-.45) if 0 else (-1,0,-.45))
s.spine('l',-15,-16,-16,-18,-12);s.drop()
for x in SDS: t=s.at('foot'+x);s.limb(x,(t[0]+.05,t[1]+SG[x]*.05,t[2]-.03),(0,SG[x],-.2)).hand(x,(-1,-SG[x]*.35,.2),(-.2,-SG[x],0)).fing(x,'hold')
s.soft().drop().name('dhanurasana')
# lying on the back
def su(): s=Pose('supine-bent');return s
def leg(s,x,d,k=None): return s.aim('thigh'+x,'calf'+x,d).aim('calf'+x,'foot'+x,k or d)
def feet(s,x,d): d=np.array(d,float);n=np.array([d[2],0,-d[0]]);return s.foot(x,tuple(n*-.94+d*.34) if 0 else tuple(np.array([-d[2],0,d[0]])*.8+d*.6),tuple(d*.8-np.array([-d[2],0,d[0]])*.6))
s=su();[feet(leg(s,x,(1,0,.0)),x,(1,0,0)) for x in SDS];s.drop().name('supine-long')
for n,a in(('uttanapada-30',30),('uttanapadasana',45),('ardha-halasana',89)):
  s=su();d=(np.cos(np.radians(a)),0,np.sin(np.radians(a)));[feet(leg(s,x,d),x,d) for x in SDS];s.drop().name(n)
def pav(both,head):
  s=su();ls=SDS if both else('_r',)
  for x in SDS:
    m=SG[x]
    if x in ls: leg(s,x,(-.62,.02*m,.78),(.93,0,-.20));feet(s,x,(.93,0,-.2))
    else: feet(leg(s,x,(1,0,0)),x,(1,0,0))
  if head: s.spine('l',6,12,16,30,22)
  for x,o in(('_l',.010),('_r',-.010)):
    m=SG[x];c=0 if both else -.09;k=s.at('calf_r');s.limb(x,(k[0]+.085+o,c+m*.075,k[2]+.055),(-.4,m,-.35)).hand(x,(.15,-m,-.05),(-.35,0,-1)).fing(x,'lace')
  s.touch((-.35,0,-1));return s.drop()
pav(0,0).name('pavana-one');pav(1,0).name('pavana-low');pav(1,1).name('pavanamuktasana')
s=su();[feet(leg(s,x,(1,0,0)),x,(1,0,0)) for x in SDS];s.spine('l',16,14,-14,-58,-46)
for x in SDS: m=SG[x];s.limb(x,(.03,m*.10,.20),(-.3,m*.6,-1)).hand(x,(1,-m*.1,0),(0,0,-1)).fing(x,'closed')
s.touch((0,0,-1)).soft().drop().name('sarala-matsyasana')
s=Pose('salamba-sarvangasana');c=s.at('neck_01');s.f,s.l=np.array([1.,0,0]),np.array([0,1.,0]);s.all('l',38,(-.18,0,.06));s.rot('neck_01','l',-38);d=(-.10,0,1);[leg(s,x,d) for x in SDS];[feet(s,x,d) for x in SDS];s.drop()
for x in SDS: m=SG[x];h=s.at('thigh'+x);s.limb(x,(h[0]+.055,m*.10,h[2]-.085),(.25,m*.25,-1)).hand(x,(.35,-m*.15,1),(-.9,0,.35)).fing(x,'spread')
s.touch((-1,0,.2)).soft().drop().name('viparitakarani')
s=Pose('supine-long');s.all('l',26.5,(.72,0,.05));s.drop()
for x in SDS: s.foot(x,(1,0,-.02))
s.spine('l',-2,-3,-4,-12,-8);s.drop()
for x in SDS: h=s.at('upperarm'+x);s.limb(x,(h[0]+.02,h[1]+SG[x]*.02,.03),(-1,SG[x]*.2,0)).hand(x,(1,0,0),(0,0,-1)).fing(x,'floor')
s.flat().name('purvottanasana')
# hand gestures and breathing in the seat
s=Pose('sukhasana');[s.fing(x,'curl',('middle','ring','pinky')) for x in SDS];[settle(s.p,(x,)) for x in SDS];s.name('chinmaya','sukhasana')
s=Pose('jnana');s.inside=1;[s.fing(x,'fist') for x in SDS];[settle(s.p,(x,)) for x in SDS];s.soft().name('adi','sukhasana')
s=Pose('sukhasana');s.inside=1
for x in SDS: m=SG[x];s.limb(x,(.085,m*.088,.325),(-.2,m,-.2)).hand(x,(.12,-m,-.02),(0,0,1)).fing(x,'fist')
s.touch((-1,0,0)).soft().name('brahma','sukhasana')
s=Pose('sukhasana');h=s.at('head')
for x in SDS: m=SG[x];s.limb(x,(h[0]+.035,m*.135,h[2]-.035),(.25,m,-.12)).hand(x,(-.25,-m*.45,.85),(0,-m,-.1)).fing(x,'curl',('middle','ring','pinky')).fing(x,'curl',('thumb',));s.fing(x,'closed',('index',))
s.name('bhramari','sukhasana')
