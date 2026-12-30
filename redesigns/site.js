/* Shared by all ten versions: the photos, the words, and the full-screen photo viewer. */
const SERIES = [
  { id: 'isis', name: 'Isis', alts: ['Isis leaning on the back of a yellow chair', 'Isis sitting with one knee drawn up', 'Isis standing, hands on her hips, by a red and green bench'] },
  { id: 'dara', name: 'Dara', alts: ['Dara in a cream blouse, eyes closed, in soft window light', 'Dara in a black top against a white wall', 'Dara in profile, half in shadow', 'Dara with one arm resting on a door frame, in black and white', 'Dara crouching on a concrete floor', 'Dara lying on a concrete floor, seen from above', 'Dara seated in the corner of a bare room, one hand over her face', 'Dara in a white shirt, arms wrapped around herself', 'Dara crouching beside a bright doorway', 'Dara in a white wrap dress beside a leaded window', 'Dara on mossy stone steps', 'Dara in profile beside red flowers', 'Dara against a faded pink wall', 'Dara leaning by a window of round panes', 'Dara among ferns and dark stone', 'Dara seated on a carved wooden bench'] },
  { id: 'nina', name: 'Nina', alts: ['Close-up of Nina’s eyes with dark winged makeup', 'Nina holding a flower toward the camera, in black and white', 'Nina sitting on a patterned rug against a pink wall', 'Nina in close-up behind a flower, in black and white', 'Nina with one boot raised toward the camera', 'Nina hugging her knees on a patterned rug', 'Close-up of Nina’s eyes, in black and white'] },
  { id: 'nefer', name: 'Nefer', alts: ['Nefer resting her head on her hands in blue light', 'Nefer in silhouette at a tall window, in black and white', 'Nefer in warm light at a window frame', 'Nefer looking out from behind an old door', 'Nefer with eyes lowered beside a curtain, in black and white', 'Nefer looking toward an open window, in black and white'] },
  { id: 'orjowan', name: 'Orjowan', alts: ['Orjowan small among large soft shadows, in black and white', 'Orjowan in profile in golden light', 'Orjowan with both hands in her hair, in black and white'] },
  { id: 'grad', name: 'Graduation', alts: ['Four graduates dancing on a brick path', 'A graduate holding a cat in a matching cap and gown', 'Two graduates laughing together at sunset', 'Two graduates posing by a stone column', 'Three graduates stacked in a tower under an oak tree', 'Three friends posing together by a stone wall', 'A graduate leaning on a stone balustrade', 'A graduate in front of a garden arch', 'A graduate sitting on dark grass in a patch of light', 'Four graduates sitting on a ledge', 'A graduate seated on a stone ledge by tall columns', 'A graduate lounging on a wooden bench', 'Two graduates beneath a tall clock tower', 'Four graduates sitting on a balustrade', 'Four graduates in front of brick steps', 'A graduate reading in a library', 'A smiling graduate in a white shirt'] },
];
const RATIO = { 'bio-1': 1.333, 'dara-4': 1.5, 'dara-5': 1.5, 'dara-6': 1.5, 'dara-7': 1.5, 'dara-9': 1.5, 'dara-11': 1.5, 'dara-12': 1.5, 'dara-14': 1.5, 'dara-15': 1.5, 'dara-16': 1.5, 'nina-1': 1.5, 'nina-2': 1.072, 'nina-3': 1.327, 'nina-4': 1.5, 'nina-7': 1.5, 'nefer-1': 1.5, 'nefer-4': 1.32, 'nefer-6': 1.52, 'orjowan-1': 1.5, 'orjowan-2': 1.5, 'orjowan-3': 1.5, 'grad-1': 1.5, 'grad-12': 1.5, 'grad-15': 1.5 };
const BIO = [
  'My name is Azalea Bailey and I’m a photographer, musician, and computer scientist. Growing up, I found myself dabbling in a myriad of activities, from fishing to sewing to playing the recorder. Nowadays, I’m working in tech while steadily exploring being a musician and photographer in San Francisco.',
  'Throughout my pursuits, I’m driven by human connection. I fell in love with photography because it lets me bring out a confidence in my subjects that I once lacked in myself. The best part about singing and playing trumpet is seeing the crowd go wild after a performance. And I’m deeply grateful for my particular space in tech (education and gig work), where I can help people learn and grow.',
  'I’m always open to meeting new people and connecting. We can jam, I could take your photos, or something else entirely. Feel free to reach out via <a href="https://www.instagram.com/azalea.maharani/" target="_blank" rel="noopener">Instagram</a> DM or <a href="mailto:azalea.mbailey@berkeley.edu">email</a> &lt;3',
];
const GRAD_TEXT = 'Graduation days carry something I can never quite put into words — equal parts relief, pride, and nostalgia for a place still being left. These are some of my favorite sessions to shoot.';
const CONTACT = [
  ['Instagram', 'https://www.instagram.com/azalea.maharani/'],
  ['LinkedIn', 'https://www.linkedin.com/in/azaleambailey/'],
  ['azalea.mbailey@berkeley.edu', 'mailto:azalea.mbailey@berkeley.edu'],
];

