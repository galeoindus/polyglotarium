const MODEL = "@cf/meta/m2m100-1.2b";
const LANG = {
  af:"afrikaans", am:"amharic", ar:"arabic", ast:"asturian", az:"azerbaijani", ba:"bashkir", be:"belarusian", bg:"bulgarian", bn:"bengali", br:"breton", bs:"bosnian", ca:"catalan", ceb:"cebuano", cs:"czech", cy:"welsh", da:"danish", de:"german", el:"greek", en:"english", eo:"esperanto", es:"spanish", et:"estonian", fa:"persian", ff:"fulah", fi:"finnish", fr:"french", fy:"western frisian", ga:"irish", gd:"scottish gaelic", gl:"galician", gu:"gujarati", ha:"hausa", he:"hebrew", hi:"hindi", hr:"croatian", ht:"haitian creole", hu:"hungarian", hy:"armenian", id:"indonesian", ig:"igbo", ilo:"iloko", is:"icelandic", it:"italian", ja:"japanese", jv:"javanese", ka:"georgian", kk:"kazakh", km:"khmer", kn:"kannada", ko:"korean", lb:"luxembourgish", lg:"ganda", ln:"lingala", lo:"lao", lt:"lithuanian", lv:"latvian", mg:"malagasy", mi:"maori", mk:"macedonian", ml:"malayalam", mn:"mongolian", mr:"marathi", ms:"malay", my:"burmese", ne:"nepali", nl:"dutch", nso:"northern sotho", ny:"chichewa", oc:"occitan", pa:"punjabi", pl:"polish", ps:"pashto", pt:"portuguese", ro:"romanian", ru:"russian", sd:"sindhi", si:"sinhala", sk:"slovak", sl:"slovenian", sn:"shona", so:"somali", sq:"albanian", sr:"serbian", ss:"swati", su:"sundanese", sv:"swedish", sw:"swahili", ta:"tamil", te:"telugu", th:"thai", tl:"tagalog", tn:"tswana", tr:"turkish", uk:"ukrainian", ur:"urdu", uz:"uzbek", vi:"vietnamese", xh:"xhosa", yi:"yiddish", yo:"yoruba", zh:"chinese"
};
const cors = {"access-control-allow-origin":"*","access-control-allow-methods":"GET,POST,OPTIONS","access-control-allow-headers":"content-type","access-control-max-age":"86400"};
const json = (data, status=200, headers={}) => new Response(JSON.stringify(data), {status, headers:{...cors,"content-type":"application/json; charset=utf-8",...headers}});
const normalizeCode = code => String(code || "").toLowerCase().split("-")[0];

async function listLanguages(env) {
  const cache = caches.default;
  const key = new Request("https://polyglotarium-cache.invalid/languages-v1");
  const cached = await cache.match(key);
  if (cached) return cached;
  const url = "https://meta.wikimedia.org/w/api.php?action=sitematrix&format=json&smtype=language&smlangprop=code%7Cname%7Clocalname%7Cdir%7Csite&smlimit=5000&origin=*";
  const upstream = await fetch(url, {headers:{"user-agent":"Polyglotarium/1.0 (language catalog; contact: project maintainers)"}});
  if (!upstream.ok) throw new Error("Wikimedia language catalog is temporarily unavailable");
  const raw = await upstream.json();
  const langs = [];
  for (const [key, group] of Object.entries(raw.sitematrix || {})) {
    if (key === "count" || !group || !group.code) continue;
    const code = group.code;
    const wiki = (group.site || []).find(s => s.code === "wiki" || String(s.dbname || "").endsWith("wiki"));
    langs.push({code, name:group.name || code, nativeName:group.localname || group.name || code, direction:group.dir || "ltr", wikipedia:!!wiki, translationSupported:!!LANG[normalizeCode(code)], modelLanguage:LANG[normalizeCode(code)] || null});
  }
  langs.sort((a,b)=>a.name.localeCompare(b.name));
  const response = json({source:"Wikimedia SiteMatrix",updatedAt:new Date().toISOString(),count:langs.length,languages:langs});
  await cache.put(key, response.clone(), {expirationTtl:86400});
  return response;
}

export default {
 async fetch(request, env) {
  const url = new URL(request.url);
  if (request.method === "OPTIONS") return new Response(null,{status:204,headers:cors});
  if (url.pathname === "/api/health") return json({ok:true,service:"Polyglotarium API",version:"3.0.0",engine:env.AI?"cloudflare-workers-ai":"catalog-only"});
  if (url.pathname === "/api/languages" && request.method === "GET") {
    try { return await listLanguages(env); } catch(e) { return json({error:"language_catalog_unavailable",message:e.message},502); }
  }
  if (url.pathname === "/api/translate" && request.method === "POST") {
    if (!env.AI) return json({error:"ai_binding_missing",message:"Bind Workers AI as `AI` in wrangler.toml before translating."},503);
    let body; try { body=await request.json(); } catch { return json({error:"invalid_json"},400); }
    const text = typeof body.text === "string" ? body.text.trim() : "";
    const source = normalizeCode(body.source || "en"); const target = normalizeCode(body.target || "hi");
    if (!text) return json({error:"empty_text",message:"Text is required."},400);
    if (text.length > 5000) return json({error:"text_too_long",message:"Maximum input length is 5,000 characters."},413);
    if (!LANG[source] || !LANG[target]) return json({error:"unsupported_language",message:"One or both language codes are not supported by this translation model."},422);
    if (source === target) return json({translation:text,source,target,model:MODEL,provider:"Cloudflare Workers AI",unchanged:true});
    try {
      const result = await env.AI.run(MODEL,{text,source_lang:LANG[source],target_lang:LANG[target]});
      const translated = result?.translated_text || result?.translation || result?.response;
      if (typeof translated !== "string" || !translated.trim()) throw new Error("Model returned no translation");
      return json({translation:translated,source,target,model:MODEL,provider:"Cloudflare Workers AI"});
    } catch(e) { return json({error:"translation_failed",message:e.message || "Translation failed"},502); }
  }
  return json({error:"not_found",routes:["GET /api/health","GET /api/languages","POST /api/translate"]},404);
 }
};
