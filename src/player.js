// Shows the 3D figure moving: the whole body, and live close-ups of head, hand and foot.
import { figure } from './figure.js';
const V = { Front: null, Side: 1.571, Back: 3.1416, Above: 'up' }, PART = ['Head', 'Hand', 'Foot'], calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
export async function play(box, clips) {
  const cv = box.querySelector('canvas'), $ = (s) => box.querySelector(s), mini = box.dataset.mini !== undefined, Y = await figure(cv);
  if (box.dataset.bg) { Y.look.bg = box.dataset.bg; Y.look.mat = box.dataset.mat; }
  let id, C, seq, i = 0, t = 0, phase = 'hold', wait = .8, mirror = false, on = !calm, seen = false, part = null, yaw = 0, pitch = .12, toYaw = null, toPitch = null, last = 0, br = 0, speed = 1, S, dirty = true, cam = {}, cap = Math.min(2, devicePixelRatio || 1), slow = 0, main = null;
    function choose(k) {
    id = k; C = clips[k]; const s = C.sun ? Array.from({ length: 154 }, (_, j) => 'sun' + j).concat('sun0') : C.k; seq = C.sun ? s : [...s, ...s.slice(0, -1).reverse()]; S = Y.span([...new Set(C.sun ? s.filter((_, j) => j % 7 === 0) : s)]); i = 0; t = 0; phase = 'hold'; wait = .8; mirror = false; toYaw = null; toPitch = null; yaw = C.y || .3; pitch = C.e || .12; part = null; main = null; cam = {}; dirty = true;
    if ($('.fn')) { $('.fn').textContent = C.n; $('.ft').textContent = C.t; box.querySelectorAll('[data-clip]').forEach((b) => b.setAttribute('aria-pressed', b.dataset.clip === k)); marks(); }
  }
  const marks = () => { const p = $('.pp'); if (p) p.textContent = on ? 'Pause' : 'Play'; box.querySelectorAll('[data-part]').forEach((b) => b.setAttribute('aria-pressed', b.dataset.part === part)); };
  const size = () => { const w = Math.max(280, Math.round(cv.clientWidth * cap)), h = mini ? w : Math.round(w * 4 / 3); if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; dirty = true; } };
  const ease = (x) => x * x * x * (x * (6 * x - 15) + 10), un = (a) => { const l = Math.hypot(...a) || 1; return a.map((x) => x / l); }, dt3 = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], sub = (a, b) => a.map((x, j) => x - b[j]), md = (a, b, k = .5) => a.map((x, j) => x + (b[j] - x) * k);
  function look(p) { // the camera of a close-up, in the world of the figure before it is mirrored
    const fl = mirror ? -1 : 1, H = Y.at('head'), hand = Y.at('hand_r'), base = yaw * fl;
    if (p === 'Head') { const n = un(sub(H, Y.at('neck_01'))), c = H.map((x, j) => x + n[j] * .075), f = Y.dir('head', [0, -1, 0]), flat = Math.hypot(f[0], f[1]) > .45 && dt3(f, un(sub(Y.at('pelvis'), H))) < .3; return { aim: c, half: .19, yaw: flat ? Math.atan2(f[0], -f[1]) + .45 : base, pitch: flat ? .08 : .12 }; }
    if (p === 'Hand') { const c = md(hand, Y.at('middle_02_r'), .75), q = Y.palm('_r'), to = un(sub(md(Y.at('spine_02'), Y.at('pelvis')), hand)), joined = Math.hypot(...sub(hand, Y.at('hand_l'))) < .14; if (joined) return { aim: c, half: .16, yaw: base + .5, pitch: .15 }; const s = q[2] < -.45 ? [Math.sin(base) * .6, -Math.cos(base) * .6, .8] : dt3(q, to) > .35 ? q.map((x) => -x) : q, u = un(s), z = Math.max(.08, Math.min(1.15, Math.asin(Math.max(-1, Math.min(1, u[2]))))); return { aim: c, half: .15, yaw: Math.hypot(u[0], u[1]) > .25 ? Math.atan2(u[0], -u[1]) : base, pitch: z }; }
    const F = Y.at('foot_r'), P = Y.at('pelvis'), ox = F[0] - P[0], oy = F[1] - P[1], far = Math.hypot(ox, oy) > .28 && P[2] < .45; return { aim: md(F, Y.at('ball_r'), .55), half: .17, yaw: far ? Math.atan2(ox, -oy) + .5 : base + .5, pitch: .38 };
  }
  const near = (a, b) => a + ((((b - a) % 6.28319) + 9.42478) % 6.28319 - 3.14159);
  function follow(k, L, q) { const c = cam[k]; if (!c) return (cam[k] = { ...L }); c.aim = md(c.aim, L.aim, q); c.half += (L.half - c.half) * q; c.yaw += (near(c.yaw, L.yaw) - c.yaw) * q * .6; c.pitch += (L.pitch - c.pitch) * q * .6; return c; }
  function paint(dt) {
    const w = cv.width, a = seq[i], b = seq[Math.min(i + 1, seq.length - 1)], q = Math.min(1, dt * 7) || 1, x = C.sun ? t : ease(t); Y.move(a, b, phase === 'move' ? x : 0, br, C.p || null, C.p ? 1 : 0);
    const fl = mirror ? -1 : 1, foot = mini ? 0 : cv.height - w, half = Math.max(.60, (S.hi[2] - Math.min(0, S.lo[2]) + .34) / 2, (Math.max(S.hi[0] - S.lo[0], .6 * (S.hi[1] - S.lo[1])) + .42) / 2), whole = { aim: [S.mid[0], S.mid[1], (S.hi[2] + .06) / 2], half, yaw: yaw * fl, pitch };
    const ground = [S.mid[0], S.mid[1], Math.max(.98, (S.hi[0] - S.lo[0]) / 2 + .15), Math.max(.36, (S.hi[1] - S.lo[1]) / 2 + .1)], see = (L, r) => Y.draw({ ...L, yaw: L.yaw * fl, mirror, r, ground });
    const m = part ? look(part) : whole; if (!main) main = { ...m }; else { const k = Math.min(1, dt * 5) || 1; main.aim = md(main.aim, m.aim, k); main.half += (m.half - main.half) * k; const go = part ? k * .6 : 1; main.yaw += (near(main.yaw, m.yaw) - main.yaw) * (part ? go : Math.min(1, dt * 14) || 1); main.pitch += (m.pitch - main.pitch) * (part ? go : Math.min(1, dt * 14) || 1); }
    see(main, [0, foot, w, w]); if (!mini) { const n = Math.floor(w / 3); PART.forEach((p, j) => see(follow(p, look(p), q), [j * n + (j ? 2 : 0), 0, (j === 2 ? w - 2 * n : n) - (j ? 2 : 0), foot - 4])); }
    box.classList.add('live');
  }
  function step(now) {
    requestAnimationFrame(step); if (!seen || document.hidden) { last = now; return; } if (now - last < 28) return; const dt = Math.min(.1, (now - last) / 1000); last = now; size();
    if (toYaw !== null) { yaw += (toYaw - yaw) * Math.min(1, dt * 6); if (Math.abs(toYaw - yaw) < .004) { yaw = toYaw; toYaw = null; } dirty = true; } if (toPitch !== null) { pitch += (toPitch - pitch) * Math.min(1, dt * 6); if (Math.abs(toPitch - pitch) < .004) { pitch = toPitch; toPitch = null; } dirty = true; }
    if (on) { dirty = true; br = .5 - .5 * Math.cos(now / 1000 * 1.45 * speed); const d = dt * speed;
      if (phase === 'hold') { wait -= d; if (wait <= 0) { phase = 'move'; t = 0; } } else { t += d / (C.sun ? .17 : 2.4); while (t >= 1) { i++; t = C.sun ? t - 1 : 0; const end = i >= seq.length - 1, stop = !C.sun || i % 14 === 0; if (end) { i = 0; t = 0; if (C.side || C.sun) { mirror = !mirror; cam = {}; } } if (stop || end) { phase = 'hold'; t = 0; wait = C.sun ? 1.1 : end ? .9 : i === C.k.length - 1 ? 3.6 : 1.6; break; } } } }
    if (!dirty && main && !part) return; const a = performance.now(); paint(dt); dirty = false; const ms = performance.now() - a; if (ms > 34 && ++slow > 20 && cap > .8) { cap = Math.max(.8, cap - .4); slow = 0; } else if (ms < 20 && slow) slow--;
  }
  if (!mini) {
    box.addEventListener('click', (e) => { const b = e.target.closest('button'); if (!b) return; if (b.dataset.clip) { choose(b.dataset.clip); if (box.getBoundingClientRect().top < 0) box.scrollIntoView({ block: 'start', behavior: calm ? 'auto' : 'smooth' }); } else if (b.dataset.view) { part = null; const v = V[b.dataset.view]; toYaw = near(yaw, v === null ? C.k && Y.dirOf(C.k[C.k.length - 1]) || C.sun && 1.571 || 0 : v === 'up' ? yaw : v + (C.k && Y.dirOf(C.k[C.k.length - 1]) || C.sun && 1.571 || 0)); toPitch = v === 'up' ? 1.15 : .1; marks(); } else if (b.dataset.part) { part = part === b.dataset.part ? null : b.dataset.part; dirty = true; marks(); } else if (b.classList.contains('pp')) { on = !on; marks(); } else if (b.classList.contains('sl')) { speed = speed === 1 ? .45 : 1; b.setAttribute('aria-pressed', speed < 1); } });
    let from = null; cv.addEventListener('pointerdown', (e) => { from = [e.clientX, e.clientY, yaw, pitch]; }); addEventListener('pointermove', (e) => { if (!from) return; if (Math.abs(e.clientX - from[0]) > 5) { part = null; marks(); toYaw = toPitch = null; yaw = from[2] - (e.clientX - from[0]) * .010; if (e.pointerType === 'mouse') pitch = Math.max(.02, Math.min(1.3, from[3] + (e.clientY - from[1]) * .006)); dirty = true; } }); for (const n of ['pointerup', 'pointercancel']) addEventListener(n, () => { from = null; });
  }
  choose(box.dataset.start); marks(); size(); paint(1); const io = new IntersectionObserver((e) => { seen = e[e.length - 1].isIntersecting; }, { rootMargin: '60px' }); io.observe(cv); requestAnimationFrame(step); return { choose, Y, set: (o) => { if (o.i !== undefined) i = o.i; if (o.on !== undefined) on = o.on; if (o.part !== undefined) part = o.part; phase = 'hold'; wait = 9; dirty = true; main = null; cam = {}; paint(1); } };
}
