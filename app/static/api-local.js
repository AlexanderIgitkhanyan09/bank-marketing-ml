// Backend for the online (static) version: runs the exported models in the browser.
// Mirrors app/app.py (validation, priorities, call list) and src/features.py (feature engineering).
(function (root) {
  const CATEGORICAL = ["job", "marital", "education", "default", "housing", "loan", "contact", "month", "poutcome"];
  const LIMITS = { age: [18, 100], balance: [-100000, 1000000], day: [1, 31], campaign: [1, 100],
                   pdays: [-1, 1000], previous: [0, 300], duration: [0, 10000] };
  const REQUIRED = Object.keys(LIMITS).filter((c) => c !== "duration").concat(CATEGORICAL);
  const MAX_ROWS = 50000;

  function toNum(v) {
    if (v === null || v === undefined) return NaN;
    const s = String(v).trim();
    return s === "" ? NaN : Number(s);
  }

  // ---- same as BankFeatureEngineer.transform
  function engineer(r) {
    const pd = r.pdays;
    return {
      age: r.age, day: r.day,
      balance_log: Math.sign(r.balance) * Math.log1p(Math.abs(r.balance)),
      campaign: Math.min(r.campaign, 15), previous: Math.min(r.previous, 15),
      pdays: pd === -1 ? 0 : pd, contacted_before: pd !== -1 ? 1 : 0,
      duration_log: Math.log1p(r.duration),
    };
  }

  // ---- same as the ColumnTransformer: StandardScaler on numeric, one-hot on categories
  function vectorize(r, eng, prep) {
    const x = [];
    prep.numeric.forEach((c, i) => x.push((eng[c] - prep.mean[i]) / prep.scale[i]));
    prep.categorical.forEach((c, i) => prep.categories[i].forEach((cat) => x.push(r[c] === cat ? 1 : 0)));
    return x;
  }

  function makeEngine(meta, rfBuffer, hgb) {
    const N = meta.rf.n_nodes, T = meta.rf.n_trees, starts = meta.rf.tree_starts;
    const thr = new Float64Array(rfBuffer, 0, N);
    const right = new Uint16Array(rfBuffer, 8 * N, N);
    const feat = new Int8Array(rfBuffer, 10 * N, N);

    function forestProba(x) {
      // sklearn trees compare float32 features with float64 thresholds
      const xf = x.map(Math.fround);
      let s = 0;
      for (let t = 0; t < T; t++) {
        const b = starts[t];
        let i = 0;
        for (;;) {
          const f = feat[b + i];
          if (f < 0) { s += thr[b + i]; break; }
          i = xf[f] <= thr[b + i] ? i + 1 : right[b + i];
        }
      }
      return s / T;
    }

    function boostingProba(x) {
      // Most boosting split points sit exactly on a training value. JS and NumPy log1p can differ in
      // the last digit, so a value within 1e-9 of a split counts as equal (real values are ~1e-4 apart).
      let raw = hgb.baseline;
      for (const tr of hgb.trees) {
        let i = 0;
        while (!tr.leaf[i]) {
          const t = tr.t[i];
          i = x[tr.f[i]] <= t + 1e-9 * Math.max(1, Math.abs(t)) ? tr.l[i] : tr.r[i];
        }
        raw += tr.v[i];
      }
      return 1 / (1 + Math.exp(-raw));
    }

    function clean(rows) {
      if (!rows.length) throw new Error("The file has no rows.");
      const cols = Object.keys(rows[0]);
      const missing = REQUIRED.filter((c) => !cols.includes(c));
      if (missing.length) throw new Error(`Missing column(s): ${missing.join(", ")}`);
      return rows.map((src, k) => {
        const r = {};
        for (const [c, [lo, hi]] of Object.entries(LIMITS)) {
          let v = toNum(src[c]);
          if (c === "duration" && Number.isNaN(v)) v = 0;   // optional, never used before the call
          if (Number.isNaN(v) || v < lo || v > hi)
            throw new Error(`Row ${k + 1}: '${c}' must be a number between ${lo} and ${hi}`);
          r[c] = v;
        }
        for (const c of CATEGORICAL) {
          const v = String(src[c] ?? "").trim().toLowerCase();
          if (!meta.choices[c].includes(v))
            throw new Error(`Row ${k + 1}: '${c}' = '${v}' is not one of ${meta.choices[c].join(", ")}`);
          r[c] = v;
        }
        return r;
      });
    }

    const pre = (r) => forestProba(vectorize(r, engineer(r), meta.rf.prep));
    const post = (r) => boostingProba(vectorize(r, engineer(r), meta.hgb.prep));

    function priority(p) {
      const thr0 = meta.threshold;
      if (p >= Math.max(thr0 + 0.25, 0.75)) return "Call first";
      return p >= thr0 ? "Call" : "Low priority";
    }

    function predict(data) {
      const [r] = clean([data]);
      const p = pre(r);
      const out = { probability: p, threshold: meta.threshold, decision: priority(p), model: meta.label };
      if (r.duration > 0) { out.after_call_probability = post(r); out.after_call_model = meta.after_label; }
      return out;
    }

    function scoreRows(rawRows) {
      if (!rawRows.length) throw new Error("The file has no rows.");
      if (rawRows.length > MAX_ROWS) throw new Error(`Too many rows (max ${MAX_ROWS.toLocaleString()}).`);
      const rows = rawRows.map((r) => Object.fromEntries(Object.entries(r).map(([k, v]) => [k.trim().toLowerCase(), v])));
      const cleaned = clean(rows);
      const scored = rows.map((r, i) => ({ r, p: pre(cleaned[i]) }));
      scored.sort((a, b) => b.p - a.p);
      const cols = Object.keys(rows[0]);
      const columns = ["rank", "probability_yes", "priority", ...cols];
      const out = scored.map(({ r, p }, i) => [i + 1, Math.round(p * 1e4) / 1e4, priority(p),
        ...cols.map((c) => { const n = toNum(r[c]); return Number.isNaN(n) ? r[c] : n; })]);
      const summary = { rows: out.length, to_call: scored.filter((s) => s.p >= meta.threshold).length,
                        call_first: out.filter((o) => o[2] === "Call first").length };
      if (cols.includes("deposit")) {
        const y = scored.map((s) => String(s.r.deposit).trim().toLowerCase() === "yes");
        const top = y.slice(0, Math.max(1, Math.round(y.length * 0.3)));
        summary.top30_capture = top.filter(Boolean).length / Math.max(1, y.filter(Boolean).length);
      }
      return { summary, columns, rows: out };
    }

    return { predict, scoreRows, pre, post };
  }

  // ---- small CSV parser: quotes, and , ; or tab as separator
  function parseCsv(text) {
    text = text.replace(/^﻿/, "");
    const first = text.split(/\r?\n/, 1)[0];
    const sep = [",", ";", "\t"].sort((a, b) => first.split(b).length - first.split(a).length)[0];
    const rows = []; let row = [], cell = "", q = false;
    for (let i = 0; i < text.length; i++) {
      const ch = text[i];
      if (q) {
        if (ch === '"' && text[i + 1] === '"') { cell += '"'; i++; }
        else if (ch === '"') q = false;
        else cell += ch;
      } else if (ch === '"') q = true;
      else if (ch === sep) { row.push(cell); cell = ""; }
      else if (ch === "\n" || ch === "\r") {
        if (ch === "\r" && text[i + 1] === "\n") i++;
        row.push(cell); rows.push(row); row = []; cell = "";
      } else cell += ch;
    }
    if (cell !== "" || row.length) { row.push(cell); rows.push(row); }
    const data = rows.filter((r) => r.some((c) => c.trim() !== ""));
    if (data.length < 1) throw new Error("Could not read the file as CSV.");
    const head = data[0].map((h) => h.trim());
    return data.slice(1).map((r) => Object.fromEntries(head.map((h, i) => [h, r[i] ?? ""])));
  }

  if (typeof module !== "undefined" && module.exports) {
    module.exports = { makeEngine, parseCsv };
    return;
  }

  // ---- browser: load the model files in the background as soon as the page opens
  // (the forest is stored as base64 text because the host serves text types only)
  function b64ToBuffer(text) {
    const bin = atob(text.trim());
    const bytes = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
    return bytes.buffer;
  }
  const base = "model/";
  const ready = (async () => {
    const [meta, rf, hgb] = await Promise.all([
      fetch(base + "meta.json").then((r) => r.json()),
      fetch(base + "rf.b64.txt").then((r) => r.text()).then(b64ToBuffer),
      fetch(base + "hgb.json").then((r) => r.json()),
    ]);
    return makeEngine(meta, rf, hgb);
  })();
  ready.catch((e) => console.error("model failed to load", e));

  root.API = {
    sampleUrl: "sample.csv",
    copyInsteadOfDownload: true,
    async predict(data) { return (await ready).predict(data); },
    async score(file) {
      if (file.size > 5 * 1024 * 1024) throw new Error("File is larger than 5 MB.");
      let rows;
      try { rows = parseCsv(await file.text()); } catch { throw new Error("Could not read the file as CSV."); }
      return (await ready).scoreRows(rows);
    },
  };
})(typeof window !== "undefined" ? window : globalThis);
