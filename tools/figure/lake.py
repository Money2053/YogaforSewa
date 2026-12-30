import bpy,sys,numpy as np,math
from mathutils import noise,Vector
OUT,VIEW,W,H,SPP=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5])
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.render.engine='CYCLES';C=S.cycles;C.device='CPU';C.samples=SPP;C.use_denoising=True;C.max_bounces=6;C.transparent_max_bounces=24;S.render.resolution_x=W;S.render.resolution_y=H;S.view_settings.view_transform='Standard'
rng=np.random.default_rng(4)
def lin(h): c=np.array([int(h[i:i+2],16)/255 for i in(1,3,5)]);return (*np.where(c<.04045,c/12.92,((c+.055)/1.055)**2.4),1.)
def mat(n): m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;t.nodes.clear();o=t.nodes.new('ShaderNodeOutputMaterial');return m,t,o
def N(t,k,**v):
  n=t.nodes.new('ShaderNode'+k)
  for a,b in v.items():
    if a in n.inputs.keys() or a.isdigit(): n.inputs[int(a) if a.isdigit() else a].default_value=b
    else: setattr(n,a,b)
  return n
def mesh(n,v,f,m,smooth=True,col=None):
  me=bpy.data.meshes.new(n);me.from_pydata([tuple(x) for x in v],[],[tuple(int(i) for i in x) for x in f]);me.update()
  if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
  if col is not None: a=me.color_attributes.new('Col','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.c_[col,np.ones(len(col))].astype('f4').ravel())
  o=bpy.data.objects.new(n,me);S.collection.objects.link(o);me.materials.append(m);return o
# the air between the eye and the far hills: warm near the sun, cooler to the side
def haze(t,sh,o,far,top=1.):
  cd=N(t,'CameraData');d=N(t,'Math',operation='DIVIDE');t.links.new(cd.outputs['View Distance'],d.inputs[0]);d.inputs[1].default_value=-far;e=N(t,'Math',operation='EXPONENT');t.links.new(d.outputs[0],e.inputs[0]);i=N(t,'Math',operation='SUBTRACT');i.inputs[0].default_value=1;t.links.new(e.outputs[0],i.inputs[1])
  g=N(t,'NewGeometry');s=N(t,'SeparateXYZ');t.links.new(g.outputs['Position'],s.inputs[0]);mr=N(t,'MapRange');mr.inputs[1].default_value=-900;mr.inputs[2].default_value=900;t.links.new(s.outputs['X'],mr.inputs[0]);r=N(t,'ValToRGB');t.links.new(mr.outputs[0],r.inputs[0]);cr=r.color_ramp;cr.elements[0].color=lin('#E9D5B4');cr.elements[1].color=lin('#C6CFC4');x=cr.elements.new(.52);x.color=lin('#FBE3BC')
  em=N(t,'Emission',Strength=1.0);t.links.new(r.outputs[0],em.inputs[0]);mx=N(t,'MixShader');t.links.new(i.outputs[0],mx.inputs[0]);t.links.new(sh.outputs[0],mx.inputs[1]);t.links.new(em.outputs[0],mx.inputs[2]);t.links.new(mx.outputs[0],o.inputs[0])
# sky
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;t=w.node_tree;t.nodes.clear();o=N(t,'OutputWorld');bg=N(t,'Background',Strength=1.0);tc=N(t,'TexCoord');s=N(t,'SeparateXYZ');t.links.new(tc.outputs['Generated'],s.inputs[0]);r=N(t,'ValToRGB');t.links.new(s.outputs['Z'],r.inputs[0]);cr=r.color_ramp
cr.elements[0].position=0;cr.elements[0].color=lin('#FCE2B8');cr.elements[1].position=.75;cr.elements[1].color=lin('#9FB9B8')
for p,c in((.10,'#F9E4C4'),(.22,'#EFE3CF'),(.42,'#CBD5CB')): x=cr.elements.new(p);x.color=lin(c)
SUN=Vector((.02,1,.150) if VIEW=='wide' else (-.12,1,.17)).normalized()
dt=N(t,'VectorMath',operation='DOT_PRODUCT');t.links.new(tc.outputs['Generated'],dt.inputs[0]);dt.inputs[1].default_value=SUN
def glow(k,a):
  p=N(t,'Math',operation='POWER',use_clamp=True);t.links.new(dt.outputs['Value'],p.inputs[0]);p.inputs[1].default_value=k;m=N(t,'Math',operation='MULTIPLY');t.links.new(p.outputs[0],m.inputs[0]);m.inputs[1].default_value=a;return m
a=glow(30,.35);b=glow(700,.9);c=glow(9000,9.);ad=N(t,'Math',operation='ADD');t.links.new(a.outputs[0],ad.inputs[0]);t.links.new(b.outputs[0],ad.inputs[1]);ae=N(t,'Math',operation='ADD');t.links.new(ad.outputs[0],ae.inputs[0]);t.links.new(c.outputs[0],ae.inputs[1])
em=N(t,'Background',Color=lin('#FFD79A'));t.links.new(ae.outputs[0],em.inputs[1])
# soft high clouds
mp=N(t,'Mapping');mp.inputs['Scale'].default_value=(1.6,1.6,9);t.links.new(tc.outputs['Generated'],mp.inputs[0]);nz=N(t,'TexNoise',Scale=2.2,Detail=7.,Roughness=.56);t.links.new(mp.outputs[0],nz.inputs['Vector']);cr2=N(t,'ValToRGB');t.links.new(nz.outputs[0],cr2.inputs[0]);cr2.color_ramp.elements[0].position=.48;cr2.color_ramp.elements[1].position=.78;cm=N(t,'Mix',data_type='RGBA');cm.inputs[7].default_value=lin('#FFF1DA');mm=N(t,'Math',operation='MULTIPLY');t.links.new(cr2.outputs[0],mm.inputs[0]);mm.inputs[1].default_value=.62;t.links.new(mm.outputs[0],cm.inputs[0]);t.links.new(r.outputs[0],cm.inputs[6]);t.links.new(cm.outputs[2],bg.inputs[0])
sm=N(t,'AddShader');t.links.new(bg.outputs[0],sm.inputs[0]);t.links.new(em.outputs[0],sm.inputs[1]);t.links.new(sm.outputs[0],o.inputs[0])
l=bpy.data.lights.new('sun','SUN');l.energy=4.2;l.angle=.03;l.color=(1,.80,.55);lo=bpy.data.objects.new('sun',l);S.collection.objects.link(lo);lo.visible_glossy=False;lo.rotation_euler=Vector((-.30,1,.30)).normalized().to_track_quat('Z','Y').to_euler()
# water
m,t,o=mat('water');g=N(t,'BsdfGlossy',Roughness=.05,Color=(.80,.83,.80,1));df=N(t,'BsdfDiffuse',Color=lin('#3E5F55'));fr=N(t,'LayerWeight',Blend=.35);mx=N(t,'MixShader');mr=N(t,'MapRange');mr.inputs[3].default_value=.45;mr.inputs[4].default_value=1.;t.links.new(fr.outputs['Facing'],mr.inputs[0]);t.links.new(mr.outputs[0],mx.inputs[0]);t.links.new(df.outputs[0],mx.inputs[1]);t.links.new(g.outputs[0],mx.inputs[2])
ge=N(t,'NewGeometry');mp=N(t,'Mapping');mp.inputs['Scale'].default_value=(.5,1.6,1);t.links.new(ge.outputs['Position'],mp.inputs[0]);nz=N(t,'TexNoise',Scale=1.1,Detail=3.);t.links.new(mp.outputs[0],nz.inputs['Vector']);bu=N(t,'Bump',Strength=.05,Distance=.12);t.links.new(nz.outputs[0],bu.inputs['Height']);t.links.new(bu.outputs[0],g.inputs['Normal']);haze(t,mx,o,900)
mesh('water',[(-6000,-30,0),(6000,-30,0),(6000,9000,0),(-6000,9000,0)],[(0,1,2,3)],m,False)
# hills with forest
def hill(n,y0,dep,xr,hf,col,far,seed,nx=420,ny=70,rough=1.):
  m,t,o=mat(n);nz=N(t,'TexNoise',Scale=.05,Detail=8.);ge=N(t,'NewGeometry');t.links.new(ge.outputs['Position'],nz.inputs['Vector']);r=N(t,'ValToRGB');t.links.new(nz.outputs[0],r.inputs[0]);r.color_ramp.elements[0].position=.35;r.color_ramp.elements[0].color=[c*.55 for c in lin(col)[:3]]+[1];r.color_ramp.elements[1].position=.7;r.color_ramp.elements[1].color=[min(1,c*1.3) for c in lin(col)[:3]]+[1];d=N(t,'BsdfDiffuse');t.links.new(r.outputs[0],d.inputs[0]);haze(t,d,o,far)
  X=np.linspace(*xr,nx);Y=np.linspace(0,1,ny);v=[];f=[]
  for q in Y:
    for x in X:
      p=math.sin(math.pi*min(1,q*1.0)*.5)**1.3;h=hf(x)*p;k=noise.fractal(Vector((x*.004+seed,q*dep*.004,seed)),1.,2.1,7)*.34*hf(x)*rough*min(1,q*4);v.append((x,y0+q*dep,max(-2,h+k*p-1.2)))
  for j in range(ny-1):
    for i in range(nx-1): a=j*nx+i;f.append((a,a+1,a+nx+1,a+nx))
  mesh(n,v,f,m);return np.array(v)
G=lambda x,c,w: math.exp(-((x-c)/w)**2)
hill('h5',4600,900,(-5200,5200),lambda x:420+560*G(x,-2300,900)+640*G(x,1750,1000)+330*G(x,3400,800)+180*G(x,300,800),'#4E6B66',1900,3.1,rough=.55)
hill('h4',2900,600,(-3400,3400),lambda x:120+390*G(x,-1900,700)+330*G(x,1500,620)+130*G(x,-500,500),'#46655B',1750,8.4,rough=.7)
h3=hill('h3',1500,420,(-1900,1900),lambda x:30+240*G(x,1250,480)+215*G(x,-1350,430),'#3E5E4C',1500,12.7)
h2=hill('h2',720,240,(-1000,1000),lambda x:6+118*G(x,760,250)+105*G(x,-800,240),'#35543F',1250,17.9)
# conifers
def tree(sd):
  r=np.random.default_rng(sd);v=[];f=[];n=9
  for k in range(13):
    q=k/12;z=.10+.86*q;rad=.17*(1-q)**.85+.012;b=len(v);v.append((0,0,z+.10));a0=r.random()*6
    for i in range(n*2): a=a0+i*math.pi/n;R=rad*(1.12 if i%2 else .62)*(.8+.4*r.random());v.append((R*math.cos(a),R*math.sin(a),z-.03*(i%2)))
    f+=[(b,b+1+i,b+1+(i+1)%(n*2)) for i in range(n*2)]
  b=len(v);v+=[(.012,0,0),(-.008,.01,0),(-.008,-.01,0),(0,0,.5)];f+=[(b,b+1,b+3),(b+1,b+2,b+3),(b+2,b,b+3)];return v,f
def forest(P,count,hmin,far,col,size,mk):
  m,t,o=mat('fir'+mk);d=N(t,'BsdfDiffuse',Color=lin(col));haze(t,d,o,far);ms=[]
  for s in range(4): v,f=tree(s+7);x=mesh('t'+mk+str(s),v,f,m,False);ms.append(x.data);bpy.data.objects.remove(x)
  Q=P[P[:,2]>hmin];pick=Q[rng.integers(0,len(Q),count)]+np.c_[rng.normal(0,3,count),rng.normal(0,3,count),np.zeros(count)]
  for i,p in enumerate(pick): o_=bpy.data.objects.new('f',ms[i%4]);S.collection.objects.link(o_);z=size*(.6+.8*rng.random());o_.location=(p[0],p[1],p[2]-1);o_.scale=(z,z,z);o_.rotation_euler=(0,0,rng.random()*6)
forest(h2,5200,1,1250,'#2C4A38',21,'a');forest(h3,6500,4,1500,'#38584A',24,'b')
# mist over the water
m,t,o=mat('mist');tc=N(t,'TexCoord');mp=N(t,'Mapping');mp.inputs['Scale'].default_value=(5,1,1.1);t.links.new(tc.outputs['UV'],mp.inputs[0]);oi=N(t,'ObjectInfo');ad=N(t,'VectorMath',operation='ADD');t.links.new(mp.outputs[0],ad.inputs[0]);t.links.new(oi.outputs['Location'],ad.inputs[1]);nz=N(t,'TexNoise',Scale=1.5,Detail=6.,Roughness=.55);t.links.new(ad.outputs[0],nz.inputs['Vector']);s=N(t,'SeparateXYZ');t.links.new(tc.outputs['UV'],s.inputs[0]);r=N(t,'ValToRGB');t.links.new(s.outputs['Y'],r.inputs[0]);e=r.color_ramp;e.elements[0].color=(0,0,0,1);e.elements[1].color=(0,0,0,1);x=e.elements.new(.16);x.color=(1,1,1,1);x=e.elements.new(.45);x.color=(.35,.35,.35,1)
q=N(t,'MapRange');q.inputs[1].default_value=.34;q.inputs[2].default_value=.72;t.links.new(nz.outputs[0],q.inputs[0]);mu=N(t,'Math',operation='MULTIPLY');t.links.new(r.outputs[0],mu.inputs[0]);t.links.new(q.outputs[0],mu.inputs[1]);mv=N(t,'Math',operation='MULTIPLY');t.links.new(mu.outputs[0],mv.inputs[0]);mv.inputs[1].default_value=.8;tr=N(t,'BsdfTransparent');em=N(t,'Emission',Color=lin('#FDEBCD'),Strength=1.);mx=N(t,'MixShader');t.links.new(mv.outputs[0],mx.inputs[0]);t.links.new(tr.outputs[0],mx.inputs[1]);t.links.new(em.outputs[0],mx.inputs[2]);t.links.new(mx.outputs[0],o.inputs[0])
for y,h,wd in((690,46,2600),(980,95,3400),(1460,150,4600),(2700,300,8000),(4400,520,12000)):
  me=bpy.data.meshes.new('mi');me.from_pydata([(-wd/2,0,0),(wd/2,0,0),(wd/2,0,h),(-wd/2,0,h)],[],[(0,1,2,3)]);uv=me.uv_layers.new();uv.data.foreach_set('uv',[0,0,1,0,1,1,0,1]);me.materials.append(m);x=bpy.data.objects.new('mi',me);S.collection.objects.link(x);x.location=(0,y,-h*.1)
# rock
m,t,o=mat('rock');b=N(t,'BsdfPrincipled',Roughness=.86);ge=N(t,'NewGeometry');n1=N(t,'TexNoise',Scale=2.4,Detail=12.,Roughness=.65);t.links.new(ge.outputs['Position'],n1.inputs['Vector']);r=N(t,'ValToRGB');t.links.new(n1.outputs[0],r.inputs[0]);r.color_ramp.elements[0].position=.32;r.color_ramp.elements[0].color=lin('#4A4A41');r.color_ramp.elements[1].position=.70;r.color_ramp.elements[1].color=lin('#A39A84');x=r.color_ramp.elements.new(.5);x.color=lin('#77735F')
n2=N(t,'TexNoise',Scale=1.6,Detail=8.,Roughness=.7);t.links.new(ge.outputs['Position'],n2.inputs['Vector']);sn=N(t,'SeparateXYZ');t.links.new(ge.outputs['Normal'],sn.inputs[0]);k=N(t,'Math',operation='MULTIPLY');t.links.new(sn.outputs['Z'],k.inputs[0]);t.links.new(n2.outputs[0],k.inputs[1]);kr=N(t,'ValToRGB');t.links.new(k.outputs[0],kr.inputs[0]);kr.color_ramp.elements[0].position=.52;kr.color_ramp.elements[1].position=.62;mc=N(t,'Mix',data_type='RGBA');t.links.new(kr.outputs[0],mc.inputs[0]);t.links.new(r.outputs[0],mc.inputs[6]);mc.inputs[7].default_value=lin('#6F7C4A');t.links.new(mc.outputs[2],b.inputs['Base Color'])
n3=N(t,'TexNoise',Scale=22.,Detail=10.,Roughness=.7);t.links.new(ge.outputs['Position'],n3.inputs['Vector']);bu=N(t,'Bump',Strength=.55,Distance=.02);t.links.new(n3.outputs[0],bu.inputs['Height']);t.links.new(bu.outputs[0],b.inputs['Normal']);t.links.new(b.outputs[0],o.inputs[0]);ROCK=m
def rock(cx,cy,a,bb,h,sd,flat=.0):
  bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=7);x=bpy.context.object;me=x.data;v=np.empty(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',v);v=v.reshape(-1,3);o_=[]
  for p in v:
    p=Vector(p);d=1+.30*noise.fractal(p*1.1+Vector((sd,0,0)),1.,2.,3)+.10*noise.fractal(p*3.4+Vector((sd,3,0)),.9,2.1,6);q=p*d;z=q.z*h
    if flat and z>flat: z=flat+(z-flat)*.10
    o_.append((cx+q.x*a,cy+q.y*bb,z))
  me.vertices.foreach_set('co',np.array(o_,'f4').ravel());me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));me.update();me.materials.append(ROCK);return np.array(o_)
