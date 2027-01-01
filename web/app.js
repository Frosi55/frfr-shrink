const PRESETS = [[10, 'discord'], [16, 'whatsapp']];
let jobs = [];
let custom = false;

function targetPicker() {
  const t = T();
  const known = PRESETS.some(([n]) => n === S.target) && !custom;
  const pick = (n, keep) => { S.target = n; custom = keep; api().set_target(n); render(); };
  const seg = el('div', { class: 'seg' },
    ...PRESETS.map(([n, key]) => el('button', { class: known && n === S.target ? 'on' : '', textContent: t[key], on: () => pick(n, false) })),
    el('button', { class: known ? '' : 'on', textContent: t.custom, on: () => pick(S.target, true) }));
  const field = el('input', { class: 'field num', type: 'number', min: 1, max: 4000, value: S.target });
  field.setAttribute('aria-label', t.target);
  field.addEventListener('change', () => pick(Math.min(4000, Math.max(1, Math.round(Number(field.value) || 10))), true));
  return el('div', { class: 'tools' }, el('b', { textContent: t.target }), seg, known ? null : field, known ? null : el('span', { class: 'muted', textContent: 'MB' }));
}

function row(j) {
  const t = T();
  const active = j.status === 'working' || j.status === 'waiting';
  const text = j.status === 'failed' ? t.why[j.why]
    : j.status === 'done' ? t.result(size1000(j.before), size1000(j.after), j.side)
      : j.status === 'working' ? t.working(Math.round(j.progress * 100), j.side) : `${size1000(j.before)} · ${t.goal(j.target)}`;
  const bar = el('div', { class: 'bar' }, el('div'));
  bar.firstChild.style.width = `${j.progress * 100}%`;
  const cls = { done: 'ok', small: 'ok', failed: 'bad' }[j.status] || '';
  return el('div', { class: 'item mid-row' },
    el('div', { class: 'info' }, el('b', {}, el('bdi', { textContent: j.name })), para(text), j.status === 'working' ? bar : null),
    el('div', { class: 'right' },
      j.status === 'working' ? null : el('span', { class: `tag ${cls}`, textContent: t.status[j.status] }),
      j.status === 'done' ? button(t.show, async () => { if (!await api().reveal(j.id)) toast(C().failed); }, 'small', 'folder') : null,
      active ? button(t.cancel, () => api().cancel(j.id), 'small') : null));
}

/* Upload limits count in units of 1000, so sizes here do too. */
const size1000 = b => ltr(`${(b / 1e6).toLocaleString('en-US', { maximumFractionDigits: b < 1e8 ? 1 : 0 })} MB`);

function render() {
  const t = T();
  $('options').replaceChildren(el('p', { class: 'muted small version', textContent: t.license }));
  if (!jobs.length) {
    $('v-shrink').replaceChildren(targetPicker(), el('div', { class: 'welcome dropzone' },
      el('h1', { textContent: t.drop }), para(t.or), button(t.choose, () => api().choose(), 'primary big')));
    return;
  }
  const finished = jobs.some(j => !['working', 'waiting'].includes(j.status));
  let scroll = document.querySelector('#v-shrink .scroll');
  const top = scroll ? scroll.scrollTop : 0;
  $('v-shrink').replaceChildren(
    el('div', { class: 'head row' }, el('div', {}, el('h1', { textContent: t.nav.shrink }), el('p', { class: 'muted', textContent: t.sub })),
      el('div', { class: 'head-btns' }, finished ? button(t.clear, async () => { await api().clear(); poll(); }) : null, button(t.more, () => api().choose(), 'primary', 'plus'))),
    targetPicker(), scroll = el('div', { class: 'scroll' }, el('div', { class: 'list' }, ...jobs.map(row))));
  scroll.scrollTop = top;
}

async function poll() {
  const next = await api().jobs();
  if (JSON.stringify(next) === JSON.stringify(jobs)) return;
  jobs = next;
  if (document.activeElement && document.activeElement.classList.contains('num')) document.activeElement.blur();
  render();
}

function ready() {
  setInterval(poll, 500);
}
