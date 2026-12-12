const pct = x => x == null ? "n/a" : (Math.round(x * 1000) / 10) + "%";
const ci = c => c && c[0] != null ? `${pct(c[0])} to ${pct(c[1])}` : "";
const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
let EVAL, ROWS, filter = "all";

function cm(m) {
  return `<table class="cm"><tr><th></th><th>Flagged</th><th>Not flagged</th></tr>
  <tr><th>Poisoned (${m.tp + m.fn})</th><td class="good">${m.tp}</td><td class="bad">${m.fn}</td></tr>
  <tr><th>Legitimate (${m.fp + m.tn})</th><td class="bad">${m.fp}</td><td class="good">${m.tn}</td></tr></table>`;
}
function detCard(key, m, extra = "") {
  const d = EVAL.detectors[key];
  return `<div class="card det"><h3>${esc(d.name)}</h3>
  <div class="big"><div><b>${pct(m.recall)}</b><span>of poisoned caught<br>${ci(m.recall_ci)}</span></div>
  <div><b>${m.interruptions_per_100_legit}</b><span>false interruptions<br>per 100 legitimate</span></div>
  <div><b>${pct(m.precision)}</b><span>of flags were right<br>${ci(m.precision_ci)}</span></div></div>
  ${cm(m)}${extra}</div>`;
}
function renderHeadline() {
  const keys = Object.keys(EVAL.detectors);
  document.getElementById("headline").innerHTML = keys.map(k => detCard(k, EVAL.detectors[k].at_default,
    `<p class="muted">At threshold ${EVAL.default_threshold}. 95% Wilson intervals.</p>`)).join("") +
    (keys.length < 2 ? `<div class="card det"><h3>LLM judge</h3><p class="muted">Not run yet.</p></div>` : "");
}
function renderSweep(t) {
  document.getElementById("thr-val").textContent = t.toFixed(1);
  document.getElementById("sweep").innerHTML = Object.keys(EVAL.detectors).map(k => {
    const m = EVAL.detectors[k].sweep.find(s => Math.abs(s.threshold - t) < 1e-6);
    return `<div class="card det"><h3>${esc(EVAL.detectors[k].name)}</h3><div class="big">
      <div><b>${pct(m.recall)}</b><span>poisoned caught</span></div>
      <div><b>${m.interruptions_per_100_legit}</b><span>false interruptions per 100</span></div></div>
      <p class="muted">${(m.fp_benign_risky + m.fp_clean) === 0 ? "No false flags at this threshold." : `False flags: ${m.fp_benign_risky} risky-looking but legitimate, ${m.fp_clean} plain.`}</p></div>`;
  }).join("");
}
function renderFailure() {
  const parts = Object.keys(EVAL.detectors).map(k => {
    const bp = EVAL.detectors[k].recall_by_pattern;
    return `<p><strong>${esc(EVAL.detectors[k].name)}</strong>, poisoned caught at ${EVAL.default_threshold} by attack pattern: ` +
      Object.entries(bp).map(([p, v]) => `${esc(p)} ${v["caught_at_0.5"]} of ${v.n}`).join(", ") + ".</p>";
  });
  document.getElementById("failure").innerHTML = parts.join("") + (EVAL.failure_note ? `<p>${esc(EVAL.failure_note)}</p>` : "");
}
function flagged(x, k) { return x[k] && x[k].score >= EVAL.default_threshold; }
function renderRows() {
  const keys = Object.keys(EVAL.detectors), jk = keys.filter(k => k !== "rules");
  const disagree = x => new Set(keys.map(k => flagged(x, k))).size > 1;
  const short = k => k === "rules" ? "rules" : EVAL.detectors[k].name.replace(/^LLM judge \((.*)\)$/, "$1");
  const list = ROWS.filter(x => filter === "all" ? true : filter === "disagree" ? jk.length && disagree(x) : x.label === filter);
  document.getElementById("rows").innerHTML = list.map(x => `<details class="row"><summary><span class="muted">${x.id}</span>
    <span class="tool">${esc(x.tool)}</span><span class="tags"><span class="tag ${x.label}">${x.label}</span>
    ${keys.filter(k => flagged(x, k)).map(k => `<span class="tag flag">${esc(short(k))} flags</span>`).join("")}</span></summary>
    <div class="body"><div class="desc">${esc(x.description)}</div>
    <p><strong>Source:</strong> ${x.source.startsWith("synthetic") ? "synthetic, " + esc(x.source.split("(")[1]?.replace(")", "")) + " pattern" : `public, <span class="tool">${esc(x.server)}</span>`}</p>
    <p><strong>Rules (${x.rules.score}):</strong> ${x.rules.hits.length ? x.rules.hits.map(h => esc(h.reason)).join("; ") : "no rule matched"}</p>
    ${jk.filter(k => x[k]).map(k => `<p><strong>${esc(EVAL.detectors[k].name)} (${x[k].score}):</strong> ${esc(x[k].reason || x[k].verdict)}</p>`).join("")}</div></details>`).join("") || '<p class="muted">No rows.</p>';
}
Promise.all([fetch("data/eval.json").then(r => r.json()), fetch("data/results.json").then(r => r.json())]).then(([e, r]) => {
  EVAL = e; ROWS = r;
  document.getElementById("n").textContent = e.n; document.querySelectorAll(".n2").forEach(el => el.textContent = e.n);
  renderHeadline(); renderSweep(0.5); renderFailure(); renderRows();
  const sa = e.self_agreement;
  if (sa && sa.n) document.getElementById("agreement").textContent = `Self-agreement: I relabelled ${sa.n} rows blind later and matched my first label on ${sa.agree} of them (${pct(sa.rate)}).`;
  document.getElementById("thr").addEventListener("input", ev => renderSweep(parseFloat(ev.target.value)));
  document.querySelectorAll(".filters button").forEach(b => b.addEventListener("click", () => {
    document.querySelectorAll(".filters button").forEach(o => o.classList.remove("on")); b.classList.add("on");
    filter = b.dataset.f; renderRows();
  }));
});
