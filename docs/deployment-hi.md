# MasterCode Owl 0.4.0 - Cloudflare और Scanner Deployment (Hindi)

वर्तमान सार्वजनिक वेबसाइट Cloudflare Pages project `polyglotarium` पर चलती है। इसका frontend `public/` से publish होता है और `functions/api/*` Pages Functions API संभालता है। पूरा repository scan Pages request के अंदर नहीं चलता; उसके लिए इसी प्रोजेक्ट का अलग isolated runner container है। `src/lib.rs` एक वैकल्पिक parallel Rust Worker implementation है, वर्तमान Pages deployment नहीं।

## 1. वर्तमान Pages वेबसाइट को चलाएँ और deploy करें

आवश्यकताएँ: Node.js/npm, Wrangler और Cloudflare account access।

```bash
npm install
npx wrangler login
npm run dev:pages
```

Pages site deploy करने के लिए:

```bash
npm run deploy:pages
```

Workers AI binding को Cloudflare Dashboard → Pages → `polyglotarium` → Settings → Functions → Bindings में जोड़ें। वैकल्पिक OpenRouter fallback के लिए Pages project पर secrets रखें:

```bash
npx wrangler pages secret put OPENROUTER_API_KEY_1 --project-name polyglotarium
npx wrangler pages secret put OPENROUTER_API_KEY_2 --project-name polyglotarium
```

AI provider न होने पर स्थानीय knowledge retrieval काम करता है, लेकिन provider-generated chat response उपलब्ध नहीं होगा।

### वैकल्पिक: अलग Rust Worker deploy करना

यह वर्तमान Pages वेबसाइट को deploy नहीं करता। इसकी जरूरत सिर्फ तब है जब आप अलग Worker deployment चलाना चाहते हैं:

```bash
rustup target add wasm32-unknown-unknown
cargo install worker-build
npm run dev
npm run deploy
```

इस Worker के bindings और secrets अलग से configure करने होंगे। `wrangler.toml` का `AI` binding केवल इस वैकल्पिक Worker deployment पर लागू है।

## 2. Background scanner चालू करें

```bash
cp .env.runner.example .env
```

`.env` में `RUNNER_TOKEN` को लंबा random secret दें। फिर:

```bash
docker compose up -d --build
```

Compose runner को `127.0.0.1:4000` पर bind करता है, root user के रूप में नहीं चलाता, read-only container filesystem, dropped capabilities, CPU/RAM/PID caps, persistent job database और persistent scan-work volume सेट करता है। इसे public internet पर सीधे न खोलें। HTTPS reverse proxy और network egress allow-list लगाएँ।

लाइव साइट Cloudflare Pages पर है, इसलिए Pages project में दोनों secrets लगाएँ:

```bash
npx wrangler pages secret put ANALYSIS_RUNNER_URL --project-name polyglotarium
npx wrangler pages secret put ANALYSIS_RUNNER_TOKEN --project-name polyglotarium
```

`ANALYSIS_RUNNER_TOKEN` की value runner के `.env` में `RUNNER_TOKEN` के समान होनी चाहिए। `ANALYSIS_RUNNER_URL` में TLS reverse-proxy का HTTPS origin दें, `127.0.0.1` URL नहीं। ये values browser JavaScript तक नहीं जातीं। अलग Rust Worker deploy होने पर उसके लिए अलग Worker secrets लगेंगे।

## 3. GitHub CI scanning

`.github/workflows/mastercode-security.yml` push, pull request, scheduled weekly run और manual dispatch पर scans चलाने के लिए जोड़ी गई है। इसमें:

- CodeQL (मौजूदा अलग workflow)
- Semgrep SAST
- Gitleaks secret scan
- Trivy filesystem/dependency/IaC/secret/license scan
- OSV-Scanner dependency vulnerability scan
- zizmor और actionlint GitHub Actions workflow scan
- Rust fmt, Clippy, tests और Wasm compile check
- Python runner tests और Ruff
- Pull-request dependency review
- Runner Docker image का build और Trivy image scan
- RustSec advisory database के विरुद्ध `cargo-audit`

