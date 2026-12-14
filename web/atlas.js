// 无障碍全景图 — one map with three views (map, coverage grid, list), zoom, and a side panel for details.
// The page works without this file: the map is drawn at reading size and scrolls, icons link to
// their sites, the view switch is CSS only, and the list shows every description.
(() => {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const root = document.documentElement;
  const form = $('#filters');
  const status = $('#status');
  const viewport = $('#viewport');
  const canvas = $('#canvas');
  const drawer = $('#drawer');
  const tip = $('#tip');
  const zoomer = $('.zoomer');
  const drillbar = $('.drillbar');
  const howto = $('#howto');
  const tiles = $$('li.t');
  const total = tiles.length;
  const cats = $$('.canvas section.cat');
  const wide = matchMedia('(min-width: 48em)');
  const reduce = matchMedia('(prefers-reduced-motion: reduce)');
  const motion = () => (reduce.matches ? 'auto' : 'smooth');

  // a second, quiet live region for zoom and panel changes (the status line keeps the filter count)
  const say = document.createElement('p');
  say.className = 'vh';
  say.setAttribute('role', 'status');
  document.body.append(say);
  const announce = (zh, en) => { say.innerHTML = `${zh}<span lang="en">${en}</span>`; };

  // ---- views: map, coverage, list -----------------------------------------------------
  const VIEW_KEY = 'a11y-landscape-view';
  const radios = $$('input[name=view]');
  const view = () => (radios.find((r) => r.checked) || radios[0]).value;
  const setView = (v) => { radios.forEach((r) => { r.checked = r.value === v; }); onView(); };
  function onView() {
    const v = view();
    zoomer.hidden = v !== 'map' || !!drilled;
    drillbar.hidden = v !== 'map' || !drilled;
    howto.hidden = v !== 'map';
    if (v === 'map' && !drilled && stale) refit(); else applyZoom();
    try { localStorage.setItem(VIEW_KEY, v); } catch (e) { /* storage blocked */ }
    sync();
  }
  radios.forEach((r) => r.addEventListener('change', () => { if (drilled && view() !== 'map') undrill(false, true); onView(); }));

  // ---- zoom: the map is drawn in tile units, so zooming only changes the unit ----------
  // Level 0 is the whole map: the bands are repacked to the width of the window and the tile
  // is the largest at which everything fits in it. The steps above scale that same layout.
  const Z = [24, 30, 40, 56, 76, 96]; // px per tile for the steps above the whole map
  const zClass = (u) => (u >= 76 ? 'l' : u >= 40 ? 'm' : 's'); // l: every name drawn; m: big tiles named
  const FIT_MIN = 16; // smallest tile for the whole map; below it the map scrolls instead
  let levels = [24, ...Z.slice(1)];
  let zi = 0;
  let drilled = null;
  let stale = true; // the packing was made for another window size
  let wantZ = 0; // a zoom step asked for in the address, applied after the first fit
  function applyZoom() {
    const u = drilled ? 96 : levels[zi];
    canvas.style.setProperty('--u', `${u}px`);
    canvas.dataset.z = view() === 'list' ? 'l' : zClass(u);
    $('#z-out').disabled = zi <= 0;
    $('#z-in').disabled = zi >= levels.length - 1;
  }

  // The map is a stack of zones; each zone is rows of categories, each category a row of
  // subcategory columns. The script decides where each zone's rows break (order never changes)
  // and how many tiles across each column gets, so the whole map fits the window.
  const zones = $$('.canvas .zone').map((zone) => {
    const holder = zone.querySelector('.bands');
    const cs = $$('.cat', zone).map((el) => ({ el, row0: el.parentElement, head: el.querySelector('.cat-head'), w0: el.style.getPropertyValue('--w') }));
    cs.forEach((c) => {
      c.subs = $$('.sub', c.el).map((el) => ({
        el, cat: c, h5: el.querySelector('h5'), w0: el.style.getPropertyValue('--w'), rows: new Map(),
        spans: $$('li.t', el).map((li) => (li.classList.contains('t-l') ? 2 : 1)),
      }));
      c.subs.forEach((x) => { x.min = x.spans.includes(2) ? 2 : 1; });
    });
    return { zone, holder, strip: zone.querySelector('.zone-h'), cats: cs, rows: $$('.mrow', holder) };
  });
  const allCats = zones.flatMap((z) => z.cats);
  const allSubs = allCats.flatMap((c) => c.subs);
  function rowsUsed(x, cols) { // rows the browser's grid needs for these tiles, placed in order (2 = a 2 x 2 tile)
    cols = Math.max(cols, x.min);
    if (x.rows.has(cols)) return x.rows.get(cols);
    const taken = new Set();
    let r = 0; let c = 0; let rows = 0;
    for (const n of x.spans) {
      for (;;) {
        if (c + n > cols) { r += 1; c = 0; continue; }
        let free = true;
        for (let i = 0; i < n && free; i++) for (let j = 0; j < n; j++) if (taken.has((r + i) * 1024 + c + j)) { free = false; break; }
        if (free) break;
        c += 1;
      }
      for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) taken.add((r + i) * 1024 + c + j);
      rows = Math.max(rows, r + n);
      c += n;
    }
    x.rows.set(cols, rows);
    return rows;
  }
  let labelCache = new Map(); // label sizes by type size and zoom class; counts change them, so filters clear it
  const clamp = (lo, x, hi) => Math.min(hi, Math.max(lo, x));
  function measure(u) { // how wide each label is on one line, and how tall one line is
    const key = `${clamp(13, u * 0.4, 18)}|${clamp(11, u * 0.3, 14)}|${zClass(u)}`; // the label sizes in atlas.css
    const hit = labelCache.get(key);
    if (hit) { hit.forEach((f) => f()); return; }
    canvas.classList.add('is-measure');
    allSubs.forEach((x) => { const r = x.h5.getBoundingClientRect(); x.lw = r.width; x.lh = r.height; });
    allCats.forEach((c) => { const r = c.head.getBoundingClientRect(); c.hw = r.width; c.hh = r.height; });
    zones.forEach((z) => { z.sw = z.strip.offsetWidth; z.sh = z.strip.offsetHeight; });
    canvas.classList.remove('is-measure');
    const keep = [
      ...allSubs.map((x) => { const { lw, lh } = x; return () => { x.lw = lw; x.lh = lh; }; }),
      ...allCats.map((c) => { const { hw, hh } = c; return () => { c.hw = hw; c.hh = hh; }; }),
      ...zones.map((z) => { const { sw, sh } = z; return () => { z.sw = sw; z.sh = sh; }; }),
    ];
    labelCache.set(key, keep);
  }
  const place = (z, lines) => { // put the categories into rows; extra rows are kept, empty and hidden
    while (z.rows.length < lines.length) {
      const r = document.createElement('div');
      r.className = 'mrow';
      z.holder.append(r);
      z.rows.push(r);
    }
    const was = document.activeElement; // moving an element drops focus from inside it; give it back
    z.rows.forEach((r, i) => {
      const line = lines[i] || [];
      const now = [...r.children];
      if (now.length !== line.length || now.some((e, k) => e !== line[k].el)) line.forEach((c) => r.append(c.el));
      r.classList.toggle('is-unused', !line.length);
    });
    if (was && was !== document.activeElement && z.zone.contains(was)) was.focus({ preventScroll: true });
  };
  const restore = () => { // the layout the page was built with
    zones.forEach((z) => place(z, z.rows.map((r) => z.cats.filter((c) => c.row0 === r))));
    allSubs.forEach((x) => x.el.style.setProperty('--w', x.w0));
    allCats.forEach((c) => c.el.style.setProperty('--w', c.w0));
  };
  // Pack the map for tile size u in a window W px wide. Returns the height it expects the map to
  // have, or false if some category cannot fit the width at all.
  function pack(u, W) {
    canvas.style.setProperty('--u', `${u}px`);
    canvas.dataset.z = zClass(u);
    measure(u);
    const px = (el, ...ks) => { const s = getComputedStyle(el); return ks.reduce((a, k) => a + (parseFloat(s[k]) || 0), 0); };
    const subPad = px(allSubs[0].el, 'paddingLeft', 'paddingRight');
    const gap = px(zones[0].rows[0], 'columnGap');
    const rowGap = px(zones[0].holder, 'rowGap');
    const zgap = px(zones[0].zone, 'columnGap');
    // what a row adds besides its heading, labels and tiles: column padding, label margin, borders
    const extra = px(allSubs[0].el, 'paddingTop', 'paddingBottom') + px(allSubs[0].h5, 'marginBottom') + px(allCats[0].el, 'borderTopWidth', 'borderBottomWidth');
    const inner = W - px(canvas, 'paddingLeft', 'paddingRight') - 2; // 2px to spare for rounding
    const own = (x) => subPad + (x === x.cat.subs[0] ? 0 : 1); // padding, and the rule between columns
    // a column's height with `cols` tiles across: its label (wrapped if wider) and its tiles;
    // Chinese breaks between any two characters, so most of one character's width is slack
    const tall = (x, cols) => (x.lw <= cols * u ? 1 : Math.ceil(x.lw / Math.max(1, cols * u - 8))) * x.lh + rowsUsed(x, cols) * u;
    // One row of categories: the lowest height at which every column fits the width,
    // with each category's heading on one line if there is room for that.
    const line = (cats, room0) => {
      const subs = cats.flatMap((c) => c.subs);
      const fixed = subs.reduce((a, x) => a + own(x), 0) + cats.length * 2 + (cats.length - 1) * gap;
      const room = Math.floor((room0 - fixed) / u);
      if (subs.reduce((a, x) => a + x.min, 0) > room) return null;
      const cap = (x) => Math.max(x.min, Math.min(room, x.spans.length * 2));
      const fewest = (x, h) => { for (let c = x.min; c <= cap(x); c++) if (tall(x, c) <= h) return c; return Infinity; };
      const headCols = (c) => Math.ceil((c.hw - c.subs.reduce((a, y) => a + own(y), 0)) / u);
      const plan = (h, heads) => {
        const cols = new Map(subs.map((x) => [x, fewest(x, h)]));
        let sum = 0;
        for (const c of cats) {
          let n = c.subs.reduce((a, x) => a + cols.get(x), 0);
          const need = heads ? headCols(c) - n : 0;
          if (need > 0) { const big = c.subs.reduce((m, x) => (x.spans.length > m.spans.length ? x : m)); cols.set(big, cols.get(big) + need); n += need; }
          sum += n;
        }
        return sum <= room ? cols : null;
      };
      const hs = [...new Set(subs.flatMap((x) => { const o = []; for (let c = x.min; c <= cap(x); c++) o.push(tall(x, c)); return o; }))].sort((p, q) => p - q);
      for (const heads of [true, false]) {
        let lo = 0; let hi = hs.length - 1; let best = null;
        while (lo <= hi) {
          const m = (lo + hi) >> 1;
          const p = plan(hs[m], heads);
          if (p) { best = { h: hs[m], cols: p }; hi = m - 1; } else lo = m + 1;
        }
        if (best) {
          const head = Math.max(...cats.map((c) => {
            const w = c.subs.reduce((a, x) => a + best.cols.get(x) * u + own(x), 0);
            return c.hh + (Math.ceil(c.hw / w) - 1) * Math.max(16, c.hh - 6);
          }));
          return { h: head + best.h + extra, cols: best.cols };
        }
      }
      return null;
    };
    let total = px(canvas, 'paddingTop', 'paddingBottom') + (zones.length - 1) * px(zones[zones.length - 1].zone, 'marginTop');
    for (const z of zones) {
      // where to break this zone into rows: the split with the lowest total height (a small dynamic program)
      const room0 = inner - z.sw - zgap;
      const n = z.cats.length;
      const best = [{ h: 0, from: -1 }];
      const lines = new Map();
      for (let i = 1; i <= n; i++) {
        best[i] = { h: Infinity, from: -1 };
        for (let j = 0; j < i; j++) {
          if (best[j].h === Infinity) continue;
          const l = line(z.cats.slice(j, i), room0);
          if (!l) continue;
          lines.set(`${j}-${i}`, l);
          const h = best[j].h + l.h + (j ? rowGap : 0);
          if (h < best[i].h) best[i] = { h, from: j };
        }
      }
      if (best[n].h === Infinity) { restore(); return false; }
      const out = [];
      for (let i = n; i > 0; i = best[i].from) {
        const j = best[i].from;
        const l = lines.get(`${j}-${i}`);
        z.cats.slice(j, i).forEach((c) => c.subs.forEach((x) => { x.c = l.cols.get(x); }));
        out.unshift(z.cats.slice(j, i));
      }
      place(z, out);
      total += Math.max(z.sh, best[n].h);
    }
    allSubs.forEach((x) => x.el.style.setProperty('--w', x.c));
    allCats.forEach((c) => c.el.style.setProperty('--w', c.subs.reduce((a, x) => a + x.c, 0)));
    return total;
  }
  let fitCache = new Map(); // window size -> the tile size that fits it
  function fitU() { // the largest tile at which the whole map fits the window
    const W = viewport.clientWidth; // the gutter for the side scroll bar is always kept, so this is stable
    const H = viewport.offsetHeight - 2; // inside the border, with no scroll bar along the bottom
    const key = `${W}x${H}`;
    const hit = fitCache.get(key);
    if (hit) {
      if (hit.packed) pack(hit.u, W); else restore();
      return hit.u;
    }
    let u = 24;
    let packed = false;
    if (wide.matches && pack(FIT_MIN, W)) {
      // no tile can be bigger than the one at which the tiles alone would fill the window
      const area = allSubs.reduce((a, x) => a + x.spans.reduce((b, n) => b + n * n, 0), 0);
      let lo = FIT_MIN; let hi = clamp(FIT_MIN, Math.floor(Math.sqrt((W * H) / area)), 96); let best = FIT_MIN;
      while (lo <= hi) { // by the expected height, which needs no layout
        const m = (lo + hi) >> 1;
        const h = pack(m, W);
        if (h && h <= H) { best = m; lo = m + 1; } else hi = m - 1;
      }
      // then check the real height once, and step down if the estimate was short
      packed = !!pack(best, W);
      while (packed && best > FIT_MIN && canvas.offsetHeight > H) { best -= 1; packed = !!pack(best, W); }
      u = best;
    } else restore(); // too narrow: keep the built-in layout and scroll
    fitCache.set(key, { u, packed });
    return u;
  }
  function refit() {
    if (view() !== 'map' || drilled) { stale = true; return; }
    stale = false;
    const keep = levels[zi];
    const f = fitU();
    levels = [f, ...Z.filter((z) => z > f * 1.15)];
    if (wantZ) { const k = levels.indexOf(wantZ); if (k > 0) zi = k; wantZ = 0; } else if (zi > 0) {
      const k = levels.findIndex((z) => z >= keep);
      zi = k > 0 ? k : levels.length - 1;
    }
    applyZoom();
  }
  function setZoom(i, opts = {}) {
    i = Math.max(0, Math.min(levels.length - 1, i));
    if (i === zi && !opts.force) return;
    const was = levels[zi];
    const cx = (viewport.scrollLeft + viewport.clientWidth / 2) / was;
    const cy = (viewport.scrollTop + viewport.clientHeight / 2) / was;
    zi = i;
    if (i === 0) { refit(); viewport.scrollTo(0, 0); } else {
      applyZoom();
      viewport.scrollTo(cx * levels[i] - viewport.clientWidth / 2, cy * levels[i] - viewport.clientHeight / 2);
    }
    if (opts.say !== false) {
      const z = zClass(levels[i]);
      const what = { s: '只画图标', m: '大图标带名称', l: '全部带名称' }[z];
      const whatEn = { s: 'icons only', m: 'big icons named', l: 'all names shown' }[z];
      if (i === 0) announce(`全图：整张图谱放进窗口，${what}。`, `Whole map in the window, ${whatEn}.`);
      else announce(`放大第 ${i} 级，共 ${levels.length - 1} 级，${what}。`, `Zoom step ${i} of ${levels.length - 1}, ${whatEn}.`);
    }
    sync();
  }
  const fit = () => setZoom(0, { force: true });
  // the panel opening, a resize or a rotated phone change the window: at the whole-map level, fit again
  let seen = '';
  let raf = 0;
  new ResizeObserver(() => {
    const size = `${viewport.offsetWidth}x${viewport.offsetHeight}`;
    if (size === seen) return;
    seen = size;
    stale = true;
    if (zi !== 0 || view() !== 'map' || drilled) return;
    cancelAnimationFrame(raf);
    raf = requestAnimationFrame(() => {
      refit();
      if (selected && selected.matches('li.t')) selected.scrollIntoView({ block: 'nearest', inline: 'nearest' });
    });
  }).observe(viewport);
  $('#z-in').addEventListener('click', () => setZoom(zi + 1));
  $('#z-out').addEventListener('click', () => setZoom(zi - 1));
  $('#z-fit').addEventListener('click', fit);
  viewport.addEventListener('keydown', (e) => {
    if (view() !== 'map' || drilled || e.target.matches('input, select, textarea') || e.ctrlKey || e.metaKey || e.altKey) return;
    if (e.key === '+' || e.key === '=') setZoom(zi + 1);
    else if (e.key === '-' || e.key === '_') setZoom(zi - 1);
    else if (e.key === '0') fit();
    else return;
    e.preventDefault();
  });

  // ---- drag the map to pan (mouse only; touch scrolls natively) -----------------------
  let pan = null;
  viewport.addEventListener('pointerdown', (e) => {
    if (e.pointerType !== 'mouse' || e.button !== 0 || view() === 'list') return;
    if (e.target.closest('button, a, input, select, label, summary, details, .more')) return;
    pan = { x: e.clientX, y: e.clientY, l: viewport.scrollLeft, t: viewport.scrollTop, moved: false };
    e.preventDefault();
  });
  window.addEventListener('pointermove', (e) => {
    if (!pan) return;
    const dx = e.clientX - pan.x;
    const dy = e.clientY - pan.y;
    if (!pan.moved && Math.abs(dx) + Math.abs(dy) < 4) return;
    pan.moved = true;
    viewport.classList.add('is-panning');
    viewport.scrollLeft = pan.l - dx;
    viewport.scrollTop = pan.t - dy;
  });
  const endPan = () => { pan = null; viewport.classList.remove('is-panning'); };
  window.addEventListener('pointerup', endPan);
  window.addEventListener('pointercancel', endPan);

  // ---- zoom into one category -----------------------------------------------------------
  let mapScroll = [0, 0];
  const catName = (cat) => cat.querySelector('h4').innerHTML;
  function drill(cat, focus = true) {
    if (!cat || cat === drilled) return;
    if (!drilled) mapScroll = [viewport.scrollLeft, viewport.scrollTop];
    else { drilled.classList.remove('is-zoomed'); drilled.closest('.zone').classList.remove('is-zoomed'); }
    drilled = cat;
    canvas.classList.add('is-drill');
    cat.classList.add('is-zoomed');
    cat.closest('.zone').classList.add('is-zoomed');
    const i = cats.indexOf(cat);
    $('#drill-where').innerHTML = `放大：${catName(cat)}`;
    $('#drill-prev').disabled = i === 0;
    $('#drill-next').disabled = i === cats.length - 1;
    if (view() !== 'map') setView('map'); else onView();
    viewport.scrollTo(0, 0);
    if (focus) cat.querySelector('h4').focus({ preventScroll: true });
    const n = cat.querySelector('.cat-count').dataset.n;
    announce(`已放大：${cat.querySelector('h4 .n1').textContent}，${n} 个条目。`, `Zoomed into this category, ${n} entries.`);
    sync();
  }
  function undrill(focus = true, quiet = false) {
    const cat = drilled;
    if (!cat) return;
    cat.classList.remove('is-zoomed');
    cat.closest('.zone').classList.remove('is-zoomed');
    canvas.classList.remove('is-drill');
    drilled = null;
    if (quiet) return;
    onView();
    viewport.scrollTo(mapScroll[0], mapScroll[1]);
    if (focus) cat.querySelector('.zoom').focus({ preventScroll: true });
    announce('已回到全图。', 'Back to the whole map.');
    sync();
  }
  cats.forEach((cat) => {
    const b = cat.querySelector('.zoom');
    b.hidden = false;
    b.addEventListener('click', () => (drilled === cat ? undrill() : drill(cat)));
  });
  $('#drill-back').addEventListener('click', () => undrill());
  $('#drill-prev').addEventListener('click', () => drill(cats[cats.indexOf(drilled) - 1]));
  $('#drill-next').addEventListener('click', () => drill(cats[cats.indexOf(drilled) + 1]));

  // ---- tiles and grid cells become buttons that open the side panel ---------------------
  const upgrade = (el, cls) => {
    const b = document.createElement('button');
    b.type = 'button';
    b.className = cls;
    for (const [k, v] of Object.entries(el.dataset)) b.dataset[k] = v;
    b.innerHTML = el.innerHTML;
    el.replaceWith(b);
    return b;
  };
  tiles.forEach((li) => {
    const b = upgrade(li.querySelector('a.tile'), 'tile');
    b.setAttribute('aria-haspopup', 'dialog');
    b.addEventListener('click', () => showEntry(li, b));
  });
  const cells = $$('.matrix span.cell').map((s) => {
    const b = upgrade(s, 'cell');
    b.setAttribute('aria-haspopup', 'dialog');
    b.addEventListener('click', () => showCell(b));
    return b;
  });
  const dotsOf = new Map(); // entry id -> its dots in the grid (collected after the cells became buttons)
  $$('.matrix .d[data-e]').forEach((d) => {
    if (!dotsOf.has(d.dataset.e)) dotsOf.set(d.dataset.e, []);
    dotsOf.get(d.dataset.e).push(d);
  });

  // ---- the side panel ------------------------------------------------------------------
  const dTitle = $('#dw-title');
  const dIc = $('.dw-ic', drawer);
  const dBody = $('.dw-body', drawer);
  const dBack = $('.dw-back', drawer);
  let opener = null;
  let back = null;
  let selected = null;
  const select = (el) => {
    if (selected) selected.classList.remove('is-sel');
    selected = el;
    if (el) el.classList.add('is-sel');
  };
  function showDrawer() {
    if (!drawer.open) {
      if (wide.matches) drawer.show(); else drawer.showModal();
    }
    document.body.classList.toggle('panel-open', wide.matches); // on wide screens the page makes room for the panel
    dTitle.focus();
  }
  let refocus = true; // give focus back to the opener only if it was in the panel when it closed
  const closeDrawer = () => {
    if (!drawer.open) return;
    const a = document.activeElement;
    refocus = !a || a === document.body || drawer.contains(a);
    drawer.close();
  };
  // 'close' is the usual signal, but some Chrome builds skip it while still sending 'toggle'
  const closed = () => {
    if (drawer.open) return;
    const from = opener;
    opener = null;
    back = null;
    select(null);
    document.body.classList.remove('panel-open');
    if (location.hash.startsWith('#e-')) history.replaceState(null, '', location.pathname + location.search);
    if (from && refocus && document.contains(from)) from.focus({ preventScroll: true });
    refocus = true;
  };
  drawer.addEventListener('close', closed);
  drawer.addEventListener('toggle', (e) => { if (e.newState === 'closed') closed(); });
  $('.dw-close', drawer).addEventListener('click', closeDrawer);
  document.addEventListener('keydown', (e) => {
    if (e.key !== 'Escape') return;
    if (!tip.hidden) { hideTip(); return; }
    if (drawer.open && !drawer.matches(':modal')) { e.preventDefault(); closeDrawer(); }
  });
  wide.addEventListener('change', closeDrawer);
  // the filters fold away on phones; wide screens have no toggle for them, so open them again
  wide.addEventListener('change', () => { if (wide.matches) $('.filters-wrap').open = true; });
  dBack.addEventListener('click', () => { const b = back; if (b) b.go(); });

  const nameOf = (li) => li.querySelector('.nm').innerHTML;
  function showEntry(li, from, via) {
    if (from) opener = from;
    back = via || null;
    dBack.hidden = !via;
    if (via) dBack.innerHTML = via.label;
    drawer.classList.toggle('is-gap', li.classList.contains('is-gap'));
    dIc.replaceChildren(li.querySelector('.ic').cloneNode(true));
    dTitle.innerHTML = nameOf(li);
    const more = li.querySelector('.more').cloneNode(true);
    const body = [more];
    if (view() !== 'map' || drilled || via) {
      const find = document.createElement('p');
      find.className = 'dw-more';
      find.innerHTML = '<button type="button" class="btn btn-quiet">在图谱上找到它 <span lang="en">Find it on the map</span></button>';
      find.querySelector('button').addEventListener('click', () => locate(li));
      body.push(find);
    }
    dBody.replaceChildren(...body);
    select(li);
    showDrawer();
    history.replaceState(null, '', `${location.pathname}${location.search}#${li.id}`);
    if (view() === 'map' && wide.matches) li.scrollIntoView({ block: 'nearest', inline: 'nearest', behavior: motion() });
  }
  function locate(li) { // show an entry in place on the whole map
    if (drilled) undrill(false, true);
    if (view() !== 'map') setView('map'); else onView();
    if (li.inert) { form.reset(); apply(true); }
    li.scrollIntoView({ block: 'center', inline: 'center' });
    const t = li.querySelector('.tile');
    if (wide.matches) showEntry(li, t); // the panel stays open beside the map
    else { opener = t; closeDrawer(); }
  }

  const label = (sel, value) => {
    const o = [...form.elements[sel].options].find((x) => x.value === value);
    return o ? o.textContent.replace(/\s*[（(]\d+[）)]$/, '') : '';
  };
  function showCell(cell, focusId) {
    opener = cell;
    back = null;
    dBack.hidden = true;
    drawer.classList.remove('is-gap');
    dIc.replaceChildren();
    const layer = label('layer', cell.dataset.layer);
    const who = label('who', cell.dataset.who);
    dTitle.textContent = `${layer} × ${who}`;
    const items = tiles.filter((li) => li.dataset.layer === cell.dataset.layer
      && li.dataset.who.split(' ').includes(cell.dataset.who) && li.dataset.base !== '0');
    const nGap = items.filter((li) => li.classList.contains('is-gap')).length;
    const note = document.createElement('p');
    note.className = 'dw-note';
    note.innerHTML = `${items.length - nGap} 个条目${nGap ? `，另有 ${nGap} 处缺口` : ''}。选一个看详情。`
      + `<span lang="en">${items.length - nGap} entries${nGap ? `, plus ${nGap} ${nGap === 1 ? 'gap' : 'gaps'}` : ''}. Choose one for details.</span>`;
    const ul = document.createElement('ul');
    ul.className = 'dw-list';
    items.forEach((li) => {
      const item = document.createElement('li');
      const b = document.createElement('button');
      b.type = 'button';
      b.className = 'dw-item';
      b.dataset.e = li.id;
      const nm = document.createElement('span');
      nm.innerHTML = nameOf(li);
      b.append(li.querySelector('.ic').cloneNode(true), nm);
      const st = li.querySelector('.state');
      if (st) b.append(st.cloneNode(true));
      b.addEventListener('click', () => showEntry(li, null, {
        label: `← 返回 ${dTitle.textContent}`,
        go: () => showCell(cell, li.id),
      }));
      item.append(b);
      ul.append(item);
    });
    const mark = document.createElement('p');
    mark.innerHTML = '<button type="button" class="btn btn-quiet">在图谱上标出这一格 <span lang="en">Show these on the map</span></button>';
    mark.querySelector('button').addEventListener('click', () => {
      form.elements.layer.value = cell.dataset.layer;
      form.elements.who.value = cell.dataset.who;
      opener = null;
      closeDrawer();
      if (drilled) undrill(false);
      setView('map');
      apply(true);
      const cat = $(`.canvas .cat[data-cat="${cell.dataset.layer}"]`);
      cat.scrollIntoView({ block: 'start', inline: 'start', behavior: motion() });
      cat.querySelector('h4').focus({ preventScroll: true });
    });
    dBody.replaceChildren(note, ul, mark);
    select(cell);
    showDrawer();
    if (wide.matches) cell.scrollIntoView({ block: 'nearest', inline: 'nearest', behavior: motion() }); // keep the cell beside the panel
    if (focusId) { const b = ul.querySelector(`[data-e="${focusId}"]`); if (b) b.focus(); }
  }

  // ---- name tip, when the name is not drawn at this zoom --------------------------------
  let tipFor = null;
  let tipTimer;
  const named = (b) => canvas.dataset.z === 'l' || (canvas.dataset.z === 'm' && b.closest('.t-l'));
  function showTip(b) {
    clearTimeout(tipTimer);
    if (view() !== 'map' || named(b)) { hideTip(); return; }
    // the hidden "，" inside .state and .why only separates words for screen readers; drop it here
    const seen = (el) => { const c = el.cloneNode(true); c.querySelectorAll('.vh').forEach((x) => x.remove()); return c.innerHTML.trim(); };
    const extra = [...b.querySelectorAll('.state, .why')].map(seen).filter(Boolean);
    tip.innerHTML = b.querySelector('.nm').innerHTML + extra.map((x) => `<span class="tip-x">${x}</span>`).join('');
    tip.hidden = false;
    const r = b.getBoundingClientRect();
    const t = tip.getBoundingClientRect();
    const x = Math.min(Math.max(4, r.left + r.width / 2 - t.width / 2), innerWidth - t.width - 4);
    const y = r.top - t.height - 6 >= 4 ? r.top - t.height - 6 : r.bottom + 6;
    tip.style.left = `${x}px`;
    tip.style.top = `${y}px`;
    tipFor = b;
  }
  function hideTip() { clearTimeout(tipTimer); tip.hidden = true; tipFor = null; }
  const later = () => { clearTimeout(tipTimer); tipTimer = setTimeout(hideTip, 150); };
  canvas.addEventListener('pointerover', (e) => {
    const b = e.target.closest('button.tile');
    if (b && b !== tipFor && !pan) showTip(b); else if (b) clearTimeout(tipTimer);
  });
  canvas.addEventListener('pointerout', (e) => {
    const b = e.target.closest('button.tile');
    if (b && !b.contains(e.relatedTarget) && !tip.contains(e.relatedTarget)) later();
  });
  tip.addEventListener('pointerenter', () => clearTimeout(tipTimer));
  tip.addEventListener('pointerleave', later);
  canvas.addEventListener('focusin', (e) => {
    const b = e.target.closest('button.tile');
    if (b && b.matches(':focus-visible')) showTip(b); else hideTip();
  });
  canvas.addEventListener('focusout', hideTip);
  viewport.addEventListener('scroll', () => { if (tipFor) hideTip(); }, { passive: true });

  // ---- filters: dim what does not match, so the map keeps its shape ---------------------
  const PARAMS = ['q', 'region', 'layer', 'who', 'oss', 'live', 'gaps'];
  const read = () => {
    const f = new FormData(form);
    const v = (k) => (f.get(k) || '').toString();
    return {
      q: v('q').trim().toLowerCase(), region: v('region'), layer: v('layer'), who: v('who'),
      oss: !!f.get('oss'), live: !!f.get('live'), gaps: !!f.get('gaps'),
    };
  };
  const counted = (box, sel) => {
    const n = box.querySelectorAll('li.t:not(.is-out)').length;
    const c = box.querySelector(sel);
    // "3 / 12": zoomed out only the 3 is drawn (the dimmed tiles show the rest), so labels keep their width
    let of = c.querySelector(':scope > .of');
    if (!of) { of = document.createElement('span'); of.className = 'of'; c.firstChild.after(of); }
    c.firstChild.textContent = n;
    of.textContent = n === +c.dataset.n ? '' : ` / ${c.dataset.n}`;
    box.classList.toggle('is-empty', n === 0);
  };
  function apply(say) {
    const c = read();
    const words = c.q.split(/\s+/).filter(Boolean);
    let shown = 0;
    const live = new Set();
    tiles.forEach((li) => {
      const st = li.dataset.status.split(' ');
      const base = (!c.region || li.dataset.region === c.region)
        && (!c.oss || st.includes('open-source'))
        && (!c.live || !(st.includes('archived') || st.includes('ending')))
        && (!c.gaps || st.includes('gap'))
        && words.every((w) => li.dataset.text.includes(w));
      const ok = base && (!c.layer || li.dataset.layer === c.layer)
        && (!c.who || li.dataset.who.split(' ').includes(c.who));
      li.classList.toggle('is-out', !ok);
      li.inert = !ok;
      li.dataset.base = base ? '1' : '0';
      if (ok) shown++;
      if (base) live.add(li.id);
      (dotsOf.get(li.id) || []).forEach((d) => d.classList.toggle('dim', !base));
    });
    cells.forEach((b) => {
      b.querySelector('.cnt').textContent = [...b.querySelectorAll('.d:not(.g)')].filter((d) => live.has(d.dataset.e)).length;
    });
    $$('.canvas .sub').forEach((s) => counted(s, '.sub-count'));
    cats.forEach((s) => counted(s, '.cat-count'));
    $$('.canvas .zone').forEach((z) => z.classList.toggle('is-empty', !z.querySelector('li.t:not(.is-out)')));
    // the counts in the labels changed width: forget what was measured, and fit again only if the map now overflows
    labelCache = new Map();
    fitCache = new Map();
    if (ready && zi === 0 && view() === 'map' && !drilled && canvas.offsetHeight > viewport.offsetHeight - 2) refit();
    if (say) {
      const where = [c.layer && label('layer', c.layer), c.who && label('who', c.who)].filter(Boolean).join('／');
      const scope = where ? `${where}：` : '';
      status.innerHTML = shown === 0
        ? '没有符合条件的条目，可以清除条件再试。<span lang="en">No entries match. Clear the filters to try again.</span>'
        : (shown !== total
          ? `${scope}亮着 ${shown} / ${total} 个条目。<span lang="en">Showing ${shown} of ${total} entries.</span>`
          : `共 ${total} 个条目。<span lang="en">${total} entries.</span>`);
    }
    sync();
  }
  let timer;
  form.addEventListener('input', (e) => {
    clearTimeout(timer);
    timer = setTimeout(() => apply(true), e.target.type === 'search' ? 350 : 0);
  });
  form.addEventListener('submit', (e) => { e.preventDefault(); apply(true); });
  form.addEventListener('reset', () => setTimeout(() => apply(true), 0));

  // ---- the address keeps the view, zoom, zoomed category and filters --------------------
  let ready = false;
  function sync() {
    if (!ready) return;
    const p = new URLSearchParams();
    Object.entries(read()).forEach(([k, v]) => { if (v) p.set(k, v === true ? '1' : v); });
    if (view() !== 'map') p.set('view', view());
    if (drilled) p.set('zoom', drilled.dataset.cat);
    else if (zi > 0) p.set('z', String(levels[zi]));
    const qs = p.toString();
    history.replaceState(null, '', location.pathname + (qs ? `?${qs}` : '') + location.hash);
  }

  const params = new URLSearchParams(location.search);
  let filtered = false;
  PARAMS.forEach((k) => {
    const el = form.elements[k];
    if (!el || !params.has(k)) return;
    if (el.type === 'checkbox') el.checked = params.get(k) === '1'; else el.value = params.get(k);
    filtered = true;
  });
  // the map opens whole, fitted to the window, unless the address asks for a zoom step
  if (Z.includes(Number(params.get('z')))) wantZ = Number(params.get('z'));
  let v0 = params.get('view');
  if (!v0) { try { v0 = localStorage.getItem(VIEW_KEY); } catch (e) { /* storage blocked */ } }
  if (radios.some((r) => r.value === v0)) radios.forEach((r) => { r.checked = r.value === v0; });
  if (!wide.matches && !filtered) $('.filters-wrap').open = false;
  onView();
  apply(filtered);
  ready = true;
  const zc = params.get('zoom') && cats.find((c) => c.dataset.cat === params.get('zoom'));
  if (zc) drill(zc, false);
  sync();
  const fromHash = () => {
    const id = decodeURIComponent(location.hash.slice(1));
    if (!id.startsWith('e-')) return;
    const li = document.getElementById(id);
    if (li) { li.scrollIntoView({ block: 'center', inline: 'center' }); showEntry(li, li.querySelector('.tile')); }
  };
  window.addEventListener('hashchange', fromHash);
  fromHash();
})();
