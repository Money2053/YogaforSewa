// Accounts: students and the master. Kept in one SQLite Durable Object in the EU.
// The master is the account with the address whose SHA-256 is below. It can only be opened, or given a new password,
// with ADMIN_KEY (a secret in Cloudflare), so nobody else can take it by signing up first.
import { DurableObject } from 'cloudflare:workers';
import chapters from '../src/chapters.json';
import ASANAS from '../src/asanas.mjs';

const MASTER = '7b27ff8359b6d57aac0c9d3bb9c21cfab3586c59302353c600911cbc7cee6a2c';
const DAY = 86400e3, QUARTER = 900e3, DAYS = 30, ITER = 100000, enc = new TextEncoder(), IDS = new Set(chapters.map(c => c.id));
const hex = b => [...new Uint8Array(b)].map(x => x.toString(16).padStart(2, '0')).join(''), sha = async s => hex(await crypto.subtle.digest('SHA-256', enc.encode(s)));
const rand = (n = 32) => hex(crypto.getRandomValues(new Uint8Array(n)));
const same = async (a, b) => { const k = rand(8), [x, y] = [await sha(k + a), await sha(k + b)]; return x === y; };
const derive = async (pw, salt) => hex(await crypto.subtle.deriveBits({ name: 'PBKDF2', hash: 'SHA-256', salt: enc.encode(salt), iterations: ITER }, await crypto.subtle.importKey('raw', enc.encode(pw), 'PBKDF2', false, ['deriveBits']), 256));
const hashPw = async pw => { const s = rand(16); return s + '$' + await derive(pw, s); }, checkPw = async (pw, h) => { const [s, v] = String(h || 'x$y').split('$'); return same(await derive(pw, s), v); };
const clip = (v, n) => String(v ?? '').replace(/[\u0000-\u001f\u007f]/g, ' ').trim().slice(0, n), mailOf = v => clip(v, 200).toLowerCase();
const bad = (error, status = 400) => ({ status, body: { error } }), good = (body = { ok: true }, cookie) => ({ status: 200, body, cookie });
const AB = 'ABCDEFGHJKMNPQRSTVWXYZ23456789', newCode = () => { let s = ''; while (s.length < 12) for (const b of crypto.getRandomValues(new Uint8Array(24))) if (b < 240 && s.length < 12) s += AB[b % 30]; return s.match(/.{4}/g).join('-'); }, plain = s => String(s || '').toUpperCase().replace(/[^A-Z0-9]/g, '').slice(0, 40);
const pwProblem = (pw, email) => typeof pw !== 'string' || pw.length < 10 ? 'The password needs at least 10 characters.' : pw.length > 200 ? 'The password is too long.' : pw.toLowerCase() === email || /^(.)\1+$/.test(pw) || /^(1234567890|0123456789|password\d*|qwertyuiop)$/i.test(pw) ? 'That password is too easy to guess.' : null;
// what a student tells about himself or herself; first holds the full name, last is only used by the oldest accounts
const about = b => ({ first: clip(b.name ?? b.first, 120), country: clip(b.country, 60), phone: clip(b.phone, 30), job: clip(b.job, 100), exp: clip(b.exp, 1000), why: clip(b.why, 1000), sewa: clip(b.sewa, 1000) });
const missing = a => a.first.length < 2 ? 'Please enter your full name.' : !/^\+?[\d\s()./-]{6,30}$/.test(a.phone) || a.phone.replace(/\D/g, '').length < 6 ? 'Please enter a valid phone number, with the country code.' : !a.job ? 'Please enter your occupation.' : !a.country ? 'Please enter your country.' : !a.exp ? 'Please write about your experience with yoga.' : !a.why ? 'Please write what motivated you to do yoga.' : !a.sewa ? 'Please write what motivates you to do sewa.' : null;
const store = env => { const ns = env.LOCAL === '1' ? env.PEOPLE : env.PEOPLE.jurisdiction('eu'); return ns.get(ns.idFromName('all')); };
const token = req => /(?:^|;\s*)yfs=([0-9a-f]{64})(?:;|$)/.exec(req.headers.get('cookie') || '')?.[1] || '';
export const whoIs = async (req, env) => { const t = token(req); return t ? store(env).who(t) : null; };
/** What a visitor may open: everything (all), or the approved courses and the chapters opened for the batches. */
export const reach = async (req, env) => store(env).reach(token(req));
export const hasBatch = async (env, id) => store(env).hasBatch(id);

