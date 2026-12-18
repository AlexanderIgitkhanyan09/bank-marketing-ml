// ---------- language (English / Armenian). Static text uses <span class="en"> / <span class="hy">;
// texts made by this script come from I18N.
const I18N = {
  en: {
    "Call first": "Call first", "Call": "Call", "Low priority": "Low priority",
    above: (t, m) => `Above the ${t}% threshold: the ${m} expects this customer to say yes.`,
    below: (t) => `Below the ${t}% threshold: better to call other customers first.`,
    scored: "customers scored", toCall: "above the threshold (call)", callFirst: "marked ‘call first’",
    top30: "of real subscribers in the top 30% (file has answers)",
    rank: "rank", pyes: "P(yes)", priority: "priority",
    copied: "Copied - paste into Excel", copyFailed: "Copy failed", chooseFile: "Please choose a CSV file first.",
    openAll: "Open all code", closeAll: "Close all code",
  },
  hy: {
    "Call first": "Զանգել առաջինը", "Call": "Զանգել", "Low priority": "Ցածր առաջնահերթություն",
    above: (t, m) => `Շեմից (${t}%) բարձր է․ ${m}-ը ակնկալում է, որ այս հաճախորդը «այո» կասի։`,
    below: (t) => `Շեմից (${t}%) ցածր է․ ավելի լավ է նախ զանգել այլ հաճախորդների։`,
    scored: "գնահատված հաճախորդ", toCall: "շեմից բարձր (զանգել)", callFirst: "նշված «զանգել առաջինը»",
    top30: "իրական բաժանորդների՝ ցուցակի առաջին 30%-ում (ֆայլում կան պատասխաններ)",
    rank: "հերթ", pyes: "P(այո)", priority: "առաջնահերթություն",
    copied: "Պատճենված է․ տեղադրեք Excel-ում", copyFailed: "Չհաջողվեց պատճենել", chooseFile: "Նախ ընտրեք CSV ֆայլ։",
    openAll: "Բացել ամբողջ կոդը", closeAll: "Փակել ամբողջ կոդը",
  },
};
const OPTION_HY = {
  "admin.": "վարչական աշխատող", "blue-collar": "բանվոր", entrepreneur: "ձեռներեց", housemaid: "տնային աշխատող",
  management: "ղեկավար", retired: "թոշակառու", "self-employed": "ինքնազբաղված", services: "սպասարկում",
  student: "ուսանող", technician: "տեխնիկ", unemployed: "գործազուրկ", unknown: "անհայտ",
  divorced: "ամուսնալուծված", married: "ամուսնացած", single: "ամուրի",
  primary: "տարրական", secondary: "միջնակարգ", tertiary: "բարձրագույն", yes: "այո", no: "ոչ",
  cellular: "բջջային", telephone: "քաղաքային հեռախոս", failure: "անհաջող", other: "այլ", success: "հաջող",
  jan: "հունվար", feb: "փետրվար", mar: "մարտ", apr: "ապրիլ", may: "մայիս", jun: "հունիս",
  jul: "հուլիս", aug: "օգոստոս", sep: "սեպտեմբեր", oct: "հոկտեմբեր", nov: "նոյեմբեր", dec: "դեկտեմբեր",
};
const lang = () => (document.documentElement.dataset.lang === "hy" ? "hy" : "en");
const t = (k) => I18N[lang()][k] ?? k;
let lastPrediction = null, lastScore = null, lastCsv = null;

function setLang(l) {
  document.documentElement.dataset.lang = l;
  document.documentElement.lang = l;
  try { localStorage.setItem("lang", l); } catch (e) { /* storage may be blocked */ }
  document.querySelectorAll("select option").forEach((o) => {
    o.textContent = l === "hy" && OPTION_HY[o.value] ? OPTION_HY[o.value] : o.value;
  });
  document.querySelectorAll("[data-ph-en]").forEach((el) => { el.placeholder = el.dataset[l === "hy" ? "phHy" : "phEn"]; });
  if (lastPrediction) showPrediction(lastPrediction);
  if (lastScore) render(lastScore);
  syncCodeButtons();
}
document.getElementById("lang-btn").addEventListener("click", () => setLang(lang() === "hy" ? "en" : "hy"));

// ---------- single prediction
const form = document.getElementById("predict-form");
const never = document.getElementById("never");
const pdays = form.elements.pdays;

