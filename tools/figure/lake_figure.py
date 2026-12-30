import json,base64,numpy as np
from playwright.sync_api import sync_playwright as P
with P() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--no-proxy-server','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
  g=b.new_page();g.on('pageerror',lambda e:print(str(e)[:400]));g.goto('http://localhost:8802/a.txt');g.set_content('<canvas id=c width=600 height=600></canvas>')
  print(g.evaluate("""async()=>{const m=await import('http://localhost:8802/f.js');window.Y=await m.figure(document.getElementById('c'),'http://localhost:8802/characters/man.bin');return [Y.poses,Y.look]}"""))
  for n in ['jnana','padmasana']:
    r=g.evaluate("""n=>{Y.move(n,n,0,.4,null,0,1);Y.draw({yaw:.3,pitch:.1,aim:[0,0,.5],half:.6,r:[0,0,600,600],ground:[0,0,1,.4]});const h=a=>{let s='';const u=new Uint8Array(a.buffer,a.byteOffset,a.byteLength);for(let i=0;i<u.length;i+=30000)s+=String.fromCharCode(...u.subarray(i,i+30000));return btoa(s)};return {fp:h(__F.fp),fr:h(__F.fr),ft:h(__F.ft),fi:h(__I)}}""",n)
    d={k:np.frombuffer(base64.b64decode(v),'<u4' if k=='fi' else '<f4').reshape(-1,3) for k,v in r.items()};np.savez(n+'.npz',**d);print(n,d['fp'].shape,d['fi'].shape,d['fp'].min(0),d['fp'].max(0),d['ft'].min(0),d['ft'].max(0))
