# 12-20 GB repositories: deployment and capacity notes

MasterCode Owl does not upload a 12-20 GB repository through the Rust Worker. The Worker receives a small scan request and forwards it to a background analysis runner.

## How the large scan works

1. The runner performs a shallow partial clone with Git blob filtering. It reads commit/tree metadata before fetching file contents.
2. It excludes generated directories, dependency folders, common binary/media/archive extensions and individual files above the configured size limit.
3. It materializes selected text/source files in bounded 512 MiB shards.
4. It runs each installed static analyzer against the shard, saves normalized findings and proceeds to the next shard.
5. Findings are deduplicated by stable fingerprint. Analyzer failures, missing tools, skipped files and source-budget truncation remain visible in the report.

## Profile defaults

| Profile | Maximum selected source bytes |
|---|---:|
| Quick | 250 MiB |
| Standard | 2 GiB |
| Deep | 20 GiB |

यह budget repository की सभी चुनी हुई source/configuration files का कुल योग है; यह एक अकेली 20 GiB source file को parse करने की क्षमता नहीं है। Default `MAX_FILE_BYTES` 50 MiB है, इसलिए इससे बड़ी single file skip होती है। Actual capacity profile cap और `MAX_SOURCE_BYTES` में जो कम हो, उतनी है। Excluded file types, generated directories और total source budget से आगे की files भी report में skip होती हैं। The report contains skip counters.

## Local / external runner

The included `compose.yaml` defines a 12 GiB RAM / 4 CPU example with a persistent `/work` volume and a persistent SQLite `/data` volume. Use a host with at least 40 GB free working disk for a full 20 GB source budget; increase CPU/RAM and disk according to repository shape and analyzer count. The compose file is a starting resource profile, not a capacity guarantee.

Run:

```bash
cp .env.runner.example .env
# Edit .env and set RUNNER_TOKEN to a long random value.
docker compose up -d --build
```

The service is bound to `127.0.0.1:4000`; put a TLS reverse proxy and network allow-list in front of it before connecting Cloudflare Pages. Set `ANALYSIS_RUNNER_URL` and `ANALYSIS_RUNNER_TOKEN` as Pages project secrets; for this deployment use `wrangler pages secret put ... --project-name polyglotarium`. A separately deployed Rust Worker needs its own Worker secrets.

## Cloudflare Container constraint

Cloudflare's published Container table lists 20 GB disk for standard-4, the largest named standard instance. That disk has to hold the runtime, Git metadata, current shard, scanner databases and scratch files. For that reason, do not set a 20 GiB source budget on a standard-4 Container and assume it will fit. A safer Cloudflare Container setting is a smaller source cap (for example 8-12 GiB) after testing against the actual instance. For full 20 GiB source analysis, prefer an external runner with 40 GB or more free work disk, or a future R2-backed shard service that does not retain fetched Git blobs locally.

## R2 uploads

Large archive upload is a separate feature from Git URL scanning. When archive ingestion is implemented, issue short-lived presigned multipart URLs so the browser uploads directly to R2. Do not send large archive bytes through the Worker API. The current starter has not implemented R2 multipart upload endpoints or resumable archive-job orchestration.

## Important scan coverage limits

- Current runner scans the selected commit tree, not all commit history.
- The current local analyzers do not offer full interprocedural semantic analysis across all languages. CodeQL and compiler/type-checker workflows are configured in GitHub Actions for supported languages.
- File-level shard scanning may weaken analysis that needs the whole monorepo or multi-file build graph. Build-graph-aware analysis must use separate project-specific jobs.
- The runner does not execute repository code, build scripts, tests or package installation hooks.
