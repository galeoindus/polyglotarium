#!/usr/bin/env python3
"""Refresh Wikimedia SiteMatrix metadata and annotate configured AI adapter support."""
import json, urllib.request, pathlib, datetime
ROOT = pathlib.Path(__file__).resolve().parents[1]
URL = "https://meta.wikimedia.org/w/api.php?action=sitematrix&format=json&smtype=language&smlangprop=code%7Cname%7Clocalname%7Cdir%7Csite&smlimit=5000&origin=*"
req = urllib.request.Request(URL, headers={"User-Agent":"Polyglotarium/4.0 (language catalogue; no article scraping)"})
with urllib.request.urlopen(req, timeout=45) as response:
    raw = json.load(response)
model_map = json.loads((ROOT / "data" / "model-language-support.json").read_text(encoding="utf-8"))
model_codes = {row["code"] for row in model_map["languages"]}
pack_index_path = ROOT / "data" / "language-packs.index.json"
pack_index = json.loads(pack_index_path.read_text(encoding="utf-8")) if pack_index_path.exists() else {"packs": []}
packs = {row["code"]: row for row in pack_index.get("packs", [])}
languages=[]
for key, group in raw.get("sitematrix", {}).items():
    if key == "count" or not isinstance(group, dict) or not group.get("code"): continue
    code=group["code"].lower().split("-")[0]
    sites=group.get("site", [])
    has_wikipedia=any(s.get("code")=="wiki" or str(s.get("dbname","")).endswith("wiki") for s in sites)
    pack=packs.get(code)
    languages.append({
        "code":group["code"],"name":group.get("name",group["code"]),
        "nativeName":group.get("localname",group.get("name",group["code"])),
        "direction":group.get("dir","ltr"),"wikipedia":has_wikipedia,
        "aiTranslationAvailable":code in model_codes,
        "languagePackAvailable":bool(pack),
        "languagePackStatus":pack.get("status") if pack else "catalog_only"
    })
languages.sort(key=lambda x:x["name"].casefold())
out={"source":"Wikimedia SiteMatrix API","updatedAt":datetime.datetime.now(datetime.timezone.utc).isoformat(),"count":len(languages),"languages":languages}
path=ROOT/"data"/"wikimedia-languages.json"
path.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(f"Wrote {len(languages)} Wikimedia language records to {path}")