export async function people(req, env, path, m) {
  const P = store(env), url = new URL(req.url), t = token(req), send = r => new Response(JSON.stringify(r.body), { status: r.status, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store', 'x-content-type-options': 'nosniff', ...(r.cookie === undefined ? {} : { 'set-cookie': `yfs=${r.cookie}; Path=/; HttpOnly; SameSite=Lax; Max-Age=${r.cookie ? DAYS * 86400 : 0}${url.protocol === 'https:' ? '; Secure' : ''}` }) } });
  if (m === 'GET') { if (path === '/api/me') return send(good(await P.me(t))); if (path === '/api/my-data') return send(await P.mine(t)); if (path === '/api/students') return send(await P.students(t)); if (path === '/api/batches') return send(await P.batches(t)); return null; }
  const open = ['signup', 'login', 'logout', 'reset', 'progress', 'password', 'details', 'emails', 'leave', 'settings'].find(x => path === '/api/' + x), one = /^\/api\/students\/(\d+)(\/code|\/mark)?$/.exec(path), ba = /^\/api\/batches(?:\/(\d+))?$/.exec(path), un = m === 'DELETE' && /^\/api\/students\/(\d+)\/mark\/(\d+)$/.exec(path); if (un) return send(await P.unmark(t, +un[1], +un[2])); if (!open && !one && !ba) return null;
  const raw = m === 'DELETE' ? '{}' : await req.text(); if (raw.length > 60000) return send(bad('Too much data.', 413)); const b = JSON.parse(raw || '{}'); if (!b || typeof b !== 'object') return send(bad('The request could not be read.'));
  if (ba) return send(m === 'DELETE' && ba[1] ? await P.endBatch(t, +ba[1]) : m !== 'POST' ? bad('Not found', 404) : await P.batch(t, +ba[1] || 0, b));
  if (one) return send(m === 'DELETE' && !one[2] ? await P.removeStudent(t, +one[1]) : m !== 'POST' ? bad('Not found', 404) : one[2] === '/mark' ? await P.mark(t, +one[1], b) : one[2] ? await P.giveCode(t, +one[1]) : await P.change(t, +one[1], b)); if (m !== 'POST') return send(bad('Not found', 404));
  const ip = req.headers.get('cf-connecting-ip') || 'local'; return send(open === 'signup' || open === 'login' || open === 'reset' ? await P[open](b, ip) : await P[open](t, b));
}

export class PeopleStore extends DurableObject {
  constructor(ctx, env) {
    super(ctx, env); this.sql = ctx.storage.sql;
    this.sql.exec(`CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY AUTOINCREMENT, email TEXT UNIQUE NOT NULL, first TEXT, last TEXT, country TEXT, pw TEXT NOT NULL, master INTEGER DEFAULT 0, status TEXT DEFAULT 'waiting', ypi INTEGER DEFAULT 1, ywi INTEGER DEFAULT 1, code TEXT, code_until INTEGER, progress TEXT DEFAULT '{}', agreed INTEGER, created INTEGER, seen INTEGER);
      CREATE TABLE IF NOT EXISTS sessions(hash TEXT PRIMARY KEY, uid INTEGER, until INTEGER); CREATE TABLE IF NOT EXISTS hits(k TEXT, at INTEGER); CREATE TABLE IF NOT EXISTS settings(k TEXT PRIMARY KEY, v TEXT);
      CREATE TABLE IF NOT EXISTS marks(id INTEGER PRIMARY KEY AUTOINCREMENT, uid INTEGER, title TEXT, p TEXT, note TEXT, at INTEGER);
      CREATE TABLE IF NOT EXISTS batches(id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, level TEXT, start TEXT, at INTEGER); CREATE TABLE IF NOT EXISTS members(batch INTEGER, uid INTEGER, PRIMARY KEY(batch, uid)); CREATE TABLE IF NOT EXISTS taught(batch INTEGER, chapter TEXT, at INTEGER, PRIMARY KEY(batch, chapter));`);
    const has = new Set(this.all('PRAGMA table_info(users)').map(x => x.name)); for (const k of ['phone', 'job', 'exp', 'why', 'sewa', 'want', 'mail2']) if (!has.has(k)) this.sql.exec(`ALTER TABLE users ADD COLUMN ${k} TEXT DEFAULT ''`);
    // when the master address changes, an account with an earlier one becomes an ordinary student and is logged out
    ctx.blockConcurrencyWhile(async () => { for (const u of this.all('SELECT id, email FROM users WHERE master = 1')) if (await sha(u.email) !== MASTER) { this.sql.exec("UPDATE users SET master = 0, status = 'approved' WHERE id = ?", u.id); this.sql.exec('DELETE FROM sessions WHERE uid = ?', u.id); } });
  }
  all(q, ...a) { return this.sql.exec(q, ...a).toArray(); }
  limited(k, max, ms) { this.sql.exec('DELETE FROM hits WHERE at < ?', Date.now() - DAY); if (this.all('SELECT count(*) n FROM hits WHERE k = ? AND at > ?', k, Date.now() - ms)[0].n >= max) return true; this.sql.exec('INSERT INTO hits VALUES(?, ?)', k, Date.now()); return false; }
  setting(k) { return this.all('SELECT v FROM settings WHERE k = ?', k)[0]?.v || ''; }
  // closed until approval, unless the master has opened the course for everyone; OPEN is only for tests
  get open() { const v = this.setting('lock'); return v === '0' || (!v && this.env.OPEN === '1'); }
  hasBatch(id) { return this.all('SELECT id FROM batches WHERE id = ?', id).length > 0; }
  batchesOf(u) { return this.all('SELECT b.id, b.name, b.level, b.start FROM batches b JOIN members m ON m.batch = b.id WHERE m.uid = ? ORDER BY b.at DESC', u.id).filter(b => u[b.level]).map(b => ({ ...b, taught: this.all('SELECT chapter c, at FROM taught WHERE batch = ? ORDER BY at DESC', b.id) })); }
  async reach(t) {
    const u = await this.row(t), all = !!u?.master || this.open, ok = u?.status === 'approved', B = u && ok && !u.master ? this.batchesOf(u) : [];
    return { user: !!u, master: !!u?.master, all, in: all || ok, ypi: all || !!(ok && u.ypi), ywi: all || !!(ok && u.ywi), chapters: B.flatMap(b => b.taught.map(x => x.c)), batches: B.map(b => b.id) };
  }
  get keyReady() { return typeof this.env.ADMIN_KEY === 'string' && this.env.ADMIN_KEY.length >= 12; }
  byMail(e) { return this.all('SELECT * FROM users WHERE email = ?', e)[0]; }
  byId(i) { return this.all('SELECT * FROM users WHERE id = ?', i)[0]; }
  async row(t) { if (!t) return null; const s = this.all('SELECT uid FROM sessions WHERE hash = ? AND until > ?', await sha(t), Date.now())[0], u = s && this.byId(s.uid); return u && (u.master || u.status !== 'blocked') ? u : null; }
  pub(u) { return { id: u.id, email: u.email, first: u.first, last: u.last, country: u.country, phone: u.phone || '', job: u.job || '', exp: u.exp || '', why: u.why || '', sewa: u.sewa || '', want: u.want || '', mail2: u.mail2 || '', master: !!u.master, status: u.master ? 'approved' : u.status, ypi: !!u.ypi, ywi: !!u.ywi, created: u.created }; }
  async who(t) { const u = await this.row(t); return u ? this.pub(u) : null; }
  async me(t) { const u = await this.row(t); if (u && Date.now() - (u.seen || 0) > 3600e3) this.sql.exec('UPDATE users SET seen = ? WHERE id = ?', Date.now(), u.id); return { user: u ? this.pub(u) : null, progress: u ? JSON.parse(u.progress) : null, locked: !this.open, may: await this.reach(t), batches: u && !u.master && u.status === 'approved' ? this.batchesOf(u) : [] }; }
  async session(u) { const t = rand(); this.sql.exec('DELETE FROM sessions WHERE until < ?', Date.now()); this.sql.exec('INSERT INTO sessions VALUES(?, ?, ?)', await sha(t), u.id, Date.now() + DAYS * DAY); this.sql.exec('UPDATE users SET seen = ? WHERE id = ?', Date.now(), u.id); return t; }

  async signup(b, ip) {
    if (b.website) return bad('Something went wrong. Please try again.');
    const email = mailOf(b.email), a = about(b), master = await sha(email) === MASTER;
    { const no = missing(a); if (no) return bad(no); } if (!/^[^\s@]{1,64}@[^\s@]+\.[^\s@]{2,}$/.test(email)) return bad('Please enter a valid email address.'); const p = pwProblem(b.password, email); if (p) return bad(p);
    const mail2 = mailOf(b.mail2); { const no = mail2 && await this.second(mail2, email); if (no) return bad(no); }
    const want = ['ypi', 'ywi', 'both'].includes(b.want) ? b.want : ''; if (!want && !master) return bad('Please choose the course you want to join.');
    if (b.agree !== true) return bad('Please confirm the two points below the form.'); if (this.limited('signup:' + ip, 10, 3600e3)) return bad('Too many new accounts from this connection. Try again in an hour.', 429);
    if (master) { if (!this.keyReady) return bad('The master account needs one step in Cloudflare first: add the secret ADMIN_KEY.', 503); if (!b.key) return { status: 401, body: { error: 'This address is the master of the course. Enter the master key, too.', key: true } }; if (this.limited('key', 10, QUARTER)) return bad('Too many attempts. Wait 15 minutes.', 429); if (!await same(String(b.key), this.env.ADMIN_KEY)) return { status: 401, body: { error: 'The master key is not right.', key: true } }; }
    const pw = await hashPw(b.password); if (this.byMail(email)) return bad(master ? 'There is already an account with this address. Choose a new password with the master key instead of a code.' : 'There is already an account with this address. Please log in.', 409);
    this.sql.exec('INSERT INTO users(email, first, last, country, phone, job, exp, why, sewa, pw, master, status, agreed, created) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)', email, a.first, '', a.country, a.phone, a.job, a.exp, a.why, a.sewa, pw, master ? 1 : 0, master ? 'approved' : 'waiting', Date.now(), Date.now()); if (!master) this.sql.exec('UPDATE users SET mail2 = ?, want = ?, ypi = ?, ywi = ? WHERE email = ?', mail2, want, +(want !== 'ywi'), +(want !== 'ypi'), email); const u = this.byMail(email); return good({ user: this.pub(u) }, await this.session(u));
  }
  async login(b, ip) {
    const email = mailOf(b.email); if (this.limited('login:' + ip, 30, QUARTER) || this.limited('login:' + email, 10, QUARTER)) return bad('Too many attempts. Wait 15 minutes.', 429);
    const u = this.byMail(email), ok = await checkPw(String(b.password ?? '').slice(0, 200), u?.pw); if (!u || !ok) return bad('The email address or password is not right.', 401); if (!u.master && u.status === 'blocked') return bad('This account has been closed by the course.', 403); return good({ user: this.pub(u) }, await this.session(u));
  }
  async logout(t) { if (t) this.sql.exec('DELETE FROM sessions WHERE hash = ?', await sha(t)); return good({ ok: true }, ''); }
  /** A new password: students with a code from the master, the master with the master key. */
  async reset(b, ip) {
    const email = mailOf(b.email); if (this.limited('reset:' + ip, 10, QUARTER) || this.limited('reset:' + email, 6, QUARTER)) return bad('Too many attempts. Wait 15 minutes.', 429); const p = pwProblem(b.password, email); if (p) return bad(p);
    const u = this.byMail(email), master = await sha(email) === MASTER; let ok = false; if (u && master) ok = this.keyReady && await same(String(b.code ?? ''), this.env.ADMIN_KEY); else if (u?.code && u.code_until > Date.now()) ok = await same(await sha(plain(b.code)), u.code); if (!ok) return bad('The address or code is not right, or the code is too old.', 401); if (!master && u.status === 'blocked') return bad('This account has been closed by the course.', 403);
    const pw = await hashPw(b.password); if (master) this.sql.exec("UPDATE users SET master = 1, status = 'approved' WHERE id = ?", u.id); this.sql.exec('UPDATE users SET pw = ?, code = NULL WHERE id = ?', pw, u.id); this.sql.exec('DELETE FROM sessions WHERE uid = ?', u.id); return good({ user: this.pub(this.byId(u.id)) }, await this.session(u));
  }
  merge(old, b) {
    const done = { ...(old.done || {}) }, res = new Map((old.res || []).map(x => [x.at + x.n, x])); if (b.done && typeof b.done === 'object') for (const [k, v] of Object.entries(b.done)) if (IDS.has(k) && Number.isFinite(+v)) done[k] = Math.max(done[k] || 0, Math.max(0, Math.min(100, Math.round(+v))));
    if (Array.isArray(b.res)) for (const x of b.res.slice(-60)) { const y = { n: clip(x?.n, 60), ok: Math.round(+x?.ok), of: Math.round(+x?.of), at: Math.round(+x?.at) }; if (y.n && y.of > 0 && y.of <= 200 && y.ok >= 0 && y.ok <= y.of && y.at > 0 && y.at < Date.now() + DAY) res.set(y.at + y.n, y); }
    const prac = { ...(old.prac || {}) }; if (b.prac && typeof b.prac === 'object') for (const [k, v] of Object.entries(b.prac).slice(0, 300)) if (Object.hasOwn(ASANAS, k) && Array.isArray(v) && v[0] > 0 && v[1] > 0) { const n = Math.min(9999, Math.round(+v[0])), at = Math.min(Date.now(), Math.round(+v[1])); prac[k] = [Math.max(prac[k]?.[0] || 0, n), Math.max(prac[k]?.[1] || 0, at)]; }
    const part = { ...(old.part || {}) }; if (b.part && typeof b.part === 'object') for (const [k, v] of Object.entries(b.part)) if (IDS.has(k) && Number.isInteger(v) && v >= 0 && v < 4) part[k] = b.sync ? part[k] | v : v;
    const last = IDS.has(b.last) ? b.last : old.last, extra = { ...(Object.keys(part).length ? { part } : {}), ...(Object.keys(prac).length ? { prac } : {}), ...(last ? { last } : {}) }; return { ...extra, done, res: [...res.values()].sort((a, c) => a.at - c.at).slice(-60) };
  }
  async progress(t, b) { const u = await this.row(t); if (!u) return bad('Please log in again.', 401); const p = this.merge(JSON.parse(this.byId(u.id).progress), b); this.sql.exec('UPDATE users SET progress = ? WHERE id = ?', JSON.stringify(p), u.id); return good({ progress: p }); }
  async sure(t, pw) { const u = await this.row(t); if (!u) return [null, bad('Please log in again.', 401)]; if (this.limited('pw:' + u.id, 8, QUARTER)) return [null, bad('Too many attempts. Wait 15 minutes.', 429)]; if (!await checkPw(String(pw ?? '').slice(0, 200), u.pw)) return [null, bad('Your present password is not right.', 401)]; this.sql.exec('DELETE FROM hits WHERE k = ?', 'pw:' + u.id); return [u]; }
  /** Students correct their own details. */
  async details(t, b) { const u = await this.row(t); if (!u) return bad('Please log in.', 401); const a = about(b), no = missing(a); if (no) return bad(no); this.sql.exec("UPDATE users SET first = ?, last = '', country = ?, phone = ?, job = ?, exp = ?, why = ?, sewa = ? WHERE id = ?", a.first, a.country, a.phone, a.job, a.exp, a.why, a.sewa, u.id); return good({ user: this.pub(this.byId(u.id)) }); }
  /** Is this a possible second address? Gives the reason if not. The address of the master is never free. */
  async second(m, first) { return !/^[^\s@]{1,64}@[^\s@]+\.[^\s@]{2,}$/.test(m) ? 'Please enter a valid secondary email address.' : m === first ? 'The secondary address must be different from the main address.' : await sha(m) === MASTER ? 'This address cannot be used.' : null; }
  /** The two addresses of a student. Both changes need the present password. */
  async emails(t, b) {
    const [u, no] = await this.sure(t, b.current); if (no) return no; if (u.master) return bad('The master address cannot be changed here.');
    if (!b.swap) { const m = mailOf(b.mail2), why = m && await this.second(m, u.email); if (why) return bad(why); this.sql.exec('UPDATE users SET mail2 = ? WHERE id = ?', m, u.id); return good({ user: this.pub(this.byId(u.id)) }); }
    if (!u.mail2) return bad('Save a secondary address first.'); const why = await this.second(u.mail2, u.email); if (why) return bad(why); if (this.byMail(u.mail2)) return bad('There is already an account with this address.', 409);
    // the old main address becomes the secondary one; an open password code and all other logins end
    this.sql.exec('UPDATE users SET email = ?, mail2 = ?, code = NULL WHERE id = ?', u.mail2, u.email, u.id); this.sql.exec('DELETE FROM sessions WHERE uid = ?', u.id); const n = this.byId(u.id); return good({ user: this.pub(n) }, await this.session(n));
  }
  async password(t, b) { const [u, no] = await this.sure(t, b.current); if (no) return no; const p = pwProblem(b.password, u.email); if (p) return bad(p); const pw = await hashPw(b.password); this.sql.exec('UPDATE users SET pw = ? WHERE id = ?', pw, u.id); this.sql.exec('DELETE FROM sessions WHERE uid = ?', u.id); return good({ ok: true }, await this.session(u)); }
  drop(id) { this.sql.exec('DELETE FROM members WHERE uid = ?', id); this.sql.exec('DELETE FROM marks WHERE uid = ?', id); this.sql.exec('DELETE FROM sessions WHERE uid = ?', id); this.sql.exec('DELETE FROM users WHERE id = ?', id); }
  async leave(t, b) { const [u, no] = await this.sure(t, b.current); if (no) return no; if (u.master) return bad('The master account cannot be deleted here.'); this.drop(u.id); return good({ ok: true }, ''); }
  async mine(t) { const u = await this.row(t); return u ? good({ ...this.pub(u), batches: this.batchesOf(u).map(b => b.name), agreed: u.agreed, lastSeen: u.seen, progress: JSON.parse(u.progress), marks: this.marks(u.id) }) : bad('Please log in again.', 401); }

  async boss(t) { const u = await this.row(t); return u?.master ? null : bad('Only the master can do this.', 403); }
  async students(t) { return await this.boss(t) || good({ locked: !this.open, students: this.all('SELECT * FROM users WHERE master = 0 ORDER BY created DESC').map(u => ({ ...this.pub(u), seen: u.seen, progress: JSON.parse(u.progress), marks: this.marks(u.id) })) }); }
  async change(t, id, b) {
    const no = await this.boss(t); if (no) return no; const u = this.byId(id); if (!u || u.master) return bad('This student no longer exists.', 404);
    const s = ['waiting', 'approved', 'blocked'].includes(b.status) ? b.status : u.status, f = k => typeof b[k] === 'boolean' ? +b[k] : u[k]; this.sql.exec('UPDATE users SET status = ?, ypi = ?, ywi = ? WHERE id = ?', s, f('ypi'), f('ywi'), id); if (s === 'blocked') this.sql.exec('DELETE FROM sessions WHERE uid = ?', id); return good();
  }
  async batches(t) { return await this.boss(t) || good({ batches: this.all('SELECT id, name, level, start FROM batches ORDER BY at DESC').map(b => ({ ...b, members: this.all('SELECT uid FROM members WHERE batch = ?', b.id).map(x => x.uid), taught: this.all('SELECT chapter c, at FROM taught WHERE batch = ? ORDER BY at DESC', b.id) })) }); }
  /** Makes a batch (id 0) or changes one: name, start, add or remove a student, open or close a chapter. */
  async batch(t, id, b) {
    const no = await this.boss(t); if (no) return no; const name = clip(b.name, 80), start = /^\d{4}-\d\d-\d\d$/.test(b.start) ? b.start : '';
    if (!id) { if (!name) return bad('Give the batch a name.'); if (!['ypi', 'ywi'].includes(b.level)) return bad('Choose YPI or YWI.'); this.sql.exec('INSERT INTO batches(name, level, start, at) VALUES(?,?,?,?)', name, b.level, start, Date.now()); return good(); }
    const B = this.all('SELECT * FROM batches WHERE id = ?', id)[0]; if (!B) return bad('This batch no longer exists.', 404);
    if (b.name !== undefined) { if (!name) return bad('Give the batch a name.'); this.sql.exec('UPDATE batches SET name = ?, start = ? WHERE id = ?', name, start, id); }
    if (b.add) { const u = this.byId(+b.add); if (!u || u.master) return bad('This student no longer exists.', 404); if (u.status !== 'approved') return bad('Approve the student first.'); if (!u[B.level]) return bad(`This student is not approved for ${B.level.toUpperCase()}.`); this.sql.exec('INSERT OR IGNORE INTO members VALUES(?, ?)', id, u.id); }
    if (b.remove) this.sql.exec('DELETE FROM members WHERE batch = ? AND uid = ?', id, +b.remove);
    if (b.teach) { if (!IDS.has(b.teach) || !b.teach.startsWith(B.level + '-')) return bad('This chapter does not belong to the course of the batch.'); this.sql.exec('INSERT OR IGNORE INTO taught VALUES(?, ?, ?)', id, b.teach, Date.now()); }
    if (b.close) this.sql.exec('DELETE FROM taught WHERE batch = ? AND chapter = ?', id, String(b.close)); return good();
  }
  async endBatch(t, id) { const no = await this.boss(t); if (no) return no; for (const x of ['members', 'taught']) this.sql.exec(`DELETE FROM ${x} WHERE batch = ?`, id); this.sql.exec('DELETE FROM batches WHERE id = ?', id); return good(); }
  marks(uid) { return this.all('SELECT id, title, p, note, at FROM marks WHERE uid = ? ORDER BY at DESC', uid).map(x => ({ ...x, p: JSON.parse(x.p) })); }
  /** A practical assessment: the four marks of the syllabus (80, 40, 10, 10) and a note. */
  async mark(t, id, b) { const no = await this.boss(t); if (no) return no; const u = this.byId(id); if (!u || u.master) return bad('This student no longer exists.', 404); const p = Array.isArray(b.p) ? b.p.map(x => Math.round(+x)) : [], title = clip(b.title, 80); if (!title || p.length !== 4 || p.some((x, i) => !(x >= 0 && x <= [80, 40, 10, 10][i]))) return bad('Write what was assessed and give the marks: 80, 40, 10 and 10 at the most.'); if (this.marks(id).length >= 100) return bad('There are already 100 assessments for this student.'); this.sql.exec('INSERT INTO marks(uid, title, p, note, at) VALUES(?,?,?,?,?)', id, title, JSON.stringify(p), clip(b.note, 500), Date.now()); return good(); }
  async unmark(t, id, n) { const no = await this.boss(t); if (no) return no; this.sql.exec('DELETE FROM marks WHERE id = ? AND uid = ?', n, id); return good(); }
  async giveCode(t, id) { const no = await this.boss(t); if (no) return no; const u = this.byId(id); if (!u || u.master) return bad('This student no longer exists.', 404); const c = newCode(); this.sql.exec('UPDATE users SET code = ?, code_until = ? WHERE id = ?', await sha(plain(c)), Date.now() + 2 * DAY, id); return good({ code: c }); }
  async removeStudent(t, id) { const no = await this.boss(t); if (no) return no; const u = this.byId(id); if (u && !u.master) this.drop(id); return good(); }
  async settings(t, b) { const no = await this.boss(t); if (no) return no; if (typeof b.locked === 'boolean') this.sql.exec('INSERT INTO settings VALUES(?, ?) ON CONFLICT(k) DO UPDATE SET v = excluded.v', 'lock', b.locked ? '1' : '0'); return good(); }
}
