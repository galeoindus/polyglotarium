# HCL and Terraform

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Declarative configuration language (HCL2): blocks, attributes and expressions; types are `string`, `number`, `bool`, `list`, `set`, `map`, `object`, `tuple`, `any`; the graph is built from references, not calls |
| Runtime or VM | The `terraform` (or `opentofu`) binary: parse → graph → plan → apply; providers are separate Go plugins fetched per module |
| Package and build tool | Modules from a registry or git; `terraform init` installs providers and modules, `terraform validate`, `terraform plan -out=tf.plan`, `terraform apply tf.plan` |
| Test runner | `terraform test` (1.6+) with `.tftest.hcl` files; Terratest (Go) for real infrastructure; `terraform plan` against a scratch workspace as a smoke test |
| Linter | `terraform fmt -check -recursive`, `terraform validate`, `tflint` (provider-aware), `checkov`/`trivy config`/`tfsec` for policy |
| Formatter | `terraform fmt` — canonical and non-negotiable in review |
| Debugger | `TF_LOG=DEBUG terraform plan`, `terraform graph`, `terraform state list/show`, `terraform console`, `terraform plan -json` |
| Profiler | `TF_LOG` timings per provider call; plan size and refresh time are the real metrics (`-refresh=false` to isolate) |

## Snapshot

Terraform is a declarative graph builder. You describe the desired end state — resources, their attributes and the references between them — and Terraform computes a diff against three things: the configuration, the state file, and the real APIs. The state file is the crux. It is the mapping from your configuration addresses to real resource IDs, it is the only memory Terraform has, and it is the single most common source of disaster: a lost or stale state file means Terraform no longer knows what it created, and a state file committed to git means every secret in your infrastructure is committed with it, because provider responses (including generated passwords and keys) are stored in state in plaintext. HCL itself is small: blocks, expressions, `for` expressions, conditionals, functions, and a strict rule that everything is an expression evaluated at plan time — so a value you cannot know until apply (an ID, an IP) is marked unknown and anything derived from it becomes unknown too, which is why `count` and `for_each` cannot depend on computed values. The language also has no loops in the imperative sense; you express repetition with `for_each`, `count`, `dynamic` blocks and modules, and the addresses those produce become part of your state, which is why changing a `for_each` key destroys and recreates resources. Since 2023 there are two implementations of the same language: Terraform (BUSL licence since 1.6) and OpenTofu (MPL-2.0, Linux Foundation), which track the same HCL and provider protocol closely but not identically — pin the binary and check which one CI runs.

## Project structure

```
infra/
  versions.tf              required_version + required_providers with exact pins
  backend.tf               remote state: bucket, key, region, lock table (or OpenTofu equivalent)
  providers.tf             provider blocks; credentials from env/OIDC, never literals
  main.tf                  the root module's resources
  variables.tf             every input, typed, with description and validation
  locals.tf                computed names, common tags
  outputs.tf               what callers may consume; mark sensitive outputs sensitive
  terraform.tfvars         non-secret values per environment (secrets come from the environment)
  .terraform.lock.hcl      committed: provider versions and checksums
  modules/
    network/               one module per concern, with its own variables/outputs
    service/
  envs/
    staging/               thin root modules: backend + module calls + tfvars
    prod/
  tests/
    plan.tftest.hcl
```

Two rules carry most of the safety: one root module per environment with its own state (never `workspace` as a substitute for environment isolation when the blast radius differs), and small modules with narrow inputs and outputs — a module that takes twenty variables and returns nothing is a script with extra steps. Never commit `.terraform/`, `terraform.tfstate*`, `*.tfplan` or `crash.log`; do commit `.terraform.lock.hcl`.

## Toolchain

```bash
terraform fmt -recursive                    # format; -check in CI
terraform init -backend-config=envs/prod/backend.hcl
terraform validate                          # syntax + type check, no API calls
tflint --recursive
terraform plan -out=tfplan -var-file=envs/prod/terraform.tfvars
terraform show -json tfplan | jq '.resource_changes[] | select(.change.actions != ["no-op"])'
terraform apply tfplan                      # apply the reviewed plan, do not re-plan
terraform plan -replace=aws_instance.web    # targeted replacement (replaces `taint`)

terraform state list                        # addresses in state
terraform state show aws_instance.web
terraform state mv module.old module.new    # refactor without destroy
terraform import aws_s3_bucket.b my-bucket  # adopt existing infrastructure
terraform console                           # evaluate expressions interactively
terraform test                              # .tftest.hcl assertions

# OpenTofu: identical commands, different binary
tofu init && tofu plan -out=tfplan && tofu apply tfplan
```

