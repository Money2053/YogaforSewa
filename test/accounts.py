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
  base=dict(name='A B',phone='+46 70 123 45 67',job='Nurse',country='Sweden',exp='Two years',why='Calm',sewa='To help',want='ypi',password='good-pass-77',agree=True)
  st,j=post(N,'/api/signup',{**base,'email':M});ok('master needs key',st==401 and j.get('key'),(st,j))
  ok('wrong key',post(N,'/api/signup',{**base,'email':M.upper(),'key':'x'})[0]==401)
  ok('foreign origin',post(N,'/api/signup',{**base,'email':'q@q.se'},o='https://evil.example')[0]==403)
  def sign(g,f,l,e,pw,key=None,want='ypi'):
    g.goto(B+'/account/');g.wait_for_selector('#aout:not([hidden])')
    for i,v in zip(('s1','s4','s5','s8','s9','s3','sx','sy','sz'),(f+' '+l,e,pw,'+46 70 123 45 67','Nurse','Sweden','Two years of haṭha','To be calm','To help others')):g.fill('#'+i,v)
    g.select_option('#sw',want)
    for i in('g2','g3'):g.check('#'+i)
    g.click('#su button');
    if key:g.wait_for_selector('#mkey:not([hidden])');g.fill('#s6',key);g.click('#su button')
    g.wait_for_selector('#ain:not([hidden])',timeout=9000)
  sign(a,'Hemantha','M',M,'master-pass-99',K);ok('master',"master" in a.inner_text('#st'),a.inner_text('#st'))
  # student studies as guest first, then signs up: results follow
  s.goto(B+'/account/');s.evaluate("localStorage.setItem('yogaforsewa',JSON.stringify({done:{'ypi-what-is-yoga':100},res:[{n:'YPI mock examination',ok:40,of:50,at:Date.now()}]}))")
  sign(s,'Asha','<b>Rao</b>','asha@example.org','student-pass-1');ok('waiting','waiting' in s.inner_text('#st'));mu=s.request.get(B+'/api/me').json()['user'];ok('details kept',(mu['phone'],mu['job'],mu['country'],mu['exp'],mu['why'],mu['sewa'])==('+46 70 123 45 67','Nurse','Sweden','Two years of haṭha','To be calm','To help others'),mu);[ok('needs '+k,post(N,'/api/signup',{**base,'email':'z@z.se',k:''})[0]==400) for k in('name','phone','job','country','exp','why','sewa','want')];s.click('.acc summary');ok('form filled',s.input_value('#kz')=='To help others');s.fill('#k9','Midwife');s.click('#de button');s.wait_for_timeout(400);ok('details changed',s.request.get(B+'/api/me').json()['user']['job']=='Midwife');ok('guest cannot change',post(N,'/api/details',base)[0]==401);s.click('.acc summary')
  ok('progress',s.request.get(B+'/api/my-data').json()['progress']['done']=={'ypi-what-is-yoga':100},s.request.get(B+'/api/my-data').json())
  sign(t,'Ben','Berg','ben@example.org','student-pass-2',want='both');ok('no mix',t.request.get(B+'/api/my-data').json()['progress'].get('done')=={})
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
  G=['/learn/ypi-what-is-yoga/','/ypi/','/ywi/','/ypi/unit-1/','/ypi/practical/','/practice/','/practice/tree/','/exam/','/ypi','/YPI/','/%79pi/','//practice/tree/','/practice/tree/index.html','/ypi/index.html','/exam/index.html']
  for u in G:
    for who,k in(('guest',''),('waiting',c(S))): z=raw(u,k);ok(f'closed {who} {u}',z[0]!=200 and len(z[1])<400,z[0])
  for u in('/','/about/','/account/'): ok('open '+u,raw(u)[0]==200)
  no.set_viewport_size({'width':1280,'height':800});no.goto(B+'/');no.wait_for_timeout(700);gm=[x.inner_text().strip() for x in no.locator('#nav a').all() if x.is_visible()];ok('guest menu',gm==['Home','About','Log in or sign up'],gm)
  # approval for the chosen course only
  ok('chosen course','Wants YPI' in a.inner_text('.stu:has-text("Asha")') and not a.locator('.stu:has-text("Asha") [data-l=ywi]').is_checked() and a.locator('.stu:has-text("Ben") [data-l=ywi]').is_checked())
  R=c(S);bp=lambda b,x=A,i='':post(x,'/api/batches'+i,b)
  ok('student no batches',S.request.get(B+'/api/batches').status==403 and bp({'name':'x','level':'ypi'},S)[0]==403 and post(S,'/api/batches/1',{'teach':'ypi-what-is-yoga'})[0]==403 and S.request.delete(B+'/api/batches/1',headers={'origin':B}).status==403)
  a.fill('#nb1','YPI <i>January</i>');a.fill('#nb3','2027-01-10');a.click('#nb button');a.wait_for_selector('#bl .bat');ok('batch made','YPI <i>January</i>' in a.inner_text('#bl') and '0 of 36' in a.inner_text('#bl'),a.inner_text('#bl')[:200])
  ok('waiting not in batch',bp({'add':mu['id']},A,'/1')[0]==400)
  a.locator('.stu:has-text("Asha") [data-do=approved]').click();a.wait_for_timeout(500)
  ok('course page opens',raw('/ypi/',R)[0]==200 and raw('/practice/tree/',R)[0]==200 and raw('/exam/',R)[0]==200);ok('other course closed',raw('/ywi/',R)[0]==302 and raw('/ywi/unit-1/',R)[0]==302);ok('chapter waits for the class',raw(L,R)[0]==302 and S.request.get(B+'/questions.json').json()==[])
  s.goto(B+L);ok('told to wait','after the class' in s.inner_text('#as') or s.wait_for_timeout(700) or 'after the class' in s.inner_text('#st'),s.inner_text('main')[:200])
  a.locator('.stu:has-text("Asha") [data-b]').select_option('1');a.wait_for_timeout(600);ok('in the batch','Batch: YPI <i>January</i>' in a.inner_text('.stu:has-text("Asha")'))
  a.click('#bl summary:has-text("Chapters")');a.check('#bl [data-ch=ypi-what-is-yoga]');a.wait_for_timeout(700);ok('still unfolded',a.locator('#bl [data-ch=ypi-what-is-yoga]').is_visible() and 'Open since' in a.inner_text('#bl'));a.screenshot(path='/tmp/bat.png',full_page=True)
  ok('chapter open',raw(L,R)[0]==200 and raw('/learn/ypi-what-is-yoga/index.html',R)[0] in(200,307));ok('next still closed',raw('/learn/ypi-origin/',R)[0]!=200);ok('Ben still out',raw(L,c(T))[0]==302)
  for u in('/learn/ypi-what-is-yoga/../ywi-upanishads/','/learn/ypi-what-is-yoga/%2e%2e/ywi-upanishads/','/learn/ypi-what-is-yoga%2F..%2Fywi-upanishads/','/learn/ypi-what-is-yoga/x/ywi-upanishads/'): ok('no way round '+u,'Upani' not in raw(u,R)[1])
  ok('refused',bp({'teach':'ywi-upanishads'},A,'/1')[0]==400 and bp({'name':'x','level':'q'})[0]==400 and bp({'name':'','level':'ypi'})[0]==400 and bp({'add':99},A,'/1')[0]==404 and bp({'name':'z'},A,'/9')[0]==404)
  q=S.request.get(B+'/questions.json').json();ok('bank',[x['id'] for x in q]==['ypi-what-is-yoga'],len(q));ok('master reads',raw('/learn/ywi-upanishads/',c(A))[0]==200)
  no.goto(B+L);ok('sent to login','/account/#login' in no.url,no.url)
  s.goto(B+L+'#questions');s.wait_for_selector('#quiz fieldset');ok('quiz for approved',s.locator('#quiz fieldset').count()==10)
  s.goto(B+'/ypi/');s.wait_for_selector('tr.shut');ok('others wait',s.locator('tr.shut').count()==35 and s.locator('tr:not(.shut) .pt').count()==2);ok('width shut',s.evaluate('document.documentElement.scrollWidth')<=390);s.screenshot(path='/tmp/shut.png')
  s.goto(B+'/exam/#ypi-unit-2');s.wait_for_timeout(400);s.click('#ut button');s.wait_for_timeout(500);ok('empty unit','No chapter of this part' in s.inner_text('#run'));s.goto(B+'/exam/#ypi-mock');s.wait_for_timeout(400);s.click('#mk button');s.wait_for_timeout(500);ok('final waits','opens when all' in s.inner_text('#run'),s.inner_text('#run')[:80])
  # files and links
  a.select_option('#mc','ypi-what-is-yoga');a.fill('#vt','Film');a.fill('#vu','https://youtu.be/dQw4w9WgXcQ');a.click('#vf button');a.wait_for_timeout(500)
  open('/tmp/b.pdf','wb').write(b'%PDF-1.4\n'+b'x'*2500000);a.fill('#ft','Notes');a.set_input_files('#fi','/tmp/b.pdf');a.click('#ff button');a.wait_for_timeout(900)
  a.fill('#kt','Ministry <b>');a.fill('#ku','https://yoga.ayush.gov.in/x?a=1&b="2"');a.click('#kf button');a.wait_for_timeout(500);ok('link listed','Ministry <b>' in a.inner_text('#ml2') and 'Link' in a.inner_text('#ml2'),a.inner_text('#ml2'))
  for x in('javascript:alert(1)','data:text/html,x','ftp://a.b','https://u:p@evil.example','hello'): ok('link refused '+x,post(A,'/api/link',{'chapter':'ypi-what-is-yoga','title':'x','url':x})[0]==400)
  ok('student no link',post(S,'/api/link',{'chapter':'ypi-what-is-yoga','title':'x','url':'https://a.se'})[0]==401)
  bp({'name':'Second','level':'ypi'});ok('batch file',post(A,'/api/link',{'chapter':'','batch':2,'title':'Only second','url':'https://a.se'})[0]==201 and post(A,'/api/link',{'chapter':'','batch':1,'title':'For the first','url':'https://b.se'})[0]==201 and post(A,'/api/link',{'chapter':'','batch':7,'title':'x','url':'https://b.se'})[0]==400 and post(A,'/api/link',{'chapter':'','title':'x','url':'https://b.se'})[0]==400)
  post(A,'/api/link',{'chapter':'ywi-upanishads','title':'Closed','url':'https://c.se'})
  it=S.request.get(B+'/api/items').json()['items'];ok('material',sorted(x['title'] for x in it)==['Film','For the first','Ministry <b>','Notes'],[x['title'] for x in it]);f=[x['id'] for x in it if x['type']=='pdf'][0];ok('file',len(S.request.get(B+'/api/file/'+f).body())==2500009);ok('guest no file',N.request.get(B+'/api/file/'+f).status==403);ok('waiting no file',T.request.get(B+'/api/file/'+f).status==403);ok('guest no items',N.request.get(B+'/api/items').json()['items']==[] and T.request.get(B+'/api/items').json()['items']==[])
  s.goto(B+L+'#material');s.wait_for_selector('#material .lnk');ok('link shown',s.get_attribute('#material .lnk','rel')=='noopener noreferrer' and 'yoga.ayush.gov.in' in s.inner_text('#material .lnk'))
  s.goto(B+'/account/');s.wait_for_selector('#bt .bat');ok('my batch','YPI <i>January</i>' in s.inner_text('#bt') and 'etymology' in s.inner_text('#bt') and 'For the first' in s.inner_text('#bt') and s.locator('#pr .lev').count()==1,s.inner_text('#bt'));ok('width batch',s.evaluate('document.documentElement.scrollWidth')<=390);s.screenshot(path='/tmp/mybatch.png',full_page=True)
  a.reload();a.wait_for_selector('#bl .bat');a.set_viewport_size({'width':390,'height':850});a.wait_for_timeout(300);[d.click() for d in a.locator('#bl .bat >> nth=1 >> summary').all()];ok('master on the phone',a.evaluate('document.documentElement.scrollWidth')<=390);a.locator('#batc').screenshot(path='/tmp/batp.png');a.set_viewport_size({'width':1280,'height':850})
  # two addresses
  em=lambda b,x=S:post(x,'/api/emails',{'current':'student-pass-1',**b})[0]
  s.click('.acc summary');ok('no swap without a second',s.locator('#ms').is_hidden() and em({'swap':True})==400);ok('password needed',em({'mail2':'new@example.org','current':'x'})==401 and em({'mail2':'new@example.org'},N)==401)
  ok('bad second',[em({'mail2':x}) for x in('nonsense','asha@example.org',M,M.upper())]==[400]*4)
  s.fill('#m2','ben@example.org');s.fill('#m3','student-pass-1');s.click('#em .go');s.wait_for_timeout(500);ok('second saved',s.request.get(B+'/api/me').json()['user']['mail2']=='ben@example.org');ok("nobody takes another's address",em({'swap':True})==409)
  s.fill('#m2','Asha.New@example.org');s.fill('#m3','student-pass-1');s.click('#em .go');s.wait_for_timeout(500);ok('master sees it','asha.new@example.org' in A.request.get(B+'/api/students').text())
  s.fill('#m3','student-pass-1');s.click('#ms');s.wait_for_timeout(600);z=s.request.get(B+'/api/me').json();ok('changed',(z['user']['email'],z['user']['mail2'])==('asha.new@example.org','asha@example.org') and 'asha.new' in s.inner_text('#em .msg') and len(z['batches'])==1,z['user']);ok('width mails',s.evaluate('document.documentElement.scrollWidth')<=390);s.locator('#em').screenshot(path='/tmp/em.png')
  ok('old login ends',raw(L,R)[0]==302);R=c(S);ok('new login',post(N,'/api/login',{'email':'asha@example.org','password':'student-pass-1'})[0]==401 and post(ctx()[0],'/api/login',{'email':'asha.new@example.org','password':'student-pass-1'})[0]==200)
  ok('master address fixed',post(A,'/api/emails',{'mail2':'q@q.se','current':'master-pass-99'})[0]==400);ok('and back',em({'swap':True})==200);R=c(S);ok('second at sign-up',post(ctx()[0],'/api/signup',{**base,'email':'k@k.se','mail2':M})[0]==400)
  # closing, removing and ending
  bp({'close':'ypi-what-is-yoga'},A,'/1');ok('closed again',raw(L,R)[0]==302);bp({'teach':'ypi-what-is-yoga'},A,'/1');bp({'remove':mu['id']},A,'/1');ok('removed student is out',raw(L,R)[0]==302 and raw('/ypi/',R)[0]==200);bp({'add':mu['id']},A,'/1');ok('back in',raw(L,R)[0]==200)
  A.request.delete(B+'/api/batches/1',headers={'origin':B});ok('batch ended',raw(L,R)[0]==302 and len(A.request.get(B+'/api/batches').json()['batches'])==1);a.reload();a.wait_for_selector('.stu')
  # password code
  a.locator('.stu:has-text("Ben") [data-do=code]').click();a.wait_for_timeout(500);m=a.inner_text('#sm');code=m.split(': ')[1].split('.')[0];N2,z=ctx();z.goto(B+'/account/');z.fill('#r1','ben@example.org');z.fill('#r2',code.lower());z.fill('#r3','new-pass-333');z.click('#rs1 button');z.wait_for_selector('#ain:not([hidden])');ok('old session ended',T.request.get(B+'/api/me').json()['user'] is None);ok('code once',post(N,'/api/reset',{'email':'ben@example.org','code':code,'password':'new-pass-444'})[0]==401)
  ok('master reset needs key',post(N,'/api/reset',{'email':M,'code':'bad','password':'new-pass-444'})[0]==401)
  a.locator('.stu:has-text("Ben") [data-do=blocked]').click();a.wait_for_timeout(400);ok('blocked out',N2.request.get(B+'/api/me').json()['user'] is None);ok('blocked login',post(N,'/api/login',{'email':'ben@example.org','password':'new-pass-333'})[0]==403)
  d=a.locator('.stu:has-text("Ben") [data-do=del]');d.click();d.click();a.wait_for_timeout(500);ok('deleted',a.locator('.stu').count()==1)
  s.goto(B+'/account/');s.wait_for_selector('#ain:not([hidden])');s.screenshot(path='/tmp/me.png',full_page=True);ok('width',s.evaluate('document.documentElement.scrollWidth')<=390);s.click('#ou');s.wait_for_selector('#aout:not([hidden])');ok('local cleared',s.evaluate("localStorage.getItem('yogaforsewa')") in(None,'{"done":{},"res":[]}'));s.screenshot(path='/tmp/su.png',full_page=True)
  s.fill('#le','asha@example.org');s.fill('#lpw','student-pass-1');s.click('#li button');s.wait_for_selector('#pr progress');ok('results back','1 of 36' in s.inner_text('#pr'),s.inner_text('#pr'))
  s.click('.acc summary');s.fill('#d1','student-pass-1');s.click('#da button');s.wait_for_selector('#aout:not([hidden])');ok('gone',post(N,'/api/login',{'email':'asha@example.org','password':'student-pass-1'})[0]==401)
  X,_=ctx();post(X,'/api/signup',{**base,'email':'lim@k.se'});ok('password limit',[post(X,'/api/emails',{'current':'x'})[0] for _ in range(9)][-1]==429 and post(X,'/api/emails',{'current':'good-pass-77','mail2':'v@v.se'})[0]==429)
  ok('limit',any(post(N,'/api/login',{'email':M,'password':'x'})[0]==429 for _ in range(12)))
  a.check('#lk0');a.wait_for_timeout(400);ok('open again',raw(L)[0]==200)
  for u in('/','/about/','/exam/','/ypi/',L,'/manage/','/account/'):
    for w in(360,1280):
      no.set_viewport_size({'width':w,'height':800});no.goto(B+u);no.wait_for_timeout(150);ok('w%d %s'%(w,u),no.evaluate('document.documentElement.scrollWidth')<=w)
print(n,set(er))
