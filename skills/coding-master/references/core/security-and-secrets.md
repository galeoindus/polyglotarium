# Security and Secrets

Written for the working developer: the defects that actually cause breaches, how to spot them in code review, and what to do instead. Not a compliance document.

## The defects that cause most breaches

| # | Defect | Where it hides | Fix |
|---|---|---|---|
| 1 | Injection (SQL, shell, LDAP, template, NoSQL) | string-built queries, `exec`, `eval`, `os.system`, ORM `.raw()` | parameterised queries, argument arrays, allow-lists |
| 2 | Broken authorisation | an endpoint that checks *logged in* but not *owns this record* | check ownership on every object access, server-side |
| 3 | Secrets in the repo or logs | `.env` committed, tokens in URLs, debug prints | secret manager, placeholders, rotate anything leaked |
| 4 | Path traversal | file download/upload using a user-supplied name | canonicalise and verify the path stays inside the root |
| 5 | Unsafe deserialisation | `pickle`, `yaml.load`, Java `ObjectInputStream`, PHP `unserialize` | safe formats (JSON with a schema), never unpickle untrusted data |
| 6 | SSRF | fetching a URL the user supplies | allow-list hosts, block link-local/metadata IPs |
| 7 | Missing input validation | trusting length, type, range, encoding | validate at the boundary, reject early, allow-list over deny-list |
| 8 | Weak crypto | MD5/SHA1 for passwords, ECB mode, homemade crypto, static IV | argon2id/bcrypt/scrypt, AES-GCM, library defaults |
| 9 | Broken session/auth | JWT without signature check, `alg: none`, no expiry, token in localStorage | verify signature and claims, short expiry, httpOnly cookie |
| 10 | Vulnerable dependency | an old transitive package with a CVE | audit in CI, pin and update |
| 11 | Verbose errors in production | stack traces and SQL returned to the client | generic message to the user, detail to the log |
| 12 | Missing rate limit | login, OTP, password reset, expensive search | per-identity and per-IP limits |
| 13 | Insecure defaults | `--insecure`, `verify=False`, debug mode on, CORS `*` with credentials | secure by default, opt in explicitly |
| 14 | PII in logs and analytics | full card numbers, Aadhaar, phone, email in plaintext logs | redact at the logger, hash identifiers |

## Injection: the shape of every instance

The rule is not "escape the string". The rule is **never build a command out of data**. Keep code and data in separate channels.

```python
# wrong
cur.execute(f"SELECT * FROM users WHERE email = '{email}'")
os.system("convert " + filename + " out.png")

# right
cur.execute("SELECT * FROM users WHERE email = %s", (email,))
subprocess.run(["convert", filename, "out.png"], check=True)   # no shell
```

Same rule for: `ORDER BY {column}` (allow-list the column names), `LIKE '%{q}%'` (parameterise the pattern, escape `%` and `_`), template engines (autoescape on; never `|safe` on user data), and regex built from user input (escape, or use a literal match).

## Authorisation: the check everyone forgets

Authentication answers "who are you". Authorisation answers "may you touch *this* row". Most real breaches are a valid user reading another user's data through an endpoint that only checked the first.

```python
# wrong: any logged-in user can read any invoice
inv = db.invoice(id)
return inv

# right: ownership is part of the query, not a later if
inv = db.invoice(id, owner_id=current_user.id)
if inv is None: raise NotFound          # not Forbidden — do not leak existence
```

Do it in the query, so there is no code path that forgets it. For roles, centralise the policy (a middleware or a policy module) instead of scattering `if user.role == "admin"` across handlers.

## Secrets

- **Never in the repo.** Not in code, not in a committed `.env`, not in a test fixture, not in a Dockerfile, not in git history.
- **Never in a log, URL, error message, or analytics event.** URLs land in proxy logs and browser history.
- **Load from the environment or a secret manager**, fail loudly at startup if absent (a silent default of `""` is how staging keys reach production).
- **Scan for them** before every push: `gitleaks detect`, `trufflehog filesystem .`, or a pre-commit hook.
- **Rotate on exposure.** Deleting the commit does not help — it is in the reflog, the forks and the CI cache. Revoke first, then clean.
- **Scope them.** A read-only key for a read-only job. A per-environment key. Short expiry over long.

```bash
# the grep that finds most accidental commits
rg -n --hidden -g '!**/.git/**' \
  '(api[_-]?key|secret|password|passwd|token|private[_-]?key)\s*[:=]\s*["'"'"'][^"'"'"']{8,}'
rg -n 'BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY'
```

## Input handling: validate at the boundary

Validate once, at the edge where data enters (HTTP handler, message consumer, file parser), and convert into a typed value. After that, the rest of the code trusts the type. This is the only approach that scales.

- Length limits on every string (there is no legitimate 10 MB username).
- Numeric ranges checked, not assumed.
- Enumerations allow-listed, never deny-listed.
- File uploads: check size, extension *and* magic bytes, store outside the web root with a generated name, never trust the client's filename or content type.
- JSON: a schema, and reject unknown fields where the contract is closed.
- Reject early with a clear message; do not "clean up" hostile input and continue.

## Crypto, briefly

- Passwords: `argon2id` (or bcrypt/scrypt). Never SHA-256, never MD5, never a homemade salt scheme. Compare with a constant-time function.
- Symmetric encryption: AES-GCM or ChaCha20-Poly1305 with a random nonce per message. Never ECB. Never a fixed IV.
- Randomness for anything security-related: the CSPRNG (`secrets`, `crypto.randomBytes`, `OsRng`, `SecureRandom`), never `random()`/`rand()`.
- Hashing for integrity: SHA-256 or better; for comparison use constant-time equality.
- TLS: verify certificates. `verify=False`, `-k`, `NODE_TLS_REJECT_UNAUTHORIZED=0` are all "we gave up" flags — if a proxy or internal CA is the reason, install the CA.
- Do not invent a protocol. Use the library's high-level API (libsodium, the platform's crypto framework, a maintained JWT library with signature verification on).

## Dependencies and supply chain

```bash
pip-audit ; npm audit --omit=dev ; cargo audit ; govulncheck ./...
mvn org.owasp:dependency-check-maven:check ; dotnet list package --vulnerable
```

- Commit the lockfile; build from it in CI.
- Audit on a schedule, not only on release day.
- Be suspicious of a new dependency with a name one character from a popular one (typosquatting), no repository, or a recent ownership change.
- Fewer dependencies is a security posture, not just a preference. Every one is code you did not read running with your privileges.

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

## If you find a live secret or an exploitable hole

Say it plainly and immediately, name the file and line, and give the fix. Do not paste the secret value back into the chat or the file. If it is already committed, the first action is rotation, not cleanup — say so in that order.