rk=rock(0,0,1.75,1.35,.62,2.3,.40)
TOP=float(np.max(rk[(np.abs(rk[:,0])<.55)&(np.abs(rk[:,1])<.42),2]));print('top',TOP)
rock(-2.2,1.3,.42,.34,.20,5.);rock(2.35,1.3,.6,.55,.36,6.1);rock(3.4,.4,.9,.7,.42,7.7)
# mat
m,t,o=mat('mat');b=N(t,'BsdfPrincipled',Roughness=.95);b.inputs['Base Color'].default_value=lin('#C9B083');wv=N(t,'TexNoise',Scale=260.);bu=N(t,'Bump',Strength=.3,Distance=.003);ge=N(t,'NewGeometry');t.links.new(ge.outputs['Position'],wv.inputs['Vector']);t.links.new(wv.outputs[0],bu.inputs['Height']);t.links.new(bu.outputs[0],b.inputs['Normal']);t.links.new(b.outputs[0],o.inputs[0])
bpy.ops.mesh.primitive_cube_add(size=1);x=bpy.context.object;x.scale=(.94,.80,.03);x.location=(0,-.03,TOP+.0);x.data.materials.append(m);bm=x.modifiers.new('b','BEVEL');bm.width=.014;bm.segments=4;MT=TOP+.0175
# the figure
d=np.load('/tmp/sc/jnana.npz');fp,fr,ft,fi=d['fp'].copy(),d['fr'],d['ft'],d['fi']
X,Y,Z=np.abs(fr[:,0]),fr[:,1],fr[:,2];tag=fr[:,0]
def ln(x,y): return np.interp(y,[-.125,-.095,-.07,-.052,-.042,-.03,-.012,.004,.018,.045,.09],[1.543,1.541,1.524,1.492,1.468,1.462,1.445,1.428,1.413,1.392,1.39])-np.where(y<-.05,.019*(X/.06)**2.4,0)
skin=np.array(lin('#A9714C')[:3]);hair=np.array(lin('#1B1512')[:3]);bot=np.array(lin('#235040')[:3]);c=np.tile(skin,(len(fp),1))
e=np.where(X>.034,np.hypot((Y+.041)/.024,(Z-1.46)/.034),9.);hh=np.clip((Z-ln(X,Y)+.002)/.006,0,1)*np.clip((e-.98)/.12,0,1)*((Z>1.37)&(X<.12));c=c*(1-hh[:,None])+hair*hh[:,None]
al=(np.c_[X,Y,Z]-[.1539,-.0207,1.2532])@np.array([.6776,-.0167,-.7353]);arm=(X>np.where(Z<1.02,.2,.165))&(al>0)&(Z>.5);sd=np.minimum(.950-Z,Z-.655);sd=np.where((tag<1.1)&(Y<.9)&~arm,sd,-.05);hr=hh.copy();hr[tag>1.1]=1;c[tag>1.1]=hair;c[(Y>.9)&(tag<1.1)]=[.8,.78,.75]
print('low',fp[:,2].min(),fp.min(0),fp.max(0))
# he looks over the lake: turned from -y to +y
fp=fp*[-1,-1,1]+[0,0,MT-fp[:,2].min()-.004]
m,t,o=mat('body');b=N(t,'BsdfPrincipled',Roughness=.5);at_=N(t,'VertexColor',layer_name='Col');aa=N(t,'Attribute',attribute_name='sd');gt=N(t,'MapRange');gt.inputs[1].default_value=-.0006;gt.inputs[2].default_value=.0006;t.links.new(aa.outputs['Fac'],gt.inputs[0]);mc=N(t,'Mix',data_type='RGBA');t.links.new(gt.outputs[0],mc.inputs[0]);t.links.new(at_.outputs[0],mc.inputs[6]);mc.inputs[7].default_value=(*bot,1);t.links.new(mc.outputs[2],b.inputs['Base Color']);ha=N(t,'Attribute',attribute_name='hr');mxr=N(t,'Math',operation='MAXIMUM');t.links.new(ha.outputs['Fac'],mxr.inputs[0]);t.links.new(gt.outputs[0],mxr.inputs[1]);rr=N(t,'MapRange');rr.inputs[3].default_value=.5;rr.inputs[4].default_value=.95;t.links.new(mxr.outputs[0],rr.inputs[0]);t.links.new(rr.outputs[0],b.inputs['Roughness']);b.inputs['Subsurface Weight'].default_value=.12;b.inputs['Subsurface Radius'].default_value=(.02,.008,.004);b.inputs['Subsurface Scale'].default_value=.5
ge=N(t,'NewGeometry');n3=N(t,'TexNoise',Scale=240.,Detail=3.);t.links.new(ge.outputs['Position'],n3.inputs['Vector']);bu=N(t,'Bump',Strength=.12,Distance=.002);t.links.new(n3.outputs[0],bu.inputs['Height']);t.links.new(bu.outputs[0],b.inputs['Normal']);t.links.new(b.outputs[0],o.inputs[0]);man=mesh('man',fp,fi,m,True,c)
for k_,a_ in(('sd',sd),('hr',hr)): man.data.attributes.new(k_,'FLOAT','POINT').data.foreach_set('value',a_.astype('f4'))
# lotus leaves and flowers
m,t,o=mat('pad');b=N(t,'BsdfPrincipled',Roughness=.42);oi=N(t,'ObjectInfo');r=N(t,'ValToRGB');t.links.new(oi.outputs['Random'],r.inputs[0]);r.color_ramp.elements[0].color=lin('#3F6B45');r.color_ramp.elements[1].color=lin('#7F9A56');t.links.new(r.outputs[0],b.inputs['Base Color']);t.links.new(b.outputs[0],o.inputs[0]);v=[(0,0,.0)];f=[];n=54
for k in range(1,7):
  for i in range(n): a=.16+(2*math.pi-.32)*i/(n-1);R=k/6*(1+.03*math.sin(a*9));v.append((R*math.cos(a),R*math.sin(a),.012*math.sin(a*11)*(k/6)**3+.05*(k/6)**6))
