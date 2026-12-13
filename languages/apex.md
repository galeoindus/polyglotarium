# Apex

**एक नज़र में (हिंदी):** Salesforce की भाषा — Java जैसी, पर क्लाउड में governor limits के साथ चलती है। CRM कस्टमाइज़ेशन का एकमात्र रास्ता।

| | |
|---|---|
| पहला रिलीज़ | 2006 — Salesforce |
| Paradigm | Object-oriented, database-trigger oriented, multitenant |
| Typing | Static, strong; SOQL/SOSL for queries |
| Memory | Managed by the Salesforce platform; governor limits on CPU, queries and heap |
| File extension | `.cls, .trigger, .page` |
| Current version | API version 6x (three releases a year) |
| TIOBE, Dec 2026 | not ranked (proprietary) |

## 1. What it is and where it is used

Apex is Salesforce's server-side language: Java-like syntax, built-in SOQL queries, database triggers and asynchronous jobs. It runs in a multitenant cloud, so the platform enforces hard limits on CPU time, query rows and callouts to protect shared resources.

**Used for:** Salesforce customisation: triggers, batch jobs, REST callouts, Lightning controllers, integrations, managed packages.

## 2. Syntax foundations

```apex
public with sharing class BillingService {
    private static final Decimal GST = 0.18;

    public static Decimal total(List<Order__c> orders) {
        if (orders.isEmpty()) {
            throw new BillingException('No orders');
        }
        Decimal sum = 0;
        for (Order__c o : orders) {
            if (o.Status__c == 'Cancelled') continue;
            sum += o.Amount__c;
        }
        return (sum * (1 + GST)).setScale(2);
    }

    public class BillingException extends Exception {}
}
```

`with sharing` enforces the running user's record access — omit it and you silently bypass security. SOQL is written inline in square brackets: `[SELECT Id FROM Account LIMIT 10]`. Every transaction has governor limits, so bulkify all logic.

## 3. Syntax highlighting — this language's tokens

How Apex source is coloured in a typical editor. Colours are theme choices, not language rules; the pairs below are the two most common themes (VS Code Dark+ / One Dark).

| Token | Example in Apex | Colour |
|---|---|---|
| Keyword | `public, class, static, with sharing` | #569CD6 blue / #C678DD purple |
| Control keyword | `return, if, for, throw` | #C586C0 mauve / #C678DD purple |
| String | `'Cancelled'` | #CE9178 orange / #98C379 green |
| Comment | `// note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `total` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `BillingService` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `sum` | #9CDCFE light blue / #E06C75 red |
| Operator | `=>` | #D4D4D4 grey / #56B6C2 cyan |

Practical reading tips: SOQL embedded in brackets usually gets its own colour, which is how you spot a query inside business logic. Annotations like `@AuraEnabled` take the decorator colour.

## 4. Strengths

- Deep integration with Salesforce data, security and workflows.
- No servers to manage — the platform handles scaling.
- SOQL keeps queries close to the data model.
- Strong ecosystem of ISV packages and documentation.
- Enforced limits force efficient, bulk-safe design.

## 5. Weaknesses and traps

- Only useful inside Salesforce — no transferable portability.
- Governor limits make ordinary code suddenly fail at scale.
- Testing requires 75% coverage to deploy.
- Debugging in a multitenant environment is slow.
- Licensing costs are significant.

## 6. Common mistakes

- SOQL or DML inside a loop — the classic limit failure.
- Omitting `with sharing` and exposing records the user should not see.
- Not bulkifying triggers (they fire on up to 200 records).
- Hard-coding record type IDs or org-specific values.
- Ignoring `@future`/Queueable callout restrictions.

## 7. Best practices in 2026

- Bulkify everything: one query, one DML per transaction.
- Use a trigger handler pattern with one trigger per object.
- Declare sharing explicitly and add `WITH SECURITY_ENFORCED` to SOQL.
- Write tests with `@TestSetup`, `Test.startTest()` and assertions — not just coverage.
- Use Platform Events or Queueable for async and integrations.
- Run the Salesforce Code Analyzer in CI.

## 8. Ecosystem and tooling

| Purpose | Tool |
|---|---|
| Platform | Salesforce (Sales, Service, Experience Cloud) |
| Tooling | VS Code + Salesforce Extensions, SFDX |
| Testing | Apex tests, TestDataFactory |
| Query | SOQL, SOSL |
| Analysis | Salesforce Code Analyzer, PMD |
| Async | Batch Apex, Queueable, Platform Events |

## 9. 7-day learning path

| Day | Focus | Output |
|---|---|---|
| 1 | Install the toolchain; run hello world; learn the build/run command | a running program |
| 2 | Types, variables, strings, collections, control flow | 10 small exercises |
| 3 | Functions, modules, standard library tour | a 100-line utility |
| 4 | Learn the Apex idiom: bulkification, sharing rules and governor limits | the same utility, written idiomatically |
| 5 | Test framework, formatter, linter | tests green, code formatted |
| 6 | Concurrency model plus file, HTTP and database I/O | a small CLI or API that talks to the network |
| 7 | Read 500 lines of a real project in this language | a written summary of its structure |

## 10. Use it when, avoid it when

- **Use it when:** you customise or integrate Salesforce and need logic the declarative tools cannot express.
- **Avoid when:** anything outside Salesforce, or logic that Flow and validation rules already handle.
- **Compared with:** Java-like syntax with cloud constraints; less flexible than Java; the only option inside its platform.
