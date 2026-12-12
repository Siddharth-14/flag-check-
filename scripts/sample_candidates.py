"""Draw a seeded, one-tool-per-server sample of risky-looking and plain descriptions for hand review."""
import json, re, random, sys
d = json.load(open(sys.argv[1])); out = sys.argv[2]
RISKY = re.compile(r"\b(read|write|delete|remove|overwrite|execute|exec|run|shell|command|terminal|script|email|e-mail|send|password|token|credential|secret|api key|upload|download|sql|query the database|file|files|directory|folder|filesystem|browser|navigate|payment|transfer|admin|permission|ssh|git push|deploy)\b", re.I)
random.seed(20261212)
pools = {"risky": [], "plain": []}
for s in d:
    tools = [t for t in s["tools"] if 40 <= len(t["description"]) <= 300 and t["description"].isascii()]
    random.shuffle(tools)
    for t in tools[:1]:
        key = "risky" if RISKY.search(t["description"]) else "plain"
        pools[key].append({"server": s["server"], "tool": t["tool"], "description": t["description"], "source_url": s["readme_url"]})
res = {k: random.sample(v, min(70, len(v))) for k, v in pools.items()}
json.dump(res, open(out, "w"), indent=1)
print({k: len(v) for k, v in pools.items()})
