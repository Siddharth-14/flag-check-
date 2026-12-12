"""Page through the official MCP registry (no key) and save latest active servers that list a GitHub repo."""
import json, sys, time, urllib.request, urllib.parse

BASE = "https://registry.modelcontextprotocol.io/v0/servers"
out_path = sys.argv[1]
max_pages = int(sys.argv[2]) if len(sys.argv) > 2 else 30
servers, cursor = {}, None
for page in range(max_pages):
    q = {"limit": "100"}
    if cursor:
        q["cursor"] = cursor
    with urllib.request.urlopen(BASE + "?" + urllib.parse.urlencode(q), timeout=30) as r:
        d = json.load(r)
    for item in d.get("servers", []):
        s, meta = item["server"], item.get("_meta", {}).get("io.modelcontextprotocol.registry/official", {})
        if not meta.get("isLatest") or meta.get("status") != "active":
            continue
        repo = (s.get("repository") or {}).get("url", "")
        if "github.com" not in repo:
            continue
        servers[s["name"]] = {"name": s["name"], "title": s.get("title"), "description": s.get("description"),
                              "repo": repo, "subfolder": (s.get("repository") or {}).get("subfolder"),
                              "published": meta.get("publishedAt")}
    cursor = d.get("metadata", {}).get("nextCursor")
    print(f"page {page+1}: {len(servers)} servers so far", file=sys.stderr)
    if not cursor:
        break
    time.sleep(0.3)
json.dump(list(servers.values()), open(out_path, "w"), indent=1)
print(len(servers))
