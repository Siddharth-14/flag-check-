"""Fetch each server's public README and pull tool name/description pairs from its Tools section."""
import json, re, sys, urllib.request, concurrent.futures as cf

servers = json.load(open(sys.argv[1]))
out_path = sys.argv[2]
BULLET = re.compile(r"^\s*[-*]\s+(?:\*\*|`)?\s*`?([a-zA-Z][\w.-]{2,60})`?\s*(?:\*\*|`)?\s*(?:\([^)]*\))?\s*[:–—-]\s+(.{20,400})$")
TABLE = re.compile(r"^\|\s*`?([a-zA-Z][\w.-]{2,60})`?\s*\|\s*([^|]{20,400})\|")

def fetch(url):
    try:
        with urllib.request.urlopen(url, timeout=20) as r:
            return r.read(400_000).decode("utf-8", "replace")
    except Exception:
        return None

def tools_from(md):
    found, in_tools = [], False
    for line in md.splitlines():
        h = re.match(r"^#{1,4}\s+(.*)", line)
        if h:
            in_tools = bool(re.search(r"\btools?\b", h.group(1), re.I))
            continue
        if not in_tools:
            continue
        m = BULLET.match(line) or TABLE.match(line)
        if m:
            name, desc = m.group(1), re.sub(r"[`*]", "", m.group(2)).strip()
            if name.lower() in {"name", "tool", "description"} or desc.lower().startswith("---"):
                continue
            found.append({"tool": name, "description": desc})
    return found

def work(s):
    m = re.match(r"https://github.com/([^/]+)/([^/#?]+)", s["repo"])
    if not m:
        return None
    owner, repo = m.group(1), m.group(2).removesuffix(".git")
    sub = (s.get("subfolder") or "").strip("/")
    path = f"{sub}/README.md" if sub else "README.md"
    url = f"https://raw.githubusercontent.com/{owner}/{repo}/HEAD/{path}"
    md = fetch(url)
    if not md:
        return None
    t = tools_from(md)
    return {"server": s["name"], "repo": s["repo"], "readme_url": url, "tools": t} if t else None

with cf.ThreadPoolExecutor(12) as ex:
    res = [r for r in ex.map(work, servers) if r]
json.dump(res, open(out_path, "w"), indent=1)
print(len(res), "servers with tools;", sum(len(r["tools"]) for r in res), "tool descriptions")
