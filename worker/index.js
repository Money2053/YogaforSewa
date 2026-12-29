import { DurableObject } from 'cloudflare:workers';
import chapters from '../src/chapters.json';

const MAX = 25 * 1024 * 1024, CHUNK = 1024 * 1024, HOURS = 12;
const HEAD = { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store', 'x-content-type-options': 'nosniff' };
const json = (x, status = 200, more = {}) => new Response(JSON.stringify(x), { status, headers: { ...HEAD, ...more } });
const fail = (error, status = 400) => json({ error }, status);
const enc = new TextEncoder();
const ready = env => typeof env.ADMIN_KEY === 'string' && env.ADMIN_KEY.length >= 12;
const sign = async (env, text) => {
  const k = await crypto.subtle.importKey('raw', enc.encode(env.ADMIN_KEY), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
  return [...new Uint8Array(await crypto.subtle.sign('HMAC', k, enc.encode(text)))].map(b => b.toString(16).padStart(2, '0')).join('');
};
const same = async (env, a, b) => await sign(env, 'compare:' + a) === await sign(env, 'compare:' + b);
const isTeacher = async (req, env) => {
  if (!ready(env)) return false;
  const m = /(?:^|;\s*)teacher=(\d+)\.([0-9a-f]{64})(?:;|$)/.exec(req.headers.get('cookie') || '');
  return !!m && +m[1] > Date.now() && same(env, m[2], await sign(env, 'session:' + m[1]));
};
const cookie = (v, age, url) => `teacher=${v}; Path=/api; HttpOnly; SameSite=Strict; Max-Age=${age}${url.protocol === 'https:' ? '; Secure' : ''}`;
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
      CREATE TABLE IF NOT EXISTS tries(who TEXT, at INTEGER);`);
  }
  // counts the try first, so that many at once cannot slip through
  attempt(who) {
    const since = Date.now() - 15 * 60e3;
    this.sql.exec('DELETE FROM tries WHERE at < ?', since);
    const mine = this.sql.exec('SELECT count(*) n FROM tries WHERE who = ?', who).one().n, all = this.sql.exec('SELECT count(*) n FROM tries').one().n;
    if (mine >= 8 || all >= 100) return false;
    this.sql.exec('INSERT INTO tries VALUES(?, ?)', who, Date.now()); return true;
  }
  forgive(who) { this.sql.exec('DELETE FROM tries WHERE who = ?', who); }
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

export default {
  async fetch(req, env) {
    const url = new URL(req.url), path = url.pathname, m = req.method;
    if (!path.startsWith('/api/')) return env.ASSETS.fetch(req);
    try {
      const store = env.STORE.get(env.STORE.idFromName('main'));
      if (m === 'GET' && path === '/api/items') return json({ items: await store.list() });
      if (m === 'GET' && /^\/api\/file\/[0-9a-f-]{36}$/.test(path)) return store.fetch(req);
      if (m === 'GET' && path === '/api/me') return json({ teacher: await isTeacher(req, env), ready: ready(env) });
      if (m !== 'POST' && m !== 'DELETE') return fail('Not found', 404);
      if (req.headers.get('origin') !== url.origin) return fail('Not allowed', 403);
      if (path === '/api/login' && m === 'POST') {
        if (!ready(env)) return fail('The teacher’s key has not been set in Cloudflare yet.', 503);
        const who = req.headers.get('cf-connecting-ip') || 'local';
        if (!await store.attempt(who)) return fail('Too many attempts. Wait 15 minutes.', 429);
        if (!await same(env, String((await req.json()).key ?? ''), env.ADMIN_KEY)) return fail('That key is not right.', 401);
        await store.forgive(who);
        const exp = Date.now() + HOURS * 3600e3;
        return json({ ok: true }, 200, { 'set-cookie': cookie(`${exp}.${await sign(env, 'session:' + exp)}`, HOURS * 3600, url) });
      }
      if (path === '/api/logout') return json({ ok: true }, 200, { 'set-cookie': cookie('', 0, url) });
      if (!await isTeacher(req, env)) return fail('Please sign in again.', 401);
      if (m === 'DELETE' && path.startsWith('/api/items/')) { await store.drop(path.slice(11)); return json({ ok: true }); }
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
