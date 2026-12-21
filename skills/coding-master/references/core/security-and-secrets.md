# Security and Secrets

Written for the working developer: the defects that actually cause breaches, how to spot them in code review, and what to do instead. Not a compliance document, and not a threat-model template — the things you can find by reading a diff.

## The defects that cause most breaches

| # | Defect | Where it hides | Fix |
|---|---|---|---|
| 1 | Injection (SQL, shell, LDAP, template, NoSQL) | string-built queries, `exec`, `eval`, `os.system`, ORM `.raw()` | parameterised queries, argument arrays, allow-lists |
| 2 | Broken authorisation | an endpoint that checks *logged in* but not *owns this record* | check ownership on every object access, server-side, in the query |
| 3 | Secrets in the repo or logs | `.env` committed, tokens in URLs, debug prints | secret manager, placeholders, rotate anything leaked |
| 4 | Path traversal | file download/upload using a user-supplied name | canonicalise and verify the path stays inside the root |
| 5 | Unsafe deserialisation | `pickle`, `yaml.load`, Java `ObjectInputStream`, PHP `unserialize` | safe formats (JSON with a schema), never unpickle untrusted data |
| 6 | SSRF | fetching a URL the user supplies | allow-list hosts, block link-local and metadata IPs |
| 7 | Missing input validation | trusting length, type, range, encoding | validate at the boundary, reject early, allow-list over deny-list |
| 8 | Weak crypto | MD5/SHA1 for passwords, ECB mode, homemade crypto, static IV | argon2id/bcrypt/scrypt, AES-GCM, library defaults |
| 9 | Broken session/auth | JWT without signature check, `alg: none`, no expiry, token in `localStorage` | verify signature and claims, short expiry, httpOnly cookie |
| 10 | Vulnerable dependency | an old transitive package with a CVE | audit in CI, pin and update |
| 11 | Verbose errors in production | stack traces and SQL returned to the client | generic message to the user, detail to the log |
| 12 | Missing rate limit | login, OTP, password reset, expensive search | per-identity and per-IP limits |
| 13 | Insecure defaults | `--insecure`, `verify=False`, debug mode on, CORS `*` with credentials | secure by default, opt in explicitly |
| 14 | PII in logs and analytics | full card numbers, Aadhaar, phone, email in plaintext logs | redact at the logger, hash identifiers |
| 15 | Mass assignment | binding a request body straight onto a model | explicit field allow-list per endpoint |
| 16 | Missing tenant isolation | a query that filters by id but not by tenant | tenant id in the query, and a test that proves it |

Items 2, 15 and 16 are the same defect wearing different hats: the server trusted something the client sent. Almost every "IDOR" report is one of them.

## Injection: the shape of every instance

The rule is not "escape the string". The rule is **never build a command out of data**. Keep code and data in separate channels, and let the library do the escaping.

```python
# wrong
cur.execute(f"SELECT * FROM users WHERE email = '{email}'")
os.system("convert " + filename + " out.png")

# right
cur.execute("SELECT * FROM users WHERE email = %s", (email,))
subprocess.run(["convert", filename, "out.png"], check=True)   # no shell
```

Same rule for: `ORDER BY {column}` (allow-list the column names), `LIKE '%{q}%'` (parameterise the pattern, escape `%` and `_`), template engines (autoescape on; never `|safe` on user data), and regex built from user input (escape, or use a literal match).

The instance-per-language table, because "we use an ORM" is not a defence:

| Channel | Wrong | Right |
|---|---|---|
| SQL, Python | `cur.execute("... " + x)` | `cur.execute("... %s", (x,))` |
| SQL, Node | ``db.query(`... ${x}`)`` | `db.query('... $1', [x])` |
| SQL, Java | `stmt.executeQuery("... " + x)` | `stmt.setString(1, x)` |
| SQL, Go | `db.Query("... " + x)` | `db.Query("... $1", x)` |
| Shell | `os.system("rm " + f)` | `subprocess.run(["rm", "--", f])` |
| Shell, Node | `exec('ls ' + d)` | `execFile('ls', [d])` |
| Template | `render_string(user_html)` | `render(template, {x: user_html})` with autoescape |
| NoSQL | `{"$where": user}` or `{"u": {"$ne": None}}` built from JSON | typed query builders; reject keys starting with `$` |
| LDAP | `"(uid=" + u + ")"` | the library's escape function, or a parameterised filter |
| Header/redirect | `Location: user_url` | allow-list of paths, or validate the host |
| Log | `log.info("q=" + q)` | structured logging with a redaction filter |

