/* Chemistry scenes: eqn (balanced equations with state symbols), series (reactivity series), ptable (periodic table),
   struct (displayed / dot-and-cross structural formulas), molemap (mole road map), tri (formula triangle) */
(function () {
  const { SCENES, h, E, W, H, TR, clamp } = ENGINE;
  const NS = 'http://www.w3.org/2000/svg';
  const topY = (sp) => (sp.kicker || sp.title ? 122 : 56);
  const finish = (S, hold = 1.3) => { S.dur = S.cur + hold + TR; };
  const addIn = (S, parent, el, o) => { const it = S.add(el, o); parent.appendChild(el); return it; };
  const svgEl = (tag, attrs) => { const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); return e; };
  const fitW = (sp, w) => { const a = sp.actor; if (!a || a.x == null) return w; const aw = a.w || (a.h ? a.h * ENGINE.aspect(a.img) : 300); return Math.max(420, Math.min(w, 1224 - (a.x + aw + 22))); };
  const disp = (s) => ENGINE.dispText(s);

  // ───────────── species / equation markup ─────────────
  const STATE = /\((s|l|g|aq)\)$/;
  function species(txt) {
    const m = /^(\d+(?:\/\d+)?)?(.*)$/.exec(txt.trim());
    let rest = m[2], st = '';
    const sm = STATE.exec(rest); if (sm) { st = sm[0]; rest = rest.slice(0, sm.index); }
    return (m[1] ? '<b class="co">' + m[1] + '</b>' : '') + '<span class="fm">' + rest + '</span>' + (st ? '<span class="st">' + st + '</span>' : '');
  }
  function eqNode(eq, cond) {
    const row = h('div', 'eqrow', '');
    const parts = []; const [lhs, rhs] = eq.split(/\s*[→⟶]\s*/);
    lhs.split(/\s+\+\s+/).forEach((x, i) => { if (i) parts.push({ op: '+' }); parts.push({ sp: x }); });
    parts.push({ arr: true });
    if (rhs != null) rhs.split(/\s+\+\s+/).forEach((x, i) => { if (i) parts.push({ op: '+' }); parts.push({ sp: x }); });
    const els = parts.map((p) => {
      if (p.op) return h('span', 'op', '+');
      if (p.arr) { const a = h('span', 'arr', ''); if (cond) a.appendChild(h('span', 'cond', disp(cond))); a.appendChild(h('span', 'ar', '⟶')); return a; }
      return h('span', 'spc', species(p.sp));
    });
    els.forEach((e) => row.appendChild(e));
    return { row, els };
  }
  ENGINE.species = species;

  // eqn: { items: [{ eq: '2Na(s) + 2H₂O(l) → 2NaOH(aq) + H₂(g)', word: 'صوديوم + ماء ← ...', cond: 'Ni، 150 °C', say, note }], fs }
  SCENES.eqn = (sp, S) => {
    S.hdr(sp.kicker, sp.title);
    const a = sp.actor; const w = fitW(sp, a ? (sp.w || 860) : (sp.w || 1168));
    const box = h('div', 'abs', '', { right: '56px', top: topY(sp) + 'px', width: w + 'px', display: 'flex', flexDirection: 'column', gap: '14px' }); S.root.appendChild(box);
    let t = 0.5;
    sp.items.forEach((it, i) => {
      const card = h('div', 'card eqcard', '', { position: 'relative', right: 'auto', top: 'auto', padding: '12px 22px 14px' });
      if (it.word) card.appendChild(h('div', 'eqw', disp(it.word)));
      const { row, els } = eqNode(it.eq, it.cond); if (it.cond) row.classList.add('hascond'); card.appendChild(row);
      if (it.note) { const nt = S.txt(it.note, { at: 0 }); nt.el.classList.add('eqn-note'); card.appendChild(nt.el); card._note = nt; }
      addIn(S, box, card, { kind: 'slide', at: t, dur: 0.45 }); S.cue(t, 'pop', 0.8, 0.9 + i * 0.05);
      const d = ENGINE.vo ? S.voAdd(t + 0.25, it.say || it.word || it.eq) : els.length * 0.35;
      els.forEach((e, k) => { const at = t + 0.25 + (d * 0.9) * (k / Math.max(1, els.length)); S.add(e, { kind: e.classList.contains('arr') ? 'grow' : 'pop', at, dur: 0.35 }); });
      t += 0.35 + Math.max(d, 1.4);
      if (card._note) { card._note.at = t; t += card._note.dur + 0.15; }
      t += 0.2;
    });
    S.fit(box, 720 - topY(sp) - 40, sp.fs || 40, 20);
    const bh = box.offsetHeight, av = 720 - topY(sp) - 40; if (bh < av) box.style.top = (topY(sp) + (av - bh) / 2) + 'px';
    if (a) ENGINE.actor(S, a);
    S.cur = t; finish(S, 1.2);
  };

  // ───────────── series: reactivity series as a row of element tiles ─────────────
  const SERIES = [['K', 'بوتاسيوم'], ['Na', 'صوديوم'], ['Ca', 'كالسيوم'], ['Mg', 'ماغنيسيوم'], ['Al', 'ألومنيوم'], ['C', 'كربون', 1], ['Zn', 'خارصين'], ['Fe', 'حديد'], ['Sn', 'قصدير'], ['Pb', 'رصاص'], ['H', 'هيدروجين', 1], ['Cu', 'نحاس'], ['Ag', 'فضة'], ['Au', 'ذهب']];
  // { items?: [[sym, name, bracket]], read: true, bands: [{ from, to, label, c, say }], hl: [syms], text: [...] }
  SCENES.series = (sp, S) => {
    S.hdr(sp.kicker, sp.title);
    const items = sp.items || SERIES.filter((x) => !sp.only || sp.only.includes(x[0]));
    const n = items.length, gap = 6, tw = Math.min(118, (1168 - gap * (n - 1)) / n), th = sp.th || 118;
    const y0 = topY(sp) + 62;
    // activity arrow
    const bar = h('div', 'abs', '', { right: '56px', width: '1168px', top: (y0 - 50) + 'px', height: '36px', borderRadius: '18px', background: 'linear-gradient(270deg,#ff4d6d,#ffb703 55%,#8ecae6)', boxShadow: '0 4px 0 rgba(0,0,0,.2)' });
    bar.appendChild(h('div', 'big', 'الأكثر نشاطًا', { position: 'absolute', right: '16px', top: '1px', fontSize: '22px', color: '#fff' }));
    bar.appendChild(h('div', 'big', 'الأقل نشاطًا', { position: 'absolute', left: '16px', top: '1px', fontSize: '22px', color: '#1d1a3a' }));
    S.add(bar, { kind: 'wipe', at: 0.3, dur: 0.8 }); S.cue(0.3, 'whoosh', 0.6);
    const tiles = {};
    let t = 1.0;
    const intro = sp.say ? S.voAdd(0.9, sp.say) : 0; if (intro) t = 0.9 + intro + 0.2;
    items.forEach(([sym, name, br], i) => {
      const x = 56 + (n - 1 - i) * (tw + gap);
      const el = h('div', 'card', '', { right: 'auto', left: (W - x - tw) + 'px', top: y0 + 'px', width: tw + 'px', height: th + 'px', padding: '6px 2px', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: '2px',
        border: br ? '3px dashed #8a8fa8' : '0', background: br ? 'rgba(255,255,255,.72)' : '#fff' });
      el.appendChild(h('div', 'big', sym, { fontSize: Math.min(46, tw * 0.46) + 'px', color: br ? '#6b7088' : 'var(--k1)', direction: 'ltr', lineHeight: 1 }));
      el.appendChild(h('div', '', name, { fontSize: Math.min(19, tw * 0.2) + 'px', color: 'var(--ink)', fontWeight: 700, whiteSpace: 'nowrap' }));
      S.add(el, { kind: 'pop', at: t, dur: 0.35 }); S.cue(t, 'tick', 0.6, 0.8 + i * 0.03);
      tiles[sym] = el;
      t += sp.read === false ? 0.16 : Math.max(0.45, S.voAdd(t, (br ? '[' : '') + name) + 0.05);
    });
    let yb = y0 + th + 16;
    (sp.bands || []).forEach((b, k) => {
      const i0 = Math.min(b.from, b.to), i1 = Math.max(b.from, b.to);
      const xr = 56 + i0 * (tw + gap), xl = 56 + i1 * (tw + gap) + tw;
      const band = h('div', 'abs', '', { right: xr + 'px', width: (xl - xr) + 'px', top: (yb + (b.row || 0) * 54) + 'px', height: '44px', borderRadius: '12px', background: b.c || '#2ec4b6', color: '#fff', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: (b.fs || 20) + 'px', fontWeight: 800, textAlign: 'center', lineHeight: 1.05, padding: '0 6px', boxShadow: '0 4px 0 rgba(0,0,0,.18)' });
      band.innerHTML = disp(b.label);
      S.add(band, { kind: 'wipe', at: t, dur: 0.5 }); S.cue(t, 'swish', 0.6);
      t += Math.max(1.0, S.voAdd(t + 0.1, b.say || b.label) + 0.25);
    });
    if (sp.bands && sp.bands.length) yb += 54 * (1 + Math.max(0, ...sp.bands.map((b) => b.row || 0)));
    if (sp.hl) {
      const at = t;
      S.ups.push((lt) => { const q = clamp((lt - at) / 0.5); Object.entries(tiles).forEach(([s, el]) => { if (!sp.hl.includes(s)) el.style.opacity = String(1 - 0.6 * q); else el.style.boxShadow = q > 0 ? '0 0 0 4px var(--acc), 0 8px 0 rgba(0,0,0,.2)' : ''; }); });
      t += 0.6;
    }
    if (sp.text) {
      const box = h('div', 'abs', '', { right: '56px', width: '1168px', top: (yb + 4) + 'px', display: 'flex', flexDirection: 'column', gap: '10px' }); S.root.appendChild(box);
      [].concat(sp.text).forEach((x) => { const c = h('div', 'card', '', { position: 'relative', right: 'auto', top: 'auto', padding: '10px 22px' }); const tx = S.txt(x, { at: t + 0.2 }); c.appendChild(tx.el); addIn(S, box, c, { kind: 'slide', at: t, dur: 0.45 }); S.cue(t, 'pop', 0.7); t += tx.dur + 0.3; });
      S.fit(box, 720 - yb - 36, sp.fs || 30, 18);
    }
    if (sp.actor) ENGINE.actor(S, sp.actor);
    S.cur = t; finish(S, 1.2);
  };

  // ───────────── ptable: compact periodic table (periods 1-6) with highlighted sets ─────────────
  const PT = [
    'H,,,,,,,,,,,,,,,,,He', 'Li,Be,,,,,,,,,,,B,C,N,O,F,Ne', 'Na,Mg,,,,,,,,,,,Al,Si,P,S,Cl,Ar', 'K,Ca,Sc,Ti,V,Cr,Mn,Fe,Co,Ni,Cu,Zn,Ga,Ge,As,Se,Br,Kr',
    'Rb,Sr,Y,Zr,Nb,Mo,Tc,Ru,Rh,Pd,Ag,Cd,In,Sn,Sb,Te,I,Xe', 'Cs,Ba,La,Hf,Ta,W,Re,Os,Ir,Pt,Au,Hg,Tl,Pb,Bi,Po,At,Rn'].map((r) => r.split(','));
  const SETS = {
    g1: ['Li', 'Na', 'K', 'Rb', 'Cs'], g2: ['Be', 'Mg', 'Ca', 'Sr', 'Ba'], g7: ['F', 'Cl', 'Br', 'I', 'At'], g8: ['He', 'Ne', 'Ar', 'Kr', 'Xe', 'Rn'],
    tm: PT.slice(3).flatMap((r) => r.slice(2, 12)), nonmetal: ['H', 'C', 'N', 'O', 'F', 'Ne', 'P', 'S', 'Cl', 'Ar', 'Se', 'Br', 'Kr', 'I', 'Xe', 'Rn', 'He'],
  };
  const GRP = { 0: 'I', 1: 'II', 12: 'III', 13: 'IV', 14: 'V', 15: 'VI', 16: 'VII', 17: 'VIII' };
  // { groups: [{ set: 'g1' | [syms], c, label, say }], text: [...] }
  SCENES.ptable = (sp, S) => {
    S.hdr(sp.kicker, sp.title);
    const cw = 60, chh = sp.ch || 54, gap = 4, x0 = (W - (18 * cw + 17 * gap)) / 2, y0 = topY(sp) + 34;
    const cells = {};
    const g = h('div', 'abs', '', { left: '0', top: '0', width: W + 'px', height: H + 'px' }); S.root.appendChild(g);
    PT.forEach((row, r) => row.forEach((sym, c) => {
      if (!sym) return;
      const x = x0 + (17 - c) * (cw + gap) * 0 + c * (cw + gap), y = y0 + r * (chh + gap);
      const el = h('div', '', '', { position: 'absolute', left: x + 'px', top: y + 'px', width: cw + 'px', height: chh + 'px', borderRadius: '9px', background: 'rgba(255,255,255,.9)', color: '#1d1a3a', display: 'flex', alignItems: 'center', justifyContent: 'center',
        fontFamily: 'Cairo', fontWeight: 800, fontSize: '23px', direction: 'ltr', boxShadow: '0 3px 0 rgba(0,0,0,.18)', transition: 'none' });
      el.textContent = sym; g.appendChild(el); cells[sym] = el;
      S.add(el, { kind: 'pop', at: 0.3 + (r * 18 + c) * 0.006, dur: 0.3 });
    }));
    Object.entries(GRP).forEach(([c, lab]) => { const el = h('div', 'big', lab, { position: 'absolute', left: (x0 + c * (cw + gap)) + 'px', top: (y0 - 32) + 'px', width: cw + 'px', textAlign: 'center', fontSize: '20px', color: '#fff', direction: 'ltr' }); g.appendChild(el); S.add(el, { kind: 'fade', at: 0.6 }); });
    S.cue(0.3, 'whoosh', 0.6);
    let t = 1.2;
    const lay = [];
    const ly = y0 + 6 * (chh + gap) + 8;
    const legend = h('div', 'abs', '', { right: '56px', width: '1168px', top: ly + 'px', display: 'flex', gap: '12px', justifyContent: 'center', flexWrap: 'wrap' }); S.root.appendChild(legend);
    (sp.groups || []).forEach((gr, k) => {
      const set = Array.isArray(gr.set) ? gr.set : SETS[gr.set] || [];
      const at = t, col = gr.c || '#ffb703';
      lay.push({ set, at, col });
      if (gr.label && gr.float) {
        const els = set.map((s) => cells[s]).filter(Boolean);
        const xs = els.map((e) => parseFloat(e.style.left)), ys = els.map((e) => parseFloat(e.style.top));
        const cx = (Math.min(...xs) + Math.max(...xs) + cw) / 2, top = gr.below ? Math.max(...ys) + chh + 8 : Math.min(...ys) - 44;
        const lab = h('div', 'chip', disp(gr.label), { position: 'absolute', left: (cx - 200) + 'px', width: '400px', textAlign: 'center', top: (gr.y != null ? gr.y : top) + 'px', fontSize: (gr.fs || 22) + 'px', background: col, color: '#1d1a3a', padding: '4px 14px 7px' });
        lab.style.width = 'fit-content'; lab.style.left = cx + 'px'; lab.style.transform = 'translateX(-50%)'; lab.style.marginLeft = '0';
        g.appendChild(lab); S.add(lab, { kind: 'fade', at: at + 0.3, dur: 0.4 });
      }
      if (gr.label && !gr.float) {
        const chip = h('div', 'chip', disp(gr.label), { fontSize: (gr.fs || 24) + 'px', background: col, color: '#1d1a3a', padding: '4px 16px 7px' });
        legend.appendChild(chip); S.add(chip, { kind: 'pop', at: at + 0.2, dur: 0.4 });
      }
      S.cue(at, 'pop', 0.8);
      t += Math.max(1.2, S.voAdd(at + 0.1, gr.say || gr.label || '') + 0.3);
    });
    S.ups.push((lt) => lay.forEach((l) => { const q = clamp((lt - l.at) / 0.4); l.set.forEach((s) => { const el = cells[s]; if (!el) return; if (q > 0) { el.style.background = l.col; el.style.transform = `translateY(${-4 * Math.sin(q * Math.PI)}px)`; } }); }));
    if (sp.text) {
      const yb = ly + ((sp.groups || []).some((g) => g.label && !g.float) ? 56 : 6);
      const box = h('div', 'abs', '', { right: '56px', width: '1168px', top: yb + 'px', display: 'flex', flexDirection: 'column', gap: '8px' }); S.root.appendChild(box);
      [].concat(sp.text).forEach((x) => { const c = h('div', 'card', '', { position: 'relative', right: 'auto', top: 'auto', padding: '8px 22px' }); const tx = S.txt(x, { at: t + 0.2 }); c.appendChild(tx.el); addIn(S, box, c, { kind: 'slide', at: t, dur: 0.45 }); t += tx.dur + 0.3; });
      S.fit(box, 720 - yb - 30, sp.fs || 28, 18);
    }
    S.cur = t; finish(S, 1.2);
  };

  // ───────────── struct: displayed formulas drawn from a compact spec ─────────────
  // mol: { c: 3, db: 1 (double bond after carbon 1), oh: true (OH on the last carbon), br: [1, 2], dots: true (dot-and-cross) }
  const ACOL = { C: '#1d1a3a', H: '#5b6b8c', O: '#d62828', Br: '#9c4a1a' };
  function drawMol(m, scale = 1) {
    const n = m.c, sx = 104, atoms = [], bonds = [];
    const cx = (i) => i * sx;
    for (let i = 0; i < n; i++) atoms.push({ e: 'C', x: cx(i), y: 0 });
    const dbl = new Set([].concat(m.db || []));
    for (let i = 0; i < n - 1; i++) bonds.push({ a: i, b: i + 1, o: dbl.has(i + 1) ? 2 : 1 });
    const add = (e, x, y, to, o = 1) => { atoms.push({ e, x, y }); bonds.push({ a: to, b: atoms.length - 1, o }); return atoms.length - 1; };
    for (let i = 0; i < n; i++) {
      let used = (i > 0 ? (dbl.has(i) ? 2 : 1) : 0) + (i < n - 1 ? (dbl.has(i + 1) ? 2 : 1) : 0);
      const slots = [[0, -1], [0, 1]]; if (i === 0) slots.push([-1, 0]); if (i === n - 1) slots.push([1, 0]); if (n === 1) slots.splice(2, 1, [-1, 0], [1, 0]);
      const subs = [];
      if ((m.br || []).includes(i + 1)) subs.push('Br');
      if (m.oh && i === n - 1) subs.push('OH');
      let free = 4 - used;
      const order = subs.includes('OH') ? [[1, 0], [0, -1], [0, 1], [-1, 0]] : slots;
      const cand = order.filter((s) => slots.some((q) => q[0] === s[0] && q[1] === s[1]));
      for (const [dx, dy] of cand) {
        if (free <= 0) break;
        let e = 'H';
        if (subs.includes('OH') && dx === 1) { e = 'O'; subs.splice(subs.indexOf('OH'), 1); const o = add('O', cx(i) + sx * 0.8, 0, i); add('H', cx(i) + sx * 1.6, 0, o); free--; continue; }
        if (subs.includes('Br') && dy === -1) { e = 'Br'; subs.splice(subs.indexOf('Br'), 1); }
        add(e, cx(i) + dx * sx * 0.8, dy * sx * 0.8, i); free--;
      }
    }
    const xs = atoms.map((a) => a.x), ys = atoms.map((a) => a.y), pad = 34;
    const minx = Math.min(...xs) - pad, maxx = Math.max(...xs) + pad, miny = Math.min(...ys) - pad, maxy = Math.max(...ys) + pad;
    const svg = svgEl('svg', { viewBox: `${minx} ${miny} ${maxx - minx} ${maxy - miny}`, width: (maxx - minx) * scale, height: (maxy - miny) * scale }); svg.style.overflow = 'visible'; svg.style.direction = 'ltr';
    const parts = [];
    bonds.forEach((bd) => {
      const A = atoms[bd.a], B = atoms[bd.b], dx = B.x - A.x, dy = B.y - A.y, L = Math.hypot(dx, dy), ux = dx / L, uy = dy / L, sh = 22;
      const x1 = A.x + ux * sh, y1 = A.y + uy * sh, x2 = B.x - ux * sh, y2 = B.y - uy * sh;
      const g = svgEl('g', {}); svg.appendChild(g);
      if (m.dots) {
        const mx = (A.x + B.x) / 2, my = (A.y + B.y) / 2, nx = -uy, ny = ux;
        for (let k = 0; k < bd.o; k++) {
          const off = (k - (bd.o - 1) / 2) * 16;
          const px = mx + nx * off, py = my + ny * off;
          g.appendChild(svgEl('circle', { cx: px - ux * 7, cy: py - uy * 7, r: 5, fill: '#1d1a3a' }));
          const cxx = px + ux * 7, cyy = py + uy * 7;
          g.appendChild(svgEl('path', { d: `M${cxx - 5},${cyy - 5} L${cxx + 5},${cyy + 5} M${cxx + 5},${cyy - 5} L${cxx - 5},${cyy + 5}`, stroke: '#d62828', 'stroke-width': 3, 'stroke-linecap': 'round' }));
        }
      } else {
        for (let k = 0; k < bd.o; k++) {
          const off = (k - (bd.o - 1) / 2) * 11, nx = -uy * off, ny = ux * off;
          g.appendChild(svgEl('line', { x1: x1 + nx, y1: y1 + ny, x2: x2 + nx, y2: y2 + ny, stroke: bd.o === 2 ? '#e85d04' : '#1d1a3a', 'stroke-width': 5, 'stroke-linecap': 'round' }));
        }
      }
      parts.push({ g, kind: 'b', d: Math.max(A.x, B.x) });
    });
    atoms.forEach((a) => {
      const g = svgEl('g', {}); svg.appendChild(g);
      const t = svgEl('text', { x: a.x, y: a.y + 13, 'text-anchor': 'middle', 'font-family': 'Cairo', 'font-weight': 800, 'font-size': a.e === 'C' ? 40 : 36, fill: ACOL[a.e] || '#1d1a3a' }); t.textContent = a.e; g.appendChild(t);
      parts.push({ g, kind: 'a', d: a.x });
    });
    return { svg, parts, w: (maxx - minx) * scale, h: (maxy - miny) * scale };
  }
  // { mols: [{ name, f: 'C₂H₄', m: { c: 2, db: 1 }, say }], cols, scale, text }
  SCENES.struct = (sp, S) => {
    S.hdr(sp.kicker, sp.title);
    const ms = sp.mols, cols = sp.cols || ms.length, rows = Math.ceil(ms.length / cols), gap = 18;
    const areaH = 720 - topY(sp) - 40 - (sp.text ? (sp.textH || 120) : 0);
    const cw = (1168 - gap * (cols - 1)) / cols, ch = Math.min(sp.ch || 400, (areaH - gap * (rows - 1)) / rows), oy = Math.max(0, (areaH - (ch * rows + gap * (rows - 1))) / 2);
    let t = 0.5;
    ms.forEach((mo, i) => {
      const r = Math.floor(i / cols), c = i % cols;
      const card = h('div', 'card', '', { right: (56 + c * (cw + gap)) + 'px', top: (topY(sp) + oy + r * (ch + gap)) + 'px', width: cw + 'px', height: ch + 'px', padding: '8px 12px', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'space-between' });
      const head = h('div', '', '', { display: 'flex', gap: '14px', alignItems: 'baseline', justifyContent: 'center' });
      head.appendChild(h('div', 'big', disp(mo.name), { fontSize: (sp.nfs || 32) + 'px', color: 'var(--k1)' }));
      if (mo.f) head.appendChild(h('div', 'big', mo.f, { fontSize: (sp.nfs || 32) * 0.9 + 'px', color: 'var(--k2)', direction: 'ltr' }));
      card.appendChild(head);
      const d = drawMol(mo.m, 1);
      const avW = cw - 30, avH = ch - 70 - (mo.note ? 40 : 0), sc = Math.min(sp.scale || 1.5, avW / d.w, avH / d.h);
      d.svg.setAttribute('width', d.w * sc); d.svg.setAttribute('height', d.h * sc);
      const hold = h('div', '', '', { flex: '1', display: 'flex', alignItems: 'center', justifyContent: 'center' }); hold.appendChild(d.svg); card.appendChild(hold);
      if (mo.note) card.appendChild(h('div', '', disp(mo.note), { fontSize: '22px', color: 'rgba(29,26,58,.75)', textAlign: 'center' }));
      S.root.appendChild(card); S.add(card, { kind: 'pop', at: t, dur: 0.45 }); S.cue(t, 'pop', 0.8);
      const dd = ENGINE.vo ? S.voAdd(t + 0.25, mo.say || mo.name) : 1.2;
      const span = Math.max(1.2, dd), maxd = Math.max(...d.parts.map((p) => p.d)), mind = Math.min(...d.parts.map((p) => p.d));
      d.parts.forEach((p) => { const k = (p.d - mind) / Math.max(1, maxd - mind); S.add(p.g, { kind: p.kind === 'a' ? 'pop' : 'fade', at: t + 0.35 + k * span * 0.7, dur: 0.3 }); });
      t += 0.35 + span + 0.3;
    });
    if (sp.text) {
      const yb = topY(sp) + areaH + 10;
      const box = h('div', 'abs', '', { right: '56px', width: '1168px', top: yb + 'px', display: 'flex', flexDirection: 'column', gap: '8px' }); S.root.appendChild(box);
      [].concat(sp.text).forEach((x) => { const c = h('div', 'card', '', { position: 'relative', right: 'auto', top: 'auto', padding: '8px 22px' }); const tx = S.txt(x, { at: t + 0.2 }); c.appendChild(tx.el); addIn(S, box, c, { kind: 'slide', at: t, dur: 0.45 }); t += tx.dur + 0.3; });
      S.fit(box, 720 - yb - 30, sp.fs || 28, 18);
    }
    S.cur = t; finish(S, 1.2);
  };

  // ───────────── molemap: the road map of every quantitative problem ─────────────
  SCENES.molemap = (sp, S) => {
    S.hdr(sp.kicker || 'خريطة المول', sp.title || 'كل المسائل تمر بالمولات');
    const svg = svgEl('svg', { width: W, height: H, viewBox: `0 0 ${W} ${H}` }); svg.style.cssText = 'position:absolute;left:0;top:0;overflow:visible'; S.root.appendChild(svg);
    const INS = sp.ins || [['الكتلة (g)', '÷ M'], ['حجم الغاز (L)', '÷ 24'], ['محلول: c و V (L)', 'c × V']];
    const OUTS = sp.outs || [['الكتلة (g)', '× M'], ['حجم الغاز (L)', '× 24'], ['التركيز (mol/L)', '÷ V']];
    const ys = [235, 395, 555], BW = 230, rx = W - 56 - BW, lx = 56;
    const n1 = [W - 430, 395], n2 = [430, 395], RAD = 85;
    let t = 0.5;
    const box = (x, y, txt, col) => { const e = h('div', 'card', '', { position: 'absolute', left: x + 'px', top: (y - 42) + 'px', width: BW + 'px', height: '84px', right: 'auto', display: 'flex', alignItems: 'center', justifyContent: 'center', textAlign: 'center', fontSize: '25px', fontWeight: 800, color: col, padding: '4px 10px', lineHeight: 1.15 }); e.innerHTML = disp(txt); S.root.appendChild(e); return e; };
    const circ = (x, y, txt, col) => { const e = h('div', '', '', { position: 'absolute', left: (x - RAD) + 'px', top: (y - RAD) + 'px', width: 2 * RAD + 'px', height: 2 * RAD + 'px', borderRadius: '50%', background: col, color: '#fff', display: 'flex', alignItems: 'center', justifyContent: 'center', textAlign: 'center', fontSize: '30px', fontWeight: 900, lineHeight: 1.15, boxShadow: '0 8px 0 rgba(0,0,0,.22)', padding: '10px' }); e.innerHTML = txt; S.root.appendChild(e); return e; };
    const arrow = (x1, y1, x2, y2, lab, col) => {
      const g = svgEl('g', {}); svg.appendChild(g);
      const L = svgEl('line', { x1, y1, x2, y2, stroke: col, 'stroke-width': 7, 'stroke-linecap': 'round' }); g.appendChild(L);
      const a = Math.atan2(y2 - y1, x2 - x1); const hx = x2, hy = y2;
      g.appendChild(svgEl('path', { d: `M${hx},${hy} L${hx - 22 * Math.cos(a - 0.45)},${hy - 22 * Math.sin(a - 0.45)} L${hx - 22 * Math.cos(a + 0.45)},${hy - 22 * Math.sin(a + 0.45)} Z`, fill: col }));
      const tx = svgEl('text', { x: (x1 + x2) / 2, y: (y1 + y2) / 2 - (Math.abs(y2 - y1) < 4 ? 24 : 12), 'text-anchor': 'middle', 'font-family': 'Cairo', 'font-weight': 900, 'font-size': 28, fill: col, stroke: '#fff', 'stroke-width': 6, 'paint-order': 'stroke', direction: 'ltr' }); tx.textContent = lab; g.appendChild(tx);
      return g;
    };
    const say = sp.say || ['من اليمين، ثلاثة مداخل حسب شكل المعطى: كتلة، أو حجم غاز، أو محلول.', 'نحوّل المعطى إلى مولات: الكتلة مقسومة على الكتلة المولية، أو الحجم مقسومًا على أربعة وعشرين، أو التركيز ضرب الحجم باللتر.',
      'ثم نستخدم نسبة المعادلة الموزونة لإيجاد مولات المطلوب.', 'ثم نحوّل إلى الشكل المطلوب: الكتلة تساوي المولات ضرب الكتلة المولية، والحجم يساوي المولات ضرب أربعة وعشرين، والتركيز يساوي المولات مقسومة على الحجم.'];
    INS.forEach(([txt, op], i) => { const b = box(rx, ys[i], txt, 'var(--k1)'); S.add(b, { kind: 'pop', at: t + i * 0.25, dur: 0.4 }); });
    S.cue(t, 'pop', 0.8); t += Math.max(2.2, S.voAdd(t, say[0]) + 0.2);
    INS.forEach(([txt, op], i) => { const a0 = Math.atan2(ys[i] - n1[1], rx - n1[0]); const g = arrow(rx - 8, ys[i], n1[0] + (RAD + 8) * Math.cos(a0), n1[1] + (RAD + 8) * Math.sin(a0), op, '#e85d04'); S.add(g, { kind: 'fade', at: t + i * 0.3, dur: 0.4 }); });
    const c1 = circ(n1[0], n1[1], 'مولات<br>المعطى', 'var(--k1)'); S.add(c1, { kind: 'spring', at: t + 0.2, dur: 0.6 }); S.cue(t, 'whoosh', 0.6);
    t += Math.max(2.5, S.voAdd(t, say[1]) + 0.2);
    const gm = arrow(n1[0] - RAD - 10, n1[1], n2[0] + RAD + 10, n2[1], 'نسبة المعادلة', '#7b2cbf'); S.add(gm, { kind: 'fade', at: t, dur: 0.5 });
    const c2 = circ(n2[0], n2[1], 'مولات<br>المطلوب', 'var(--k2)'); S.add(c2, { kind: 'spring', at: t + 0.4, dur: 0.6 }); S.cue(t, 'pop', 0.9);
    t += Math.max(2.0, S.voAdd(t, say[2]) + 0.2);
    OUTS.forEach(([txt, op], i) => { const b = box(lx, ys[i], txt, 'var(--k2)'); S.add(b, { kind: 'pop', at: t + i * 0.3, dur: 0.4 }); const a0 = Math.atan2(ys[i] - n2[1], lx + BW - n2[0]); const g = arrow(n2[0] + (RAD + 8) * Math.cos(a0), n2[1] + (RAD + 8) * Math.sin(a0), lx + BW + 10, ys[i], op, '#2a9d8f'); S.add(g, { kind: 'fade', at: t + i * 0.3, dur: 0.4 }); });
    t += Math.max(3, S.voAdd(t, say[3]) + 0.3);
    if (sp.tip) { const tip = h('div', 'chip', disp(sp.tip).replace(/\*/g, ''), { position: 'absolute', left: '50%', transform: 'translateX(-50%)', bottom: '46px', fontSize: '26px', width: 'max-content', maxWidth: '1100px' }); S.root.appendChild(tip); S.add(tip, { kind: 'fade', at: t, dur: 0.5 }); t += Math.max(1.5, S.voAdd(t, sp.tip) + 0.3); }
    S.cur = t; finish(S, 1.5);
  };

  // ───────────── tri: formula triangle (cover the quantity you want) ─────────────
  // { top: 'm', l: 'n', r: 'M', names: { m: 'الكتلة', n: 'المولات', M: 'الكتلة المولية' }, laws: ['...'] }
  SCENES.tri = (sp, S) => {
    S.hdr(sp.kicker, sp.title);
    const cx = 330, cy = 430, R = 250;
    const svg = svgEl('svg', { width: W, height: H, viewBox: `0 0 ${W} ${H}` }); svg.style.cssText = 'position:absolute;left:0;top:0;overflow:visible'; S.root.appendChild(svg);
    const p1 = [cx, cy - R * 0.95], p2 = [cx - R, cy + R * 0.75], p3 = [cx + R, cy + R * 0.75], ym = cy + R * 0.02;
    const tri = svgEl('path', { d: `M${p1} L${p2} L${p3} Z`, fill: '#fff', stroke: 'var(--k1)', 'stroke-width': 8, 'stroke-linejoin': 'round' }); svg.appendChild(tri);
    const hl = svgEl('line', { x1: cx - R * 0.53, y1: ym, x2: cx + R * 0.53, y2: ym, stroke: 'var(--k1)', 'stroke-width': 6 }); svg.appendChild(hl);
    const vl = svgEl('line', { x1: cx, y1: ym, x2: cx, y2: p2[1], stroke: 'var(--k1)', 'stroke-width': 6 }); svg.appendChild(vl);
    const lab = (x, y, s, nm, col) => { const g = svgEl('g', {}); const t = svgEl('text', { x, y, 'text-anchor': 'middle', 'font-family': 'Cairo', 'font-weight': 900, 'font-size': 64, fill: col }); t.textContent = s; g.appendChild(t); const t2 = svgEl('text', { x, y: y + 36, 'text-anchor': 'middle', 'font-family': 'Cairo', 'font-weight': 700, 'font-size': 22, fill: '#555' }); t2.textContent = nm; g.appendChild(t2); svg.appendChild(g); return g; };
    const nm = sp.names || {};
    const gT = lab(cx, cy - R * 0.28, sp.top, nm[sp.top] || '', '#d62828'), gL = lab(cx - R * 0.42, cy + R * 0.48, sp.l, nm[sp.l] || '', '#2a6fdb'), gR = lab(cx + R * 0.42, cy + R * 0.48, sp.r, nm[sp.r] || '', '#2a9d8f');
    const x = svgEl('text', { x: cx, y: cy + R * 0.5, 'text-anchor': 'middle', 'font-family': 'Cairo', 'font-weight': 900, 'font-size': 44, fill: '#1d1a3a' }); x.textContent = '×'; svg.appendChild(x);
    S.add(tri, { kind: 'pop', at: 0.4, dur: 0.6 }); [hl, vl, x].forEach((e) => S.add(e, { kind: 'fade', at: 0.8 }));
    let t = 0.9;
    [gT, gL, gR].forEach((g, i) => { S.add(g, { kind: 'pop', at: t, dur: 0.35 }); S.cue(t, 'pop', 0.7); t += 0.35; });
    if (sp.say) t += S.voAdd(0.9, sp.say);
    t += 0.3;
    const box = h('div', 'abs', '', { right: '56px', top: (topY(sp) + 10) + 'px', width: '600px', display: 'flex', flexDirection: 'column', gap: '12px' }); S.root.appendChild(box);
    (sp.laws || []).forEach((l) => { const c = h('div', 'card', '', { position: 'relative', right: 'auto', top: 'auto', padding: '12px 22px', textAlign: 'center' }); const tx = S.txt(l, { at: t + 0.2 }); c.appendChild(tx.el); addIn(S, box, c, { kind: 'slide', at: t, dur: 0.45 }); S.cue(t, 'tick', 0.7); t += tx.dur + 0.3; });
    S.fit(box, 720 - topY(sp) - 40, sp.fs || 38, 20);
    const bh = box.offsetHeight, av = 720 - topY(sp) - 40; if (bh < av) box.style.top = (topY(sp) + (av - bh) / 2) + 'px';
    S.cur = t; finish(S, 1.3);
  };
})();
