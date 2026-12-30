// Puts both courses together in the order of the YCB syllabus: earlier chapters (ypi, ywi, more) and the added ones (ycb).
import a from './ypi.mjs'; import b from './ywi.mjs'; import more, { NEW as OLD } from './more.mjs'; import { CH as C } from './asanas.mjs'; import { MAP, NEW, EXTRA, VERSES, CHX } from './ycb.mjs';
export const CH = { ...C, ...CHX };
const key = (n) => { const m = /(\d+)\.(\d+)(b?)$/.exec(n); return +m[2] + (m[3] ? .5 : 0); };
const make = (k, list) => { for (const c of list) if (more[c.s] && !OLD.includes(c)) { c.th.push(...more[c.s].th); c.q.push(...more[c.s].q); }
  return [...list.map((c) => { const m = MAP[k][c.s]; if (!m) throw Error('Not in the syllabus map: ' + c.s); c.th.push(...(EXTRA[c.s] || [])); return { ...c, u: m[0], n: m[1], t: m[2], v: VERSES[c.s] || c.v }; }), ...NEW[k].map((c) => { CH[c.s] = c.p; return c; })].sort((x, y) => x.u - y.u || key(x.n) - key(y.n)).map((c) => ({ ...c, n: c.n.replace(/b$/, '') })); };
export const ypi = make('ypi', a), ywi = make('ywi', [...b, ...OLD]);