The discipline that makes this safe: plan in CI, store the plan artifact, review it, apply that exact artifact. `apply -auto-approve` with no saved plan re-plans against whatever the APIs say at that second and is how unreviewed changes reach production.

## Idioms that matter

- **`for_each` over a map, not `count`.** `count` is positional: remove an item and every later index shifts, so unrelated resources are destroyed and recreated. `for_each = toset(var.names)` keys by value and only touches what changed.
- **Every variable typed, described and validated.** `variable "instance_type" { type = string; description = "..."; validation { condition = can(regex("^t3\\.", var.instance_type)) ... } }` — an untyped variable accepts a list where you wanted a string and fails three modules deep.
- **Pin providers exactly and commit the lock file.** `required_providers { aws = { source = "hashicorp/aws", version = "= 5.31.0" } }`; a floating `>=` means two engineers plan against different provider behaviour.
- **Reference, never hard-code.** `aws_subnet.this.id` builds the dependency graph; a literal subnet id builds a resource that breaks when the subnet is replaced.
- **`lifecycle` is your seatbelt.** `prevent_destroy` on databases and buckets, `create_before_destroy` for zero-downtime replacements, `ignore_changes` for fields another system owns (autoscaling desired count).
- **`moved` blocks, not `state mv`, for permanent refactors.** A `moved { from = ... to = ... }` block lives in the code and works for every environment; a manual `state mv` works once, on one state.
- **`import` blocks (1.5+) make adoption reviewable.** `import { to = aws_s3_bucket.b, id = "my-bucket" }` puts adoption in the plan instead of an imperative command.
- **`sensitive = true` hides values in output, not in state.** It is a display flag; the value is still plaintext in the state file, so the state backend must be encrypted and access-controlled.
- **`depends_on` only for hidden dependencies.** Use it when there is no attribute reference (a policy that must exist before an IAM role); do not sprinkle it to fix ordering you have not understood.
- **`locals` for naming and tags.** One `local.tags` merged into every resource keeps tags consistent; repeated literal tag maps drift.
- **`dynamic` blocks for optional nested blocks.** A `dynamic "ingress"` over a variable replaces three near-identical blocks; overuse turns configuration into unreadable meta-programming.
- **`try()` and `can()` for optional attributes.** `try(var.x.y, null)` handles a missing nested value without failing the plan; do not wrap whole resources in `try`.
- **Outputs are an API.** Mark secrets `sensitive`, keep names stable, and do not expose provider objects that leak internal ids.
- **One state, one blast radius.** Separate states for network, data and application layers mean a bad plan cannot take everything down at once.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| State file in git | Secrets, passwords and keys readable in history | Remote encrypted backend with locking; rotate everything that was committed; purge history |
| Local state only | Two engineers apply simultaneously; one overwrites the other; resources orphaned | Remote backend with state locking (S3 + lock table, GCS, Azure, Terraform Cloud) |
| `apply -auto-approve` without a saved plan | Unreviewed changes; "it applied something different from the PR" | `plan -out`, review the artifact, `apply` that file |
| `count` with a changing list | Unrelated resources destroyed and recreated on every insert | `for_each` over a map or set of stable keys |
| Unpinned provider versions | Plan output changes with no code change; new argument required after upgrade | Exact pins plus committed `.terraform.lock.hcl`; upgrade deliberately |
| No `prevent_destroy` on data stores | A rename or refactor deletes a database | `lifecycle { prevent_destroy = true }` plus deletion protection at the provider |
| `sensitive = true` treated as encryption | Secrets in plaintext state, readable by anyone with bucket access | Encrypt the backend, restrict access, use a secrets manager and reference it |
| Drift never detected | Console changes accumulate; the next apply silently reverts or fights them | Scheduled `plan` in CI with drift alerts; `ignore_changes` only for fields another owner controls |
| `terraform taint` / manual `state rm` | Undocumented imperative edits; next engineer destroys something | Use `-replace=` in the plan; record any state surgery in the repo |
| Monolithic root module | One plan touches 400 resources, takes 40 minutes, and fails halfway | Split by lifecycle and blast radius; small modules, separate states |
| Secrets passed as `-var` on the command line | Secrets in shell history, CI logs and process lists | Environment variables (`TF_VAR_*` from a secret store), OIDC, or a secrets manager data source |
| Provider auth in code | Access keys committed to the repository | OIDC/instance roles and env vars; block literal credentials in review |
| `for_each` on a computed value | `Invalid for_each argument ... depends on resource attributes that cannot be determined until apply` | Move the input to a variable or use `-target` deliberately, then re-plan |
| `timestamp()` or `uuid()` in resource attributes | Perpetual diff, resource replaced every plan | Use provider-side generation or a fixed value from a variable |
| No `depends_on` where no reference exists | IAM policy applied after the role that needs it; first apply fails | Explicit `depends_on` for hidden ordering, documented with a comment |
| Modules pinned to `main` | Unreviewed upstream change breaks production overnight | Pin modules to tags or commit SHAs; upgrade via PR |
| Destroy-time provisioners and `null_resource` | Local-exec scripts run on the wrong machine or not at all | Prefer provider-native resources; provisioners as last resort, with `on_failure = continue` documented |

