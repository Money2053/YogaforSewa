# Practice studio, voice, breath, master tools. Needs: npx wrangler dev --port 8799 with a fresh .wrangler, ADMIN_KEY and LOCAL=1 in .dev.vars.
import json,sys
from playwright.sync_api import sync_playwright as P
B='http://localhost:8799';M=__import__('os').environ['MASTER_MAIL'];K='test-key-123456';n=[0,0];er=[]
def ok(t,c,x=''):
  n[0 if c else 1]+=1
  if not c:print('FAIL',t,str(x)[:300])
FAKE="""(()=>{window.said=[];let cur=null,t;const V=[['Daniel','en-GB'],['Samantha','en-US'],['Robo','en-US'],['Lekha','hi-IN']].map(([name,lang],i)=>({name,lang,voiceURI:name,localService:true,default:i===2}));
const S={speaking:false,pending:false,paused:false,getVoices:()=>window.noVoice?[]:V,addEventListener(){},speak(u){window.said.push({t:u.text,v:u.voice&&u.voice.name,r:u.rate,l:u.lang});S.speaking=true;cur=u;let left=(window.talkMs||60);const go=()=>{t=setTimeout(()=>{if(S.paused)return go();S.speaking=false;cur=null;u.onend&&u.onend()},left)};go()},cancel(){clearTimeout(t);S.speaking=false;S.paused=false;const u=cur;cur=null;u&&u.onerror&&u.onerror()},pause(){S.paused=true},resume(){S.paused=false}};
Object.defineProperty(window,'speechSynthesis',{value:S});window.SpeechSynthesisUtterance=function(t){this.text=t}})()"""
ST="document.querySelector('.studio').player.state"
with P() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--no-proxy-server','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
  def page(w=640,h=1100,voice=True,**k):
    c=b.new_context(viewport={'width':w,'height':h},bypass_csp=True,**k);voice and c.add_init_script(FAKE);g=c.new_page();g.on('pageerror',lambda e:er.append((g.url,str(e)[:300])));return c,g
  st=lambda g:g.evaluate(ST+" && (({plan,posture,...x})=>({...x,total:plan.total,L:plan.L}))("+ST+")")
  def go(g,u): g.goto(B+u);g.wait_for_function("document.querySelector('.studio')?.player",timeout=40000)
  C=json.loads(open('public/asanas.json').read());WHO=['man','woman','teacher','manfull','womanfull','film','anime']
  c,g=page();go(g,'/practice/tree/')
  ok('security rules are sent',"default-src 'self'" in c.request.get(B+'/practice/tree/').headers.get('content-security-policy',''))
  # changing the figure keeps the lesson
  g.click('[data-view=Left]');g.wait_for_timeout(900);g.click('.pp');a=st(g)
  for w in WHO[1:]+['man']:
    g.click(f'[data-who={w}]');g.wait_for_function(ST+f".who==='{w}'",timeout=40000);z=st(g);ok('figure '+w,abs(z['T']-a['T'])<.01 and abs(z['yaw']-a['yaw'])<.3 and z['i']==a['i'] and g.locator('.stage canvas').count()==2,(a,z))
  # camera
  yaw={}
  for v in('Front','Rear','Left','Right'): g.click(f'[data-view={v}]');g.wait_for_timeout(3500);yaw[v]=st(g)['yaw']%6.28319
  ok('four sides',len({round(x,1) for x in yaw.values()})==4 and abs(abs(yaw['Front']-yaw['Rear'])-3.1416)<.05,yaw);g.click('[data-view=Top]');g.wait_for_timeout(1500);ok('top',st(g)['pitch']>1.1)
  for f in('Head','Shoulders','Hand','Spine','Hips','Foot',''): g.select_option('.foc',f);g.wait_for_timeout(250);ok('look at '+f,(st(g)['part'] or '')==f)
  for _ in range(12): g.click('.zi')
  ok('zoom limit in',st(g)['zoom']>=.4)
  for _ in range(20): g.click('.zo')
  ok('zoom limit out',st(g)['zoom']<=1.3);g.click('.rs');g.wait_for_timeout(1500);ok('reset',st(g)['zoom']==1 and abs(st(g)['yaw']-.15)<.1,st(g)['yaw'])
  g.locator('.stage').scroll_into_view_if_needed();g.evaluate("document.querySelector('.stage').scrollIntoView({block:'center'})");g.wait_for_timeout(300);bx=g.locator('.stage').bounding_box();g.mouse.move(bx['x']+300,bx['y']+200);g.mouse.down();g.mouse.move(bx['x']+500,bx['y']+230,steps=5);g.mouse.up();ok('turn by hand',abs(st(g)['yaw']-.15)>1)
  # time
  g.locator('.more summary').click();t0=st(g)['T'];g.click('.f2');g.click('.f2');ok('two moments on',abs(st(g)['T']-t0-1/6)<.01);g.click('.f1');ok('one back',abs(st(g)['T']-t0-1/12)<.01);g.wait_for_timeout(500);ok('paused stays',abs(st(g)['T']-t0-1/12)<.01)
  g.click('.rep');g.wait_for_timeout(300);ok('from the start',st(g)['T']<1.2 and st(g)['on']);g.click('.next');ok('next',st(g)['i']==1);g.click('.prev');ok('back',st(g)['i']==0);g.click('.sl');x=st(g)['T'];g.wait_for_timeout(1000);d=st(g)['T']-x;ok('slow',d<.75,d);g.click('.sl')
  g.locator('.stage').focus();g.keyboard.press('Space');ok('space pauses',not st(g)['on']);y=st(g)['yaw'];g.keyboard.press('ArrowLeft');ok('arrow turns',st(g)['yaw']!=y);g.keyboard.press('Space')
  g.locator('[data-step="3"] button').click();ok('tap a step',st(g)['i']==3);g.wait_for_timeout(900);ok('step marked',g.locator('[data-step="3"].now').count()==1);y=g.locator('.stage').bounding_box()['y'];ok('figure comes into view',-5<=y<500,y)
  # comparison
  for k in [k for k,v in C.items() if v.get('wrong')]:
    go(g,f'/practice/{k}/');g.click('.cmp');g.wait_for_timeout(400);px=g.evaluate("(()=>{const c=document.querySelector('.lay'),d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let n=0;for(let i=3;i<d.length;i+=4)n+=d[i]>0;return n})()");ok('compare '+k,st(g)['cmp'] and px>500 and C[k]['wrong'][1] in g.inner_text('.wr'),px);g.locator('.stage').screenshot(path=f'/tmp/cmp-{k}.png');g.click('.cmp');ok('back to one '+k,not st(g)['cmp'])
  # voice
  go(g,'/practice/cobra/');g.locator('.more summary').click();h=st(g)['half'];g.evaluate('window.talkMs=300');g.select_option('.vr','slow');g.select_option('.vw','man');g.click('.vg');g.wait_for_timeout(700);s=g.evaluate('said');ok('man slow',s and s[-1]['v']=='Daniel' and s[-1]['r']<.8 and s[-1]['t'] in C['cobra']['steps'][0][1],s);ok('starts at the beginning',st(g)['i']==0)
  g.select_option('.vr','fast');g.select_option('.vw','woman');g.click('.again');g.wait_for_timeout(200);s=g.evaluate('said');ok('woman fast',s[-1]['v']=='Samantha' and s[-1]['r']>1.1,s[-1]);ok('voice does not change the breath',st(g)['half']==h)
  g.click('.pp');ok('voice pauses',g.evaluate('speechSynthesis.paused'));g.click('.pp');ok('voice goes on',not g.evaluate('speechSynthesis.paused'));g.click('.name');g.wait_for_timeout(200);ok('Sanskrit',g.evaluate('said').pop()['l']=='hi-IN')
  # a long instruction: whole breaths are added, the breath keeps its length
  g.evaluate('window.talkMs=99999');g.select_option('.vb','5');g.click('.rep');g.wait_for_timeout(300);g.click('.again');T0=st(g);g.evaluate("(()=>{const p=document.querySelector('.studio').player;p.set({T:p.state.plan.L[0].end-.5,on:true})})()");g.wait_for_timeout(4000);z=st(g);ok('waits for the voice',z['i']==0 and z['total']>T0['total'],(T0['total'],z['total'],z['T']));ok('whole breaths',abs((z['total']/ (2*z['half']))%1)<1e-6)
  g.click('.vg');ok('voice off',not g.evaluate('speechSynthesis.speaking'))
  # breath and movement: every in-step begins with an in-breath
  r=g.evaluate("async()=>{const m=await import('/player.js'),C=await(await fetch('/asanas.json')).json(),bad=[];for(const[k,c]of Object.entries(C))for(const h of[2.5,3.5,6]){const{L,total}=m.plan(c,h);c.steps.forEach((s,i)=>{const n=Math.round(L[i].at/h);if(Math.abs(L[i].at/h-n)>1e-6||(i&&s[2]==='in'&&n%2)||(i&&s[2]==='out'&&!(n%2))||L[i].end<L[i].at+L[i].move-1e-6)bad.push([k,i])});if(Math.round(total/h)%2)bad.push(k)}return bad}");ok('breath in step',r==[],r)
  # every practice on every figure: no broken numbers, nothing far below the floor
  for w in WHO:
    r=g.evaluate("""async w=>{const F=await import('/figure.js'),{plan}=await import('/player.js'),C=await(await fetch('/asanas.json')).json();const c=document.createElement('canvas');c.width=c.height=64;const Y=await F.figure(c,'/characters/'+w+'.bin'),bad=[],B=['head','hand_l','hand_r','foot_l','foot_r','pelvis','index_03_r'];
    for(const[k,a]of Object.entries(C)){const ps=a.steps.map(s=>s[0]==='sun154'?'sun0':s[0]);if(a.wrong)ps.push(a.wrong[0]);for(let i=0;i<ps.length;i++)for(const t of[0,.35,.7]){Y.move(ps[i],ps[(i+1)%ps.length],t,.5,a.p||null,a.p?1:0,0);for(const b of B){const q=Y.at(b);if(!q.every(Number.isFinite)||q[2]<-.03||q[2]>2.6)bad.push([k,ps[i],t,b,q.map(x=>+x.toFixed(2))])}}}c.getContext('webgl2').getExtension('WEBGL_lose_context').loseContext();return bad}""",w);ok('all movements '+w,r==[],r[:4])
  # a finished practice is remembered
  go(g,'/practice/raise/');g.evaluate("(()=>{const p=document.querySelector('.studio').player;p.set({T:p.state.plan.total-.2,on:true})})()");g.wait_for_function("JSON.parse(localStorage.yogaforsewa||'{}').prac",timeout=15000);ok('remembered',g.evaluate("JSON.parse(localStorage.yogaforsewa).prac?.raise?.[0]")==1)
  # theory aloud
  g.goto(B+'/learn/ypi-what-is-yoga/');g.evaluate('window.talkMs=150');g.click('.rd');g.wait_for_timeout(500);ok('theory',g.locator('.rnow').count()==1 and g.evaluate('said').pop()['t'] in g.inner_text('.read'));g.click('.rx');ok('theory stops',g.locator('.rnow').count()==0);g.click('.hv >> nth=0');g.wait_for_timeout(300);ok('verse',g.evaluate('said').pop()['l']=='hi-IN');c.close()
  # no voices, no WebGL, slow net, less motion
  c,g=page(voice=False);c.add_init_script("Object.defineProperty(window,'speechSynthesis',{value:undefined})");go(g,'/practice/tree/');g.click('.vg');ok('no voice is said',"no voice" in g.inner_text('.vn'));c.close()
  c,g=page();c.add_init_script("window.noVoice=1");go(g,'/practice/tree/');g.click('.vg');ok('no English voice is said','English voice' in g.inner_text('.vn'));c.close()
  c,g=page();c.add_init_script("const o=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(t,...a){return/webgl/.test(t)?null:o.call(this,t,...a)}");g.goto(B+'/practice/tree/');g.wait_for_selector('.no3d .err',timeout=20000);ok('WebGL message','cannot be shown' in g.inner_text('.err') and g.locator('.stage img').count()==0 and g.locator('.stp li').count()==7);g.screenshot(path='/tmp/nogl.png');c.close()
  c,g=page();c.route('**/characters/woman.bin',lambda r:r.abort());go(g,'/practice/tree/');g.click('[data-who=woman]');g.wait_for_function("document.querySelector('.vn').textContent",timeout=9000);ok('failed figure is said',st(g)['who']=='man' and 'could not be loaded' in g.inner_text('.vn'));c.close()
  c,g=page(reduced_motion='reduce');go(g,'/practice/tree/');ok('less motion: still',not st(g)['on']);c.close()
  # master
  A,a=page(1280);a.goto(B+'/account/');a.wait_for_selector('#aout:not([hidden])')
  for i,v in zip(('s1','s4','s5','s8','s9','s3','sx','sy','sz'),('H M',M,'master-pass-99',*('+46 70 123 45 67','Nurse','Sweden','Two years','Calm','Help'))):a.fill('#'+i,v)
  a.select_option('#sw','both')
  for i in('g2','g3'):a.check('#'+i)
  a.click('#su button');a.wait_for_selector('#mkey:not([hidden])');a.fill('#s6',K);a.click('#su button');a.wait_for_selector('#ain:not([hidden])')
  S,s=page(390,850);s.goto(B+'/account/');s.wait_for_selector('#aout:not([hidden])')
  for i,v in zip(('s1','s4','s5','s8','s9','s3','sx','sy','sz'),('Asha Rao','asha@example.org','student-pass-1',*('+46 70 123 45 67','Nurse','Sweden','Two years','Calm','Help'))):s.fill('#'+i,v)
  s.select_option('#sw','both')
  for i in('g2','g3'):s.check('#'+i)
  s.click('#su button');s.wait_for_selector('#ain:not([hidden])')
  def post(x,u,d): r=x.request.post(B+u,data=d,headers={'origin':B});return r.status
  for who,x in(('student',S),('guest',b.new_context())):
    ok(who+' no change',post(x,'/api/site',{'k':'t:home:h1','v':'x'})==401);ok(who+' no text',post(x,'/api/text',{'chapter':'ypi-what-is-yoga','title':'a','text':'b'})==401);ok(who+' no marks',post(x,'/api/students/2/mark',{'title':'a','p':[1,2,3,4]})==403);ok(who+' no list',x.request.get(B+'/api/texts').status==401 and x.request.get(B+'/api/bank').status==401);ok(who+' no unmark',x.request.delete(B+'/api/students/2/mark/1',headers={'origin':B}).status==403)
  for k,v in(('x:y','a'),('set:figure','dragon'),('a:tree','{"steps":[]}'),('a:constructor','{}'),('q:ypi-what-is-yoga:0','["a"]'),('t:a b','x'),('t:home:h1','')): ok('refused '+k,post(A,'/api/site',{'k':k,'v':v})==400)
  a.goto(B+'/');a.click('#eb');a.wait_for_selector('body.edit');a.click('h1');a.fill('dialog textarea','Learn <b>yoga</b> with us');a.click('dialog .go');a.wait_for_timeout(700);h=S.request.get(B+'/').text();ok('text changed and safe','Learn &lt;b>yoga' in h or 'Learn &lt;b&gt;yoga' in h,h[h.find('<h1'):][:200])
  a.click('h1');a.click('dialog button[value=old]');a.wait_for_timeout(900);ok('text put back','Become an authentic yoga teacher' in S.request.get(B+'/').text())
  a.goto(B+'/learn/ypi-what-is-yoga/');a.click('#eb');a.wait_for_selector('body.edit');a.click('.vs >> nth=0');a.wait_for_timeout(600);x=S.request.get(B+'/learn/ypi-what-is-yoga/').text();ok('verse hidden',x.count('class="vs"')==3)
  a.goto(B+'/manage/');a.wait_for_selector('#ql .qe');a.wait_for_selector('.stu')
  a.click('#ql .qe >> nth=0 >> [data-q=hide]');a.wait_for_timeout(500);q=S.request.get(B+'/questions.json').json()[0]['q'];ok('question hidden',len(q)==9)
  a.click('#ql .qe >> nth=1 >> [data-q=edit]');a.fill('#ql [name=i0]','A changed question?');a.click('#ql form .go');a.wait_for_timeout(500);ok('question changed',S.request.get(B+'/questions.json').json()[0]['q'][0][0]=='A changed question?')
  a.select_option('#pc','tree');a.fill('#pf [name=s3]','Raise the arms like branches.');a.fill('#pf [name=h3]','6');a.click('#pf .go');a.wait_for_timeout(600);ok('practice text',"Raise the arms like branches." in S.request.get(B+'/practice/tree/').text() and 'stay 6 breaths' in S.request.get(B+'/practice/tree/').text())
  a.select_option('#g_figure','woman');a.select_option('#g_breath','6');a.select_option('#g_theme','river');a.click('#sg .go');a.wait_for_timeout(1200)
  c,g=page();go(g,'/practice/tree/');z=st(g);ok('settings',z['who']=='woman' and z['half']==3 and g.evaluate("document.documentElement.dataset.theme")=='river',z['who']);ok('figure follows the change',g.evaluate(ST+'.plan.L[3].end-'+ST+'.plan.L[3].at')>=36);c.close()
  a.select_option('#g_figure','man');a.select_option('#g_breath','7');a.select_option('#g_theme','forest');a.click('#sg .go');a.wait_for_timeout(1000)
  a.select_option('#mc','ypi-what-is-yoga');a.fill('#tt','Our notes');a.fill('#tx','First part.\n\nSecond <i>part</i>.');a.click('#tf .go');a.wait_for_timeout(500);s.goto(B+'/learn/ypi-what-is-yoga/');s.wait_for_selector('.own h3');ok('own text',s.locator('.own p').count()==2 and '<i>part</i>' in s.inner_text('.own'))
  a.locator('.stu details:not(.told) summary').click()
  a.fill('.mkf [name=title]','Tree posture');[a.fill(f'.mkf [name=p{i}]',v) for i,v in enumerate(('60','30','7','8'))];a.fill('.mkf [name=note]','Steady. Next: breath.');a.click('.mkf .go');a.wait_for_timeout(700);s.goto(B+'/account/');s.wait_for_selector('#ass .qe');ok('student sees points','105 of 140' in s.inner_text('#ass'));ok('continue','etymology' in s.inner_text('#nxt'),s.inner_text('#nxt'))
  s.goto(B+'/practice/raise/');s.wait_for_function("document.querySelector('.studio')?.player",timeout=40000);s.evaluate("(()=>{const p=document.querySelector('.studio').player;p.set({T:p.state.plan.total-.2,on:true})})()");s.wait_for_function("JSON.parse(localStorage.yogaforsewa||'{}').prac",timeout=15000);s.wait_for_timeout(1500);ok('practice on the server',S.request.get(B+'/api/my-data').json()['progress'].get('prac',{}).get('raise',[0])[0]==1);s.goto(B+'/account/');s.wait_for_selector('#prd li');s.screenshot(path='/tmp/dash.png',full_page=True)
  a.screenshot(path='/tmp/man.png',full_page=True);ok('report','Active in the last 30 days' in a.inner_text('#rp'))
  # sizes
  c,g=page()
  for u in('/','/practice/','/practice/triangle/','/ypi/','/learn/ywi-practical-observe-and-assess/','/learn/ywi-common-health-concerns/#practical','/ywi/','/ypi/unit-1/','/ypi/practical/','/practice/gulpha/','/learn/ywi-sutra-study/','/ywi/unit-4/','/exam/','/about/','/account/'):
    for w in(320,390,768,1024,1280,1920): g.set_viewport_size({'width':w,'height':900});g.goto(B+u);g.wait_for_timeout(120);ok(f'width {u} {w}',g.evaluate('document.documentElement.scrollWidth')<=w,g.evaluate('document.documentElement.scrollWidth'))
  g.set_viewport_size({'width':390,'height':800});g.goto(B+'/');g.click('#mb');ok('menu opens',g.locator('#nav a').first.is_visible());g.screenshot(path='/tmp/menu.png');g.keyboard.press('Escape');ok('menu closes',not g.locator('#nav a').first.is_visible())
print(n,set(er));sys.exit(1 if n[1] or er else 0)
