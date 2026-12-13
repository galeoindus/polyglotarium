# Security

Security is a habit applied at every boundary, not a phase at the end.

## The five boundaries

| Boundary | What must happen |
|---|---|
| User input | Validate shape and range once, at the edge, then stop re-checking |
| Database | Parameterised queries only; never string-built SQL |
| Output | Encode for its context: HTML, JSON, shell, SQL, URL — each different |
| Identity | Authenticate once, authorise per object, on the server |
| Secrets | Environment or a vault; never in code, logs, error messages or the diff |

## The failures that keep happening

| Failure | Looks like | Fix |
|---|---|---|
| Injection | `"SELECT * FROM t WHERE id=" + id` | Prepared statements |
| Broken access control | The UI hides the button; the API does not check | Server-side check per object |
| Auth bypass | Trusting a token's claims without verifying the signature | Verify, then read claims |
| Secret in logs | A token in an error message | Redact at the logger |
| Supply chain | A typosquatted package with a postinstall script | Pin, lockfile, review new dependencies |
| SSRF | A user-supplied URL fetched by the server | Allowlist hosts, block internal ranges |
| Insecure default | Debug mode on in production | Explicit production config, tested |

## The ten-minute threat model

For any new feature, answer:

1. What can go wrong?
2. Who benefits from breaking it?
3. What is the worst case — data, money, reputation, safety?
4. What stops it today?
5. What is the cheapest control that reduces it most?

## Personal data (India)

- Collect less. Every field is a liability under the DPDP Act, 2023.
- Encrypt in transit and at rest; restrict who can query it.
- Know the retention period and the deletion path before storing anything.
- Log access to personal data, not the data itself.

## Before you call it secure

- [ ] Every input validated at one boundary
- [ ] Every query parameterised
- [ ] Authorisation checked server-side per object
- [ ] No secret in code, logs, errors or git history
- [ ] Dependencies pinned and scanned
- [ ] Errors shown to users reveal nothing internal