function syncNever() {
  pdays.disabled = never.checked;
  if (never.checked) pdays.value = -1;
  else if (Number(pdays.value) < 0) pdays.value = 30;
}
never.addEventListener("change", syncNever);

function formData() {
  const out = {};
  for (const el of form.elements) {
    if (!el.name) continue;
    out[el.name] = el.type === "number" ? (el.value === "" ? null : Number(el.value)) : el.value;
  }
  if (never.checked) out.pdays = -1;
  return out;
}

const pct = (p) => `${(p * 100).toFixed(1)}%`;
const CLS = { "Call first": "first", "Call": "call", "Low priority": "low" };
const ICON = { "Call first": "▲", "Call": "●", "Low priority": "▽" };

function showPrediction(data) {
  document.querySelector(".result-empty").hidden = true;
  document.querySelector(".result-body").hidden = false;
  document.getElementById("r-prob").textContent = pct(data.probability);
  document.getElementById("r-fill").style.width = pct(data.probability);
  document.getElementById("r-meter").setAttribute("aria-label", `probability ${pct(data.probability)}`);
  const v = document.getElementById("r-verdict");
  v.className = `verdict ${CLS[data.decision]}`;
  v.textContent = `${ICON[data.decision]} ${t(data.decision)}`;
  const thr = Math.round(data.threshold * 100);
  document.getElementById("r-explain").textContent =
    data.probability >= data.threshold ? t("above")(thr, data.model) : t("below")(thr);
  const after = document.getElementById("r-after");
  after.hidden = data.after_call_probability === undefined;
  if (!after.hidden) document.getElementById("r-after-prob").textContent = pct(data.after_call_probability);
}

async function predict(ev) {
  if (ev) ev.preventDefault();
  const err = document.getElementById("r-error");
  const btn = form.querySelector("button[type=submit]");
  err.hidden = true; btn.disabled = true;
  try {
    lastPrediction = await window.API.predict(formData());
    showPrediction(lastPrediction);
  } catch (e) {
    err.textContent = e.message; err.hidden = false;
  } finally { btn.disabled = false; }
}
form.addEventListener("submit", predict);

function loadExample(name) {
  const ex = window.EXAMPLES[name];
  document.querySelectorAll(".chip").forEach((c) => c.classList.toggle("active", c.dataset.example === name));
  for (const [k, v] of Object.entries(ex)) {
    if (k === "duration") continue;           // pre-call fields only
    if (form.elements[k]) form.elements[k].value = v;
  }
  form.elements.duration.value = "";
  never.checked = Number(ex.pdays) === -1;
  syncNever();
  if (!never.checked) pdays.value = ex.pdays;
  return predict();
}
document.querySelectorAll(".chip").forEach((chip) => chip.addEventListener("click", () => loadExample(chip.dataset.example)));
syncNever();

// ---------- call list
const sErr = document.getElementById("s-error");

async function score(file) {
  sErr.hidden = true;
  try {
    lastScore = await window.API.score(file);
    render(lastScore);
  } catch (e) { sErr.textContent = e.message || "Scoring failed"; sErr.hidden = false; }
}

function esc(s) { return String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]); }

