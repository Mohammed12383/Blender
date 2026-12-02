/* Physics scenes: symbols (circuit symbols), circuit (series / parallel with moving charge), vectors (force arrows on a picture), solve (worked example) */
(function () {
  const { SCENES, h, E, W, H, TR, clamp } = ENGINE;
  const NS = 'http://www.w3.org/2000/svg';
  const topY = (sp) => (sp.kicker || sp.title ? 122 : 56);
  const finish = (S, hold = 1.3) => { S.dur = S.cur + hold + TR; };
  const addIn = (S, parent, el, o) => { const it = S.add(el, o); parent.appendChild(el); return it; };
  const svgEl = (tag, attrs) => { const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); return e; };

  // ───────────── circuit symbols, drawn in a 160 x 80 box (wire along y = 40) ─────────────
  const INK = '#1d1a3a';
  function zig(g, x0, x1, y, amp = 10, n = 6) { let d = `M${x0},${y}`; const st = (x1 - x0) / n; for (let i = 0; i < n; i++) d += ` L${x0 + st * (i + 0.5)},${y + (i % 2 ? amp : -amp)}`; d += ` L${x1},${y}`; g.appendChild(svgEl('path', { d, fill: 'none', stroke: INK, 'stroke-width': 4, 'stroke-linejoin': 'round' })); }
  function line(g, x1, y1, x2, y2, w = 4, c = INK, extra = {}) { g.appendChild(svgEl('line', Object.assign({ x1, y1, x2, y2, stroke: c, 'stroke-width': w, 'stroke-linecap': 'round' }, extra))); }
  function arrowHead(g, x, y, ang, c = INK, s = 10) { const a = ang * Math.PI / 180; const p = (dx, dy) => [x + dx * Math.cos(a) - dy * Math.sin(a), y + dx * Math.sin(a) + dy * Math.cos(a)]; const [p1, p2] = [p(-s, -s * 0.6), p(-s, s * 0.6)]; g.appendChild(svgEl('path', { d: `M${x},${y} L${p1[0]},${p1[1]} L${p2[0]},${p2[1]} Z`, fill: c })); }
  const SYM = {
    wire: (g) => line(g, 0, 40, 160, 40),
    cell: (g) => { line(g, 0, 40, 72, 40); line(g, 72, 14, 72, 66, 4); line(g, 88, 27, 88, 53, 9); line(g, 88, 40, 160, 40); },
    battery: (g) => { line(g, 0, 40, 44, 40); line(g, 44, 14, 44, 66); line(g, 58, 27, 58, 53, 9); line(g, 60, 40, 100, 40, 3, INK, { 'stroke-dasharray': '6 6' }); line(g, 102, 14, 102, 66); line(g, 116, 27, 116, 53, 9); line(g, 116, 40, 160, 40); },
    source: (g) => { line(g, 0, 40, 58, 40); g.appendChild(svgEl('circle', { cx: 64, cy: 40, r: 6, fill: '#fff', stroke: INK, 'stroke-width': 4 })); g.appendChild(svgEl('circle', { cx: 96, cy: 40, r: 6, fill: '#fff', stroke: INK, 'stroke-width': 4 })); line(g, 102, 40, 160, 40); },
    junction: (g) => { line(g, 0, 40, 160, 40); line(g, 80, 4, 80, 40); g.appendChild(svgEl('circle', { cx: 80, cy: 40, r: 7, fill: INK })); },
    lamp: (g) => { line(g, 0, 40, 56, 40); g.appendChild(svgEl('circle', { cx: 80, cy: 40, r: 24, fill: '#fff8d6', stroke: INK, 'stroke-width': 4 })); line(g, 63, 23, 97, 57); line(g, 97, 23, 63, 57); line(g, 104, 40, 160, 40); },
    meter: (g, ch) => { line(g, 0, 40, 56, 40); g.appendChild(svgEl('circle', { cx: 80, cy: 40, r: 24, fill: '#fff', stroke: INK, 'stroke-width': 4 })); const t = svgEl('text', { x: 80, y: 51, 'text-anchor': 'middle', 'font-family': 'Cairo', 'font-weight': 800, 'font-size': 30, fill: INK }); t.textContent = ch; g.appendChild(t); line(g, 104, 40, 160, 40); },
    ammeter: (g) => SYM.meter(g, 'A'), voltmeter: (g) => SYM.meter(g, 'V'),
    switch_open: (g) => { line(g, 0, 40, 56, 40); g.appendChild(svgEl('circle', { cx: 58, cy: 40, r: 4, fill: INK })); line(g, 58, 40, 104, 18); line(g, 104, 40, 160, 40); },
    switch_closed: (g) => { line(g, 0, 40, 160, 40); g.appendChild(svgEl('circle', { cx: 58, cy: 40, r: 4, fill: INK })); line(g, 100, 40, 104, 32); },
    resistor: (g) => { line(g, 0, 40, 40, 40); zig(g, 40, 120, 40); line(g, 120, 40, 160, 40); },
    variable: (g) => { SYM.resistor(g); line(g, 52, 66, 108, 12, 3.5); arrowHead(g, 110, 10, -44); },
    thermistor: (g) => { SYM.resistor(g); line(g, 40, 64, 56, 64, 3.5); line(g, 56, 64, 108, 14, 3.5); },
    ldr: (g) => { line(g, 0, 40, 46, 40); g.appendChild(svgEl('circle', { cx: 80, cy: 40, r: 32, fill: '#fff', stroke: INK, 'stroke-width': 4 })); zig(g, 58, 102, 40, 8, 5); line(g, 102, 40, 112, 40); line(g, 114, 40, 160, 40); line(g, 30, 0, 50, 16, 3); arrowHead(g, 52, 18, 40); line(g, 44, -4, 64, 12, 3); arrowHead(g, 66, 14, 40); },
    fuse: (g) => { line(g, 0, 40, 160, 40); g.appendChild(svgEl('rect', { x: 50, y: 28, width: 60, height: 24, fill: 'none', stroke: INK, 'stroke-width': 4 })); },
  };
  ENGINE.SYM = SYM;
  function symbolSvg(name, w = 160, hgt = 80, pad = 12) {
    const svg = svgEl('svg', { width: w, height: hgt, viewBox: `${-pad} ${-pad} ${160 + 2 * pad} ${80 + 2 * pad}` }); svg.style.overflow = 'visible';
    const g = svgEl('g', {}); svg.appendChild(g); (SYM[name] || SYM.wire)(g); return svg;
  }

  // ───────────── symbols: grid of circuit-symbol cards ─────────────
  SCENES.symbols = (sp, S) => {
    S.hdr(sp.kicker, sp.title);
    const n = sp.items.length, cols = sp.cols || 4, rows = Math.ceil(n / cols), gap = 18;
    const cw = (1168 - gap * (cols - 1)) / cols, ch = Math.min(200, (720 - topY(sp) - 40 - gap * (rows - 1)) / rows);
    const y0 = topY(sp) + Math.max(0, (720 - topY(sp) - 40 - (ch * rows + gap * (rows - 1))) / 2);
    let t = 0.5;
    sp.items.forEach((it, i) => {
      const r = Math.floor(i / cols), c = i % cols;
      const card = h('div', 'card', '', { right: (56 + c * (cw + gap)) + 'px', top: (y0 + r * (ch + gap)) + 'px', width: cw + 'px', height: ch + 'px', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', padding: '8px 10px', gap: '6px' });
      const sv = symbolSvg(it.sym, Math.min(cw - 40, 200), Math.min(ch * 0.5, 100)); card.appendChild(sv);
      card.appendChild(h('div', 'big', it.name, { fontSize: (sp.fs || 30) + 'px', color: 'var(--k1)', textAlign: 'center', lineHeight: 1.1 }));
      S.add(card, { kind: 'pop', at: t, dur: 0.5 }); S.cue(t, 'pop', 0.9, 0.85 + (i % 6) * 0.05);
      t += ENGINE.vo ? Math.max(0.7, S.voAdd(t + 0.1, it.say || it.name) + 0.2) : 1.0;
    });
    S.cur = t + 0.3; finish(S, 1.0);
  };

  // ───────────── circuit: series / parallel diagram with moving charge and a narrated side card ─────────────
  SCENES.circuit = (sp, S) => {
    S.hdr(sp.kicker, sp.title);
    const side = !!(sp.text || sp.items);
    const y0 = topY(sp) + 4, bh = 720 - y0 - 46, bw = side ? (sp.cw || 640) : 1168;
    const card = h('div', 'card', '', { left: (side ? 40 : 56) + 'px', top: y0 + 'px', width: bw + 'px', height: bh + 'px', padding: '0' });
    const svg = svgEl('svg', { width: bw, height: bh, viewBox: `0 0 ${bw} ${bh}` }); svg.style.cssText = 'display:block;overflow:visible;direction:ltr'; card.appendChild(svg);
    S.add(card, { kind: 'pop', at: 0.35, dur: 0.6 }); S.cue(0.35, 'pop', 1);
    const g = svgEl('g', {}); svg.appendChild(g);
    const mx = 70, my = 60, L = mx, R = bw - mx, T = my, B = bh - my - 10;
    const sc = sp.scale || 1.3, hw = 80 * sc;
    const place = (name, cx, cy, rot = 0, lab = null, labDy = -46) => {
      const sg = svgEl('g', { transform: `translate(${cx},${cy}) scale(${sc}) rotate(${rot}) translate(-80,-40)` }); (SYM[name] || SYM.wire)(sg); g.appendChild(sg); labDy *= sc;
      if (lab) { const t = svgEl('text', { x: cx, y: cy + labDy, 'text-anchor': 'middle', 'font-family': 'Cairo', 'font-weight': 800, 'font-size': 24, fill: '#c2185b' }); t.textContent = ENGINE.dispText(lab).replace(/\$/g, ''); g.appendChild(t); }
    };
    const path = [];
    const cellX = (L + R) / 2;
    if (sp.kind === 'parallel') {
      const br = sp.parts.length, top = T, bot = B - 60, gapY = br > 1 ? (bot - top) / (br - 1) : 0, xl = L + 60, xr = R - 60;
      // bottom: cell between the outer verticals
      line(g, L, B, cellX - hw, B); line(g, cellX + hw, B, R, B); place(sp.source || 'cell', cellX, B, 0, sp.sourceLab, 52);
      line(g, L, B, L, (top + bot) / 2); line(g, R, B, R, (top + bot) / 2);
      line(g, L, (top + bot) / 2, xl, (top + bot) / 2); line(g, R, (top + bot) / 2, xr, (top + bot) / 2);
      line(g, xl, top, xl, bot); line(g, xr, top, xr, bot);
      [[xl, 'X'], [xr, 'Y']].forEach(([x, ch]) => { g.appendChild(svgEl('circle', { cx: x, cy: (top + bot) / 2, r: 8, fill: INK })); const t = svgEl('text', { x: x + (ch === 'X' ? -26 : 26), y: (top + bot) / 2 + 9, 'text-anchor': 'middle', 'font-family': 'Cairo', 'font-weight': 800, 'font-size': 24, fill: INK }); t.textContent = ch; g.appendChild(t); });
      sp.parts.forEach((p, i) => { const y = top + i * gapY, cx = (xl + xr) / 2; line(g, xl, y, cx - hw, y); line(g, cx + hw, y, xr, y); place(p.sym || p, cx, y, 0, p.lab); path.push({ pts: [[R, B], [R, (top + bot) / 2], [xr, (top + bot) / 2], [xr, y], [xl, y], [xl, (top + bot) / 2], [L, (top + bot) / 2], [L, B], [cellX + hw, B]], br: i }); });
    } else {
      const n = sp.parts.length, span = R - L, step = span / n;
      line(g, L, T, L, B); line(g, R, T, R, B); line(g, L, B, cellX - hw, B); line(g, cellX + hw, B, R, B); place(sp.source || 'cell', cellX, B, 0, sp.sourceLab, 52);
      sp.parts.forEach((p, i) => { const cx = L + step * (i + 0.5); place(p.sym || p, cx, T, 0, p.lab); line(g, L + step * i, T, cx - hw, T); line(g, cx + hw, T, L + step * (i + 1), T); });
      path.push({ pts: [[cellX - hw, B], [L, B], [L, T], [R, T], [R, B], [cellX + hw, B]] });
    }
    // moving charge (conventional current: + terminal is the long plate on the left of the cell)
    const dots = [];
    path.forEach((pp) => {
      const segs = []; let tot = 0; for (let i = 0; i < pp.pts.length - 1; i++) { const a = pp.pts[i], b = pp.pts[i + 1], l = Math.hypot(b[0] - a[0], b[1] - a[1]); segs.push({ a, b, l, s: tot }); tot += l; }
      const nd = Math.max(4, Math.round(tot / 70));
      for (let k = 0; k < nd; k++) { const c = svgEl('circle', { r: 7, fill: '#ffb703', stroke: '#fff', 'stroke-width': 2 }); g.appendChild(c); dots.push({ c, segs, tot, off: k / nd, br: pp.br }); }
    });
    const t0 = 0.9; const speed = sp.speed || 0.12;
    S.ups.push((lt) => dots.forEach((d) => { if (lt < t0) { d.c.style.opacity = 0; return; } d.c.style.opacity = 1; const u = ((lt - t0) * speed + d.off) % 1, s = u * d.tot; let sg = d.segs[0]; for (const q of d.segs) if (s >= q.s) sg = q; const f = (s - sg.s) / sg.l; d.c.setAttribute('cx', sg.a[0] + (sg.b[0] - sg.a[0]) * f); d.c.setAttribute('cy', sg.a[1] + (sg.b[1] - sg.a[1]) * f); }));
    let t = t0 + 0.2;
    if (side) {
      const sx0 = 40 + bw + 24, sw = W - 56 - sx0;
      const box = h('div', 'abs', '', { left: sx0 + 'px', width: sw + 'px', top: y0 + 'px', display: 'flex', flexDirection: 'column', gap: '12px' }); S.root.appendChild(box);
      [].concat(sp.text || sp.items).forEach((x) => { const c = h('div', 'card', '', { position: 'relative', padding: '14px 22px', right: 'auto', top: 'auto' }); const tx = S.txt(x, { at: t + 0.25 }); c.appendChild(tx.el); addIn(S, box, c, { kind: 'slide', at: t, dur: 0.5 }); S.cue(t, 'pop', 0.8); t += tx.dur + 0.25; });
      S.fit(box, bh, sp.fs || 28, 16); const hh = box.offsetHeight; if (hh < bh) box.style.top = (y0 + (bh - hh) / 2) + 'px';
    }
    S.cur = Math.max(t, 4); finish(S);
  };

  // ───────────── vectors: force / motion arrows drawn on a 3D picture ─────────────
  SCENES.vectors = (sp, S) => {
    S.hdr(sp.kicker, sp.title);
    const b = sp.box || { x: 60, y: 120, w: 620, h: 580 };
    S.sp(sp.img, { x: b.x, y: b.y, w: b.w, h: b.h }, { kind: 'zoom', at: 0.3, dur: 0.7, idle: [] }); S.cue(0.3, 'whoosh', 0.6);
    const svg = svgEl('svg', { width: W, height: H, viewBox: `0 0 ${W} ${H}` }); svg.style.cssText = 'position:absolute;left:0;top:0;pointer-events:none;overflow:visible'; S.root.appendChild(svg);
    let t = 1.0; const arrows = [];
    const side = sp.items || sp.text || (sp.arrows || []).some((x) => x.t);
    const sx0 = b.x + b.w + 30, sw = W - 56 - sx0;
    const box = side ? h('div', 'abs', '', { left: sx0 + 'px', width: sw + 'px', top: topY(sp) + 'px', display: 'flex', flexDirection: 'column', gap: '10px' }) : null; if (box) S.root.appendChild(box);
    (sp.arrows || []).forEach((ar, i) => {
      const p0 = ar.a ? ENGINE.anchor(sp.img, ar.a, b) : ar.p; const p = [p0[0] + (ar.d ? ar.d[0] : 0), p0[1] + (ar.d ? ar.d[1] : 0)];
      const ang = (ar.ang != null ? ar.ang : { up: -90, down: 90, left: 180, right: 0 }[ar.dir]) * Math.PI / 180, len = ar.len || 140, c = ar.c || '#e63946';
      const ex = p[0] + Math.cos(ang) * len, ey = p[1] + Math.sin(ang) * len;
      const g = svgEl('g', {}); svg.appendChild(g);
      const ln = svgEl('line', { x1: p[0], y1: p[1], x2: p[0], y2: p[1], stroke: c, 'stroke-width': ar.w || 11, 'stroke-linecap': 'round' }); g.appendChild(ln);
      const hd = svgEl('path', { d: 'M0,0 L-26,-16 L-26,16 Z', fill: c }); g.appendChild(hd);
      const lab = h('div', 'chip', ar.l, { position: 'absolute', fontSize: (ar.fs || 24) + 'px', padding: '5px 14px 8px', background: c, color: '#fff', whiteSpace: 'nowrap' });
      S.root.appendChild(lab);
      const lx = ex + Math.cos(ang) * 30, ly = ey + Math.sin(ang) * 30;
      lab.style.left = (lx - lab.offsetWidth / 2) + 'px'; lab.style.top = (ly - lab.offsetHeight / 2) + 'px';
      const at = t; S.add(lab, { kind: 'pop', at: at + 0.35, dur: 0.4 });
      arrows.push({ ln, hd, p, ex, ey, ang, at });
      S.cue(at, 'swish', 0.7);
      let step = 0.9;
      if (ENGINE.vo) step = Math.max(0.9, S.voAdd(at + 0.2, ar.say || ar.l) + 0.25);
      if (ar.t && box) { const c2 = h('div', 'card', '', { position: 'relative', padding: '10px 20px', right: 'auto', top: 'auto', borderRight: '10px solid ' + c }); const tx = S.txt(ar.t, { at: at + step }); c2.appendChild(tx.el); addIn(S, box, c2, { kind: 'slide', at: at + step - 0.2, dur: 0.4 }); step += tx.dur + 0.2; }
      t += step;
    });
    if (box && sp.items) sp.items.forEach((x) => { const c2 = h('div', 'card', '', { position: 'relative', padding: '12px 20px', right: 'auto', top: 'auto' }); const tx = S.txt(x, { at: t + 0.2 }); c2.appendChild(tx.el); addIn(S, box, c2, { kind: 'slide', at: t, dur: 0.45 }); S.cue(t, 'pop', 0.7); t += tx.dur + 0.25; });
    if (box) { S.fit(box, 720 - topY(sp) - 40, sp.fs || 28, 16); const hh = box.offsetHeight, av = 720 - topY(sp) - 40; if (hh < av) box.style.top = (topY(sp) + (av - hh) / 2) + 'px'; }
    // labels are positioned with transform translate(-50%,-50%); keep it when the Item animates
    S.ups.push((lt) => arrows.forEach((a) => { const q = clamp((lt - a.at) / 0.4), k = E.out(q); const x = a.p[0] + (a.ex - a.p[0]) * k, y = a.p[1] + (a.ey - a.p[1]) * k; a.ln.setAttribute('x2', x); a.ln.setAttribute('y2', y); a.hd.setAttribute('transform', `translate(${x},${y}) rotate(${a.ang * 180 / Math.PI})`); a.ln.style.opacity = a.hd.style.opacity = q > 0 ? 1 : 0; }));
    S.cur = t; finish(S);
  };

  // ───────────── solve: worked example (question → steps → boxed answer) ─────────────
  SCENES.solve = (sp, S) => {
    S.hdr(sp.kicker || 'مثال محلول', sp.title);
    const a = sp.actor; const w = a ? 860 : 1168;
    const box = h('div', 'abs', '', { right: '56px', top: topY(sp) + 'px', width: w + 'px', display: 'flex', flexDirection: 'column', gap: '10px' }); S.root.appendChild(box);
    let t = 0.5;
    const q = h('div', 'card dark', '', { position: 'relative', right: 'auto', top: 'auto', padding: '12px 24px', background: 'rgba(14,10,40,.82)' });
    const tq = S.txt(sp.q, { at: t + 0.25 }); q.appendChild(tq.el); addIn(S, box, q, { kind: 'slide', at: t, dur: 0.45 }); S.cue(t, 'blip', 0.7); t += 0.25 + tq.dur + 0.2;
    const card = h('div', 'card', '', { position: 'relative', right: 'auto', top: 'auto', padding: '12px 24px', display: 'flex', flexDirection: 'column', gap: '6px' });
    addIn(S, box, card, { kind: 'pop', at: t, dur: 0.45 });
    sp.steps.forEach((st, i) => {
      const row = h('div', 'row', '', { gap: '14px', alignItems: 'center' });
      row.appendChild(h('span', 'num', String(i + 1), { width: '1.4em', height: '1.4em', fontSize: '0.8em' }));
      const tx = S.txt(st, { at: t + 0.2 }); tx.el.style.flex = '1'; row.appendChild(tx.el); card.appendChild(row);
      const it = S.add(row, { kind: 'slide', at: t, dur: 0.4 }); S.cue(t, 'tick', 0.8, 0.9 + i * 0.06); t += 0.2 + tx.dur + 0.15;
    });
    if (sp.ans) {
      const an = h('div', '', '', { position: 'relative', alignSelf: 'center', background: 'var(--acc2)', color: '#05301c', borderRadius: '22px', padding: '8px 30px 12px', fontSize: '1.15em', boxShadow: '0 6px 0 rgba(0,0,0,.2)' });
      const ta = S.txt(sp.ans, { at: t + 0.25 }); an.appendChild(ta.el); addIn(S, box, an, { kind: 'spring', at: t, dur: 0.6 }); S.cue(t, 'tada', 0.7); t += 0.25 + ta.dur + 0.3;
    }
    S.fit(box, 720 - topY(sp) - 36, sp.fs || 32, 17);
    const bh = box.offsetHeight, av = 720 - topY(sp) - 36; if (bh < av) box.style.top = (topY(sp) + (av - bh) / 2) + 'px';
    if (a) ENGINE.actor(S, a);
    S.cur = t; finish(S, 1.2);
  };
})();
