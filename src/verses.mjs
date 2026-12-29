// Refreshes src/verses.json from the Hatha-Yogashale verse files, letter for letter: node src/verses.mjs <folder with the verse files>
import fs from 'node:fs';import a from './ypi.mjs';import b from './ywi.mjs';
const M={ys:'yoga-sutras',bg:'bhagavad-gita',hp:'hatha-pradipika'},out={};
for(const v of new Set([...a,...b].flatMap(c=>c.v))){const d=JSON.parse(fs.readFileSync(`${process.argv[2]}/${M[v.slice(0,2)]}.json`)).find(x=>x.id===v.slice(2));if(!d)throw Error('No verse '+v);out[v]={dev:d.dev,iast:d.iast,tr:d.tr||''}}
fs.writeFileSync(new URL('verses.json',import.meta.url),JSON.stringify(out,null,1));
