/* ============================================================
   deckViz: tiny deterministic helpers for generated visuals.
   All randomness is seeded (mulberry32) so every render is
   identical. Used by inline <script> blocks after each SVG.
   ============================================================ */
window.deckViz = (function () {
  "use strict";

  /* deterministic PRNG */
  function mulberry32(seed) {
    let a = seed >>> 0;
    return function () {
      a |= 0; a = (a + 0x6d2b79f5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  /* Block-structured pseudo correlation matrix.
     blockSizes: e.g. [3,4,3,2]; strength: within-block corr level. */
  function corr(n, blockSizes, seed, strength) {
    strength = strength === undefined ? 0.62 : strength;
    const rnd = mulberry32(seed || 7);
    const label = [];
    blockSizes.forEach(function (s, b) {
      for (let i = 0; i < s; i++) label.push(b);
    });
    while (label.length < n) label.push(blockSizes.length - 1);
    const M = [];
    for (let i = 0; i < n; i++) {
      M.push([]);
      for (let j = 0; j < n; j++) {
        if (i === j) { M[i][j] = 1; continue; }
        if (j < i) { M[i][j] = M[j][i]; continue; }
        const base = label[i] === label[j] ? strength : 0.06;
        const noise = (rnd() - 0.5) * 0.38;
        let v = base + noise;
        if (v > 0.97) v = 0.97;
        if (v < -0.85) v = -0.85;
        M[i][j] = v;
      }
    }
    return M;
  }

  /* Fisher-Yates permutation, seeded */
  function perm(n, seed) {
    const rnd = mulberry32(seed || 13);
    const p = [];
    for (let i = 0; i < n; i++) p.push(i);
    for (let i = n - 1; i > 0; i--) {
      const j = Math.floor(rnd() * (i + 1));
      const t = p[i]; p[i] = p[j]; p[j] = t;
    }
    return p;
  }

  /* apply permutation to rows+cols */
  function permute(M, p) {
    const n = M.length, R = [];
    for (let i = 0; i < n; i++) {
      R.push([]);
      for (let j = 0; j < n; j++) R[i][j] = M[p[i]][p[j]];
    }
    return R;
  }

  /* diverging colour: v in [-1,1] -> red <-> #f0efec <-> blue */
  function divCol(v) {
    function lerp(a, b, t) { return Math.round(a + (b - a) * t); }
    const mid = [240, 239, 236];
    const blue = [24, 79, 149];   /* #184f95 */
    const red = [227, 73, 72];    /* #e34948 */
    let c;
    if (v >= 0) {
      const t = Math.min(1, v);
      c = [lerp(mid[0], blue[0], t), lerp(mid[1], blue[1], t), lerp(mid[2], blue[2], t)];
    } else {
      const t = Math.min(1, -v);
      c = [lerp(mid[0], red[0], t), lerp(mid[1], red[1], t), lerp(mid[2], red[2], t)];
    }
    return "rgb(" + c[0] + "," + c[1] + "," + c[2] + ")";
  }

  /* render a matrix as a heatmap into <svg id=...> using its viewBox.
     opts: {x, y, size, gap} in viewBox units. */
  function heatmap(svgId, M, opts) {
    const svg = document.getElementById(svgId);
    if (!svg) return;
    opts = opts || {};
    const n = M.length;
    const size = opts.size || 300;
    const gap = opts.gap === undefined ? 1 : opts.gap;
    const x0 = opts.x || 0, y0 = opts.y || 0;
    const cell = (size - gap * (n - 1)) / n;
    const ns = "http://www.w3.org/2000/svg";
    const g = document.createElementNS(ns, "g");
    if (opts.cls) g.setAttribute("class", opts.cls);
    for (let i = 0; i < n; i++) {
      for (let j = 0; j < n; j++) {
        const r = document.createElementNS(ns, "rect");
        r.setAttribute("x", (x0 + j * (cell + gap)).toFixed(2));
        r.setAttribute("y", (y0 + i * (cell + gap)).toFixed(2));
        r.setAttribute("width", cell.toFixed(2));
        r.setAttribute("height", cell.toFixed(2));
        r.setAttribute("rx", Math.min(1.5, cell * 0.12).toFixed(2));
        r.setAttribute("fill", divCol(M[i][j]));
        g.appendChild(r);
      }
    }
    svg.appendChild(g);
    return g;
  }

  /* rounded-top vertical bar path: 4px-style radius at data end,
     square at baseline. (x,y) = top-left, h grows down to baseline. */
  function barPath(x, y, w, h, r) {
    r = Math.min(r === undefined ? 4 : r, w / 2, h);
    return "M" + x + "," + (y + h) +
      " L" + x + "," + (y + r) +
      " Q" + x + "," + y + " " + (x + r) + "," + y +
      " L" + (x + w - r) + "," + y +
      " Q" + (x + w) + "," + y + " " + (x + w) + "," + (y + r) +
      " L" + (x + w) + "," + (y + h) + " Z";
  }

  /* rounded-end horizontal bar path: baseline at x, data end at x+w */
  function barPathH(x, y, w, h, r) {
    r = Math.min(r === undefined ? 4 : r, h / 2, w);
    return "M" + x + "," + y +
      " L" + (x + w - r) + "," + y +
      " Q" + (x + w) + "," + y + " " + (x + w) + "," + (y + r) +
      " L" + (x + w) + "," + (y + h - r) +
      " Q" + (x + w) + "," + (y + h) + " " + (x + w - r) + "," + (y + h) +
      " L" + x + "," + (y + h) + " Z";
  }

  return {
    rng: mulberry32,
    corr: corr,
    perm: perm,
    permute: permute,
    divCol: divCol,
    heatmap: heatmap,
    barPath: barPath,
    barPathH: barPathH
  };
})();
