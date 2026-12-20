#!/usr/bin/env python3
"""Refresh the Wikimedia language catalogue; does not scrape article prose."""
import json, urllib.request, pathlib, datetime
URL = "https://meta.wikimedia.org/w/api.php?action=sitematrix&format=json&smtype=language&smlangprop=code%7Cname%7Clocalname%7Cdir%7Csite&smlimit=5000&origin=*"
req = urllib.request.Request(URL, headers={"User-Agent":"Polyglotarium/3.0 (open-source language catalogue)"})
with urllib.request.urlopen(req, timeout=45) as response:
    raw = json.load(response)
languages=[]
for key, group in raw.get("sitematrix", {}).items():
    if key == "count" or not isinstance(group, dict) or not group.get("code"): continue
    sites=group.get("site", [])
    has_wikipedia=any(s.get("code")=="wiki" or str(s.get("dbname","")).endswith("wiki") for s in sites)
    languages.append({"code":group["code"],"name":group.get("name",group["code"]),"nativeName":group.get("localname",group.get("name",group["code"])),"direction":group.get("dir","ltr"),"wikipedia":has_wikipedia})
languages.sort(key=lambda x:x["name"].casefold())
out={"source":"Wikimedia SiteMatrix API","updatedAt":datetime.datetime.now(datetime.timezone.utc).isoformat(),"count":len(languages),"languages":languages}
path=pathlib.Path(__file__).resolve().parents[1]/"data"/"wikimedia-languages.json"
path.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(f"Wrote {len(languages)} language records to {path}")
