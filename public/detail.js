// The written instructions of one practice. Used by the page generator, by the browser and by the server (after changes by the master).
export const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => '&#' + c.charCodeAt(0) + ';');
const li = (l) => l.map((x) => `<li>${esc(x)}</li>`).join('');
/** The step that is the final position: the one that is held longest. */
export const peak = (a) => a.g === 'suksma' ? 1 : a.steps.reduce((b, s, i) => i && s[3] > (b ? a.steps[b][3] : 0) ? i : b, 0) || 1;
export const phase = (a, i) => { const p = peak(a), n = a.steps.length; return a.sun ? `Position ${i + 1} of ${n}` : i === 0 ? 'Starting position' : a.g === 'suksma' && i < n - 1 ? 'Movement' : i === p ? 'Final position' : i === n - 1 ? 'Return and rest' : i < p ? (i === 1 ? 'Preparation' : 'Moving in') : a.g === 'pranayama' ? 'Breathing' : 'Coming out'; };
const breath = (s) => [{ in: 'Breathe in', out: 'Breathe out' }[s[2]], s[3] ? `stay ${s[3]} ${s[3] === 1 ? 'breath' : 'breaths'}` : ''].filter(Boolean).join(', ').replace(/^s/, 'S');
export const steps = (a) => `<ol class="stp">${a.steps.map((s, i) => `<li data-step="${i}"><button type="button"><b>${phase(a, i)}</b><span>${esc(s[1])}</span><small>${breath(s)}</small></button></li>`).join('')}</ol>${a.side ? '<p class="sd">Then the other side.</p>' : ''}`;
const TX = { asana: 'The names and forms of postures differ between texts and schools.' };
const EV = {
  asana: ['Research on yoga postures is still limited in quality. A Cochrane review found small improvements in chronic back pain compared with no exercise, too small to matter for most people, and about the same as other exercise. Another review found small gains in balance for people over 60.', [['Wieland 2022', '10.1002/14651858.CD010671.pub3'], ['Youkhana 2016', '10.1093/ageing/afv175']]],
  pranayama: ['A review of 15 small studies links slow breathing in healthy people with higher heart rate variability and a feeling of calm. It does not show that breathing practice treats a disease.', [['Zaccaro 2018', '10.3389/fnhum.2018.00353']]],
  dhyana: ['A review of 47 trials found small to moderate reductions of anxiety and low mood with mindfulness meditation. It was not better than other active treatments.', [['Goyal 2014', '10.1001/jamainternmed.2013.13018']]],
  mudra: ['We know of no good trials on this hand gesture alone. Its meaning comes from tradition.', []],
  bandha: ['We know of no good trials on this practice alone. Health claims about it are not proven.', []],
};
EV.support = EV.suksma = EV.asana; EV.kriya = ['We know of no good trials that show a health benefit of this practice for healthy people. Rinsing the nose with salt water is used in medicine for some complaints. That is a matter for a doctor.', []];
const INV = 'In one small study the pressure inside the eye rose in head-down positions, in people with and without glaucoma.';
/** Hands, feet, alignment, mistakes, easier version, care and the three kinds of knowledge. */
export function detail(a) {
  const e = EV[a.g], eye = /glaucoma/.test(a.care), refs = [...e[1], ...(eye ? [['Jasien 2015', '10.1371/journal.pone.0144505']] : [])];
  return `<div class="dt"><section><h4>Hands and fingers</h4><p>${esc(a.hand)}</p></section><section><h4>Feet</h4><p>${esc(a.foot)}</p></section><section><h4>Joints and alignment</h4><ul>${li(a.align)}</ul></section><section><h4>Common mistakes</h4>${a.mist.map((m) => `<p><b>${esc(m[0])}</b> ${esc(m[1])}</p>`).join('')}</section><section><h4>Easier version</h4><p>${esc(a.mod)}</p></section><section class="care"><h4>Take care</h4><p>${esc(a.care)}</p></section></div>
<details class="src"><summary>Where this knowledge comes from</summary><h4>Classical texts</h4><p>${esc(a.tx || TX.asana)}</p><h4>Teaching practice today</h4><p>${esc(a.good)} The steps and alignment points are our own teaching text, not a quotation.</p><h4>Research</h4><p>${e[0]}${eye ? ' ' + INV : ''}</p>${refs.length ? `<p>Reviews and studies, found through PubMed: ${refs.map((r) => `<a href="https://doi.org/${r[1]}">${r[0]}</a>`).join(', ')}.</p>` : ''}</details>`;
}
/** Puts the master's changes over a practice. Postures and order of the steps always stay as built. */
export function merge(a, o) {
  if (!o) return a; const r = { ...a }; for (const k of ['n', 'dev', 't', 'hand', 'foot', 'align', 'mist', 'mod', 'care', 'good', 'tx']) if (o[k] !== undefined) r[k] = o[k];
  if (Array.isArray(o.steps) && o.steps.length === a.steps.length) r.steps = a.steps.map((s, i) => [s[0], ...o.steps[i]]); return r;
}