Two failures that survive parameterisation. First, **identifier injection**: you cannot parameterise a table or column name, so any dynamic identifier must be checked against a literal allow-list (`{"name", "created_at", "total"}`), not escaped. Second, **second-order injection**: data is stored safely, then concatenated into a query later. Parameterise at the point of use, always, even when the value "came from our own database".

## Authorisation: the check everyone forgets

Authentication answers "who are you". Authorisation answers "may you touch *this* row". Most real breaches are a valid user reading another user's data through an endpoint that only checked the first.

```python
# wrong: any logged-in user can read any invoice
inv = db.invoice(id)
return inv

# right: ownership is part of the query, not a later if
inv = db.invoice(id, owner_id=current_user.id)
if inv is None:
    raise NotFound          # not Forbidden — do not leak existence
```

Do it in the query, so there is no code path that forgets it. For roles, centralise the policy (a middleware or a policy module) instead of scattering `if user.role == "admin"` across handlers.

The four shapes worth checking in every codebase:

1. **Object-level**: every read, write and delete by id must be scoped by the caller's tenant or owner. Grep for the pattern that is missing it: `find_by_id(`, `objects.get(pk=`, `WHERE id = $1` with no second predicate.
2. **Function-level**: an admin-only route must be gated by route, not by a hidden link in the UI. Check the router for a missing decorator or middleware.
3. **Field-level**: a user may edit their own profile but not their own `role` or `balance`. Mass assignment is this defect.
4. **State-level**: a state transition must be allowed from the current state, not just by the right actor. "User can cancel their own order" does not mean "user can cancel a shipped order".

`Forbidden` versus `NotFound` matters. Returning 403 for another tenant's record confirms the record exists; returning 404 for both does not. Pick 404 for cross-tenant object access and document it, so nobody "fixes" it back to 403.

## Path traversal and file handling

Any path built from user input is a traversal candidate. The check is not "reject `..`" — that misses `%2e%2e%2f`, absolute paths, Windows `..\`, and symlinks.

```python
import os
root = os.path.realpath("/srv/uploads")
target = os.path.realpath(os.path.join(root, user_supplied))
if os.path.commonpath([root, target]) != root:
    raise ValueError("path escapes root")
```

The rules:

- **Canonicalise first, then compare.** `realpath`/`EvalSymlinks` resolves `..`, symlinks and (on Windows) case. Compare the resolved path against the resolved root with a path-aware comparison, never a string `startswith` — `/srv/uploads-evil` starts with `/srv/uploads`.
- **Ignore the client's filename for storage.** Generate the name (a UUID plus a validated extension). Keep the original name as metadata for display, escaped at render.
- **Check the extension against an allow-list, and check the magic bytes too.** A `.png` that starts with `MZ` is an executable.
- **Store outside the web root**, or in object storage with a signed URL. A file served from the same origin as the app can be an XSS vector via `Content-Type: text/html`.
- **Set a size limit before reading the body**, at the proxy and in the handler. `Content-Length` is a claim; stream and count.
- **Never pass user paths to `tar`, `unzip`, or `rsync`** without the same canonicalisation; those tools have their own traversal behaviour.

## Secrets

- **Never in the repo.** Not in code, not in a committed `.env`, not in a test fixture, not in a Dockerfile, not in git history.
- **Never in a log, URL, error message, or analytics event.** URLs land in proxy logs and browser history.
- **Load from the environment or a secret manager**, and fail loudly at startup if absent. A silent default of `""` is how a staging key reaches production.
- **Scan for them** before every push: `gitleaks detect`, `trufflehog filesystem .`, or a pre-commit hook.
- **Rotate on exposure.** Deleting the commit does not help — it is in the reflog, the forks and the CI cache. Revoke first, then clean.
- **Scope them.** A read-only key for a read-only job. A per-environment key. Short expiry over long.
- **Never print one back.** Not into a chat, not into a report, not into a commit message. Show the first four characters and the location.

```bash
# the grep that finds most accidental commits
rg -n --hidden -g '!**/.git/**' \
  -e '(api[_-]?key|secret|password|passwd|token|private[_-]?key)[[:space:]]*[:=][[:space:]]*["'"'"'][^"'"'"']{8,}'