## Debugging

The plan is the artefact to read, not the apply output. `terraform plan` tells you what will change; `terraform show -json tfplan` turns it into data you can query; `terraform graph` shows the dependency edges when ordering is wrong. For provider-level failures, `TF_LOG=DEBUG` (or `TF_LOG_PROVIDER=TRACE`) prints the HTTP calls, which is usually the only way to see what the API actually rejected.

```bash
TF_LOG=DEBUG terraform plan 2> tf.log; rg -n "HTTP Response|Error" tf.log | head -40
terraform plan -json | jq -r 'select(.type=="planned_change") | "\(.change.resource.addr) \(.change.action)"'
terraform show -json tfplan | jq '.resource_changes[] | select(.change.actions|index("delete")) | .address'
terraform state list | rg 'aws_instance'
terraform state show 'module.app.aws_instance.web[0]'
terraform console <<< 'local.tags'
terraform providers                            # what is installed and from where
```

Three tells:

1. **"Provider produced inconsistent result after apply"** — the API returned something different from what was planned. Usually a provider bug or a server-side default; upgrade the provider, or set the attribute explicitly.
2. **Plan shows a destroy/create for a resource nobody edited** — an attribute changed to a computed value, or the `for_each` key set changed. Read `terraform show -json` and diff the `before`/`after` fields.
3. **"Error acquiring the state lock"** — a previous run died holding the lock. Confirm no apply is running, then `force-unlock <id>`; never delete the lock table entry blind.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `Error: Reference to undeclared resource` | Wrong address, or the resource is in another module | `module.x.aws_instance.y` for module outputs; check the address in `state list` |
| `Unsupported argument` | Provider version does not have that field, or it was renamed | Check the provider changelog; pin and upgrade deliberately |
| `Error acquiring the state lock` | Another run holds the lock, or a crash left it | Wait, then `terraform force-unlock <lock-id>` after confirming nothing is running |
| `Provider produced inconsistent result after apply` | Planned value ≠ applied value | Upgrade the provider; set the attribute explicitly; report the bug with `TF_LOG` |
| `Error: Cycle: A, B` | Resources reference each other | Break the cycle with a separate resource, a `depends_on`-free design, or split the modules |
| `Invalid for_each argument` | The collection depends on values unknown until apply | Use a variable; apply the producer first, then re-plan |
| `Error: Failed to install provider ... checksum` | Lock file mismatch or a corrupted cache | `terraform init -upgrade` deliberately, or clear `.terraform/` and re-init |
| `Error loading state: unsupported state format version` | The state was written by a newer binary | Use the matching version; never downgrade against a newer state |
| `No valid credential sources found` | Provider auth missing | Set `AWS_PROFILE`/OIDC/env vars; verify with `aws sts get-caller-identity` |
| `Error: creating ... AccessDenied` / `403` | The identity lacks that IAM permission | Grant the specific action; read the provider debug log for the exact API call |
| `count cannot be computed` / `depends on resource attributes` | A computed value used where plan-time knowledge is required | Restructure to variables; two-stage apply |
| `Error: Module not installed` | `.terraform/modules` missing after a clone | `terraform init` |
| `Error: Provider configuration not present` | A resource left in state whose provider block was removed | Restore the provider block, or remove the resource from state after destroying |
| `Error: Error parsing ... expected "="` | HCL syntax error — often a missing `=` or an unquoted string with a colon | `terraform fmt` and `terraform validate` show the line |
| `Error: Invalid legacy provider address` | Pre-0.13 provider address in state | `terraform state replace-provider` with the old and new addresses |

