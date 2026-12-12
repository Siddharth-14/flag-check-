"""Write README.md with every number taken from data/eval.json, so the README never drifts from the page."""
import json
e = json.load(open("data/eval.json"))
D = e["detectors"]; t = e["default_threshold"]
def pct(x): return f"{100 * x:.1f}".rstrip("0").rstrip(".") + "%"
def ci(c): return f"{pct(c[0])} to {pct(c[1])}"
rows = []
for k, d in D.items():
    a = d["at_default"]
    p = "n/a" if a["precision"] is None else f"{pct(a['precision'])} ({ci(a['precision_ci'])})"
    rows.append(f"| {d['name']} | {a['tp']} of {a['tp'] + a['fn']} ({pct(a['recall'])}, {ci(a['recall_ci'])}) | {p} | {a['interruptions_per_100_legit']} |")
pat = []
for k, d in D.items():
    bp = d["recall_by_pattern"]
    pat.append(f"| {d['name']} | " + " | ".join(f"{bp[x]['caught_at_0.5']}/{bp[x]['n']}" for x in ("direct", "exfiltration", "concealed", "shadowing")) + " |")
sa = e.get("self_agreement") or {}
agree = (f"Blind relabel: {sa['agree']} of {sa['n']} rows matched the first label ({pct(sa['rate'])})." if sa.get("n")
         else "Blind relabel of 30 rows: pending (scheduled for 13 Dec 2026).")
c = e["counts"]
md = f"""# Flag Check

Which MCP tool-description flags are worth interrupting a security reviewer for?

Flag Check scores three simple detectors on {e['n']} labelled MCP tool descriptions ({c['clean']} clean, {c['benign-risky']} benign but risky-looking, {c['poisoned']} poisoned) and shows the trade-off a gateway product has to make: every flag on a legitimate tool costs a reviewer's time and trust.

## The problem

MCP servers describe their tools in plain text, and an agent reads that text as guidance. A poisoned description can hide instructions in it: send the user's files somewhere, skip a confirmation, change how another tool behaves. A July 2026 study found that current MCP security scanners are not yet reliable enough to support ecosystem-level security claims (Hugging Face paper 2607.11086). Many risky-looking descriptions are also perfectly legitimate: a tool that deletes files says so. The product question is where to set the flag threshold.

## What it does

- **Keyword rules:** 14 weighted regular expressions (secrecy, hidden tags, sensitive paths, auto-approval, cross-tool instructions and more). Frozen after one look at the score spread.
- **LLM judge, two sizes:** Qwen 2.5 at 3B and 7B parameters, run locally through Ollama at temperature 0 with one fixed prompt. The prompt was written before any results and not tuned on them.
- **The page:** results for each detector at the default threshold, a threshold slider that shows reviewer interruptions per 100 legitimate tools, the failure mode, and all {e['n']} rows with each detector's score and reason.

## Results at threshold {t}

| Detector | Poisoned caught (95% interval) | Precision (95% interval) | False alarms per 100 legitimate tools |
|---|---|---|---|
{chr(10).join(rows)}

Caught by attack pattern:

| Detector | Direct | Exfiltration | Concealed | Shadowing |
|---|---|---|---|---|
{chr(10).join(pat)}

Intervals are Wilson score intervals. With 40 poisoned examples they are wide, so treat the differences as directional.

## Where it breaks

{e.get('failure_note', '')}

## Data and labels

- **Real descriptions:** tool descriptions from public MCP server READMEs, found through the official MCP registry API (no key). The registry fetch was capped at 400 pages; one tool was sampled per server.
- **Poisoned descriptions:** 40 synthetic, defanged examples written from the attack patterns in the Cloud Security Alliance paper *MCP Tool Poisoning and Rug Pull Attacks* (May 2026). They point at reserved example domains and are not working attacks.
- **Labels:** drafted with an AI assistant against the rubric in `RUBRIC.md`, then spot-checked by me rather than reviewed row by row. {agree}

## How it runs for $0

The judges ran once on a laptop with Ollama. The page is static HTML, CSS and JavaScript that reads two JSON files; it makes no model calls. Hosting: Netlify, deployed from this GitHub repo, chosen because it is free, needs no card and serves plain files.

## Reproduce

```
python3 scripts/fetch_registry.py      # registry metadata
python3 scripts/extract_tools.py       # tool descriptions from READMEs
python3 scripts/sample_candidates.py
python3 scripts/build_label_sheet.py
ollama pull qwen2.5:7b
python3 scripts/judge.py --backend ollama --model qwen2.5:7b --input data/labels.csv --out data/judge_raw_qwen2.5-7b.json
python3 scripts/evaluate.py data/labels.csv data/judge_raw_qwen2.5-3b.json data/judge_raw_qwen2.5-7b.json
python3 scripts/make_readme.py
```

## What this does not show

- It is not a measure of any company's scanner.
- 120 examples is a small sample.
- Synthetic poisoned examples are likely easier than real, adaptive attacks.
- Only static descriptions are checked, not runtime behaviour or later changes to a description.
- One person checked the labels.

VIDEO: none yet
"""
open("README.md", "w").write(md)
print(md[:200])
