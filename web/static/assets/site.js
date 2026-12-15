(() => {
  'use strict';
  const brand = document.title.includes('PeluangKu') ? 'peluangku' : 'mrkarir';
  const savedKey = `${brand}-saved-v1`, historyKey = `${brand}-history-v1`;
  const read = (key, fallback) => { try { return JSON.parse(localStorage.getItem(key) || JSON.stringify(fallback)); } catch (_) { return fallback; } };
  const write = (key, value) => { try { localStorage.setItem(key, JSON.stringify(value)); } catch (_) {} };
  const safePath = x => typeof x === 'string' && x.startsWith('/') && !x.startsWith('//') && !/[\x00-\x1f]/.test(x);
  let stored = read(savedKey, []);
  const saved = new Set(Array.isArray(stored) ? stored.filter(safePath).slice(0, 300) : []);
  const cards = [...document.querySelectorAll('[data-card]')], filters = [...document.querySelectorAll('[data-filter]')];
  const search = document.querySelector('#search'), more = document.querySelector('#load-more'), sort = document.querySelector('#sort');
  const cardParent = cards[0]?.parentElement;
  let filter = 'all', limit = 12, previousOrder = '';
  function update() {
    document.querySelectorAll('[data-save]').forEach(b => { const on = saved.has(b.dataset.save); b.hidden = false; b.setAttribute('aria-pressed', String(on)); b.textContent = on ? 'Tersimpan' : 'Simpan'; });
    const count = document.querySelector('#saved-count'); if (count) count.textContent = String(saved.size);
    const query = (search?.value || '').toLocaleLowerCase('id').trim().split(/\s+/).filter(Boolean);
    const mode = sort?.value || 'latest';
    const ordered = [...cards].sort((a,b) => mode === 'az' ? a.dataset.title.localeCompare(b.dataset.title, 'id') : mode === 'short' ? Number(a.dataset.minutes) - Number(b.dataset.minutes) : Number(b.dataset.date) - Number(a.dataset.date));
    const order = ordered.map(c => c.dataset.id).join('|');
    if (cardParent && order !== previousOrder) { ordered.forEach(c => cardParent.append(c)); previousOrder = order; }
    let matches = 0, shown = 0;
    ordered.forEach(c => { const category = filter === 'all' || (filter === 'saved' ? saved.has(c.dataset.id) : c.dataset.category === filter); const ok = category && query.every(q => c.dataset.search.includes(q)); if (ok) matches++; c.hidden = !ok || matches > limit; if (!c.hidden) shown++; });
    const label = document.querySelector('#result-count'); if (label && cards.length) label.textContent = `${matches} artikel ditemukan · ${shown} ditampilkan`;
    const empty = document.querySelector('#empty'); if (empty) empty.hidden = matches !== 0;
    if (more) more.hidden = shown >= matches;
    filters.forEach(b => { const on = b.dataset.filter === filter; b.classList.toggle('active',on); b.setAttribute('aria-pressed',String(on)); });
  }
  document.querySelectorAll('[data-save]').forEach(b => b.addEventListener('click', () => { const id = b.dataset.save; if (!safePath(id)) return; if (saved.has(id)) saved.delete(id); else saved.add(id); write(savedKey,[...saved]); update(); }));
  filters.forEach(b => b.addEventListener('click', () => { filter = b.dataset.filter; limit = 12; update(); }));
  search?.addEventListener('input', () => { limit = 12; update(); }); sort?.addEventListener('change',update);
  more?.addEventListener('click', () => { limit += 12; update(); });
  document.querySelectorAll('[data-show-saved]').forEach(a => a.addEventListener('click', () => { if (cards.length && search) { filter = 'saved'; search.value = ''; limit = 12; update(); } else { try { sessionStorage.setItem(`${brand}-open-saved`,'1'); } catch (_) {} } }));
  try { if (cards.length && sessionStorage.getItem(`${brand}-open-saved`) === '1') { filter = 'saved'; sessionStorage.removeItem(`${brand}-open-saved`); } } catch (_) {}
  const tools = document.querySelector('#search-tools'); if (tools) tools.hidden = false; update();
  const theme = document.querySelector('[data-theme-toggle]');
  function themeLabel() { if(theme) { const dark = document.documentElement.dataset.theme === 'dark'; theme.textContent = dark ? '☀ Terang' : '☾ Gelap'; theme.setAttribute('aria-label', dark ? 'Aktifkan tema terang' : 'Aktifkan tema gelap'); } }
  if (theme) { theme.hidden = false; themeLabel(); theme.addEventListener('click', () => { const value = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark'; document.documentElement.dataset.theme = value; try { localStorage.setItem(`${brand}-theme`,value); } catch (_) {} themeLabel(); }); }
  const reader = document.querySelector('[data-reading-url]');
  if (reader) {
    const old = read(historyKey, []), path = reader.dataset.readingUrl;
    if (safePath(path)) write(historyKey, [path, ...(Array.isArray(old) ? old.filter(x => safePath(x) && x !== path) : [])].slice(0,30));
    const readingTools = document.querySelector('#reading-tools'); if (readingTools) readingTools.hidden = false;
    document.querySelector('[data-share]')?.addEventListener('click', async () => { const status = document.querySelector('.action-status'); try { await navigator.clipboard.writeText(location.origin + location.pathname); if (status) status.textContent = 'Tautan tersalin.'; } catch (_) { if (status) status.textContent = 'Salin tautan dari bilah alamat browser.'; } });
    document.querySelector('[data-print]')?.addEventListener('click', () => window.print());
    const progress = document.querySelector('#reading-progress');
    function readingProgress() { if (!progress) return; const prose = reader.querySelector('.prose'); const end = (prose?.getBoundingClientRect().bottom || reader.getBoundingClientRect().bottom) + scrollY - innerHeight; progress.value = end > 0 ? Math.max(0, Math.min(100, scrollY / end * 100)) : 100; }
    addEventListener('scroll',readingProgress,{passive:true}); addEventListener('resize',readingProgress); readingProgress();
  }
  document.querySelector('#editor-search')?.addEventListener('input', e => { const q = e.target.value.toLocaleLowerCase('id').trim(); document.querySelectorAll('[data-editor-row]').forEach(row => { row.hidden = !row.dataset.editorSearch.includes(q); }); });
  const historyList = document.querySelector('#history-list');
  if (historyList) {
    const clear = document.querySelector('[data-clear-history]');
    if (clear) { clear.hidden = false; clear.addEventListener('click', () => { try { localStorage.removeItem(historyKey); } catch (_) {} historyList.replaceChildren(); const p = document.createElement('p'); p.textContent = 'Riwayat telah dihapus.'; historyList.append(p); const status = document.querySelector('#history-status'); if (status) status.textContent = 'Riwayat dihapus pada browser ini.'; }); }
    (async () => { try { const response = await fetch('/index.json', {credentials:'omit'}); if (!response.ok) throw Error('index'); const items = await response.json(); const value = read(historyKey,[]); const paths = Array.isArray(value) ? value.filter(safePath).slice(0,30) : []; historyList.replaceChildren(); let count = 0; for (const path of paths) { const item = items.find(x => x.url === path); if (!item) continue; const a = document.createElement('a'); a.className = 'history-item'; a.href = path; a.textContent = item.title; historyList.append(a); count++; } if (!count) { const p = document.createElement('p'); p.textContent = 'Belum ada riwayat. Buka satu artikel untuk mulai membaca.'; historyList.append(p); } } catch (_) { historyList.textContent = 'Riwayat belum dapat dimuat. Silakan coba kembali.'; } })();
  }
})();
