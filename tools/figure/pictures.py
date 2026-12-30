# Draws the small pictures of the practices (c-*.webp) and of the figures (p-*.webp) with the same engine as the site.
# Needs: python3 -m http.server 8801 in public/, Playwright and Pillow.
import io,json,subprocess
from playwright.sync_api import sync_playwright as P
from PIL import Image
C=json.loads(subprocess.check_output(['node','-e',"import('./src/asanas.mjs').then(m=>console.log(JSON.stringify(m.default)))"]));O='public/img/'
with P() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--no-proxy-server','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
  def body(w):
    g=b.new_page(viewport={'width':900,'height':900});g.on('pageerror',lambda e:print('ERR',str(e)[:500]));g.goto('http://localhost:8801/robots.txt');g.set_content('<body style="margin:0"><canvas id=c width=900 height=900></canvas>');g.evaluate("async w=>{const m=await import('http://localhost:8801/figure.js');window.Y=await m.figure(document.getElementById('c'),'http://localhost:8801/characters/'+w+'.bin')}",w);return g
  g=body('man');n_=len(C);sh=Image.new('RGB',(10*180,(n_//10+1)*180))
  for i,(k,c) in enumerate(C.items()):
    pk=max(range(1,len(c['steps'])),key=lambda j:(c['steps'][j][3],-j));n=c['pic'] if c.get('pic') else 'sun42' if c.get('sun') else 'marjaryasana' if k=='catcow' else 'nadi-r' if k=='nadi' else c['steps'][pk][0]
    g.evaluate('''([n,c])=>{Y.move(n,n,0,.4,c.p||null,c.p?1:0,c.s?1:0);const s=Y.span([n]);Y.draw({yaw:c.y,pitch:c.e||.12,aim:[s.mid[0],s.mid[1],(s.hi[2]+.06)/2],half:Math.max(.46,(s.hi[2]+.3)/2,(s.hi[0]-s.lo[0]+.4)/2,(s.hi[1]-s.lo[1]+.3)/2),r:[0,0,900,900],ground:[s.mid[0],s.mid[1],Math.max(.98,(s.hi[0]-s.lo[0])/2+.15),Math.max(.36,(s.hi[1]-s.lo[1])/2+.1)]})}''',[n,c]);im=Image.open(io.BytesIO(g.screenshot())).convert('RGB').resize((480,480),3);im.save(O+f'c-{k}.webp',quality=82,method=6);sh.paste(im.resize((180,180)),(i%10*180,i//10*180))
  g.close();sh.save('/tmp/st.png');q=Image.new('RGB',(7*200,200))
  for i,w in enumerate(['man','woman','teacher','manfull','womanfull','film','anime']):
    g=body(w);g.evaluate("()=>{Y.move('body-front','body-front',0,.4,null,0,0);Y.span(['body-front']);const h=Y.at('head');Y.draw({yaw:.35,pitch:.06,aim:[h[0],h[1],h[2]+.045],half:.235,r:[0,0,900,900],ground:[0,0,.98,.36]})}");im=Image.open(io.BytesIO(g.screenshot())).convert('RGB').resize((160,160),3);im.save(O+f'p-{w}.webp',quality=86,method=6);q.paste(im.resize((200,200)),(i*200,0));g.close()
  q.save('/tmp/pp.png')