rg -n 'BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY'
rg -n -g '*.{json,yml,yaml,env,tf}' -e 'AKIA[0-9A-Z]{16}' -e 'ghp_[A-Za-z0-9]{36}' -e 'sk-[A-Za-z0-9]{20,}'
```

Those three patterns cover AWS access keys, GitHub tokens and generic `sk-` API keys. `gitleaks` has a few hundred more, maintained; use it rather than growing this list.

If a secret was committed, the order is: **revoke, then rotate, then remove from history**. Removal is the last step because it is the only one that does not actually restore security — the value is already in every clone, fork, CI cache and backup. `git filter-repo --path .env --invert-paths` rewrites history; it does not un-leak the key.

## Input handling: validate at the boundary

Validate once, at the edge where data enters (HTTP handler, message consumer, file parser), and convert into a typed value. After that, the rest of the code trusts the type. This is the only approach that scales.

- Length limits on every string. There is no legitimate 10 MB username.
- Numeric ranges checked, not assumed.
- Enumerations allow-listed, never deny-listed.
- File uploads: check size, extension *and* magic bytes, store outside the web root with a generated name, never trust the client's filename or content type.
- JSON: a schema, and reject unknown fields where the contract is closed.
- Reject early with a clear message; do not "clean up" hostile input and continue.
- Validate on the server even when the client validates. The client check is a courtesy, not a control.
- Validate the *shape* before the *meaning*: parse into a typed object, then apply business rules to the typed value.

One caveat that matters for injection: validation does not replace parameterisation. A field validated as "digits only" is still data; pass it as a parameter. Validation reduces the attack surface, escaping removes the channel.

## SSRF and outbound requests

Any feature that fetches a URL the user supplies — a webhook tester, an image importer, a PDF renderer, an RSS reader — is an SSRF candidate. In a cloud environment the prize is the instance metadata endpoint, which hands out credentials.

```python
# the four checks that matter, in order
1  scheme in {"http", "https"}          # no file:, gopher:, ftp:, dict:
2  host resolves to a public IP         # resolve, then check every A/AAAA answer
3  no redirects to a private IP         # re-check after each hop, or disable redirects
4  egress allow-list at the network      # the only check an attacker cannot talk past
```

Block at minimum: `127.0.0.0/8`, `10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`, `169.254.0.0/16` (link-local, and `169.254.169.254` is the AWS/GCP/Azure metadata address), `::1`, `fc00::/7`, `fe80::/10`, and `0.0.0.0/8`. Then remember that DNS rebinding defeats a check-then-fetch design: resolve, pin the IP, and connect to the pinned IP with the `Host` header preserved. Or run the fetcher in a network namespace with no route to anything internal, which is the design that does not depend on getting the list right.

## Crypto, briefly

- Passwords: `argon2id` (or bcrypt/scrypt). Never SHA-256, never MD5, never a homemade salt scheme. Compare with a constant-time function.
- Symmetric encryption: AES-GCM or ChaCha20-Poly1305 with a random nonce per message. Never ECB. Never a fixed IV. A 96-bit random nonce is safe for about 2^32 messages per key — past that, rotate the key.
- Randomness for anything security-related: the CSPRNG (`secrets`, `crypto.randomBytes`, `OsRng`, `SecureRandom`), never `random()`/`rand()`.
- Hashing for integrity: SHA-256 or better; for comparison use constant-time equality.
- TLS: verify certificates. `verify=False`, `-k`, `NODE_TLS_REJECT_UNAUTHORIZED=0` are all "we gave up" flags — if a proxy or internal CA is the reason, install the CA.
- Do not invent a protocol. Use the library's high-level API (libsodium, the platform's crypto framework, a maintained JWT library with signature verification on).
- For a JWT: verify the signature with an explicit algorithm allow-list, then check `exp`, `nbf`, `aud`, and `iss`. A library that reads `alg` from the token header without an allow-list is the `alg: none` bug.
- Passwords are hashed, not encrypted. If you can recover it, it is stored wrong.

## Dependencies and supply chain

```bash
pip-audit ; npm audit --omit=dev ; cargo audit ; govulncheck ./...
mvn org.owasp:dependency-check-maven:check ; dotnet list package --vulnerable
bundle audit check --update ; composer audit
```

- Commit the lockfile; build from it in CI.
- Audit on a schedule, not only on release day. A CVE published after your last release is still yours.
- Be suspicious of a new dependency with a name one character from a popular one (typosquatting), no repository, or a recent ownership change.
- Fewer dependencies is a security posture, not just a preference. Every one is code you did not read running with your privileges.
- Pin by hash where the ecosystem supports it (`pip --require-hashes`, `npm ci` with a lockfile, `go.sum`). A tag is mutable; a hash is not.
- Check the install hooks before adding: `npm view pkg scripts`, and read `setup.py`/`build.rs` if you add a native package.

## The review checklist

1. Does every query, shell call and template use parameters, not concatenation?
2. Does every object access check ownership, server-side, in the query?
3. Is anything secret in the diff, the config, the log, or the error message?
4. Is every user-supplied path canonicalised and confined?
5. Is every deserialisation of untrusted data using a safe format?
6. Are auth tokens verified (signature, expiry, audience) and stored safely?
7. Are errors generic to the user and detailed only in the log?
8. Are the rate limits present on the expensive and the guessable endpoints?
9. Do the dependencies audit clean?
10. Is anything fetched from a user-supplied URL?

Three more that catch what the first ten miss:

11. Does the diff add a field to a request-bound model without an allow-list (mass assignment)?
12. Does every new query that filters by id also filter by tenant or owner?
13. Does the new feature write anything to a log that a user would not want in a log?

## A worked example

A file-export endpoint, as it usually arrives: correct-looking, wrong twice.

```python
# the code in review
@app.get("/export")
def export(name: str, user: User = Depends(current_user)):
    path = os.path.join(EXPORT_DIR, name)
    with open(path, "rb") as f:
        return StreamingResponse(f)
