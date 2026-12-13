# HCL (Terraform)

**एक नज़र में (हिंदी):** इन्फ्रास्ट्रक्चर को कोड में लिखने की भाषा — सर्वर, नेटवर्क, डेटाबेस सब एक फ़ाइल में। बदलाव से पहले plan दिखता है।

| | |
|---|---|
| पहला रिलीज़ | 2014 (HashiCorp Configuration Language) — Mitchell Hashimoto, HashiCorp |
| Paradigm | Declarative configuration; resource graph with plan/apply |
| Typing | Loosely typed values with type constraints in variables |
| Memory | State file records the real infrastructure; nothing runs in memory |
| File extension | `.tf, .tfvars, .hcl` |
| Current version | Terraform 1.1x / OpenTofu 1.x (2025–26) |
| TIOBE, Dec 2026 | not ranked (configuration language) |

## 1. What it is and where it is used

HCL is HashiCorp's declarative configuration language, used mainly by Terraform to describe cloud infrastructure: resources, variables, modules and outputs. Terraform compares your description with a state file, shows a plan, then applies it.

**Used for:** provisioning cloud infrastructure (AWS, Azure, GCP, Cloudflare), network and DNS, Kubernetes and database resources, reusable infrastructure modules, policy as code.

## 2. Syntax foundations

```hcl-terraform
variable "gst_rate" {
  type    = number
  default = 0.18
}

resource "aws_s3_bucket" "invoices" {
  bucket = "acme-invoices-prod"

  tags = {
    Environment = "prod"
    CostCentre  = "finance"
  }
}

output "bucket_arn" {
  value = aws_s3_bucket.invoices.arn
}
```

Blocks have a type, optional labels and a body. `var.` and `local.` reference values; resource attributes are read as `aws_s3_bucket.invoices.arn`. `terraform plan` shows the diff; `apply` makes it real.

## 3. Syntax highlighting — this language's tokens

How HCL (Terraform) source is coloured in a typical editor. Colours are theme choices, not language rules; the pairs below are the two most common themes (VS Code Dark+ / One Dark).

| Token | Example in HCL (Terraform) | Colour |
|---|---|---|
| Keyword | `resource, variable, module, output` | #569CD6 blue / #C678DD purple |
| Control keyword | `for_each, count, dynamic` | #C586C0 mauve / #C678DD purple |
| String | `"prod"` | #CE9178 orange / #98C379 green |
| Comment | `# note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `merge()` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `aws_s3_bucket` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `var.gst_rate` | #9CDCFE light blue / #E06C75 red |
| Operator | `=>` | #D4D4D4 grey / #56B6C2 cyan |

Practical reading tips: Block types and resource types get distinct colours; interpolation `${...}` inside strings is parsed as code. A `plan` output is colour-coded green/red for add/destroy.

## 4. Strengths

- Reproducible, reviewable infrastructure instead of console clicking.
- Plan output shows exactly what will change before it happens.
- Huge provider ecosystem (thousands of APIs).
- Modules make patterns reusable across teams.
- State enables drift detection and dependency ordering.

## 5. Weaknesses and traps

- State files are a security and concurrency hazard (must be locked and encrypted).
- HCL is limited: no real loops or logic beyond `for_each` and conditionals.
- Large configurations get slow and hard to refactor.
- Provider version drift breaks plans.
- Licensing changes pushed many teams to OpenTofu.

## 6. Common mistakes

- Committing state files to git with secrets inside.
- Using `terraform apply` without reviewing the plan.
- One giant root module instead of small composable modules.
- Hard-coding account IDs and regions.
- No remote backend with state locking.

## 7. Best practices in 2026

- Remote, encrypted, locked state (S3+DynamoDB, Terraform Cloud, OpenTofu backend).
- Always review the plan; require approval in CI for production.
- Pin provider and module versions.
- Split environments into separate state files.
- Run `tflint`, `checkov`/`tfsec` and `terraform fmt` in CI.
- Prefer OpenTofu if licence terms matter to you.

## 8. Ecosystem and tooling

| Purpose | Tool |
|---|---|
| Tools | Terraform, OpenTofu, Terragrunt, Atlantis |
| Lint / security | tflint, checkov, tfsec, trivy |
| State | S3+DynamoDB, Terraform Cloud, Spacelift |
| Testing | Terratest, kitchen-terraform |
| Alternatives | Pulumi (real languages), CloudFormation, Bicep, CDK |

## 9. 7-day learning path

| Day | Focus | Output |
|---|---|---|
| 1 | Install the toolchain; run hello world; learn the build/run command | a running program |
| 2 | Types, variables, strings, collections, control flow | 10 small exercises |
| 3 | Functions, modules, standard library tour | a 100-line utility |
| 4 | Learn the HCL idiom: resources, variables, modules and the plan/apply cycle | the same utility, written idiomatically |
| 5 | Test framework, formatter, linter | tests green, code formatted |
| 6 | Concurrency model plus file, HTTP and database I/O | a small CLI or API that talks to the network |
| 7 | Read 500 lines of a real project in this language | a written summary of its structure |

## 10. Use it when, avoid it when

- **Use it when:** you manage cloud infrastructure that must be reproducible and reviewed.
- **Avoid when:** application configuration files, or one-off manual changes where a CLI is faster.
- **Compared with:** declarative like SQL and CSS; Pulumi and CDK let you write infrastructure in TypeScript, Python or Go.