## Performance

Plan and apply time is dominated by API round trips and provider refresh, not by HCL evaluation.

1. **Split state.** A 400-resource plan serialises hundreds of API calls; separate states by layer and plan in parallel.
2. **`-refresh=false` for CI syntax checks**, and a nightly full refresh for drift detection. Refreshing everything on every PR is the usual cause of five-minute plans.
3. **`-target` only for emergencies.** It produces partial plans that can leave state inconsistent; use it, then run a full plan.
4. **Fewer resources, not faster ones.** Data sources that list 10 000 objects are slower than one API parameter; `for_each` over a list of 500 creates 500 API calls.
5. **Cache providers** in CI (`TF_PLUGIN_CACHE_DIR`) so every job does not re-download 300 MB of provider binaries.
6. **Parallelism** is 10 by default (`-parallelism`); raise it only when you know the provider and the API quota can take it, lower it when you hit rate limits.

## Security

Infrastructure code is the highest-privilege code in the organisation. Treat every plan as a potential production change and every state file as a secret store.

- **State contains secrets.** Passwords, keys, connection strings and provider tokens are in state in plaintext. Encrypt at rest, restrict read access, never commit it, and rotate anything that leaked into a public repo.
- **No credentials in HCL.** Use OIDC federation in CI, instance roles on cloud VMs, and environment variables locally; block literal `access_key`/`secret_key` in review and with a scanner.
- **Least privilege for the runner.** The CI identity should be able to create the resources the module declares and nothing else; a runner with `*:*` turns a typo into an outage.
- **Policy as code.** `checkov`, `trivy config`, `tfsec` or OPA/Conftest on the plan JSON catches public buckets, unencrypted volumes, open security groups and missing logging before apply.
- **Review the plan, not the code.** A two-line diff can replace a database. Require plan output in the PR, and a human approval for destructive actions (`delete`, `replace`).
- **Protect the state backend.** Versioning and object-lock on the bucket, access logging, and a separate account or project for the state store.
- **Lock the module sources.** A registry module or git ref you do not pin is remote code execution in your infrastructure.

## Review checklist

- Remote backend configured, encrypted, with locking; state never in the repository.
- `required_version` and every provider pinned; `.terraform.lock.hcl` committed.
- Plan artifact produced in CI, reviewed, and the same artifact applied.
- Destructive changes (`delete`, `replace`) called out explicitly in the PR.
- `prevent_destroy` and provider-level deletion protection on data stores.
- `for_each` over stable keys; no positional `count` on changing lists.
- Secrets from a secret manager or OIDC; nothing sensitive in `tfvars`, outputs or code.
- `sensitive = true` on secret outputs, with the caveat that state still holds them.
- Policy scan (`checkov`/`trivy`) and `tflint` clean, or exceptions documented.
- Tags/labels applied from one `local`, including cost and owner.
- `moved`/`import` blocks used for refactors and adoption instead of manual state surgery.
- Module versions pinned to tags or SHAs.
- Drift detection scheduled, and someone owns the alerts.

## Primary sources and version checks

- [Terraform language documentation](https://developer.hashicorp.com/terraform/language)
- [Terraform CLI commands](https://developer.hashicorp.com/terraform/cli/commands)
- [Terraform provider registry](https://registry.terraform.io/browse/providers)
- [HCL native syntax specification](https://github.com/hashicorp/hcl/blob/main/hclsyntax/spec.md)
- [OpenTofu documentation](https://opentofu.org/docs/)
- [OpenTofu releases](https://github.com/opentofu/opentofu/releases)
- [tflint rules](https://github.com/terraform-linters/tflint)

Version-sensitive: Terraform changed licence at 1.6 (BUSL) and OpenTofu forked from 1.6 with MPL-2.0 — confirm which binary CI runs, since state format and provider protocol have diverged at the edges. `terraform test` requires 1.6+, `import` blocks 1.5+, `moved` blocks 1.1+, and `-replace` superseded `taint` in 0.15.4. Read `terraform version` output in the failing job before trusting any guide.
