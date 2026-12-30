import json,http.client
from playwright.sync_api import sync_playwright as P
B='http://localhost:8799';M=__import__('os').environ['MASTER_MAIL'];K='test-key-123456';n=[0,0]
def ok(t,c,x=''):
  n[0 if c else 1]+=1
  if not c:print('FAIL',t,x)
def raw(path,c=''):
  h=http.client.HTTPConnection('localhost',8799);h.putrequest('GET',path);c and h.putheader('Cookie',c);h.endheaders();r=h.getresponse();return r.status,r.read().decode('utf8','ignore')
with P() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--no-proxy-server','--use-angle=swiftshader','--enable-unsafe-swiftshader']);er=[]
  def ctx(w=390):
    x=b.new_context(viewport={'width':w,'height':850});x.set_extra_http_headers({});g=x.new_page();g.on('pageerror',lambda e:er.append((g.url,str(e)[:200])));return x,g
  def post(x,u,d,m='post',o=B): r=getattr(x.request,m)(B+u,data=d if m!='delete' else None,headers={'origin':o});return r.status,r.json()
  A,a=ctx(1280);S,s=ctx();T,t=ctx();N,no=ctx()
  base=dict(name='A B',phone='+46 70 123 45 67',job='Nurse',country='Sweden',exp='Two years',why='Calm',sewa='To help',password='good-pass-77',agree=True)
  st,j=post(N,'/api/signup',{**base,'email':M});ok('master needs key',st==401 and j.get('key'),(st,j))
  ok('wrong key',post(N,'/api/signup',{**base,'email':M.upper(),'key':'x'})[0]==401)
  ok('foreign origin',post(N,'/api/signup',{**base,'email':'q@q.se'},o='https://evil.example')[0]==403)
  def sign(g,f,l,e,pw,key=None):
    g.goto(B+'/account/');g.wait_for_selector('#aout:not([hidden])')
    for i,v in zip(('s1','s4','s5','s8','s9','s3','sx','sy','sz'),(f+' '+l,e,pw,'+46 70 123 45 67','Nurse','Sweden','Two years of haṭha','To be calm','To help others')):g.fill('#'+i,v)
    for i in('g1','g2','g3'):g.check('#'+i)
    g.click('#su button');
    if key:g.wait_for_selector('#mkey:not([hidden])');g.fill('#s6',key);g.click('#su button')
    g.wait_for_selector('#ain:not([hidden])',timeout=9000)
  sign(a,'Hemantha','M',M,'master-pass-99',K);ok('master',"master" in a.inner_text('#st'),a.inner_text('#st'))
  # student studies as guest first, then signs up: results follow
  s.goto(B+'/account/');s.evaluate("localStorage.setItem('yogaforsewa',JSON.stringify({done:{'ypi-what-is-yoga':100},res:[{n:'YPI mock examination',ok:40,of:50,at:Date.now()}]}))")
  sign(s,'Asha','<b>Rao</b>','asha@example.org','student-pass-1');ok('waiting','waiting' in s.inner_text('#st'));mu=s.request.get(B+'/api/me').json()['user'];ok('details kept',(mu['phone'],mu['job'],mu['country'],mu['exp'],mu['why'],mu['sewa'])==('+46 70 123 45 67','Nurse','Sweden','Two years of haṭha','To be calm','To help others'),mu);[ok('needs '+k,post(N,'/api/signup',{**base,'email':'z@z.se',k:''})[0]==400) for k in('name','phone','job','country','exp','why','sewa')];s.click('.acc summary');ok('form filled',s.input_value('#kz')=='To help others');s.fill('#k9','Midwife');s.click('#de button');s.wait_for_timeout(400);ok('details changed',s.request.get(B+'/api/me').json()['user']['job']=='Midwife');ok('guest cannot change',post(N,'/api/details',base)[0]==401);s.click('.acc summary')
  ok('progress',s.request.get(B+'/api/my-data').json()['progress']['done']=={'ypi-what-is-yoga':100},s.request.get(B+'/api/my-data').json())
  sign(t,'Ben','Berg','ben@example.org','student-pass-2');ok('no mix',t.request.get(B+'/api/my-data').json()['progress'].get('done')=={})
  for u,m in(('/api/students','get'),('/api/students/2','delete')):
    r=getattr(S.request,m)(B+u,headers={'origin':B});ok('student cannot '+m,r.status==403,r.status);r=getattr(N.request,m)(B+u,headers={'origin':B});ok('guest cannot '+m,r.status==403)
  ok('student cannot change',post(S,'/api/students/2',{'status':'approved'})[0]==403);ok('student no settings',post(S,'/api/settings',{'locked':False})[0]==403);ok('student no upload',post(S,'/api/video',{'chapter':'ypi-what-is-yoga','url':'https://youtu.be/dQw4w9WgXcQ'})[0]==401)
  a.goto(B+'/manage/');a.wait_for_selector('.stu');ok('list',a.locator('.stu').count()==2 and 'Asha <b>Rao</b>' in a.inner_text('#sl') and '40 of 50' in a.inner_text('#sl'),a.inner_text('#sl'))
  a.screenshot(path='/tmp/man.png',full_page=True)
  a.check('#lk1');a.wait_for_timeout(500);ok('locked',N.request.get(B+'/api/me').json()['locked'])
  c=lambda x:'; '.join(k['name']+'='+k['value'] for k in x.cookies())
  L='/learn/ypi-what-is-yoga/'
  for u in(L,'/learn/ypi-what-is-yoga','/learn/ypi-what-is-yoga/index.html','/%6Cearn/ypi-what-is-yoga/','//learn/ypi-what-is-yoga/','/learn//ypi-what-is-yoga/','/ypi/../learn/ypi-what-is-yoga/','/learn/ypi%2Dwhat-is-yoga/','/LEARN/ypi-what-is-yoga/','/%256Cearn/ypi-what-is-yoga/','/learn%2Fypi-what-is-yoga/','/questions.json','/%71uestions.json','//questions.json'):
    for who,k in(('guest',''),('waiting',c(S))):
      z=raw(u,k);ok(f'{who} {u}',not('Sanskrit root yuj' in z[1] or 'Which root' in z[1]),z[0])
  a.locator('.stu:has-text("Asha") [data-do=approved]').click();a.wait_for_timeout(400);a.locator('.stu:has-text("Asha") [data-l=ywi]').uncheck();a.wait_for_timeout(400)
  ok('approved reads',raw(L,c(S))[0]==200);ok('ywi closed',raw('/learn/ywi-upanishads/',c(S))[0]==302);ok('odd spelling ywi',raw('/learn/ypi-x/../ywi-upanishads/',c(S))[0]!=200)
  q=S.request.get(B+'/questions.json').json();ok('bank',{x['k'] for x in q}=={'ypi'});ok('master reads',raw('/learn/ywi-upanishads/',c(A))[0]==200)
  no.goto(B+L);ok('sent to login','/account/#login' in no.url,no.url)
  s.goto(B+L+'#questions');s.wait_for_selector('#quiz fieldset');ok('quiz for approved',s.locator('#quiz fieldset').count()==10)
  a.select_option('#mc','ypi-what-is-yoga');a.fill('#vt','Film');a.fill('#vu','https://youtu.be/dQw4w9WgXcQ');a.click('#vf button');a.wait_for_timeout(500)
  open('/tmp/b.pdf','wb').write(b'%PDF-1.4\n'+b'x'*2500000);a.fill('#ft','Notes');a.set_input_files('#fi','/tmp/b.pdf');a.click('#ff button');a.wait_for_timeout(900)
  it=S.request.get(B+'/api/items').json()['items'];ok('material',len(it)==2,it);f=[x['id'] for x in it if x['type']=='pdf'][0];ok('file',len(S.request.get(B+'/api/file/'+f).body())==2500009);ok('guest no file',N.request.get(B+'/api/file/'+f).status==403);ok('guest no items',N.request.get(B+'/api/items').json()['items']==[])
  # password code
  a.locator('.stu:has-text("Ben") [data-do=code]').click();a.wait_for_timeout(500);m=a.inner_text('#sm');code=m.split(': ')[1].split('.')[0];N2,z=ctx();z.goto(B+'/account/');z.fill('#r1','ben@example.org');z.fill('#r2',code.lower());z.fill('#r3','new-pass-333');z.click('#rs1 button');z.wait_for_selector('#ain:not([hidden])');ok('old session ended',T.request.get(B+'/api/me').json()['user'] is None);ok('code once',post(N,'/api/reset',{'email':'ben@example.org','code':code,'password':'new-pass-444'})[0]==401)
  ok('master reset needs key',post(N,'/api/reset',{'email':M,'code':'bad','password':'new-pass-444'})[0]==401)
  a.locator('.stu:has-text("Ben") [data-do=blocked]').click();a.wait_for_timeout(400);ok('blocked out',N2.request.get(B+'/api/me').json()['user'] is None);ok('blocked login',post(N,'/api/login',{'email':'ben@example.org','password':'new-pass-333'})[0]==403)
  d=a.locator('.stu:has-text("Ben") [data-do=del]');d.click();d.click();a.wait_for_timeout(500);ok('deleted',a.locator('.stu').count()==1)
  s.goto(B+'/account/');s.wait_for_selector('#ain:not([hidden])');s.screenshot(path='/tmp/me.png',full_page=True);ok('width',s.evaluate('document.documentElement.scrollWidth')<=390);s.click('#ou');s.wait_for_selector('#aout:not([hidden])');ok('local cleared',s.evaluate("localStorage.getItem('yogaforsewa')") in(None,'{"done":{},"res":[]}'));s.screenshot(path='/tmp/su.png',full_page=True)
  s.fill('#le','asha@example.org');s.fill('#lpw','student-pass-1');s.click('#li button');s.wait_for_selector('#pr progress');ok('results back','1 of 36' in s.inner_text('#pr'),s.inner_text('#pr'))
  s.click('.acc summary');s.fill('#d1','student-pass-1');s.click('#da button');s.wait_for_selector('#aout:not([hidden])');ok('gone',post(N,'/api/login',{'email':'asha@example.org','password':'student-pass-1'})[0]==401)
  ok('limit',any(post(N,'/api/login',{'email':M,'password':'x'})[0]==429 for _ in range(12)))
  a.check('#lk0');a.wait_for_timeout(400);ok('open again',raw(L)[0]==200)
  for u in('/','/about/','/exam/','/ypi/',L,'/manage/','/account/'):
    for w in(360,1280):
      no.set_viewport_size({'width':w,'height':800});no.goto(B+u);no.wait_for_timeout(150);ok('w%d %s'%(w,u),no.evaluate('document.documentElement.scrollWidth')<=w)
print(n,set(er))
