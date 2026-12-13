# Module — ship: config, deploy, CI and the release

**Trigger:** "deploy", "it works locally but not in production", "set up CI", a `_headers`/`nginx.conf`/`vercel.json`/`wrangler.toml` change, a cache or CSP problem, "the old version is still showing", a release bump, a rollback.

The code can be correct and the deployment still wrong. This lane covers everything between a green test suite and a reader seeing the page.

## 1. The three states that are never the same

| State | Where it lives | How it drifts |
|---|---|---|
| What the repository says | the working tree | generated files committed by hand |
| What the build produced | the artefact | a step that silently no-ops |
| What the reader gets | the edge | cache, a stale deploy, a preview URL |

Every "it works locally" bug is a difference between two of those. Name which two before you change anything.

## 2. Headers: the rules stack, and the broadest one wins first

On Cloudflare Pages (and most static hosts) **every matching rule applies and the values are joined**. A `Cache-Control` on `/*` therefore poisons every narrower rule, and the first `max-age` a cache reads is the one that counts.

- Put the **broadest** rule first and detach with `! Header-Name` where the host supports it (Pages does).
- Never put `Cache-Control` in a catch-all that also covers hashed assets.
- Content that changes per deploy (HTML) revalidates: `no-cache` keeps the copy and re-checks it — `no-store` throws away the back/forward cache for no gain.
- Hashed, immutable assets get `max-age=31536000, immutable`; **only** when the URL changes with the content. A bundle named from a list of file names rather than their bytes does not qualify.

## 3. CSP: start from what the page actually loads

Read the network panel, not your intentions. Then:

- `script-src 'self'` unless a host is genuinely needed; `'unsafe-inline'` only where a framework forces it, and say so in a comment.
- No wildcard host that covers other people's subdomains (`https://*.workers.dev`, `*.github.io`) — that is an exfiltration path for any injected string.
- Drop origins nothing references. An unused `style-src` origin is a live risk with no benefit.
- Keep the policy in **one** place; if it is duplicated in a middleware and a headers file, assert in a test that the two strings are byte-identical.

## 4. Publish only the site

A static host configured with the repository root as its output directory publishes **everything** — scripts, tests, CI config, lockfiles, `.md` notes, and the source of your functions.

- Add an ignore file (`.assetsignore` on Pages, `.vercelignore`, `.dockerignore`) listing every non-page path.
- Belt and braces: keep `robots.txt` `Disallow` rules for the same paths. A file that is not deployed cannot leak, and one that is should not be indexed.
- After the first deploy, fetch two or three paths that must **not** exist (the manifest, a file from the build directory) and confirm they 404.

## 5. Secrets and environment

- A key in the client bundle is public, permanently, even after you rotate it.
- Server code reads secrets from the platform's environment, never from a committed file; a `.env.example` with placeholder names is fine, a `.env` is not.
- A response must not echo a provider's error text: it names which secret is missing and which upstream refused. Log it with a reference id, return a stable sentence.
- Configuration errors (no provider, no binding) are the exception — they are safe to show and tell the operator what to fix.

## 6. CI: a gate that cannot fail is decoration

For every workflow, ask **"what would make this red?"** and then check that the thing it protects is actually tested:

- The test step runs the suite, not a subset that happens to pass.
- The build step fails on a missing file (`readSheet` throwing beats returning an empty string).
- The version/bump workflow does not push with a token that suppresses the workflows it is supposed to trigger.
- A browser check treats a failed same-origin subresource as a failure — filtering out `404` and `Failed to load resource` makes the whole check meaningless.
- Pin the tools CI downloads (`playwright`, `axe-core`); `npx <latest>` makes the gate depend on somebody else's release schedule.

## 7. Release and rollback

- **One command releases**: bump, stamp every asset URL and every page's build id, write the changelog entry. Hand-editing versions is how a footer shows a version from six releases ago.
- **Stamp after the commit exists**, or every release records the parent SHA and the "is the live site the commit we pushed" check can never pass.
- Every deploy must be reversible: know the previous build id, and how to serve it, before you ship.
- After deploying, fetch the live page and assert the build id it reports equals the one you pushed. If it does not, the deploy did not land — do not report success.

## 8. The check list

- [ ] The published tree contains pages and assets only — proved by fetching a path that must 404
- [ ] Cache rules: hashed assets immutable, HTML revalidating, nothing contradictory
- [ ] CSP has no unused origin and no wildcard over someone else's subdomains
- [ ] No secret in the client bundle, the repository, or any response body
- [ ] Every CI gate can go red, and one of them actually did once
- [ ] The live build id matches the commit that was pushed
- [ ] The rollback step is written down, not remembered
