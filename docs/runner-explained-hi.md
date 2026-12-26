# Runner क्या है? — Polyglotarium का हिंदी तकनीकी नोट

## सीधा जवाब

**Runner कोई व्यक्ति, अलग कंपनी या बाहरी scanning website नहीं है।** यह इसी repository में रखा गया backend program/service है। इसका मुख्य code `runner/main.py` में है; container बनाने के निर्देश `runner/Dockerfile` में हैं; local service wiring `compose.yaml` में है। इसे चलाने वाला computer/container ही runtime है।

## Cloudflare Pages और Runner अलग क्यों हैं?

- **Cloudflare Pages** वेबसाइट के HTML, CSS, JavaScript और Pages Functions (`functions/api/*`) serve करता है।
- **Pages Function** browser से request लेकर validation, authentication और API gateway का काम करती है।
- **Runner** Git repository clone करता है, सीमित source files पढ़ता है और native analysis programs चलाता है। इसके लिए filesystem, process execution, CPU, memory और समय की सीमा चाहिए।
- **Cloudflare Pages अपने आप Docker container नहीं चलाता।** इसलिए Pages पर वेबसाइट होने का अर्थ यह नहीं कि उसी Pages deployment में native scanner भी चल रहा है। Runner को अलग container-capable runtime पर deploy करना और Pages से HTTPS द्वारा जोड़ना आवश्यक है।

## क्या सब कुछ अपना है?

| हिस्सा | स्थिति |
|---|---|
| Frontend, Pages API gateway, scanner orchestration, job model, finding normalization, triage और report contract | इस repository का अपना code |
| Runner container recipe और local Compose setup | इसी repository में |
| SQLite job/triage persistence | Runner के अपने code द्वारा; mounted persistent volume जरूरी |
| Semgrep, Trivy, Gitleaks, OSV-Scanner, Checkov, Bandit, Ruff, ShellCheck, zizmor, actionlint | अलग-अलग upstream open-source analyzer tools; Polyglotarium इन्हें orchestrate करता है, इनका upstream source स्वयं नहीं लिखता |
| Cloudflare Pages / container host / GitHub or GitLab | hosting और public source repository providers; ये Polyglotarium का code नहीं हैं |
| Workers AI / OpenRouter | वैकल्पिक AI inference providers; AI response generation इनके बिना सीमित/local retrieval mode में रहती है |

इसलिए सही वर्णन है: **अपना product code और अपना scanner service, लेकिन स्थापित analyzer engines और hosting providers के साथ।** “पूरी तरह बिना किसी बाहरी dependency के” कहना सही नहीं होगा।

## Request कैसे चलती है?

1. Browser `POST /api/repo/scan` भेजता है।
2. Cloudflare Pages Function URL और branch validate करती है।
3. Pages Function secret token के साथ Runner के `/scan` endpoint को HTTPS request भेजती है।
4. Runner job को SQLite में दर्ज करता है और `202 + job_id` देता है।
5. Runner public GitHub/GitLab repository का सीमित clone/tree inventory करता है; target repository के build scripts या package install hooks execute नहीं करता।
6. उपलब्ध analyzers अलग-अलग चलाए जाते हैं। Missing/failed/timed-out analyzer को successful नहीं माना जाता।
7. Browser job status poll करता है और report दिखाता है।

## अभी क्या configure करना बाकी है?

- Container runtime पर `mastercode-owl-runner` image deploy करें।
- Runner में secret `RUNNER_TOKEN` रखें।
- Runner को TLS/HTTPS endpoint के पीछे रखें; container port को सीधे public न खोलें।
- Cloudflare Pages project में `ANALYSIS_RUNNER_URL` और `ANALYSIS_RUNNER_TOKEN` secrets रखें। Token का मान Runner के `RUNNER_TOKEN` से समान होना चाहिए।
- `/api/health` पर `repository_scanner.state` को `online` या `partial` देखें। `not-configured`, `unreachable` या `authentication-error` होने पर वास्तविक repository scan सक्षम नहीं है।

## ईमानदार सीमाएँ

वर्तमान Runner एक process-local asyncio task dispatcher और SQLite का उपयोग करता है। Restart के बाद queued/running jobs को फिर से queue किया जाता है, लेकिन बीच में चल रहा scan शुरुआत से दोबारा चल सकता है; shard-level checkpointing और multi-instance distributed queue अभी implemented नहीं हैं। SQLite volume persistent होना चाहिए। Deep profile का 20 GiB cap hosting machine की वास्तविक disk/RAM क्षमता की गारंटी नहीं है। केवल public GitHub/GitLab repositories समर्थित हैं; private repository access अभी नहीं।

कोई finding न मिलना code के सुरक्षित, सही या production-ready होने का प्रमाण नहीं है। Report में analyzer coverage, skipped files और partial-scan warnings देखना जरूरी है।
