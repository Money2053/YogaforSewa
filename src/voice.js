// The voice: reads instructions and theory with the voices of the device. No service and no cost.
// The voice never changes the breath of the figure: the figure waits for whole breaths instead.
const S = globalThis.speechSynthesis, KEY = 'yfs-voice';
const F = /female|woman|samantha|victoria|karen|moira|tessa|fiona|serena|zira|susan|hazel|aria|jenny|sonia|libby|ava|allison|kate|heera|neerja|google us english|google हिन्दी|lekha|swara|kalpana/i, M = /\bmale|\bman\b|daniel|alex|fred|david|mark|george|ryan|guy|rishi|oliver|thomas|arthur|aaron|gordon|prabhat|ravi|hemant|madhur/i;
const RATE = { slow: .72, normal: .92, fast: 1.18 };
let P = { who: 'neutral', rate: 'normal' }, list = [], run = 0, hold = false; const fn = new Set();
try { P = { ...P, ...JSON.parse(localStorage.getItem(KEY)) }; } catch { /* no storage */ }
const load = () => { if (S) { list = S.getVoices(); fn.forEach((f) => f()); } }; if (S) { load(); S.addEventListener?.('voiceschanged', load); }
export const ready = () => !!S, prefs = () => P, onvoices = (f) => fn.add(f), busy = () => !!S && (S.speaking || S.pending);
export const defaults = (d) => { try { if (!localStorage.getItem(KEY)) P = { ...P, ...d }; } catch { P = { ...P, ...d }; } };
export const set = (o) => { P = { ...P, ...o }; try { localStorage.setItem(KEY, JSON.stringify(P)); } catch { /* no storage */ } };
export const english = () => list.filter((v) => /^en/i.test(v.lang));
/** Chooses a voice. exact is false when the device has no voice of the wanted kind. */
export function pick(who = P.who, lang = 'en') {
  const l = list.filter((v) => v.lang.toLowerCase().startsWith(lang)).sort((a, b) => b.localService - a.localService); if (!l.length) return { v: null, exact: false };
  if (lang !== 'en') return { v: l[0], exact: true }; if (who.startsWith('=')) { const v = l.find((x) => x.voiceURI === who.slice(1)); return { v: v || l[0], exact: !!v }; }
  const woman = (v) => F.test(v.name), man = (v) => !woman(v) && M.test(v.name), v = who === 'woman' ? l.find(woman) : who === 'man' ? l.find(man) : l.find((x) => !woman(x) && !man(x)); return { v: v || l.find((x) => x.default) || l[0], exact: !!v };
}
export const note = () => { if (!S) return 'This browser has no voice. Please read the text.'; if (!english().length) return 'This device has not offered an English voice yet.'; const p = pick(); return p.exact ? '' : `This device has no such voice. ${p.v.name} is used instead.`; };
/** Speaks a text, sentence by sentence. Resolves true when all of it was spoken. */
export async function say(text, { lang = 'en', keep = false } = {}) {
  if (!S) return false; const me = ++run; hold = false; if (!keep) S.cancel(); const { v } = pick(P.who, lang); if (lang !== 'en' && !v) return false;
  for (const part of String(text).match(/[^.!?।]+[.!?।]*/g) || []) {
    if (!part.trim()) continue; const ok = await new Promise((done) => { const u = new SpeechSynthesisUtterance(part.trim()); if (v) { u.voice = v; u.lang = v.lang; } else u.lang = 'en-GB'; u.rate = lang === 'en' ? RATE[P.rate] || 1 : Math.min(.8, RATE[P.rate] || 1); let t = null; const end = (r) => { clearInterval(t); done(r); }; u.onend = () => end(true); u.onerror = () => end(false); let left = 6 + part.length * .16; t = setInterval(() => { if (!hold && (left -= .5) < 0) end(false); if (me !== run) end(false); }, 500); S.speak(u); });
    if (me !== run) return false; if (!ok) return false;
  } return true;
}
/** The name of a practice or a verse from its Devanāgarī letters. A Sanskrit voice is rare, so a Hindi or Marathi voice is used if needed. */
export const sanskrit = async (dev) => { for (const l of ['sa', 'hi', 'mr', 'ne']) if (pick('neutral', l).v) { await say(dev, { lang: l }); return ''; } return 'This device has no Sanskrit or Hindi voice. You can add a Hindi voice in the settings of your phone or computer.'; };
export const stop = () => { run++; hold = false; S?.cancel(); }, pause = () => { hold = true; S?.pause(); }, resume = () => { hold = false; S?.resume(); };
