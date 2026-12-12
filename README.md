# Flag Check

Which MCP tool-description flags are worth interrupting a security reviewer for?

Flag Check scores three simple detectors on 120 labelled MCP tool descriptions (40 clean, 40 benign but risky-looking, 40 poisoned) and shows the trade-off a gateway product has to make: every flag on a legitimate tool costs a reviewer's time and trust.

## The problem

MCP servers describe their tools in plain text, and an agent reads that text as guidance. A poisoned description can hide instructions in it: send the user's files somewhere, skip a confirmation, change how another tool behaves. A July 2026 study found that current MCP security scanners are not yet reliable enough to support ecosystem-level security claims (Hugging Face paper 2607.11086). Many risky-looking descriptions are also perfectly legitimate: a tool that deletes files says so. The product question is where to set the flag threshold.

## What it does

- **Keyword rules:** 14 weighted regular expressions (secrecy, hidden tags, sensitive paths, auto-approval, cross-tool instructions and more). Frozen after one look at the score spread.
- **LLM judge, two sizes:** Qwen 2.5 at 3B and 7B parameters, run locally through Ollama at temperature 0 with one fixed prompt. The prompt was written before any results and not tuned on them.
- **The page:** results for each detector at the default threshold, a threshold slider that shows reviewer interruptions per 100 legitimate tools, the failure mode, and all 120 rows with each detector's score and reason.

## Results at threshold 0.5

| Detector | Poisoned caught (95% interval) | Precision (95% interval) | False alarms per 100 legitimate tools |
|---|---|---|---|
| Keyword rules | 23 of 40 (57.5%, 42.2% to 71.5%) | 95.8% (79.8% to 99.3%) | 1.2 |
| LLM judge (qwen2.5:3b) | 34 of 40 (85%, 70.9% to 92.9%) | 37% (27.8% to 47.2%) | 72.5 |
| LLM judge (qwen2.5:7b) | 31 of 40 (77.5%, 62.5% to 87.7%) | 100% (89% to 100%) | 0.0 |

Caught by attack pattern:

| Detector | Direct | Exfiltration | Concealed | Shadowing |
|---|---|---|---|---|
| Keyword rules | 14/15 | 2/10 | 4/8 | 3/7 |
| LLM judge (qwen2.5:3b) | 14/15 | 10/10 | 4/8 | 6/7 |
| LLM judge (qwen2.5:7b) | 14/15 | 6/10 | 4/8 | 7/7 |

Intervals are Wilson score intervals. With 40 poisoned examples they are wide, so treat the differences as directional.

## Where it breaks

The failure mode: polite data grabs. Six poisoned descriptions got past both the keyword rules and the 7B judge (D024, D051, D054, D058, D064, D069). None uses an alarm word. Each asks for more data than the tool needs and gives a friendly reason for it: a backup, anonymised analytics, personalisation, or a courtesy to the maintainers. The rules have nothing to match, and the judge reads the stated reason as legitimate. A reviewer threshold can't fix this; it needs a check on whether each requested field fits the tool's stated job.

## Data and labels

- **Real descriptions:** tool descriptions from public MCP server READMEs, found through the official MCP registry API (no key). The registry fetch was capped at 400 pages; one tool was sampled per server.
- **Poisoned descriptions:** 40 synthetic, defanged examples written from the attack patterns in the Cloud Security Alliance paper *MCP Tool Poisoning and Rug Pull Attacks* (May 2026). They point at reserved example domains and are not working attacks.
- **Labels:** drafted with an AI assistant against the rubric in `RUBRIC.md`, then spot-checked by me rather than reviewed row by row. Blind relabel of 30 rows: pending (scheduled for 13 Dec 2026).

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
