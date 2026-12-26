// 无障碍全景图 — one map with three views (map, coverage grid, list), zoom, and a side panel for details.
// The page works without this file: the map is drawn at reading size and scrolls, icons link to
// their sites, the view switch is CSS only, and the list shows every description.
// The same file serves the Chinese page (index.html) and the English page (en/index.html); it speaks the page's language.
(() => {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const esc = (t) => String(t).replace(/[&<>"]/g, (ch) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[ch]));
  const root = document.documentElement;
  const ZH = root.lang === 'zh-CN';
  const tr = (zh, en) => (ZH ? zh : en);
  const plural = (n, one, many) => `${n} ${n === 1 ? one : many}`;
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
  const nGaps = tiles.filter((li) => li.classList.contains('is-gap')).length;
  const nEntries = total - nGaps;
  const cats = $$('.canvas section.cat');
  const wide = matchMedia('(min-width: 48em)');
  const reduce = matchMedia('(prefers-reduced-motion: reduce)');
  const motion = () => (reduce.matches ? 'auto' : 'smooth');

  // Entries without an icon show an acronym. System fonts differ in width, so measure each one in the
  // font in use and let atlas.css draw it as big as its box allows (--fit: the size, as a share of the box,
  // at which its widest line still fits, with a little room on each side).
  // Letter and word spacing set by the reader (WCAG 1.4.12) widen the marks too, so they are counted in,
  // as a share of the font size; the canvas measure leaves them out.
  const marks = $$('.ic-mono');
  const pen = document.createElement('canvas').getContext('2d');
  function fitMarks() {
    const cs = getComputedStyle(marks[0]);
    const fs = parseFloat(cs.fontSize) || 16;
    const ls = (parseFloat(cs.letterSpacing) || 0) / fs, ws = (parseFloat(cs.wordSpacing) || 0) / fs;
    pen.font = `${cs.fontWeight} 100px ${cs.fontFamily}`;
    marks.forEach((m) => {
      const lines = m.children.length ? [...m.children].map((s) => s.textContent) : [m.textContent];
      const em = Math.max(...lines.map((t) => pen.measureText(t).width / 100 + [...t].length * ls + (t.split(' ').length - 1) * ws));
      if (em > 0) m.style.setProperty('--fit', (0.82 / em).toFixed(3));
    });
  }
  if (marks.length) {
    fitMarks();
    // spacing can also arrive after the page has loaded (a bookmarklet, a user style): a hidden probe
    // word changes width when it does, and the marks are measured again
    const probe = document.createElement('span');
    probe.className = 'mono-probe';
    probe.setAttribute('aria-hidden', 'true');
    probe.textContent = 'AB CD';
    document.body.append(probe);
    let pw = 0;
    new ResizeObserver(([e]) => { const w = e.contentRect.width; if (pw && Math.abs(w - pw) > 0.5) fitMarks(); pw = w; }).observe(probe);
  }

  // a second, quiet live region for zoom and panel changes (the status line keeps the filter count)
  const say = document.createElement('p');
  say.className = 'vh';
  say.setAttribute('role', 'status');
  document.body.append(say);
  const announce = (text) => { say.textContent = text; };

  // ---- views: map, coverage, list -----------------------------------------------------
  const VIEW_KEY = 'a11y-landscape-view';
  const radios = $$('input[name=view]');
  const view = () => (radios.find((r) => r.checked) || radios[0]).value;
  const FRAME = { map: tr('全景图画布', 'Map canvas'), cover: tr('覆盖图', 'Coverage grid'), list: tr('列表', 'List') };
  const setView = (v) => { radios.forEach((r) => { r.checked = r.value === v; }); onView(); };
  function onView() {
    const v = view();
    zoomer.hidden = v !== 'map' || !!drilled;
    drillbar.hidden = v !== 'map' || !drilled;
    howto.hidden = v !== 'map';
    // only the coverage grid scrolls inside the frame, so only there does the frame take focus (arrow keys scroll it)
    if (v === 'cover') viewport.tabIndex = 0; else viewport.removeAttribute('tabindex');
    viewport.setAttribute('aria-label', FRAME[v] || FRAME.map);
    if (v === 'map' && !drilled && stale) refit(); else applyZoom();
    try { localStorage.setItem(VIEW_KEY, v); } catch (e) { /* storage blocked */ }
    sync();
  }
  radios.forEach((r) => r.addEventListener('change', () => { if (drilled && view() !== 'map') undrill(false, true); onView(); }));

  // ---- icon size: the map is drawn in tile units, so a size step only changes the unit ------
  // Every step is packed to the width of the window, so the map never scrolls sideways: it is as
  // tall as it needs to be and the page scrolls. The default tile is picked for the width of the
  // window; "fit" is the largest tile at which the whole map fits one window (wide screens only).
  const BIG = [56, 76, 96]; // the steps above the default
  const zClass = (u) => (u >= 76 ? 'l' : u >= 40 ? 'm' : 's'); // l: every name drawn; m: big tiles named
  const FIT_MIN = 16; // smallest tile for the one-window overview
  const clamp = (lo, x, hi) => Math.min(hi, Math.max(lo, x));
  // the default follows the window, not the map, so opening the side panel repacks without resizing
  const baseU = () => {
    const w = root.clientWidth;
    return wide.matches ? clamp(32, Math.round(w / 34), 48) : clamp(32, Math.round(w / 10.5), 40);
  };
  let modes = ['base']; // the steps on offer, smallest first: 'fit', 'base', then sizes from BIG
  let mode = 'base';
  let u = baseU(); // the tile size drawn now
  let drilled = null;
  let stale = true; // the packing was made for another window size
  function applyZoom() {
    const size = drilled ? 96 : u;
    canvas.style.setProperty('--u', `${size}px`);
    canvas.dataset.z = view() === 'list' ? 'l' : zClass(size);
    const i = modes.indexOf(mode);
    $('#z-out').disabled = i <= 0;
    $('#z-in').disabled = i >= modes.length - 1;
    $('#z-fit').hidden = !modes.includes('fit');
    arrange();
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
        ul: el.querySelector('.tiles'), lis0: $$('li.t', el), // the order the page was built in: big first, gaps last
        spans: $$('li.t', el).map((li) => (li.classList.contains('t-l') ? 2 : 1)),
      }));
      c.subs.forEach((x) => { x.min = x.spans.includes(2) ? 2 : 1; });
    });
    return { zone, holder, strip: zone.querySelector('.zone-h'), cats: cs, rows: $$('.mrow', holder) };
  });
  const allCats = zones.flatMap((z) => z.cats);
  const allSubs = allCats.flatMap((c) => c.subs);
  // Big tiles come first, and a 2 x 2 tile that does not fit at the end of a row would leave a hole
  // there. Each tile goes to the first free place from the top instead, so small tiles fill the holes.
  function dense(spans, cols) { // where each tile goes (row * 1024 + column), and the rows used
    const taken = new Set();
    const at = [];
    let rows = 0;
    for (const n of spans) {
      let r = 0; let c = 0;
      for (;;) {
        if (c + n > cols) { r += 1; c = 0; continue; }
        let free = true;
        for (let i = 0; i < n && free; i++) for (let j = 0; j < n; j++) if (taken.has((r + i) * 1024 + c + j)) { free = false; break; }
        if (free) break;
        c += 1;
      }
      for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) taken.add((r + i) * 1024 + c + j);
      at.push(r * 1024 + c);
      rows = Math.max(rows, r + n);
    }
    return { at, rows };
  }
  function rowsUsed(x, cols) { // rows a column's tiles need, cols tiles across (2 = a 2 x 2 tile)
    cols = Math.max(cols, x.min);
    if (!x.rows.has(cols)) x.rows.set(cols, dense(x.spans, cols).rows);
    return x.rows.get(cols);
  }
  // The grid itself places tiles in page order, so put them in the page in the order they are seen,
  // read along each row. The grid then lays them out as planned, and reading and Tab order follow the eye.
  // (CSS "dense" packing would fill the holes too, but leave the order behind.) The list keeps the built order.
  function arrange() {
    const list = view() === 'list';
    const want = allSubs.map((x) => {
      if (list) return x.lis0;
      const t = getComputedStyle(x.ul).gridTemplateColumns;
      if (!t || t === 'none') return null; // not drawn now
      const { at } = dense(x.spans, t.trim().split(/\s+/).length);
      return x.lis0.map((li, k) => [li, at[k]]).sort((p, q) => p[1] - q[1]).map((e) => e[0]);
    });
    const was = document.activeElement; // moving an element drops focus from inside it; give it back
    allSubs.forEach((x, k) => {
      const w = want[k];
      if (w && w.some((li, i) => x.ul.children[i] !== li)) x.ul.append(...w);
    });
    if (was && was !== document.activeElement && canvas.contains(was)) was.focus({ preventScroll: true });
  }
  let labelCache = new Map(); // label sizes by type size and zoom class; counts change them, so filters clear it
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
  // lines: how many lines a column's label may take before the column is widened for it
  function pack(u, W, lines = 2) {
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
    const rh = zClass(u) === 'l' ? u * 1.12 : u; // close up, rows are taller to fit names (atlas.css)
    const tall = (x, cols) => (x.lw <= cols * u ? 1 : Math.ceil(x.lw / Math.max(1, cols * u - 8))) * x.lh + rowsUsed(x, cols) * rh;
    // One row of categories: the lowest height at which every column fits the width,
    // with each category's heading on one line if there is room for that.
    const line = (cats, room0) => {
      const subs = cats.flatMap((c) => c.subs);
      const fixed = subs.reduce((a, x) => a + own(x), 0) + cats.length * 2 + (cats.length - 1) * gap;
      const room = Math.floor((room0 - fixed) / u);
      if (subs.reduce((a, x) => a + x.min, 0) > room) return null;
      const cap = (x) => Math.max(x.min, Math.min(room, x.spans.length * 2));
      // wide enough for the label to take two lines at most; if the row is short of room for all of
      // that, each column gets the same share of what it asks for beyond its tiles
      const two = (x) => Math.min(cap(x), Math.max(x.min, Math.ceil((x.lw / lines + 8) / u)));
      const ask = subs.reduce((a, x) => a + two(x) - x.min, 0);
      const spare = room - subs.reduce((a, x) => a + x.min, 0);
      const share = ask <= spare ? 1 : spare / ask;
      const lows = new Map();
      let left = spare;
      const asks = subs.map((x) => { const w = (two(x) - x.min) * share; lows.set(x, x.min + Math.floor(w)); left -= Math.floor(w); return [x, w % 1]; });
      asks.filter((e) => e[1] > 0).sort((p, q) => q[1] - p[1]).forEach(([x]) => { if (left > 0) { lows.set(x, lows.get(x) + 1); left -= 1; } });
      const low = (x) => lows.get(x);
      const fewest = (x, h) => { for (let c = low(x); c <= cap(x); c++) if (tall(x, c) <= h) return c; return Infinity; };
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
  let fitCache = new Map(); // window size -> the tile size at which the whole map fits it
  const stage = $('#map');
  const foot = $('#map-end');
  // the height the map gets when the stage is scrolled to the top of the window (less its scroll margin)
  const availH = () => innerHeight - (parseFloat(getComputedStyle(stage).scrollMarginTop) || 0)
    - (viewport.getBoundingClientRect().top - stage.getBoundingClientRect().top) - foot.offsetHeight - 12;
  function fitU() { // the largest tile at which the whole map fits one window (never above the default)
    const W = viewport.clientWidth;
    const H = availH();
    const cap = baseU();
    const key = `${W}x${H}x${cap}`;
    const hit = fitCache.get(key);
    if (hit) {
      if (!pack(hit.u, W, hit.lines)) flow(hit.u);
      return hit.u;
    }
    // labels may take three lines in the overview, or as many as it takes if that is what makes it fit
    let best = FIT_MIN;
    let lines = 3;
    if (pack(FIT_MIN, W, lines) && canvas.offsetHeight > H) lines = 99;
    if (pack(FIT_MIN, W, lines)) {
      // no tile can be bigger than the one at which the tiles alone would fill the window
      const area = allSubs.reduce((a, x) => a + x.spans.reduce((b, n) => b + n * n, 0), 0);
      let lo = FIT_MIN; let hi = clamp(FIT_MIN, Math.floor(Math.sqrt((W * H) / area)), cap);
      while (lo <= hi) { // by the expected height, which needs no layout
        const m = (lo + hi) >> 1;
        const h = pack(m, W, lines);
        if (h && h <= H) { best = m; lo = m + 1; } else hi = m - 1;
      }
      // then check the real height once, and step down if the estimate was short
      let packed = !!pack(best, W, lines);
      while (packed && best > FIT_MIN && canvas.offsetHeight > H) { best -= 1; packed = !!pack(best, W, lines); }
      if (!packed) flow(best);
      if (best === FIT_MIN && canvas.offsetHeight > H) fitOK.set(`${W}x${H}`, false);
    } else flow(best);
    fitCache.set(key, { u: best, lines });
    return best;
  }
  // when the map can't be packed (phones, or tiles too big for a category to fit across),
  // categories stack and their subcategories wrap
  function flow(size) {
    restore();
    canvas.style.setProperty('--u', `${size}px`);
    canvas.dataset.z = zClass(size);
    canvas.classList.add('is-flow');
  }
  function layout(size) {
    canvas.classList.remove('is-flow');
    if (!wide.matches || !pack(size, viewport.clientWidth)) flow(size);
  }
  // The overview is offered only where the whole map can fit the window at the smallest tile
  // (a short window or a phone cannot: the button would promise what it cannot do).
  let fitOK = new Map(); // window size -> whether it can
  function canFit() {
    if (!wide.matches) return false;
    const W = viewport.clientWidth;
    const H = availH();
    const key = `${W}x${H}`;
    if (!fitOK.has(key)) { const h = pack(FIT_MIN, W, 99); fitOK.set(key, !!h && h <= H); } // the estimate: no layout needed
    return fitOK.get(key);
  }
  // What the packing depends on: the width of the window and, on wide screens, the width of the map (the side
  // panel takes some of it) and the height (whether the overview fits). Narrow screens open the panel over the
  // page, so there the window's width is enough, and reading it does not wait for a layout.
  let seen = '';
  const sizeKey = () => (wide.matches ? `${viewport.clientWidth}x${root.clientWidth}x${innerHeight}` : `${root.clientWidth}`);
  function refit() {
    if (view() !== 'map' || drilled) { stale = true; return; }
    stale = false;
    seen = sizeKey(); // packed for this size, so the resize observer's first report (on page load) has nothing to do
    const b = baseU();
    modes = [...(canFit() ? ['fit'] : []), 'base', ...BIG.filter((z) => z > b * 1.15)];
    if (!modes.includes(mode)) mode = 'base';
    if (mode === 'fit') { canvas.classList.remove('is-flow'); u = fitU(); } else { u = mode === 'base' ? b : mode; layout(u); }
    applyZoom();
  }
  // the tile nearest the top of the window, so a new size can keep the reader's place
  function anchor() {
    const a = document.activeElement;
    if (a && canvas.contains(a) && a !== canvas) return a.closest('li.t, section.cat') || a;
    const r = viewport.getBoundingClientRect();
    if (r.top >= 0) return null; // the map starts in the window: nothing to keep
    const el = document.elementFromPoint(r.left + Math.min(r.width / 2, 200), 8);
    return el && canvas.contains(el) ? el.closest('li.t, section.sub, section.cat') : null;
  }
  function setZoom(i, opts = {}) {
    i = clamp(0, i, modes.length - 1);
    if (modes[i] === mode && !opts.force) return;
    const a = opts.top ? null : anchor();
    const y0 = a && a.getBoundingClientRect().top;
    mode = modes[i];
    refit();
    if (opts.top) stage.scrollIntoView({ block: 'start' });
    else if (a) scrollBy(0, a.getBoundingClientRect().top - y0);
    if (opts.say !== false) {
      const z = zClass(u);
      const what = tr({ s: '只画图标', m: '大图标带名称', l: '全部带名称' }[z], { s: 'icons only', m: 'big icons named', l: 'all names shown' }[z]);
      const n = modes.length;
      if (mode === 'fit') announce(tr(`一屏总览：整张图谱放进一个窗口，${what}。`, `Whole map in one window, ${what}.`));
      else if (mode === 'base') announce(tr(`默认大小，第 ${i + 1} 级，共 ${n} 级，${what}。`, `Default size, step ${i + 1} of ${n}, ${what}.`));
      else announce(tr(`图标放大，第 ${i + 1} 级，共 ${n} 级，${what}。`, `Bigger icons, step ${i + 1} of ${n}, ${what}.`));
    }
    sync();
  }
  const step = (d) => setZoom(modes.indexOf(mode) + d);
  // a resize, a rotated phone or the side panel docking change the width: pack the map again.
  // Only the width matters, and on wide screens the height (whether the overview fits);
  // the map's own height changes with every packing. (A phone's height changes as its address bar hides.)
  let raf = 0;
  const resized = () => {
    const size = sizeKey();
    if (size === seen) return;
    seen = size;
    stale = true;
    if (view() !== 'map' || drilled) return;
    cancelAnimationFrame(raf);
    raf = requestAnimationFrame(() => {
      refit();
      if (selected && selected.matches('li.t')) selected.scrollIntoView({ block: 'nearest' });
    });
  };
  new ResizeObserver(resized).observe(viewport);
  addEventListener('resize', resized);
  $('#z-in').addEventListener('click', () => step(1));
  $('#z-out').addEventListener('click', () => step(-1));
  $('#z-fit').addEventListener('click', () => setZoom(modes.indexOf('fit'), { force: true, top: true }));
  viewport.addEventListener('keydown', (e) => {
    if (view() !== 'map' || drilled || e.target.matches('input, select, textarea') || e.ctrlKey || e.metaKey || e.altKey) return;
    if (e.key === '+' || e.key === '=') step(1);
    else if (e.key === '-' || e.key === '_') step(-1);
    else if (e.key === '0') setZoom(modes.indexOf('base'));
    else return;
    e.preventDefault();
  });
  // the map no longer scrolls inside its frame, so the frame needs no place in the tab order
  viewport.removeAttribute('tabindex');

  // ---- zoom into one category -----------------------------------------------------------
  let mapScroll = 0;
  function drill(cat, focus = true) {
    if (!cat || cat === drilled) return;
    if (!drilled) mapScroll = scrollY;
    else { drilled.classList.remove('is-zoomed'); drilled.closest('.zone').classList.remove('is-zoomed'); }
    drilled = cat;
    canvas.classList.add('is-drill');
    cat.classList.add('is-zoomed');
    cat.closest('.zone').classList.add('is-zoomed');
    const i = cats.indexOf(cat);
    const name = cat.querySelector('h4 .n1').textContent;
    $('#drill-where').textContent = tr(`放大：${name}`, `Zoomed into ${name}`);
    $('#drill-prev').disabled = i === 0;
    $('#drill-next').disabled = i === cats.length - 1;
    if (view() !== 'map') setView('map'); else onView();
    if (viewport.getBoundingClientRect().top < 0) stage.scrollIntoView({ block: 'start' });
    if (focus) cat.querySelector('h4').focus({ preventScroll: true });
    const n = cat.querySelector('.cat-count').dataset.n;
    announce(tr(`已放大：${name}，${n} 个条目。`, `Zoomed into ${name}, ${plural(+n, 'entry', 'entries')}.`));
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
    scrollTo(0, mapScroll);
    cat.scrollIntoView({ block: 'nearest' });
    if (focus) cat.querySelector('.zoom').focus({ preventScroll: true });
    announce(tr('已回到全图。', 'Back to the whole map.'));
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
    b.append(...el.childNodes); // moved, not copied: copying 751 tiles' markup made the page build them twice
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
  const ctl = (x) => (x.matches('li.t') && x.querySelector('button')) || x; // a tile's control is its button
  const select = (el) => {
    // the state goes on the control itself, so it is read out when that control has focus
    if (selected) { selected.classList.remove('is-sel'); ctl(selected).removeAttribute('aria-current'); }
    selected = el;
    if (el) { el.classList.add('is-sel'); ctl(el).setAttribute('aria-current', 'true'); }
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
  // On wide screens the panel is not modal and comes after the footer, so Tab from its last control would leave
  // the page and Shift+Tab from its first would land in the footer. Instead it behaves as if it sat right after
  // the control that opened it: Shift+Tab goes back to that control, Tab goes on to the one after it.
  const FOCUSABLE = 'a[href], button, input, select, textarea, [tabindex]';
  const canTab = (x) => x.tabIndex >= 0 && !x.disabled && !x.closest('[inert]') && x.getClientRects().length > 0;
  drawer.addEventListener('keydown', (e) => {
    if (e.key !== 'Tab' || e.altKey || e.ctrlKey || e.metaKey || drawer.matches(':modal')) return;
    const a = document.activeElement;
    const ahead = e.shiftKey ? Node.DOCUMENT_POSITION_PRECEDING : Node.DOCUMENT_POSITION_FOLLOWING;
    if ([...drawer.querySelectorAll(FOCUSABLE)].some((x) => (a.compareDocumentPosition(x) & ahead) && canTab(x))) return;
    const from = [opener, selected && ctl(selected)].find((x) => x && x.isConnected && canTab(x));
    if (!from) return;
    const to = e.shiftKey ? from : [...document.querySelectorAll(FOCUSABLE)].find((x) => !drawer.contains(x)
      && (from.compareDocumentPosition(x) & Node.DOCUMENT_POSITION_FOLLOWING) && !from.contains(x) && canTab(x));
    if (!to) return;
    e.preventDefault();
    to.focus();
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
      find.innerHTML = `<button type="button" class="btn btn-quiet">${tr('在图谱上找到它', 'Find it on the map')}</button>`;
      find.querySelector('button').addEventListener('click', () => locate(li));
      body.push(find);
    }
    dBody.replaceChildren(...body);
    select(li);
    showDrawer();
    history.replaceState(null, '', `${location.pathname}${location.search}#${li.id}`);
    // on wide screens the panel narrows the page and the map or list reflows: keep the entry in sight
    if (wide.matches && view() !== 'cover') li.scrollIntoView({ block: 'nearest', inline: 'nearest', behavior: view() === 'map' ? motion() : 'auto' });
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

  const label = (sel, value) => { // a layer's or a group's name, as its option says it
    const o = [...form.elements[sel].options].find((x) => x.value === value);
    return o ? o.textContent : '';
  };
  function showCell(cell, focusId) {
    opener = cell;
    back = null;
    dBack.hidden = true;
    drawer.classList.remove('is-gap');
    dIc.replaceChildren();
    const title = `${esc(label('layer', cell.dataset.layer))} × ${esc(label('who', cell.dataset.who))}`;
    dTitle.innerHTML = title;
    const items = tiles.filter((li) => li.dataset.layer === cell.dataset.layer
      && li.dataset.who.split(' ').includes(cell.dataset.who) && li.dataset.base !== '0');
    const nGap = items.filter((li) => li.classList.contains('is-gap')).length;
    const note = document.createElement('p');
    note.className = 'dw-note';
    const ne = items.length - nGap;
    note.textContent = tr(`${ne} 个条目${nGap ? `，另有 ${nGap} 处缺口` : ''}。选一个看详情。`,
      `${plural(ne, 'entry', 'entries')}${nGap ? `, plus ${plural(nGap, 'gap', 'gaps')}` : ''}. Choose one for details.`);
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
        label: tr(`← 返回 ${title}`, `← Back to ${title}`),
        go: () => showCell(cell, li.id),
      }));
      item.append(b);
      ul.append(item);
    });
    const mark = document.createElement('p');
    mark.innerHTML = `<button type="button" class="btn btn-quiet">${tr('在图谱上标出这一格', 'Show these on the map')}</button>`;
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
    if (e.pointerType === 'touch') return; // a finger has no hover, and a tip shown on touch can cost the tap that opens the entry
    const b = e.target.closest('button.tile');
    if (b && b !== tipFor) showTip(b); else if (b) clearTimeout(tipTimer);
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
  addEventListener('scroll', () => { if (tipFor) hideTip(); }, { passive: true });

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
    // the grid ignores its own two axes (layer, who) but follows every other filter; each cell's sentence
    // and the totals are rebuilt from the same set, so nothing is read out with two different numbers
    const colSum = {};
    cells.forEach((b) => {
      const n = [...b.querySelectorAll('.d:not(.g)')].filter((d) => live.has(d.dataset.e)).length;
      const g = [...b.querySelectorAll('.d.g')].filter((d) => live.has(d.dataset.e)).length;
      colSum[b.dataset.who] = (colSum[b.dataset.who] || 0) + n;
      b.querySelector('.cnt').textContent = n;
      b.querySelector('.rest').textContent = tr(` 个条目${g ? `，另有 ${g} 处缺口` : ''}。`,
        ` ${n === 1 ? 'entry' : 'entries'}${g ? `, plus ${plural(g, 'gap', 'gaps')}` : ''}.`);
    });
    const perLayer = {};
    let nListed = 0;
    tiles.forEach((li) => {
      if (li.dataset.base !== '1' || li.classList.contains('is-gap')) return;
      nListed++;
      perLayer[li.dataset.layer] = (perLayer[li.dataset.layer] || 0) + 1;
    });
    $$('.matrix td.tot[data-layer]').forEach((td) => { td.textContent = perLayer[td.dataset.layer] || 0; });
    $$('.matrix tfoot td[data-who]').forEach((td) => { td.textContent = colSum[td.dataset.who] || 0; });
    $$('.matrix tfoot td[data-all]').forEach((td) => { td.textContent = nListed; });
    $$('.canvas .sub').forEach((s) => counted(s, '.sub-count'));
    cats.forEach((s) => counted(s, '.cat-count'));
    $$('.canvas .zone').forEach((z) => z.classList.toggle('is-empty', !z.querySelector('li.t:not(.is-out)')));
    // the counts in the labels changed width: forget what was measured, and pack again only if the map now
    // overflows (moving tiles while someone types would lose their place). A flowing map wraps instead of
    // overflowing, so it is not checked: the check makes the browser lay the whole map out at once.
    labelCache = new Map();
    fitCache = new Map();
    fitOK = new Map();
    if (ready && view() === 'map' && !drilled && !canvas.classList.contains('is-flow') && (canvas.scrollWidth > viewport.clientWidth + 1 || (mode === 'fit' && canvas.offsetHeight > availH()))) refit();
    if (say) {
      // a long layer or group is cut short in its own box, so it is named in full here
      const parts = [c.layer && label('layer', c.layer), c.who && label('who', c.who)].filter(Boolean);
      const where = parts.join(tr('／', ', '));
      // entries and gaps are counted apart, as in the introduction and the grid (715 entries plus 22 gaps)
      const sg = tiles.filter((li) => li.classList.contains('is-gap') && !li.classList.contains('is-out')).length;
      const se = shown - sg;
      const zh = [se && `${se} / ${nEntries} 个条目`, sg && `${sg} / ${nGaps} 处缺口`].filter(Boolean).join('，');
      const en = [se && `${se} of ${nEntries} entries`, sg && `${sg} of ${nGaps} gaps`].filter(Boolean).join(' and ');
      status.textContent = shown === 0
        ? tr('没有符合条件的条目，可以清除条件再试。', 'No entries match. Clear the filters to try again.')
        : (shown !== total
          ? tr(`${where ? `${where}：` : ''}亮着 ${zh}。`, `${where ? `${where}: s` : 'S'}howing ${en}.`)
          : tr(`共 ${nEntries} 个条目，另有 ${nGaps} 处缺口。`, `${nEntries} entries, plus ${nGaps} gaps.`));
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
    else if (mode !== 'base') p.set('z', String(mode));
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
  // the map opens at the default size unless the address asks for another step (old numeric steps fall back to it)
  const zq = params.get('z');
  if (zq === 'fit') mode = 'fit'; else if (BIG.includes(Number(zq))) mode = Number(zq);
  let v0 = params.get('view');
  if (!v0) { try { v0 = localStorage.getItem(VIEW_KEY); } catch (e) { /* storage blocked */ } }
  if (radios.some((r) => r.value === v0)) radios.forEach((r) => { r.checked = r.value === v0; });
  if (!wide.matches && !filtered) $('.filters-wrap').open = false;
  onView();
  apply(filtered);
  ready = true;
  root.classList.add('laid'); // icons may load now, by where they really are
  const zc = params.get('zoom') && cats.find((c) => c.dataset.cat === params.get('zoom'));
  if (zc) drill(zc, false);
  sync();

  // header links: here they switch the view or turn on the gaps filter and keep the other filters
  // (followed as plain links they reload the page, which is what they still do without JavaScript)
  const stageH = $('#map-h');
  $$('.top nav a[href="#map"], .top nav a[href^="?"]').forEach((a) => a.addEventListener('click', (e) => {
    if (e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; // new tab or window
    e.preventDefault();
    const p = new URLSearchParams(a.getAttribute('href').split('#')[0]); // not a.search: "#map" resolves to this address and its query
    const v = p.get('view') || (p.has('gaps') ? view() : 'map');
    const r = radios.find((x) => x.value === v);
    if (r && !r.checked) r.click(); // the radio's own change handler does the rest
    const g = form.elements.gaps;
    if (p.has('gaps') && !g.checked) {
      g.checked = true;
      $('.filters-wrap').open = true; // the filter that is on stays in sight, as after a reload
      g.dispatchEvent(new Event('input', { bubbles: true }));
    }
    history.replaceState(null, '', location.pathname + location.search + '#map');
    stageH.focus({ preventScroll: true }); // as a followed link would: Tab goes on from the map
    $('#map').scrollIntoView({ block: 'start', behavior: motion() });
  }));

  // the link to the other language's page opens it at the same view, filters, zoom and entry
  const other = $('.top a.lang-switch');
  if (other) {
    const page = other.getAttribute('href');
    const point = () => { other.href = page + location.search + location.hash; };
    ['pointerenter', 'pointerdown', 'focus', 'click'].forEach((t) => other.addEventListener(t, point));
  }

  const fromHash = () => {
    const id = decodeURIComponent(location.hash.slice(1));
    if (!id.startsWith('e-')) return;
    const li = document.getElementById(id);
    if (li) { li.scrollIntoView({ block: 'center', inline: 'center' }); showEntry(li, li.querySelector('.tile')); }
  };
  window.addEventListener('hashchange', fromHash);
  fromHash();
})();
