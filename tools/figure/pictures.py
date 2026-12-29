import io,json,subprocess
from playwright.sync_api import sync_playwright as P
from PIL import Image
C=json.loads(subprocess.check_output(['node','-e',"import('/home/claude/yogaforsewa/src/clips.mjs').then(m=>console.log(JSON.stringify(m.default)))"]));O='/home/claude/yogaforsewa/public/img/'
with P() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--no-proxy-server','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);g=b.new_page(viewport={'width':1000,'height':1000});g.on('pageerror',lambda e:print('ERR',str(e)[:500]));g.goto('http://localhost:8801/t.html');g.wait_for_function('window.ok',timeout=20000)
  sh=Image.new('RGB',(9*200,4*200))
  for i,(k,c) in enumerate(C.items()):
    n='sun42' if c.get('sun') else 'marjaryasana' if k=='catcow' else 'nadi-r' if k=='nadi' else c['k'][-1]
    g.evaluate('''([n,c])=>{Y.move(n,n,0,.4,c.p||null,1,c.s?1:0);const s=Y.span([n]);Y.draw({yaw:c.y,pitch:c.e||.12,aim:[s.mid[0],s.mid[1],(s.hi[2]+.06)/2],half:Math.max(.46,(s.hi[2]+.3)/2,(s.hi[0]-s.lo[0]+.4)/2,(s.hi[1]-s.lo[1]+.3)/2),r:[0,0,1000,1000],halo:[.5,.49,.41],ground:[s.mid[0],s.mid[1],Math.max(.98,(s.hi[0]-s.lo[0])/2+.15),Math.max(.36,(s.hi[1]-s.lo[1])/2+.1)]})}''',[n,c]);im=Image.open(io.BytesIO(g.screenshot())).convert('RGB').resize((640,640),3);im.save(O+f'c-{k}.webp',quality=84,method=6);sh.paste(im.resize((200,200)),(i%9*200,i//9*200))
  sh.save('/tmp/st.png')