```

Two defects, one per line. Line 1 is path traversal: `?name=../../etc/passwd` reads the file, and `?name=../../.env` reads the credentials. Line 2 is a missing authorisation check: the exports are per-user, and nothing scopes the read to `user.id`.

```python
# after review
@app.get("/export")
def export(export_id: UUID, user: User = Depends(current_user)):
    row = db.exports.get(export_id, owner_id=user.id)   # ownership in the query
    if row is None:
        raise NotFound                                   # 404, not 403
    path = os.path.realpath(os.path.join(EXPORT_DIR, row.stored_name))
    if os.path.commonpath([os.path.realpath(EXPORT_DIR), path]) != os.path.realpath(EXPORT_DIR):
        raise NotFound
    return FileResponse(path, filename=row.display_name)  # sanitised on render
```

The change is small, and the shape of the fix is the point: the identifier became opaque, the ownership moved into the query, and the path check is a canonicalise-then-compare rather than a string search for `..`.

## What to record

A security finding in a review or a report needs five fields, and the fourth is the one that gets the fix prioritised.

```text
Defect     path traversal in GET /export (app/export.py:14)
Impact     any authenticated user can read any file the process can read,
           including .env with the database password
Trigger    GET /export?name=../../.env  -> 200 with the file contents
Fix        opaque id + realpath containment check; rotate the DB password
           because it was reachable, and check access logs for the pattern
Class      one of many: grep for os.path.join with a request parameter
```

Note the last line. A finding is not one line to fix; it is a pattern to grep for. `rg -n 'os\.path\.join\((?!.*realpath)' -U` or simply `rg -n 'path.join' src/` and read the hits.

## If you find a live secret or an exploitable hole

Say it plainly and immediately, name the file and line, and give the fix. Do not paste the secret value back into the chat or the file. If it is already committed, the first action is rotation, not cleanup — say so in that order.

For an exploitable hole in production, the order is: stop the exposure (disable the route, revoke the credential, block the pattern at the edge), then find out whether it was used (access logs, for the specific path and status), then fix the code, then write the regression test. Writing the test first is right for a bug and wrong for an active exposure.

## When to stop

Security review is unbounded if you let it be. Stop when:

- **The checklist is answered for the diff.** A review is about the change, not the whole codebase. File the systemic findings as separate work with an owner.
- **The remaining risk needs a decision you cannot make.** "This needs the payment data to move out of this table" is an architecture decision. Report it, do not implement it.
- **The finding is in a dependency.** Report the CVE, the affected version, and the fixed version. Patching a vendored copy is the owner's call.
- **You cannot verify the exploit path.** Say "suspected, unverified" and describe what would confirm it. A confident claim about an exploit you did not run is worse than an honest uncertainty, because it burns trust the next time.
- **The fix would break a documented contract.** A rate limit that breaks a partner integration, a stricter validation that rejects existing data — those need a migration plan, not a patch.

The inverse rule: never let "we'll fix it later" stand for a finding that is reachable from the internet with no authentication. That class goes out today, even if the fix is to turn the endpoint off.