for i in range(n-1): f.append((0,1+i,2+i))
for k in range(5):
  for i in range(n-1): a=1+k*n+i;f.append((a,a+n,a+n+1,a+1))
pad=mesh('pad',v,f,m).data
m,t,o=mat('petal');b=N(t,'BsdfPrincipled',Roughness=.5);at_=N(t,'VertexColor',layer_name='Col');t.links.new(at_.outputs[0],b.inputs['Base Color']);tl=N(t,'BsdfTranslucent');t.links.new(at_.outputs[0],tl.inputs[0]);mx=N(t,'MixShader');mx.inputs[0].default_value=.45;t.links.new(b.outputs[0],mx.inputs[1]);t.links.new(tl.outputs[0],mx.inputs[2]);t.links.new(mx.outputs[0],o.inputs[0])
v=[];f=[];cc=[];pk=np.array(lin('#E58FA4')[:3]);wh=np.array(lin('#FFF4EE')[:3])
for ring,(cnt,tilt,L_) in enumerate(((9,.42,1.),(8,.80,.95),(7,1.12,.86),(5,1.36,.70))):
  for p in range(cnt):
    a=2*math.pi*(p+ring*.5)/cnt;bs=len(v)
    for i in range(9):
      u=i/8;wd=.27*L_*math.sin(math.pi*min(1,u*.93+.05))**.75
      for j in range(5):
        q=(j-2)/2;th=tilt+.5*u*u*(1 if ring else .3);r_=.05+L_*(u*math.cos(tilt)+.10*math.sin(u*3)*math.sin(tilt));z=L_*u*math.sin(tilt)+.10*u*u+.10*q*q*wd*3;xx,yy=r_,q*wd;v.append((xx*math.cos(a)-yy*math.sin(a),xx*math.sin(a)+yy*math.cos(a),z+.06));k=max(0,u-.45)/.55;cc.append(wh*(1-k*.75)+pk*k*.75)
    for i in range(8):
      for j in range(4): x=bs+i*5+j;f.append((x,x+5,x+6,x+1))
