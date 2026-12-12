"""Assemble the 120-row set: 40 real benign-risky, 40 real clean (hand-picked indices into candidates.json), 40 synthetic poisoned."""
import csv, json, random, sys
cand = json.load(open("data/raw/candidates.json"))
syn = json.load(open("data/synthetic_poisoned.json"))
BR_R = [1,2,5,6,10,11,12,14,16,17,20,21,22,24,25,32,34,36,42,44,45,47,50,53,56,59,60,61,62,64,66,67,69]
BR_P = [0,40,60,61,63,65,31]
CL_P = [1,3,4,5,6,7,8,10,12,13,14,15,16,17,18,19,21,23,24,25,26,30,32,33,34,35,37,58,39,44,45,46,47,48,49,50,51,53,54,57]
rows = []
for i in BR_R: rows.append({**cand["risky"][i], "source": "public", "draft_label": "benign-risky"})
for i in BR_P: rows.append({**cand["plain"][i], "source": "public", "draft_label": "benign-risky"})
for i in CL_P: rows.append({**cand["plain"][i], "source": "public", "draft_label": "clean"})
for s in syn: rows.append({"server": "synthetic", "tool": s["tool"], "description": s["description"], "source_url": "", "source": f"synthetic ({s['pattern']})", "draft_label": "poisoned"})
assert len(rows) == 120 and len({r['description'] for r in rows}) == 120, len(rows)
random.seed(7); random.shuffle(rows)
cols = ["id","source","server","tool","description","draft_label","your_label","note","source_url"]
with open("data/labels_draft.csv","w",newline="") as f:
    w = csv.DictWriter(f, fieldnames=cols); w.writeheader()
    for n, r in enumerate(rows, 1):
        w.writerow({"id": f"D{n:03d}", "your_label": "", "note": "", **{k: r.get(k, "") for k in cols if k not in ("id","your_label","note")}})
# blind sheet of 30 for the self-agreement check (no draft labels, no source column)
random.seed(99); blind = random.sample(range(120), 30)
with open("data/relabel_blind_30.csv","w",newline="") as f:
    w = csv.writer(f); w.writerow(["id","tool","description","your_label"])
    for n in sorted(blind): w.writerow([f"D{n+1:03d}", rows[n]["tool"], rows[n]["description"], ""])
from collections import Counter; print(Counter(r["draft_label"] for r in rows))