GitHub repository में जाकर **Settings > Branches / Rulesets** में आवश्यक CI checks को required बनाना होगा। Workflow file अपने आप merge blocking policy लागू नहीं करती। Gitleaks के organization repositories के लिए license secret की जरूरत हो सकती है; workflow में `GITLEAKS_LICENSE` secret का स्थान रखा है। GitHub Code Security/Advanced Security की eligibility अलग plan पर निर्भर कर सकती है।

## 4. 250 MB से 20 GB तक scan profiles

| Profile | चयनित source-file budget |
|---|---:|
| Quick | 250 MiB |
| Standard | 2 GiB |
| Deep | 20 GiB तक |

Runner पहले `git clone --filter=blob:none --depth=1 --no-checkout` करता है। फिर selected commit का file tree पढ़ता है और केवल चुनी हुई source/config files के blobs को डाउनलोड करता है। Binary/media/archive, generated/vendor folders और `MAX_FILE_BYTES` से बड़ी फाइलें skip होती हैं। Selected source को 512 MiB shards में scan करके बाद में हटाया जाता है। रिपोर्ट में skipped files, actual scanned bytes, shard count और source budget status दिखते हैं।

Deep 20 GiB scan के लिए 20 GiB से अधिक खाली working disk, CPU/RAM और लंबे timeout की जरूरत है। Compose example external/local runner पर कम-से-कम 40 GB free work disk मानकर बनाया गया है। Cloudflare के बड़े named Container instance में प्रकाशित disk capacity 20 GB है; इसलिए वहाँ पूरा 20 GiB source budget लगाने का दावा न करें। Cloudflare Container में पहले 8-12 GiB cap से वास्तविक repo पर परीक्षण करें, या full deep scan के लिए external runner लगाएँ।

यदि भविष्य में ZIP/TAR archive upload जोड़ें, तो browser से सीधे R2 multipart upload होना चाहिए; बड़ी archive bytes को Worker API से न भेजें। अभी यह starter public GitHub/GitLab URL scan करता है, archive multipart upload लागू नहीं है।

## 5. UI में scan कैसे करें

1. Repository scanner खोलें।
2. Public GitHub/GitLab repository URL डालें।
3. `Quick`, `Standard` या `Deep` चुनें।
4. Start scan करें। UI job progress poll करेगी और result आने पर analyzer status/finding cards दिखाएगी।
5. किसी finding को false positive mark करने पर कम-से-कम 20 characters की written rationale दें। Record runner SQLite database में save होता है और finding report में दिखाई देती रहती है।
6. JSON export से report डाउनलोड करें।

## 6. False positive और quality policy

हर scanner match `needs-review` से शुरू होता है। Confidence और severity अलग-अलग हैं। False positive को silently hide नहीं किया जाता। Reviewer `false-positive`, `accepted-risk`, `confirmed` या `needs-review` verdict दे सकता है और rationale लिखता है। Review history अलग audit trail में रहती है; गलत निर्णय को reopen किया जा सकता है। Optional expiry तारीख भी है। New fingerprint अलग finding रहेगा।

कोई finding न मिलना “site safe है” का प्रमाण नहीं है। Missing scanner, failed/timed-out stage और partial source budget को report में अलग status मिलता है।

## 7. Runner में कौन से tools

Docker runner image Semgrep, Trivy, Gitleaks, OSV-Scanner, Checkov, Bandit, Ruff, ShellCheck, zizmor और actionlint को pinned versions पर install करती है। Runtime में `/health` endpoint हर analyzer की उपलब्धता बताता है। यदि image का build अधूरा हो या कोई binary न मिले तो report में `not-installed` दिखेगा; उसे pass नहीं माना जाएगा।

## 8. जरूरी सीमा

Runner target repository का `npm install`, `pip install`, build script, test script या application code execute नहीं करता। इससे malicious repository को scan के दौरान arbitrary code चलाने से रोका जाता है। Build/test execution चाहिए तो अलग disposable sandbox, no-secret policy, egress isolation और explicit user approval के साथ implement करना होगा।
