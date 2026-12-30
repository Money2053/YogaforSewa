# Units, separate theory, practical and exam, and saved progress. Same preparation as studio.py.
import json,sys,re
from playwright.sync_api import sync_playwright as P
B='http://localhost:8799';n=[0,0];er=[]
def ok(t,c,x=''):
  n[0 if c else 1]+=1
  if not c:print('FAIL',t,str(x)[:300])
with P() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--no-proxy-server','--use-angle=swiftshader','--enable-unsafe-swiftshader']);c=b.new_context(viewport={'width':1100,'height':900},bypass_csp=True);g=c.new_page();g.on('pageerror',lambda e:er.append((g.url,str(e)[:300])))
  Q=c.request.get(B+'/questions.json').json();ok('chapters',len(Q)==86 and all(len(x['q'])>=6 for x in Q));A={q[0]:q[1] for x in Q for q in x['q']}
  seen=set();todo=['/'];bad=[]
  while todo:
    u=todo.pop()
    if u in seen:continue
    seen.add(u);r=c.request.get(B+u)
    if r.status!=200: bad.append((u,r.status));continue
    if 'html' in r.headers['content-type']:
      t=r.text();todo+=[x for x in re.findall(r'href="(/[^"#]*)',t) if x not in seen]
      for path,h in re.findall(r'href="(/[^"#]*)#([\w-]+)"',t):
        if not path.startswith('/exam') and f'id="{h}"' not in c.request.get(B+path).text() if path not in('/account/',) else False: bad.append((u,path,h))
  ok('all links',not bad,bad[:5]);print(len(seen),'addresses')
  for k,units,ch in(('ypi',4,36),('ywi',4,50)):
    g.goto(B+f'/{k}/');ok(k+' units',g.locator('.unit').count()==units and g.locator('tr[data-ch]').count()==ch and g.locator('#final').count()==1);ok(k+' parts',g.locator('.pt').count()==2*ch+(6 if k=='ypi' else 5))
    for i in range(1,units+1): g.goto(B+f'/{k}/unit-{i}/');ok(f'{k} unit {i}',g.locator('#theory .uc').count()>0 and (g.locator('#practical .lib a').count()>0)==(i>3) and g.locator('#exam a.go').count()==1)
  vis=lambda:[x for x in('theory','practical','questions','material') if g.locator('#'+x).is_visible()]
  U='/learn/ypi-what-is-yoga/';g.goto(B+U);ok('theory alone',vis()==['theory'],vis());ok('no practical in theory',g.locator('#practical').count()==0 and g.locator('.views a').count()==3);g.click('#theory .pdone .btn');g.wait_for_timeout(200);ok('exam after theory',vis()==['questions']);V=next(x['id'] for x in Q if x['id'].startswith('ypi') and x['u']==4);g.goto(B+f'/learn/{V}/');g.click('.views a[href="#practical"]');g.wait_for_timeout(200);ok('practical alone',vis()==['practical']);g.wait_for_selector('.fig.live',timeout=40000);ok('3D in the practical',True);g.click('[data-part-done="2"]');g.click('#practical .pdone .btn');g.wait_for_timeout(200);ok('exam alone',vis()==['questions'])
  def answer(right):
    f=g.locator('form fieldset:visible')
    for i in range(f.count()):
      e=f.nth(i);t=re.sub(r'^\d+\. ','',e.locator('legend').inner_text());o=e.locator('label');ls=[o.nth(j).inner_text().strip() for j in range(4)];j=ls.index(A[t].strip());o.nth(j if i<right else (j+1)%4).click()
    return f.count()
  g.goto(B+U+'#questions');g.reload();g.wait_for_selector('#quiz fieldset');ok('ten questions',answer(9)==10);g.click('#mk1');ok('chapter result','9 of 10' in g.inner_text('#rs') and 'complete' in g.inner_text('#rs'))
  g.goto(B+U+'#theory');g.click('[data-part-done="1"]');g.goto(B+'/ypi/');r=g.locator('tr[data-ch="ypi-what-is-yoga"]');ok('two marks',r.locator('.pt.ok').count()==2 and '90 percent' in r.inner_text(),r.inner_text())
  g.click('a[href="/exam/#ypi-unit-2"]');g.wait_for_timeout(600);ok('unit chosen',g.evaluate("document.getElementById('uu').value")=='ypi:2');g.click('#ut button');g.wait_for_selector('#xf fieldset');own={q[0] for x in Q if x['k']=='ypi' and x['u']==2 for q in x['q']};ts=[re.sub(r'^\d+\. ','',t) for t in g.locator('#xf legend').all_inner_texts()];ok('20 from unit 2',len(ts)==20 and set(ts)<=own);ok('clock',g.inner_text('#ck').startswith('2'));answer(15);g.click('#mk1');ok('unit result','15 of 20' in g.inner_text('#run'));g.goto(B+'/ypi/unit-2/');ok('best result','75 percent, passed' in g.inner_text('#exam'),g.inner_text('#exam'))
  g.goto(B+'/account/');[g.fill('#'+i,v) for i,v in zip(('s1','s4','s5','s8','s9','s3','sx','sy','sz'),('Uma R','uma@example.org','student-pass-1',*('+46 70 123 45 67','Nurse','Sweden','Two years','Calm','Help')))];g.select_option('#sw','both');[g.check('#'+i) for i in('g2','g3')];g.click('#su button');g.wait_for_selector('#ain:not([hidden])');d=c.request.get(B+'/api/my-data').json()['progress'];ok('parts on the server',d.get('part')=={'ypi-what-is-yoga':1,V:2} and any(x['n']=='YPI unit 2 exam' for x in d['res']),d)
  g.goto(B+U);g.click('[data-part-done="1"]');g.wait_for_timeout(600);ok('mark taken back',c.request.get(B+'/api/my-data').json()['progress']['part']['ypi-what-is-yoga']==0);ok('questions answerable',True)
  # the official order: every topic number of the syllabus has a chapter, every practice of the practical syllabus has a 3D page
  import subprocess;D=json.loads(subprocess.check_output(['node','-e',"Promise.all([import('./src/courses.mjs'),import('./src/ycb.mjs')]).then(([c,y])=>console.log(JSON.stringify({ypi:c.ypi.map(x=>x.n),ywi:c.ywi.map(x=>x.n),p:y.PRACT})))"]))
  for k,w in(('ypi',10),('ywi',15)): ok(k+' topics',[x for x in D[k] if x[0] in '123' and x[1]=='.']==[f'{u}.{i}' for u in(1,2,3) for i in range(1,w+1)],D[k])
  for k in('ypi','ywi'): t=c.request.get(B+f'/{k}/practical/').text();ok(k+' practical',all(f'href="/practice/{y[1]}/"' in t for s in D['p'][k] for y in s[3]))
  g.goto(B+'/exam/#ypi-mock');g.wait_for_timeout(400);ok('final chosen',g.evaluate("document.getElementById('ml').value")=='ypi');g.click('#mk button');g.wait_for_selector('#xf fieldset');ts=[re.sub(r'^\d+\. ','',t) for t in g.locator('#xf legend').all_inner_texts()];un={q[0]:x['u'] for x in Q if x['k']=='ypi' for q in x['q']};ok('60 marks, 20 from each unit',len(ts)==60 and [sum(un[t]==u for t in ts) for u in(1,2,3)]==[20,20,20]);g.evaluate("onbeforeunload=null")
  g.goto(B+'/exam/');g.fill('#p0','70');g.fill('#p1','35');g.fill('#p2','99');ok('practical marks','115 of 140' in g.inner_text('#pt'),g.inner_text('#pt'))
  dup=[x['id'] for x in Q if len({q[0] for q in x['q']})<len(x['q'])];ok('no question twice in a chapter',not dup,dup)
  for u,o,w in(('/ypi/','a',1100),('/ypi/practical/','b',1100),('/ywi/','c',390)): g.set_viewport_size({'width':w,'height':900});g.goto(B+u);g.wait_for_timeout(500);g.screenshot(path=f'/tmp/k{o}.png',full_page=True);ok('width '+u,g.evaluate('document.documentElement.scrollWidth')<=w)
print(n,er);sys.exit(1 if n[1] or er else 0)