fl=mesh('fl',v,f,m,True,np.array(cc)).data
for x in ('pad','fl'): bpy.data.objects.remove(bpy.data.objects[x])
pl=[]
def put(me,x,y,z,s,tilt=0): o_=bpy.data.objects.new('l',me);S.collection.objects.link(o_);o_.location=(x,y,z);o_.scale=(s,)*3;o_.rotation_euler=(tilt*rng.normal(),tilt*rng.normal(),rng.random()*6.3)
for cx,cy,sx,sy,n in((-2.6,-.6,1.0,.9,26),(-5.2,3.2,1.9,1.5,38),(3.3,2.6,1.5,1.3,28),(-1.6,5.5,2.2,1.0,18),(6.5,6.,2.,1.5,26)):
  for _ in range(n*6):
    x,y=rng.normal(cx,sx),rng.normal(cy,sy);s=.16+.17*rng.random()
    if (x/2.0)**2+(y/1.6)**2<1.25 or any((x-a)**2+(y-b_)**2<((s+q)*.93)**2 for a,b_,q in pl): continue
    pl.append((x,y,s));put(pad,x,y,.006,s,.02);n-=1
    if n<=0: break
for x,y,s in((-2.15,.05,.20),(-2.75,-.75,.24),(-3.5,.6,.17),(-4.6,2.7,.22),(-5.7,3.9,.2),(2.65,2.35,.20),(3.7,3.1,.19),(-1.2,5.3,.18),(6.1,5.7,.2)): put(fl,x,y,.02,s,.08)
# camera
cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);S.collection.objects.link(co);S.camera=co
V=dict(wide=((-1.75,-5.1,1.52),(-1.55,3,1.42),34,(0,.03)),tall=((-.42,-4.3,1.42),(-.12,3,1.55),30,(0,.10)),lotus=((-3.0,-2.75,.66),(-2.45,3,.40),50,(0,0)))[VIEW]
co.location=V[0];co.rotation_euler=(Vector(V[1])-Vector(V[0])).to_track_quat('-Z','Y').to_euler();cam.lens=V[2];cam.sensor_width=36;cam.shift_x,cam.shift_y=V[3];cam.clip_end=20000;cam.dof.use_dof=True;cam.dof.focus_object=man;cam.dof.focus_distance=5.2;cam.dof.aperture_fstop=4;cam.dof.focus_object=None
if VIEW=='lotus': cam.dof.focus_distance=2.35;cam.dof.aperture_fstop=5
if len(sys.argv)>7: x=[float(q) for q in sys.argv[7].split(',')];S.render.use_border=True;S.render.use_crop_to_border=True;S.render.border_min_x,S.render.border_max_x,S.render.border_min_y,S.render.border_max_y=x
S.view_settings.exposure=float(sys.argv[6]) if len(sys.argv)>6 else 0;S.render.filepath=OUT;S.render.image_settings.file_format='PNG';bpy.ops.render.render(write_still=True)
