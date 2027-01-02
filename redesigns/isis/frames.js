// Contact sheet frames. Every frame is a whole photo; only the edit changes.
const EDITS = ['print', 'negative', 'copy', 'coarse', 'lines', 'slant', 'blackout', 'cutout', 'drawing', 'solar', 'ghost', 'ground'];
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const src = (photo, edit) => `img/f-${photo}-${edit}.webp`;
function setEdit(frame, edit) {
  frame.dataset.edit = edit;
  frame.querySelector('img').src = src(frame.dataset.photo, edit);
}
// Load every edit once so that changes never flash an empty frame.
addEventListener('load', () => { for (const p of ['chair', 'rope', 'stand']) for (const e of EDITS) { const i = new Image(); i.src = src(p, e); } });
