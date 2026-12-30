import { DurableObject } from 'cloudflare:workers';
import chapters from '../src/chapters.json';
import { people, whoIs, isOpen } from './people.js';
import ASANAS from '../src/asanas.mjs';
import { steps, detail, merge } from '../src/detail.js';
export { PeopleStore } from './people.js';

const MAX = 25 * 1024 * 1024, CHUNK = 1024 * 1024;
const HEAD = { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store', 'x-content-type-options': 'nosniff' };
const json = (x, status = 200, more = {}) => new Response(JSON.stringify(x), { status, headers: { ...HEAD, ...more } });
const fail = (error, status = 400) => json({ error }, status);
const clean = (s, n) => String(s ?? '').replace(/[\u0000-\u001f\u007f]/g, ' ').trim().slice(0, n);
const place = q => {
  const chapter = clean(q.chapter, 80), part = q.part === 'practical' ? 'practical' : 'theory';
  return chapters.some(c => c.id === chapter) ? { chapter, part } : null;
};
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
  }
  /** What the master has changed: texts (t:), hidden verses (v:), practices (a:), questions (q:) and settings (set:). */
  site() { return Object.fromEntries(this.sql.exec('SELECT k, v FROM site').toArray().map(r => [r.k, r.v])); }
  change(k, v) { if (v === null) this.sql.exec('DELETE FROM site WHERE k = ?', k); else { if (this.sql.exec('SELECT count(*) n FROM site').one().n > 3000) return false; this.sql.exec('INSERT INTO site VALUES(?,?,?) ON CONFLICT(k) DO UPDATE SET v = excluded.v, at = excluded.at', k, v, Date.now()); } return true; }
  list() { return this.sql.exec('SELECT * FROM items ORDER BY at').toArray(); }
  add(x) {
    const id = crypto.randomUUID();
    this.sql.exec('INSERT INTO items VALUES(?,?,?,?,?,?,?,?)', id, x.chapter, x.part, x.type, x.title, x.data, x.size || 0, Date.now());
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

const LEVEL = /^\/learn\/(ypi|ywi)-/;
export default {
  async fetch(req, env) {
    const url = new URL(req.url), path = url.pathname, m = req.method;
    try {
      if (!path.startsWith('/api/')) {
        // every spelling of an address counts: %6Cearn, //learn, /x/../learn
        let q = path; for (let i = 0; i < 4; i++) try { q = decodeURIComponent(q); } catch { break; } q = '/' + q.toLowerCase().split(/[\\/]+/).filter(x => x && x !== '.').join('/');
        const bank = q.includes('questions.json'); const open = (!bank && !q.includes('learn')) || await isOpen(env); if (open) return bank ? json(await bankOf(req, env, url)) : shown(req, env);
        const u = await whoIs(req, env), may = l => u && (u.master || (u.status === 'approved' && u[l])), level = LEVEL.exec(q)?.[1], shut = r => { const x = new Response(r.body, r); x.headers.set('cache-control', 'private, no-store'); return x; };
        if (bank) { if (!may('ypi') && !may('ywi')) return fail('These questions are for approved students.', 403); return json((await bankOf(req, env, url)).filter(c => may(c.k))); }
        if (level ? may(level) : may('ypi') && may('ywi')) return shut(await shown(req, env));
        return new Response(null, { status: 302, headers: { location: '/account/#' + (u ? 'wait' : 'login'), 'cache-control': 'no-store' } });
      }
      if (m !== 'GET' && req.headers.get('origin') !== url.origin) return fail('Not allowed', 403);
      const own = await people(req, env, path, m); if (own) return own;
      const store = env.STORE.get(env.STORE.idFromName('main'));
      if (m === 'GET' && path === '/api/site') { const own = await store.site(), r = { set: {}, a: {} }; for (const [k, v] of Object.entries(own)) if (k.startsWith('set:')) r.set[k.slice(4)] = v; else if (k.startsWith('a:')) r.a[k.slice(2)] = JSON.parse(v); return json(r); }
      if (m === 'GET' && (path === '/api/texts' || path === '/api/bank')) { if (!(await whoIs(req, env))?.master) return fail('Please log in as the master of the course.', 401); return path === '/api/bank' ? json(await (await env.ASSETS.fetch(new Request(url.origin + '/questions.json'))).json()) : json({ own: await store.site() }); }
      if (m === 'GET') {
        const file = /^\/api\/file\/([0-9a-f-]{36})$/.exec(path); if (path !== '/api/items' && !file) return fail('Not found', 404);
        let items = await store.list(); if (!await isOpen(env)) { const u = await whoIs(req, env); items = items.filter(x => u && (u.master || (u.status === 'approved' && u[x.chapter.slice(0, 3)]))); if (file) { if (!items.some(x => x.id === file[1])) return fail('This file is for approved students.', 403); const r = await store.fetch(req), y = new Response(r.body, r); y.headers.set('cache-control', 'private, no-store'); return y; } }
        return file ? store.fetch(req) : json({ items });
      }
      if (!(await whoIs(req, env))?.master) return fail('Please log in as the master of the course.', 401);
      if (m === 'DELETE' && path.startsWith('/api/items/')) { await store.drop(path.slice(11)); return json({ ok: true }); }
      if (m !== 'POST') return fail('Not found', 404);
      if (path === '/api/site') { const b = await req.json(), k = String(b.k ?? ''), v = checked(k, b.v === null ? null : String(b.v ?? '')); if (v instanceof Error) return fail(v.message); return await store.change(k, v) ? json({ ok: true }) : fail('There are too many changes.', 413); }
      if (path === '/api/text') { const b = await req.json(), p = place(b), text = long(b.text, 20000); if (!p) return fail('Choose a chapter.'); if (!text) return fail('The text is empty.'); return json({ id: await store.add({ ...p, type: 'text', title: clean(b.title, 140) || 'Text', data: text }) }, 201); }
      if (path === '/api/file') {
        const p = place(Object.fromEntries(url.searchParams)); if (!p) return fail('Choose a chapter.');
        const size = +req.headers.get('content-length'); if (!size) return fail('Choose a file.'); if (size > MAX) return fail('The file is larger than 25 MB.', 413);
        const q = new URLSearchParams({ ...p, title: clean(url.searchParams.get('title'), 140) || 'Untitled' });
        return store.fetch(new Request(url.origin + '/file?' + q, { method: 'POST', body: req.body }));
      }
      if (path === '/api/video' || path === '/api/question') {
        const b = await req.json(), p = place(b); if (!p) return fail('Choose a chapter.');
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
