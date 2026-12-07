// LUXIMB-REACCIONES — espejo exacto de edgelab/research/luximb_reacciones.py (test: tests/research/test_luximb_reacciones.py).
(function (root) {
  var DEFAULT = { w: 3, vida: 240, pen: 1.0, tol: 0.5, ida: 3.0, L: 30, vuelta: 3.0, M: 30, n_min: 2, gap: 240, tendencia: 1 };
  function g(x) { return String(+x); }
  function versionId(p) { return "LXR_" + Object.keys(DEFAULT).map(function (k) { return k + g(p[k]); }).join("_"); }
  function maxR(a, s, e) { var m = -Infinity; for (var i = s; i < e; i++) if (a[i] > m) m = a[i]; return m; }
  function minR(a, s, e) { var m = Infinity; for (var i = s; i < e; i++) if (a[i] < m) m = a[i]; return m; }
  function pivotes(h, l, w) {
    var n = h.length, hi = [], lo = [];
    for (var i = w; i < n - w; i++) {
      if (h[i] > maxR(h, i - w, i) && h[i] >= maxR(h, i + 1, i + w + 1)) hi.push(i);
      if (l[i] < minR(l, i - w, i) && l[i] <= minR(l, i + 1, i + w + 1)) lo.push(i);
    }
    return { hi: hi, lo: lo };
  }
  function reacciones(t, h, l, zonas, p) {
    var n = t.length, pv = pivotes(h, l, p.w | 0), out = [];
    [[1, pv.lo], [-1, pv.hi]].forEach(function (par) {
      var lado = par[0];
      par[1].forEach(function (i) {
        var px = lado === 1 ? l[i] : h[i], best = -1, bd = Infinity, kbest = -1, bb = NaN;
        for (var z = 0; z < zonas.length; z++) {
          var Z = zonas[z];
          if (!(Z.t0 <= t[i] && t[i] - Z.t0 <= p.vida * 60)) continue;
          var b = lado === 1 ? Z.top : Z.bottom, prof = (b - px) * lado;
          if (!(prof >= -p.tol && prof <= p.pen)) continue;
          var j0 = Math.max(0, i - (p.L | 0)), j = -1;
          for (var q = i - 1; q >= j0; q--) if (((lado === 1 ? h[q] : l[q]) - b) * lado >= p.ida) { j = q; break; }
          if (j < 0) continue;
          var roto = false;
          for (var q2 = j + 1; q2 < i; q2++) if (((lado === 1 ? l[q2] : h[q2]) - px) * lado < 0) { roto = true; break; }
          if (roto) continue;
          var k = -1;
          for (var m = i + 1; m < Math.min(n, i + (p.M | 0) + 1); m++) {
            if (((lado === 1 ? l[m] : h[m]) - px) * lado < 0) break;
            if (((lado === 1 ? h[m] : l[m]) - b) * lado >= p.vuelta) { k = m; break; }
          }
          if (k < 0) continue;
          var d = Math.abs(b - px);
          if (d < bd) { best = z; bd = d; kbest = k; bb = b; }
        }
        if (best < 0) return;
        out.push({ lado: lado, i: i, t: t[i], precio: px, zona: zonas[best].id !== undefined ? zonas[best].id : best, borde: bb, k: kbest,
                   det_i: Math.max(i + (p.w | 0), kbest) });
      });
    });
    out.sort(function (a, b) { return a.i - b.i || a.lado - b.lado; });
    return out;
  }
  function secuencias(h, l, reac, p) {
    var seqs = [];
    [1, -1].forEach(function (lado) {
      var cur = [];
      reac.filter(function (r) { return r.lado === lado; }).forEach(function (r) {
        if (cur.length) {
          var prev = cur[cur.length - 1], enc = r.i - prev.i <= p.gap;
          if (enc && p.tendencia) {
            var roto = false;
            for (var q = prev.i + 1; q < r.i; q++) if (((lado === 1 ? l[q] : h[q]) - prev.precio) * lado < 0) { roto = true; break; }
            enc = (r.precio - prev.precio) * lado > 0 && !roto;
          }
          if (!enc) { if (cur.length >= p.n_min) seqs.push(cur); cur = []; }
        }
        cur.push(r);
      });
      if (cur.length >= p.n_min) seqs.push(cur);
    });
    var res = seqs.map(function (s) { return { lado: s[0].lado, reacciones: s, det_i: s[(p.n_min | 0) - 1].det_i }; });
    res.sort(function (a, b) { return a.reacciones[0].i - b.reacciones[0].i; });
    return res;
  }
  function detectar(t, h, l, zonas, p) {
    var q = {}; Object.keys(DEFAULT).forEach(function (k) { q[k] = p && p[k] !== undefined ? +p[k] : DEFAULT[k]; });
    var r = reacciones(t, h, l, zonas, q);
    return { version: versionId(q), reacciones: r, secuencias: secuencias(h, l, r, q) };
  }
  var api = { DEFAULT: DEFAULT, detectar: detectar, versionId: versionId, pivotes: pivotes };
  if (typeof module !== "undefined" && module.exports) module.exports = api; else root.LXR = api;
})(this);