function render({ summary, columns, rows }) {
  document.getElementById("s-out").hidden = false;
  const k = [
    [summary.rows.toLocaleString(), t("scored")],
    [summary.to_call.toLocaleString(), t("toCall")],
    [summary.call_first.toLocaleString(), t("callFirst")],
  ];
  if (summary.top30_capture !== undefined) k.push([`${Math.round(summary.top30_capture * 100)}%`, t("top30")]);
  document.getElementById("s-kpis").innerHTML = k.map(([n, l]) =>
    `<div class="kpi"><span class="kpi-num">${esc(n)}</span><span class="kpi-lbl">${esc(l)}</span></div>`).join("");

  const show = ["rank", "probability_yes", "priority", "age", "job", "balance", "contact", "month", "poutcome", "campaign", "deposit"]
    .filter((c) => columns.includes(c));
  const idx = show.map((c) => columns.indexOf(c));
  const label = (c) => (c === "probability_yes" ? t("pyes") : c === "rank" || c === "priority" ? t(c) : c);
  const head = `<thead><tr>${show.map((c) => `<th>${esc(label(c))}</th>`).join("")}</tr></thead>`;
  const body = rows.slice(0, 25).map((r) => `<tr>${idx.map((i, j) => {
    const c = show[j], v = r[i];
    if (c === "probability_yes") return `<td><span class="pbar"><i style="width:${Number(v) * 100}%"></i></span>${(Number(v) * 100).toFixed(1)}%</td>`;
    if (c === "priority") return `<td><span class="pill ${CLS[v] || ""}">${esc(t(v))}</span></td>`;
    const shown = lang() === "hy" && typeof v === "string" && OPTION_HY[v] ? OPTION_HY[v] : v;
    return `<td class="${typeof v === "number" ? "num" : ""}">${esc(shown)}</td>`;
  }).join("")}</tr>`).join("");
  document.getElementById("s-table").innerHTML = head + `<tbody>${body}</tbody>`;

  const q = (v) => { const s = String(v ?? ""); return /[",\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s; };
  lastCsv = [columns.map(q).join(","), ...rows.map((r) => r.map(q).join(","))].join("\n");
}

document.getElementById("score-form").addEventListener("submit", (e) => {
  e.preventDefault();
  const f = document.getElementById("file").files[0];
  if (!f) { sErr.textContent = t("chooseFile"); sErr.hidden = false; return; }
  score(f);
});
document.getElementById("use-sample").addEventListener("click", async () => {
  const blob = await (await fetch(window.API.sampleUrl)).blob();
  score(new File([blob], "sample_customers.csv", { type: "text/csv" }));
});
const dlBtn = document.getElementById("download");
const dlHtml = dlBtn.innerHTML;
dlBtn.addEventListener("click", async () => {
  if (!lastCsv) return;
  if (window.API.copyInsteadOfDownload) {   // the online version cannot start downloads
    try { await navigator.clipboard.writeText(lastCsv); dlBtn.textContent = t("copied"); }
    catch { dlBtn.textContent = t("copyFailed"); }
    setTimeout(() => { dlBtn.innerHTML = dlHtml; }, 2500);
    return;
  }
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([lastCsv], { type: "text/csv" }));
  a.download = "call_list_ranked.csv"; a.click();
  URL.revokeObjectURL(a.href);
});

// ---------- code boxes: "Open all code" per section
function syncCodeButtons() {
  document.querySelectorAll(".code-all").forEach((b) => {
    const boxes = [...document.querySelectorAll(`#${b.dataset.scope} details.code`)];
    const allOpen = boxes.length > 0 && boxes.every((d) => d.open);
    b.textContent = t(allOpen ? "closeAll" : "openAll");
  });
}
document.querySelectorAll(".code-all").forEach((b) => b.addEventListener("click", () => {
  const boxes = [...document.querySelectorAll(`#${b.dataset.scope} details.code`)];
  const open = !boxes.every((d) => d.open);
  boxes.forEach((d) => { d.open = open; });
  syncCodeButtons();
}));
document.querySelectorAll("details.code").forEach((d) => d.addEventListener("toggle", syncCodeButtons));

// ---------- lightbox
const box = document.getElementById("lightbox");
document.querySelectorAll(".fig-btn").forEach((b) => b.addEventListener("click", () => {
  box.querySelector("img").src = b.dataset.src;
  box.querySelector("img").alt = b.querySelector("img").alt;
  box.showModal();
}));
box.querySelector(".close").addEventListener("click", () => box.close());
box.addEventListener("click", (e) => { if (e.target === box) box.close(); });

setLang(lang());

// ---------- demo links (for presenting): ?demo=likely_yes|borderline|likely_no , ?sample=1 , ?section=model , ?lang=hy , ?code=1
(async function demoFromUrl() {
  const q = new URLSearchParams(location.search);
  if (![...q.keys()].length) return;
  document.documentElement.style.scrollBehavior = "auto";
  const only = q.get("only");   // ?only=predict -> show just that section (used for slide screenshots)
  if (only && document.getElementById(only)) {
    document.body.classList.add("only-mode");
    document.getElementById(only).classList.add("only-show");
  }
  if (q.get("code") === "1") { document.querySelectorAll("details.code").forEach((d) => { d.open = true; }); syncCodeButtons(); }
  const jump = (id) => { const el = document.getElementById(id); if (!only && el) window.scrollTo(0, el.getBoundingClientRect().top + window.scrollY - 58); };
  const demo = q.get("demo");
  if (demo && window.EXAMPLES[demo]) { await loadExample(demo); jump("predict"); }
  if (q.get("sample") === "1") {
    const blob = await (await fetch(window.API.sampleUrl)).blob();
    await score(new File([blob], "sample_customers.csv", { type: "text/csv" }));
    jump("calllist");
  }
  if (q.get("section")) jump(q.get("section"));
})();
