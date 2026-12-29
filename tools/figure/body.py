# the same man with natural instead of exaggerated muscles
import json,sys,numpy as np
from playwright.sync_api import sync_playwright
A=dict(sex='male',height=175,weight=65,muscle=int(sys.argv[1]),skin='#96694C',hair='short',hairColor='#1b1412',beard='short',top='none',topColor='#5D7F93',bottom='shorts',bottomColor='#263F34')
s=open('ab.html').read();i=s.index('<script',6000);j=s.index('</script>',i);k=s.index('<script',j);l=s.index('</script>',k)
name=s[i:i+300].split('>',1)[1].strip()[:40];print(name)
open('et.html','w').write('<!DOCTYPE html><body>'+s[i:j]+'</script>'+s[k:l]+'</script>')
var=name.split('=')[0].replace('const','').replace('let','').replace('var','').strip()
with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--no-proxy-server','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);g=b.new_page();g.on('pageerror',lambda e:print('ERR',str(e)[:300]));g.goto('http://localhost:8801/et.html')
  r=g.evaluate("async(A)=>{const E=await makeEngine(%s);const i=E.avatar(A);E.picture('tadasana',{w:200,h:200});const a=[...E.stats().rest];E.picture('dhyana',{w:200,h:200});return [i,Object.keys(E),a,[...E.stats().rest]]}"%var,A)
print(r[0],r[1],len(r[2] or []))
np.save('restc.npy',np.array(r[3]).reshape(-1,3))
if r[2]: np.save('rest.npy',np.array(r[2]).reshape(-1,3))