const $ = (s, el = document) => el.querySelector(s);
const $$ = (s, el = document) => [...el.querySelectorAll(s)];
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const series = id => SERIES.find(s => s.id === id);
const ratio = n => RATIO[n] || 0.667;
const altOf = n => { const [id, i] = n.split('-'); return id === 'bio' ? 'Azalea Bailey in a scarf on a bridge over a river' : series(id).alts[i - 1]; };
const shots = id => series(id).alts.map((_, i) => `${id}-${i + 1}`);
/* pic('isis-1') gives an <img>; size is 'small' or 'full' */
const pic = (n, size = 'small', cls = '') => `<img class="${cls}" src="img/${size}/${n}.jpg" alt="${altOf(n)}" style="--r:${ratio(n)}" width="${Math.round(720 * Math.min(1, ratio(n)))}" height="${Math.round(720 / Math.max(1, ratio(n)))}" loading="lazy" decoding="async">`;

$$('[data-bio]').forEach(el => { el.innerHTML = BIO.map(p => `<p>${p}</p>`).join(''); });
$$('[data-grad-text]').forEach(el => { el.textContent = GRAD_TEXT; });
$$('[data-contact]').forEach(el => { el.innerHTML = CONTACT.map(([t, h]) => `<a href="${h}" ${h[0] === 'h' ? 'target="_blank" rel="noopener"' : ''}>${t}</a>`).join(''); });

/* Viewer: any element with data-open="isis" (or data-open="isis-2") opens that shoot.
   It opens as a wall of photos; choosing one shows it large, with arrows and swiping. */
const viewer = document.createElement('dialog');
viewer.className = 'viewer';
document.body.append(viewer);
let current = null;
function openSeries(id, at = 0) {
  const s = series(id), list = shots(id), next = SERIES[(SERIES.indexOf(s) + 1) % SERIES.length];
  current = id;
  viewer.className = 'viewer' + (at ? ' one' : '');
  viewer.dataset.series = id;
  viewer.innerHTML = `
    <header><h2>${s.name}</h2><span class="count"></span>
      <button class="v-all">All photos</button><button class="v-close">Close</button></header>
    ${id === 'grad' ? `<p class="v-text">${GRAD_TEXT}</p>` : ''}
    <div class="wall">${list.map((n, i) => `<button data-i="${i + 1}" style="--r:${ratio(n)}" aria-label="Enlarge photo ${i + 1}">${pic(n)}</button>`).join('')}<i></i></div>
    <div class="reel" tabindex="0" aria-label="${s.name}, photos in a row">${list.map(n => `<figure>${pic(n, 'full')}</figure>`).join('')}</div>
    <footer><button class="v-prev" aria-label="Previous photo">Previous</button><button class="v-next" aria-label="Next photo">Next</button><button class="v-series">Next shoot: ${next.name}</button></footer>`;
  if (!viewer.open) viewer.showModal();
  viewer.scrollTop = 0;
  $('.v-series', viewer).onclick = () => openSeries(next.id);
  $('.reel', viewer).onscroll = count;
  if (at) go(at - 1, true); else count();
}
const reel = () => $('.reel', viewer);
const reelAt = () => { const r = reel(), m = r.scrollLeft + r.clientWidth / 2; let b = 0, d = 1e9; [...r.children].forEach((f, i) => { const x = Math.abs(f.offsetLeft + f.offsetWidth / 2 - m); if (x < d) { d = x; b = i; } }); return b; };
function go(i, now) { const r = reel(), f = r.children[Math.max(0, Math.min(r.children.length - 1, i))]; r.scrollTo({ left: f.offsetLeft + f.offsetWidth / 2 - r.clientWidth / 2, behavior: now || calm ? 'instant' : 'smooth' }); requestAnimationFrame(count); }
function count() { const n = shots(current).length; $('.count', viewer).textContent = viewer.classList.contains('one') ? `${reelAt() + 1} of ${n}` : `${n} photos`; }
viewer.addEventListener('click', e => {
  const b = e.target.closest('button');
  if (!b) return;
  if (b.dataset.i) { viewer.classList.add('one'); go(b.dataset.i - 1, true); }
  if (b.matches('.v-close')) viewer.close();
  if (b.matches('.v-all')) { viewer.classList.remove('one'); count(); }
  if (b.matches('.v-prev')) go(reelAt() - 1);
  if (b.matches('.v-next')) go(reelAt() + 1);
});
viewer.addEventListener('keydown', e => {
  if (!viewer.classList.contains('one')) return;
  if (e.key === 'ArrowRight') { e.preventDefault(); go(reelAt() + 1); }
  if (e.key === 'ArrowLeft') { e.preventDefault(); go(reelAt() - 1); }
});
document.addEventListener('click', e => {
  const o = e.target.closest('[data-open]');
  if (!o) return;
  e.preventDefault();
  const [id, i] = o.dataset.open.split('-');
  openSeries(id, +i || 0);
});
