import { DurableObject } from 'cloudflare:workers';
import chapters from '../src/chapters.json';
import { people, whoIs, reach, hasBatch } from './people.js';
import ASANAS from '../src/asanas.mjs';
import { steps, detail, merge } from '../src/detail.js';
export { PeopleStore } from './people.js';

const MAX = 25 * 1024 * 1024, CHUNK = 1024 * 1024;
const HEAD = { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store', 'x-content-type-options': 'nosniff' };
const json = (x, status = 200, more = {}) => new Response(JSON.stringify(x), { status, headers: { ...HEAD, ...more } });
const fail = (error, status = 400) => json({ error }, status);
const clean = (s, n) => String(s ?? '').replace(/[\u0000-\u001f\u007f]/g, ' ').trim().slice(0, n);
const place = q => {
  const chapter = clean(q.chapter, 80), part = q.part === 'practical' ? 'practical' : 'theory', batch = Math.max(0, Math.round(+q.batch) || 0);
  return chapters.some(c => c.id === chapter) || (batch && !chapter) ? { chapter, part, batch } : null; // without a chapter it belongs to the batch as a whole
};
// Web addresses only: no javascript:, no data:, no names or passwords in the address.
const webLink = s => { let u; try { u = new URL(String(s).trim()); } catch { return null; } return /^https?:$/.test(u.protocol) && u.hostname.includes('.') && !u.username && !u.password && u.href.length <= 1500 ? u.href : null; };
// The type is read from the first bytes, never from the name of the file.
const kind = b => {
  const t = String.fromCharCode(...b.subarray(0, 12));
  if (t.startsWith('%PDF-')) return 'application/pdf';
  if (b[0] === 0xff && b[1] === 0xd8 && b[2] === 0xff) return 'image/jpeg';
  if (t.startsWith('\x89PNG\r\n\x1a\n')) return 'image/png';
  if (t.startsWith('RIFF') && t.slice(8) === 'WEBP') return 'image/webp';
  return null;
};
const video = s => {
  let u; try { u = new URL(String(s).trim()); } catch { return null; }
  const h = u.hostname.replace(/^(www|m|music)\./, '');
  const id = h === 'youtu.be' ? u.pathname.slice(1).split('/')[0]
    : h === 'youtube.com' || h === 'youtube-nocookie.com' ? u.searchParams.get('v') || (/^\/(?:shorts|embed|live)\/([^/]+)/.exec(u.pathname) || [])[1] : null;
  return /^[\w-]{11}$/.test(id || '') ? id : null;
};

export class ChapterStore extends DurableObject {
  constructor(ctx, env) {
    super(ctx, env); this.sql = ctx.storage.sql;
    this.sql.exec(`CREATE TABLE IF NOT EXISTS items(id TEXT PRIMARY KEY, chapter TEXT, part TEXT, type TEXT, title TEXT, data TEXT, size INTEGER, at INTEGER);
      CREATE TABLE IF NOT EXISTS chunks(id TEXT, n INTEGER, b BLOB, PRIMARY KEY(id, n));
      CREATE TABLE IF NOT EXISTS tries(who TEXT, at INTEGER);
      CREATE TABLE IF NOT EXISTS site(k TEXT PRIMARY KEY, v TEXT, at INTEGER);`);
    if (!this.sql.exec('PRAGMA table_info(items)').toArray().some(x => x.name === 'batch')) this.sql.exec('ALTER TABLE items ADD COLUMN batch INTEGER DEFAULT 0');
  }
  /** What the master has changed: texts (t:), hidden verses (v:), practices (a:), questions (q:) and settings (set:). */
  site() { return Object.fromEntries(this.sql.exec('SELECT k, v FROM site').toArray().map(r => [r.k, r.v])); }
  change(k, v) { if (v === null) this.sql.exec('DELETE FROM site WHERE k = ?', k); else { if (this.sql.exec('SELECT count(*) n FROM site').one().n > 3000) return false; this.sql.exec('INSERT INTO site VALUES(?,?,?) ON CONFLICT(k) DO UPDATE SET v = excluded.v, at = excluded.at', k, v, Date.now()); } return true; }
  list() { return this.sql.exec('SELECT * FROM items ORDER BY at').toArray(); }
  add(x) {
    const id = crypto.randomUUID();
    this.sql.exec('INSERT INTO items(id, chapter, part, type, title, data, size, at, batch) VALUES(?,?,?,?,?,?,?,?,?)', id, x.chapter, x.part, x.type, x.title, x.data, x.size || 0, Date.now(), +x.batch || 0);
    return id;
  }
  drop(id) { this.ctx.storage.transactionSync(() => { this.sql.exec('DELETE FROM items WHERE id = ?', id); this.sql.exec('DELETE FROM chunks WHERE id = ?', id); }); }
  async fetch(req) {
    const url = new URL(req.url);
    if (req.method === 'POST') {
      const buf = await req.arrayBuffer();
      if (buf.byteLength > MAX) return fail('The file is larger than 25 MB.', 413);
      const type = kind(new Uint8Array(buf));
      if (!type) return fail('Only JPG, PNG, WebP and PDF files can be added.', 415);
      const q = Object.fromEntries(url.searchParams);
      return json(this.ctx.storage.transactionSync(() => {
        const id = this.add({ ...q, type: type === 'application/pdf' ? 'pdf' : 'image', data: type, size: buf.byteLength });
        for (let i = 0, n = 0; i < buf.byteLength; i += CHUNK, n++) this.sql.exec('INSERT INTO chunks VALUES(?,?,?)', id, n, buf.slice(i, i + CHUNK));
        return { id };
      }), 201);
    }
    const id = url.pathname.split('/').pop(), item = this.sql.exec("SELECT * FROM items WHERE id = ? AND type IN ('pdf','image')", id).toArray()[0];
    if (!item) return fail('Not found', 404);
    let n = 0; const sql = this.sql;
    const body = new ReadableStream({ pull(c) { const r = sql.exec('SELECT b FROM chunks WHERE id = ? AND n = ?', id, n++).toArray()[0]; r ? c.enqueue(new Uint8Array(r.b)) : c.close(); } });
    return new Response(body, { headers: { 'content-type': item.data, 'content-length': String(item.size), 'cache-control': 'public, max-age=3600', 'x-content-type-options': 'nosniff', 'content-security-policy': "default-src 'none'; style-src 'unsafe-inline'; img-src 'self'; frame-ancestors 'none'", 'content-disposition': `inline; filename="${item.type === 'pdf' ? 'chapter.pdf' : 'image'}"` } });
  }
}

const SET = { figure: ['man', 'woman', 'teacher', 'manfull', 'womanfull', 'film', 'anime'], voice: ['neutral', 'woman', 'man'], rate: ['slow', 'normal', 'fast'], breath: ['5', '6', '7', '8', '10', '12'], theme: ['forest', 'river', 'plum'] };
const long = (s, n) => String(s ?? '').replace(/\r\n?/g, '\n').replace(/[\u0000-\u0009\u000b-\u001f\u007f]/g, ' ').trim().slice(0, n);
/** Checks a change of the master. Gives the clean value, or an Error with the reason. */
function checked(k, v) {
  const [kind_, a, b] = k.split(':'); if (v === null) return /^(t|v|a|q|set):[\w:.-]{1,120}$/.test(k) ? null : Error('This cannot be changed.');
  if (kind_ === 't' && /^t:[\w:.-]{1,120}$/.test(k)) { const x = long(v, 6000); return x || Error('The text is empty.'); }
  if (kind_ === 'v' && /^v:[\w-]{1,80}:[\w.]{3,10}$/.test(k)) return 'off';
  if (kind_ === 'set' && SET[a]?.includes(v)) return v;
  if (kind_ === 'q' && chapters.some(c => c.id === a) && /^\d{1,2}$/.test(b)) { if (v === 'off') return v; const q = JSON.parse(v); if (!Array.isArray(q) || q.length !== 6) return Error('The question could not be read.'); const l = q.map(x => clean(x, 600)); if (l.slice(0, 5).some(x => !x)) return Error('Fill in the question and all four answers.'); if (new Set(l.slice(1, 5).map(x => x.toLowerCase())).size < 4) return Error('The four answers must be different.'); return JSON.stringify(l); }
  if (kind_ === 'a' && Object.hasOwn(ASANAS, a) && k === 'a:' + a) {
    const A = ASANAS[a], o = JSON.parse(v), r = {}; for (const f of ['t', 'hand', 'foot', 'mod', 'care', 'good', 'tx']) if (typeof o[f] === 'string') r[f] = clean(o[f], 800); if (!r.care) return Error('The safety note must not be empty.');
    if (!Array.isArray(o.steps) || o.steps.length !== A.steps.length) return Error('The number of steps is fixed.'); r.steps = o.steps.map(s => [clean(s[0], 400), ['in', 'out', '-'].includes(s[1]) ? s[1] : '-', Math.max(0, Math.min(30, Math.round(+s[2]) || 0))]); if (r.steps.some(s => !s[0])) return Error('Every step needs a text.');
    r.align = (Array.isArray(o.align) ? o.align : []).slice(0, 12).map(x => clean(x, 300)).filter(Boolean); r.mist = (Array.isArray(o.mist) ? o.mist : []).slice(0, 12).map(m => [clean(m[0], 300), clean(m[1], 300)]).filter(m => m[0]); return JSON.stringify(r);
  }
  return Error('This cannot be changed.');
}
/** The built page with the master's changes. If the changes cannot be read, the page is shown as built. */
async function shown(req, env) {
  let own = {}; try { own = await env.STORE.get(env.STORE.idFromName('main')).site(); } catch (e) { console.error(e); }
  if (!Object.keys(own).some(k => /^[tva]:|^set:theme/.test(k))) return env.ASSETS.fetch(req);
  const plain = new Request(req); plain.headers.delete('if-none-match'); plain.headers.delete('if-modified-since'); const r = await env.ASSETS.fetch(plain); if (!r.headers.get('content-type')?.startsWith('text/html')) return r;
  const y = new Response(r.body, r); y.headers.delete('etag'); y.headers.set('cache-control', 'no-cache');
  return new HTMLRewriter().on('html', { element(e) { if (own['set:theme']) e.setAttribute('data-theme', own['set:theme']); } }).on('[data-e]', { element(e) { const v = own['t:' + e.getAttribute('data-e')]; if (v) e.setInnerContent(v); } }).on('[data-v]', { element(e) { if (own['v:' + e.getAttribute('data-v')]) e.remove(); } })
    .on('[data-practice]', { element(e) { const k = e.getAttribute('data-practice'), v = own['a:' + k]; if (v && ASANAS[k]) { const a = merge(ASANAS[k], JSON.parse(v)); e.setInnerContent(steps(a) + detail(a), { html: true }); } } }).transform(y);
}
/** The question bank with the master's changes. */
async function bankOf(req, env, url) {
  const all = await (await env.ASSETS.fetch(new Request(url.origin + '/questions.json'))).json(), own = await env.STORE.get(env.STORE.idFromName('main')).site(); for (const c of all) c.q = c.q.map((q, i) => { const o = own[`q:${c.id}:${i}`]; return o === 'off' ? null : o ? JSON.parse(o) : q; }).filter(Boolean); return all;
}

export default {
  async fetch(req, env) {
    const url = new URL(req.url), path = url.pathname, m = req.method;
    try {
      if (!path.startsWith('/api/')) {
        // every spelling of an address counts: %6Cearn, //learn, /x/../learn
        let q = path; for (let i = 0; i < 4; i++) try { q = decodeURIComponent(q); } catch { break; } q = '/' + q.toLowerCase().split(/[\\/]+/).filter(x => x && x !== '.').join('/');
        const S = q.split('/').slice(1), at = S.findIndex(x => /^(learn|practice|exam|ypi|ywi)(\.html)?$|^questions\.json$/.test(x)); if (at < 0) return shown(req, env);
        // the course is only for approved students; a chapter opens when it has been taught to the batch
        const R = await reach(req, env), kind_ = S[at].replace('.html', ''), shut = r => { const x = new Response(r.body, r); x.headers.set('cache-control', 'private, no-store'); return x; };
        if (kind_ === 'questions.json') return R.in ? json((await bankOf(req, env, url)).filter(c => R.all || (R[c.k] && R.chapters.includes(c.id)))) : fail('These questions are for approved students.', 403);
        const id = S[at + 1] || '', ok = R.all || (kind_ === 'learn' ? R.chapters.includes(id) && S.length <= at + 3 : kind_ === 'ypi' || kind_ === 'ywi' ? R[kind_] : R.in);
        if (ok) return R.all && !R.master ? shown(req, env) : shut(await shown(req, env));
        return new Response(null, { status: 302, headers: { location: '/account/#' + (!R.user ? 'login' : !R.in ? 'wait' : kind_ === 'learn' ? 'later' : 'course'), 'cache-control': 'no-store' } });
      }
      if (m !== 'GET' && req.headers.get('origin') !== url.origin) return fail('Not allowed', 403);
      const own = await people(req, env, path, m); if (own) return own;
      const store = env.STORE.get(env.STORE.idFromName('main'));
      if (m === 'GET' && path === '/api/site') { const own = await store.site(), r = { set: {}, a: {} }; for (const [k, v] of Object.entries(own)) if (k.startsWith('set:')) r.set[k.slice(4)] = v; else if (k.startsWith('a:')) r.a[k.slice(2)] = JSON.parse(v); return json(r); }
      if (m === 'GET' && (path === '/api/texts' || path === '/api/bank')) { if (!(await whoIs(req, env))?.master) return fail('Please log in as the master of the course.', 401); return path === '/api/bank' ? json(await (await env.ASSETS.fetch(new Request(url.origin + '/questions.json'))).json()) : json({ own: await store.site() }); }
      if (m === 'GET') {
        const file = /^\/api\/file\/([0-9a-f-]{36})$/.exec(path); if (path !== '/api/items' && !file) return fail('Not found', 404);
        const R = await reach(req, env), items = (await store.list()).filter(x => R.master || ((!x.batch || R.batches.includes(x.batch)) && (x.chapter ? R.all || (R[x.chapter.slice(0, 3)] && R.chapters.includes(x.chapter)) : true)));
        if (!file) return json({ items }); const x = items.find(x => x.id === file[1]); if (!x) return fail('This file is for approved students.', 403);
        const r = await store.fetch(req); if (R.all && !R.master && !x.batch) return r; const y = new Response(r.body, r); y.headers.set('cache-control', 'private, no-store'); return y;
      }
      if (!(await whoIs(req, env))?.master) return fail('Please log in as the master of the course.', 401);
      if (m === 'DELETE' && path.startsWith('/api/items/')) { await store.drop(path.slice(11)); return json({ ok: true }); }
      if (m !== 'POST') return fail('Not found', 404);
      if (path === '/api/site') { const b = await req.json(), k = String(b.k ?? ''), v = checked(k, b.v === null ? null : String(b.v ?? '')); if (v instanceof Error) return fail(v.message); return await store.change(k, v) ? json({ ok: true }) : fail('There are too many changes.', 413); }
      if (path === '/api/link') { const b = await req.json(), p = place(b), u = webLink(b.url); if (!p) return fail('Choose a chapter.'); if (p.batch && !await hasBatch(env, p.batch)) return fail('This batch no longer exists.'); if (!u) return fail('Write the whole address of the page. It begins with https://'); return json({ id: await store.add({ ...p, type: 'link', title: clean(b.title, 140) || u, data: u }) }, 201); }
      if (path === '/api/text') { const b = await req.json(), p = place(b), text = long(b.text, 20000); if (!p || !p.chapter) return fail('Choose a chapter.'); if (!text) return fail('The text is empty.'); return json({ id: await store.add({ ...p, type: 'text', title: clean(b.title, 140) || 'Text', data: text }) }, 201); }
      if (path === '/api/file') {
        const p = place(Object.fromEntries(url.searchParams)); if (!p) return fail('Choose a chapter.'); if (p.batch && !await hasBatch(env, p.batch)) return fail('This batch no longer exists.');
        const size = +req.headers.get('content-length'); if (!size) return fail('Choose a file.'); if (size > MAX) return fail('The file is larger than 25 MB.', 413);
        const q = new URLSearchParams({ ...p, title: clean(url.searchParams.get('title'), 140) || 'Untitled' });
        return store.fetch(new Request(url.origin + '/file?' + q, { method: 'POST', body: req.body }));
      }
      if (path === '/api/video' || path === '/api/question') {
        const b = await req.json(), p = place(b); if (!p || (path === '/api/question' && !p.chapter)) return fail('Choose a chapter.'); if (p.batch && !await hasBatch(env, p.batch)) return fail('This batch no longer exists.');
        if (path === '/api/question') p.batch = 0;
        if (path === '/api/video') {
          const id = video(b.url); if (!id) return fail('This is not a YouTube video address.');
          return json({ id: await store.add({ ...p, type: 'video', title: clean(b.title, 140) || 'Video', data: id }) }, 201);
        }
        const q = [b.question, b.right, b.w1, b.w2, b.w3].map(x => clean(x, 400));
        if (q.some(x => !x)) return fail('Fill in the question and all four answers.');
        if (new Set(q.slice(1).map(x => x.toLowerCase())).size < 4) return fail('The four answers must be different.');
        return json({ id: await store.add({ ...p, type: 'question', title: q[0], data: JSON.stringify([...q, clean(b.why, 600)]) }) }, 201);
      }
      return fail('Not found', 404);
    } catch (e) { console.error(e); return fail(e instanceof SyntaxError ? 'The request could not be read.' : 'Something went wrong. Please try again.', e instanceof SyntaxError ? 400 : 500); }
  }
};
