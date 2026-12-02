/* Extra scene types (biology series): flow, chart, tour, qa, terms, formula, cards */
(function () {
  const { SCENES, h, E, W, H, TR, clamp } = ENGINE;
  const NS = 'http://www.w3.org/2000/svg';
  const topY = (sp) => (sp.kicker || sp.title ? 122 : 56);
  const fitW = (sp, w) => { const a = sp.actor; if (!a || a.x == null) return w; const aw = a.w || (a.h ? a.h * ENGINE.aspect(a.img) : 300); return Math.max(420, Math.min(w, 1224 - (a.x + aw + 22))); };
  const finish = (S, hold = 1.3) => { S.dur = S.cur + hold + TR; };
  const addIn = (S, parent, el, o) => { const it = S.add(el, o); parent.appendChild(el); return it; };
  const svgEl = (tag, attrs) => { const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); return e; };
  const stageSvg = (S) => {
    const svg = svgEl('svg', { width: W, height: H, viewBox: `0 0 ${W} ${H}` }); svg.style.cssText = 'position:absolute;left:0;top:0;pointer-events:none;overflow:visible';
    const defs = svgEl('defs', {}); defs.innerHTML = '<marker id="fa" markerWidth="7" markerHeight="7" refX="4.2" refY="3.5" orient="auto"><path d="M0,0 L7,3.5 L0,7 z" fill="#ffd23f"/></marker>';
    svg.appendChild(defs); S.root.appendChild(svg); return svg;
  };
  const relBox = (el, root) => { let x = 0, y = 0, e = el; while (e && e !== root) { x += e.offsetLeft; y += e.offsetTop; e = e.offsetParent; } return { x, y, w: el.offsetWidth, h: el.offsetHeight }; };

  // ───────────── flow: chain of cause → effect cards with drawn arrows ─────────────
  SCENES.flow = (sp, S) => {
    S.hdr(sp.kicker, sp.title);
    const a = sp.actor, n = sp.items.length;
    const areaW = fitW(sp, a ? (sp.w || 820) : (sp.w || 1168));
    const per = sp.per || (n <= 3 ? n : n === 4 ? 2 : n <= 6 ? 3 : 4);
    const gx = 64, gy = 52, cw = (areaW - gx * (per - 1)) / per;
    const grid = h('div', 'abs', '', { right: '56px', top: topY(sp) + 'px', width: areaW + 'px', display: 'grid', gridTemplateColumns: `repeat(${per}, ${cw}px)`, columnGap: gx + 'px', rowGap: gy + 'px', direction: 'rtl', alignItems: 'stretch' });
    S.root.appendChild(grid);
    let t = 0.5; const ts = [], cards = [];
    sp.items.forEach((it, i) => {
      const txt = typeof it === 'string' ? it : it.t;
      const c = h('div', 'card', '', { position: 'relative', padding: '12px 16px 14px', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', textAlign: 'center', gap: '6px', right: 'auto', top: 'auto' });
      c.appendChild(h('span', 'num', String(i + 1), { width: '1.5em', height: '1.5em', fontSize: '0.95em' }));
      if (it.img) { const el = ENGINE.sprite(it.img, { h: it.ih || sp.ih || 110 }); el.style.position = 'relative'; el.style.left = '0'; el.style.top = '0'; c.appendChild(el); if (el._loop) { S.sprites.push(el); S.loops.add(el._loop.name); } }
      const tx = S.txt(txt, { at: t + 0.25 }); c.appendChild(tx.el);
      addIn(S, grid, c, { kind: 'pop', at: t, dur: 0.5 }); S.cue(t, 'pop', 1, 0.85 + i * 0.05);
      ts.push(t); cards.push(c); t += tx.dur + (sp.gap == null ? 0.3 : sp.gap);
    });
    S.fit(grid, 720 - topY(sp) - 40, sp.fs || 30, 16);
    const gh = grid.offsetHeight, avail = 720 - topY(sp) - 40; if (gh < avail) grid.style.top = (topY(sp) + (avail - gh) / 2) + 'px';
    // arrows
    const svg = stageSvg(S); const arrows = [];
    const gx0 = W - 56 - areaW, gy0 = parseFloat(grid.style.top);
    for (let i = 0; i < n - 1; i++) {
      const A = relBox(cards[i], grid), B = relBox(cards[i + 1], grid);
      let d;
      if (Math.abs(A.y - B.y) < 4) { const y = gy0 + A.y + A.h / 2; d = `M${gx0 + A.x - 6},${y} L${gx0 + B.x + B.w + 10},${y}`; }
      else { const sx = gx0 + A.x + A.w / 2, sy = gy0 + A.y + A.h + 4, ex = gx0 + B.x + B.w / 2, ey = gy0 + B.y - 10, my = (sy + ey) / 2; d = `M${sx},${sy} L${sx},${my} L${ex},${my} L${ex},${ey}`; }
      const p = svgEl('path', { d, fill: 'none', stroke: '#ffd23f', 'stroke-width': 7, 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'marker-end': 'url(#fa)' });
      svg.appendChild(p); const len = p.getTotalLength(); p.style.strokeDasharray = len; p.style.strokeDashoffset = len;
      arrows.push({ p, len, t0: ts[i + 1] - 0.3 }); S.cue(ts[i + 1] - 0.3, 'swish', 0.5);
    }
    S.ups.push((lt) => arrows.forEach((ar) => { const q = clamp((lt - ar.t0) / 0.35); ar.p.style.strokeDashoffset = ar.len * (1 - E.out(q)); ar.p.style.opacity = q > 0 ? 1 : 0; }));
    if (a) ENGINE.actor(S, a);
    S.cur = t; finish(S);
  };

  // ───────────── chart: animated line / bar chart with an optional narrated side card ─────────────
  SCENES.chart = (sp, S) => {
    S.hdr(sp.kicker, sp.title);
    const side = !!(sp.text || sp.items);
    const y0 = topY(sp) + 4, bh = 720 - y0 - 46;
    const bx = sp.box || (side ? { x: 40, y: y0, w: sp.cw || 700, h: bh } : { x: 56, y: y0, w: 1168, h: bh });
    const card = h('div', 'card', '', { left: bx.x + 'px', top: bx.y + 'px', width: bx.w + 'px', height: bx.h + 'px', padding: '10px' });
    const cwid = bx.w - 20, chei = bx.h - 20;
    const svg = svgEl('svg', { width: cwid, height: chei, viewBox: `0 0 ${cwid} ${chei}` }); svg.style.cssText = 'display:block;overflow:visible;direction:ltr';
    card.appendChild(svg); S.add(card, { kind: 'pop', at: 0.35, dur: 0.6 }); S.cue(0.35, 'pop', 1);
    const m = { l: 96, r: 30, t: sp.legend ? 52 : 26, b: 82 };
    const pw = cwid - m.l - m.r, ph = chei - m.t - m.b;
    const Y = sp.y, ymin = Y.min || 0, ymax = Y.max, ystep = Y.step || (ymax - ymin) / 5;
    const sy = (v) => m.t + ph - (v - ymin) / (ymax - ymin) * ph;
    const g = svgEl('g', {}); svg.appendChild(g);
    const text = (x, y, s, o = {}) => { const e = svgEl('text', Object.assign({ x, y, 'font-family': 'Cairo', 'font-weight': 700, 'font-size': o.fs || 19, fill: o.fill || '#1d1a3a', 'text-anchor': o.anchor || 'middle' }, o.attrs || {})); e.textContent = ENGINE.dispText(s); g.appendChild(e); return e; };
    for (let v = ymin; v <= ymax + 1e-9; v += ystep) {
      const yy = sy(v); g.appendChild(svgEl('line', { x1: m.l, x2: m.l + pw, y1: yy, y2: yy, stroke: 'rgba(29,26,58,.12)', 'stroke-width': 2 }));
      text(m.l - 12, yy + 7, String(+v.toFixed(3)), { anchor: 'end', fs: 18 });
    }
    g.appendChild(svgEl('line', { x1: m.l, x2: m.l, y1: m.t - 6, y2: m.t + ph, stroke: '#1d1a3a', 'stroke-width': 3 }));
    g.appendChild(svgEl('line', { x1: m.l, x2: m.l + pw + 6, y1: m.t + ph, y2: m.t + ph, stroke: '#1d1a3a', 'stroke-width': 3 }));
    const yt = text(22, m.t + ph / 2, Y.label || '', { fs: 20, attrs: { transform: `rotate(-90 22 ${m.t + ph / 2})`, direction: 'rtl' } });
    text(m.l + pw / 2, chei - 12, sp.x.label || '', { fs: 20, attrs: { direction: 'rtl' } });
    const t0 = 0.8, dd = sp.drawDur || 2.4; const anims = [];
    if (sp.kind === 'bar') {
      const cats = sp.bars, nb = cats.length, slot = pw / nb, bw = Math.min(110, slot * 0.62);
      cats.forEach((c, i) => {
        const cx = m.l + slot * (i + 0.5), top = sy(c.v), base = sy(ymin);
        const r = svgEl('rect', { x: cx - bw / 2, y: base, width: bw, height: 0, rx: 8, fill: c.c || (i % 2 ? '#4cc9f0' : '#f72585') }); g.appendChild(r);
        text(cx, m.t + ph + 28, c.l, { fs: sp.x.fs || 18, attrs: { direction: 'rtl' } });
        const vl = text(cx, top - 10, c.vl || String(c.v), { fs: 20, fill: '#1d1a3a' }); vl.style.opacity = 0;
        const ta = t0 + i * dd / nb; anims.push({ ta, f: (q) => { const hh = (base - top) * E.out(q); r.setAttribute('y', base - hh); r.setAttribute('height', hh); vl.style.opacity = q > 0.9 ? 1 : 0; } }); S.cue(ta, 'pop', 0.7, 0.9 + i * 0.05);
      });
    } else {
      const X = sp.x, xmin = X.min || 0, xmax = X.max, sx = (v) => m.l + (v - xmin) / (xmax - xmin) * pw;
      (X.ticks || []).forEach((v) => { text(sx(v), m.t + ph + 28, String(v), { fs: 18 }); g.appendChild(svgEl('line', { x1: sx(v), x2: sx(v), y1: m.t + ph, y2: m.t + ph + 8, stroke: '#1d1a3a', 'stroke-width': 2 })); });
      (sp.marks || []).forEach((mk) => { const xx = sx(mk.x); g.appendChild(svgEl('line', { x1: xx, x2: xx, y1: m.t, y2: m.t + ph, stroke: mk.c || '#c2185b', 'stroke-width': 3, 'stroke-dasharray': '8 7' })); text(xx, m.t - 4 + (mk.dy || 0), mk.l, { fs: 20, fill: mk.c || '#c2185b' }); });
      (sp.series || []).forEach((se, si) => {
        const pts = se.pts.map(([x, y]) => [sx(x), sy(y)]);
        if (se.area) { const ar = svgEl('path', { d: 'M' + pts[0][0] + ',' + sy(ymin) + ' L' + pts.map((p) => p.join(',')).join(' L') + ' L' + pts[pts.length - 1][0] + ',' + sy(ymin) + ' Z', fill: (se.c || '#f72585') + '33' }); g.appendChild(ar); anims.push({ ta: t0, f: (q) => { ar.style.opacity = q; } }); }
        const p = svgEl('path', { d: (se.smooth ? smoothPath(pts) : 'M' + pts.map((q) => q.join(',')).join(' L')), fill: 'none', stroke: se.c || '#f72585', 'stroke-width': se.w || 6, 'stroke-linejoin': 'round', 'stroke-linecap': 'round', 'stroke-dasharray': se.dash || '' });
        g.appendChild(p); const len = p.getTotalLength(); if (!se.dash) { p.style.strokeDasharray = len; p.style.strokeDashoffset = len; }
        const ta = t0 + si * 0.4; anims.push({ ta, f: (q) => { if (se.dash) p.style.opacity = q; else p.style.strokeDashoffset = len * (1 - q); } });
        S.cue(ta, 'swish', 0.6);
        if (se.dots !== false) pts.forEach((pt, k) => {
          const c = svgEl('circle', { cx: pt[0], cy: pt[1], r: 7, fill: '#fff', stroke: se.c || '#f72585', 'stroke-width': 4 }); g.appendChild(c); c.style.opacity = 0;
          let lab = null; if (se.labels) { lab = text(pt[0], pt[1] - 16, String(se.pts[k][1]), { fs: 18, fill: se.c || '#f72585' }); lab.style.opacity = 0; }
          const tk = ta + dd * (k / Math.max(1, pts.length - 1)); anims.push({ ta: tk, f: (q) => { c.style.opacity = q > 0 ? 1 : 0; if (lab) lab.style.opacity = q > 0 ? 1 : 0; } });
        });
        if (sp.legend) { const lx = m.l + 20 + si * 260; g.appendChild(svgEl('rect', { x: lx, y: 8, width: 30, height: 10, rx: 5, fill: se.c || '#f72585' })); text(lx + 40, 20, se.name || '', { anchor: 'start', fs: 18, attrs: { direction: 'rtl' } }); }
      });
    }
    S.ups.push((lt) => anims.forEach((a) => a.f(clamp((lt - a.ta) / (sp.kind === 'bar' ? 0.6 : dd)))));
    let t = t0 + 0.4;
    if (side) {
      const sx0 = bx.x + bx.w + 24, sw = W - 56 - sx0;
      const box = h('div', 'abs', '', { left: sx0 + 'px', width: sw + 'px', top: y0 + 'px', display: 'flex', flexDirection: 'column', gap: '12px' }); S.root.appendChild(box);
      [].concat(sp.text || sp.items).forEach((x) => {
        const c = h('div', 'card', '', { position: 'relative', padding: '14px 22px', right: 'auto', top: 'auto' });
        const tx = S.txt(x, { at: t + 0.25 }); c.appendChild(tx.el); addIn(S, box, c, { kind: 'slide', at: t, dur: 0.5 }); S.cue(t, 'pop', 0.8); t += tx.dur + 0.25;
      });
      S.fit(box, bh, sp.fs || 28, 16);
      const hh = box.offsetHeight; if (hh < bh) box.style.top = (y0 + (bh - hh) / 2) + 'px';
    }
    S.cur = Math.max(t, t0 + dd + 1.0); finish(S);
  };
  function smoothPath(p) { let d = 'M' + p[0][0] + ',' + p[0][1]; for (let i = 0; i < p.length - 1; i++) { const p0 = p[Math.max(0, i - 1)], p1 = p[i], p2 = p[i + 1], p3 = p[Math.min(p.length - 1, i + 2)]; const c1 = [p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6], c2 = [p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6]; d += ` C${c1[0]},${c1[1]} ${c2[0]},${c2[1]} ${p2[0]},${p2[1]}`; } return d; }

  // ───────────── tour: numbered markers on a 3D picture, one narrated step at a time ─────────────
  SCENES.tour = (sp, S) => {
    S.hdr(sp.kicker, sp.title);
    const b = sp.box || { x: 30, y: 100, w: 640, h: 600 };
    S.sp(sp.img, { x: b.x, y: b.y, w: b.w, h: b.h }, { kind: 'zoom', at: 0.3, dur: 0.8, idle: [] }); S.cue(0.3, 'whoosh', 0.7);
    const cd = sp.card || { w: W - 56 - (b.x + b.w) - 24 };
    const svg = stageSvg(S);
    const N = sp.steps.length; let t = 1.0; const marks = [];
    sp.steps.forEach((st0, i) => {
      const st = st0.a ? Object.assign({}, st0, { p: ENGINE.anchor(sp.img, st0.a, b) }) : st0;
      if (st.p && st.d) st.p = [st.p[0] + st.d[0], st.p[1] + st.d[1]];
      const c = h('div', 'card', '', { right: '56px', width: cd.w + 'px', padding: '18px 26px', top: '0px' });
      const head = h('div', 'row', '', { gap: '12px', marginBottom: '8px', alignItems: 'center' });
      head.appendChild(h('span', 'num', String(i + 1)));
      head.appendChild(h('span', 'tag y', (i + 1) + ' / ' + N, { fontSize: '22px' }));
      if (st.h) head.appendChild(h('span', 'big', st.h, { fontSize: '34px', color: 'var(--k1)' }));
      c.appendChild(head);
      const tx = S.txt(st.t, { at: t + 0.3 }); c.appendChild(tx.el);
      const end = t + 0.3 + tx.dur + 0.25;
      S.add(c, { kind: 'slide', at: t, dur: 0.45, out: i < N - 1 ? { at: end - 0.05, dur: 0.25 } : null }); S.cue(t, 'tick', 0.9, 0.85 + (i % 6) * 0.06);
      S.fit(c, sp.maxH || 470, sp.fs || 34, 19);
      c.style.top = Math.max(topY(sp), (H - c.offsetHeight) / 2 + 26) + 'px';
      if (st.p) {
        const mk = h('div', 'abs', String(i + 1), { left: (st.p[0] - 22) + 'px', top: (st.p[1] - 22) + 'px', width: '44px', height: '44px', borderRadius: '50%', background: 'var(--acc)', color: '#2a1f00', fontFamily: 'Lalezar', fontSize: '26px', display: 'flex', alignItems: 'center', justifyContent: 'center', boxShadow: '0 0 0 5px #fff, 0 6px 12px rgba(0,0,0,.35)', zIndex: 5 });
        S.add(mk, { kind: 'spring', at: t + 0.1, dur: 0.5 });
        if (st.lab) { const lb = h('div', 'chip', st.lab, { position: 'absolute', left: (st.p[0] + (st.lo ? st.lo[0] : 28)) + 'px', top: (st.p[1] + (st.lo ? st.lo[1] : -20)) + 'px', fontSize: '22px', padding: '5px 14px 8px', zIndex: 4 }); S.add(lb, { kind: 'pop', at: t + 0.3, dur: 0.4 }); }
        marks.push({ el: mk, t0: t, t1: end, p: st.p });
      }
      t = end;
    });
    if (sp.path !== false && marks.length > 1) {
      const segs = [];
      for (let i = 0; i < marks.length - 1; i++) { const A = marks[i].p, B = marks[i + 1].p; const ln = svgEl('line', { x1: A[0], y1: A[1], x2: B[0], y2: B[1], stroke: '#ffd23f', 'stroke-width': 6, 'stroke-dasharray': '10 9', 'stroke-linecap': 'round' }); ln.style.opacity = 0; svg.appendChild(ln); segs.push({ ln, at: marks[i + 1].t0 }); }
      S.ups.push((lt) => segs.forEach((s) => { s.ln.style.opacity = lt >= s.at ? 0.9 : 0; }));
    }
    S.ups.push((lt) => marks.forEach((m) => { const on = lt >= m.t0 && lt < m.t1; m.el.style.boxShadow = on ? `0 0 0 ${5 + 7 * Math.abs(Math.sin(lt * 5))}px rgba(255,255,255,.9), 0 6px 12px rgba(0,0,0,.35)` : '0 0 0 5px #fff, 0 6px 12px rgba(0,0,0,.35)'; }));
    S.cur = t; finish(S, 1.0);
  };

  // ───────────── qa: book questions with their answers ─────────────
  SCENES.qa = (sp, S) => {
    const ttl = sp.title ? sp.title + (sp.pages > 1 ? ' (' + sp.page + '/' + sp.pages + ')' : '') : null;
    S.hdr(sp.kicker || 'حلول الأسئلة', ttl);
    const a = sp.actor; const w = fitW(sp, a ? 880 : 1168);
    const box = h('div', 'abs', '', { right: '56px', top: topY(sp) + 'px', width: w + 'px', display: 'flex', flexDirection: 'column', gap: '10px' }); S.root.appendChild(box);
    let t = 0.5;
    sp.items.forEach((it) => {
      const q = h('div', 'card dark row', '', { position: 'relative', right: 'auto', top: 'auto', padding: '10px 22px', gap: '14px', alignItems: 'center', background: 'rgba(14,10,40,.82)' });
      if (it.n) q.appendChild(h('span', 'tag y', it.n, { fontSize: '0.8em', flex: 'none', direction: 'ltr' }));
      const tq = S.txt((it.n ? '{|' + (it.nsay || 'سؤال ' + it.n) + '.} ' : '') + it.q, { at: t + 0.25 }); tq.el.style.flex = '1'; q.appendChild(tq.el);
      addIn(S, box, q, { kind: 'slide', at: t, dur: 0.45 }); S.cue(t, 'blip', 0.7); t += 0.25 + tq.dur + 0.15;
      const an = h('div', 'card', '', { position: 'relative', right: 'auto', top: 'auto', padding: '10px 24px', borderRight: '12px solid var(--acc2)' });
      addIn(S, box, an, { kind: 'pop', at: t, dur: 0.45 }); S.cue(t, 'ding', 0.45);
      [].concat(it.a).forEach((x, k) => { const ta = S.txt(x, { at: t + 0.2 }); if (k) ta.el.style.marginTop = '6px'; an.appendChild(ta.el); t += ta.dur + 0.1; });
      t += 0.45;
    });
    // answers pop when their text starts
    S.fit(box, 720 - topY(sp) - 36, sp.fs || 30, 16);
    const bh = box.offsetHeight, av = 720 - topY(sp) - 36; if (bh < av) box.style.top = (topY(sp) + (av - bh) / 2 - 6) + 'px';
    if (a) ENGINE.actor(S, a);
    S.cur = t; finish(S, 1.0);
  };

  // ───────────── terms: key vocabulary (Arabic + English) ─────────────
  SCENES.terms = (sp, S) => {
    S.hdr(sp.kicker || 'مصطلحات الوحدة', sp.title);
    const n = sp.items.length, cols = sp.cols || (n <= 4 ? 2 : 3), rows = Math.ceil(n / cols), gap = 18;
    const a = sp.actor; const areaW = fitW(sp, a ? 860 : 1168);
    const cw = (areaW - gap * (cols - 1)) / cols, ch = Math.min(150, (720 - topY(sp) - 50 - gap * (rows - 1)) / rows);
    const y0 = topY(sp) + Math.max(0, (720 - topY(sp) - 50 - (ch * rows + gap * (rows - 1))) / 2);
    let t = 0.5;
    sp.items.forEach(([ar, en], i) => {
      const r = Math.floor(i / cols), c = i % cols;
      const card = h('div', 'card', '', { right: (56 + c * (cw + gap)) + 'px', top: (y0 + r * (ch + gap)) + 'px', width: cw + 'px', height: ch + 'px', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', textAlign: 'center', padding: '6px 14px' });
      card.appendChild(h('div', 'big', ar, { fontSize: Math.min(40, ch * 0.33) + 'px', color: 'var(--k1)', lineHeight: 1.15 }));
      card.appendChild(h('div', '', en, { fontSize: Math.min(25, ch * 0.2) + 'px', direction: 'ltr', color: 'rgba(29,26,58,.65)', fontFamily: 'Cairo', marginTop: '4px' }));
      S.add(card, { kind: 'spring', at: t, dur: 0.55 }); S.cue(t, 'ding', 0.7, 0.85 + (i % 6) * 0.07);
      t += ENGINE.vo ? Math.max(0.6, S.voAdd(t + 0.1, ar + '، ' + en) + 0.15) : 0.9;
    });
    if (a) ENGINE.actor(S, a);
    S.cur = t + 0.4; finish(S, 1.0);
  };

  // ───────────── formula: big centred lines (laws, equations) ─────────────
  SCENES.formula = (sp, S) => {
    S.hdr(sp.kicker, sp.title);
    const a = sp.actor; const w = fitW(sp, a ? 860 : 1060);
    const card = h('div', 'card', '', { right: a ? '56px' : ((W - w) / 2) + 'px', top: topY(sp) + 'px', width: w + 'px', padding: '26px 36px', textAlign: 'center', background: 'linear-gradient(180deg,#ffffff,#fff6d6)', border: '5px solid var(--acc)' });
    let t = 0.8;
    sp.lines.forEach((ln, i) => {
      const tx = S.txt(ln, { at: t }); tx.el.style.cssText = 'font-family:Cairo;font-size:1em;line-height:1.55' + (i ? ';margin-top:14px;padding-top:12px;border-top:3px dashed rgba(0,0,0,.1)' : '');
      card.appendChild(tx.el); S.cue(t, i ? 'pop' : 'sparkle', 0.8); t += tx.dur + 0.3;
    });
    S.add(card, { kind: 'zoom', at: 0.35, dur: 0.7 });
    S.fit(card, 720 - topY(sp) - 40, sp.fs || 44, 20);
    card.style.top = Math.max(topY(sp), (H - card.offsetHeight) / 2 + 30) + 'px';
    if (a) ENGINE.actor(S, a);
    S.cur = t; finish(S);
  };

  // ───────────── cards: a row of pictures, each with a title and narrated text ─────────────
  SCENES.cards = (sp, S) => {
    S.hdr(sp.kicker, sp.title);
    const n = sp.items.length, cols = sp.cols || Math.min(n, 4), rows = Math.ceil(n / cols), gap = 20;
    const cw = (1168 - gap * (cols - 1)) / cols, avail = 720 - topY(sp) - 40, ch = Math.min(sp.chMax || 470, (avail - gap * (rows - 1)) / rows);
    const yC = topY(sp) + Math.max(0, (avail - (ch * rows + gap * (rows - 1))) / 2);
    let t = 0.5;
    const ih = sp.ih || Math.min(220, ch * 0.42);
    sp.items.forEach((it, i) => {
      const r = Math.floor(i / cols), c = i % cols;
      const card = h('div', 'card', '', { right: (56 + c * (cw + gap)) + 'px', top: (yC + r * (ch + gap)) + 'px', width: cw + 'px', height: ch + 'px', display: 'flex', flexDirection: 'column', alignItems: 'center', textAlign: 'center', padding: '10px 16px', gap: '4px' });
      if (it.img) { const el = ENGINE.sprite(it.img, { h: ih }); el.style.position = 'relative'; el.style.left = '0'; el.style.top = '0'; el.style.flex = 'none'; card.appendChild(el); if (el._loop) { S.sprites.push(el); S.loops.add(el._loop.name); } }
      if (it.title) card.appendChild(h('div', 'big', it.title, { fontSize: (sp.tfs || 34) + 'px', color: 'var(--k1)', lineHeight: 1.1 }));
      const dT = it.title && ENGINE.vo ? S.voAdd(t + 0.2, it.title) : 0;
      const body = h('div', '', '', { flex: '1', width: '100%', overflow: 'hidden' });
      const tx = S.txt(it.t || '', { at: t + 0.3 + dT }); body.appendChild(tx.el); card.appendChild(body);
      S.add(card, { kind: 'pop', at: t, dur: 0.55, idle: [] }); S.cue(t, 'pop', 1, 0.85 + i * 0.07);
      S.fit(tx.el, ch - (it.img ? ih : 0) - (it.title ? 52 : 0) - 30, sp.fs || 28, 15);
      t += 0.3 + dT + tx.dur + 0.3;
    });
    S.cur = t; finish(S);
  };
})();
