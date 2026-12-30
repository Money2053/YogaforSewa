# The characters: each has its own body, clothes and hair. All use the same skeleton, so all can do every movement.
import json,numpy as np
from playwright.sync_api import sync_playwright
B=dict(skin='#96694C',hair='short',hairColor='#1b1412',beard='none',top='none',topColor='#5D7F93',bottom='shorts',bottomColor='#263F34')
C=dict(man=dict(sex='male',height=175,weight=65,muscle=58),woman=dict(sex='female',height=166,weight=57,muscle=46),manfull=dict(sex='male',height=177,weight=96,muscle=22),womanfull=dict(sex='female',height=165,weight=80,muscle=20),manslim=dict(sex='male',height=176,weight=62,muscle=40),womanslim=dict(sex='female',height=168,weight=52,muscle=36))
with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--no-proxy-server','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);g=b.new_page();g.on('pageerror',lambda e:print('ERR',str(e)[:300]));g.goto('http://localhost:8801/et.html')
  g.evaluate("async()=>{window.E=await makeEngine(DATA)}")
  for k,a in C.items():
    r=g.evaluate("A=>{const i=E.avatar(A);E.picture('tadasana',{w:200,h:200});const a=[...E.stats().rest];E.picture('dhyana',{w:200,h:200});return [i,a,[...E.stats().rest]]}",{**B,**a});o,c=[np.array(x).reshape(-1,3) for x in r[1:]];np.save(f'c_{k}.npy',o);np.save(f'c_{k}_c.npy',c);print(k,r[0]['w'],round(r[0]['min']),round(r[0]['max']),o[:,2].min().round(3),o[:,2].max().round(3))
