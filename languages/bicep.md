# Bicep

**एक नज़र में (हिंदी):** Azure का इन्फ्रास्ट्रक्चर कोड — ARM templates का साफ़, छोटा रूप।

| | |
|---|---|
| पहला रिलीज़ | 2020 (1.0 in 2023) — Microsoft |
| Paradigm | Declarative infrastructure configuration |
| Typing | Static typing with type validation at deploy time |
| File extension | `.bicep, .bicepparam` |

## 1. What it is

Bicep is a domain-specific language that compiles to Azure Resource Manager templates. It removes JSON boilerplate, adds modules, loops and type checking, and is the recommended way to deploy Azure resources as code.

**Used for:** Azure infrastructure provisioning, landing zones, repeatable environment deployment, policy-driven resource sets.

## 2. Syntax at a glance

```bicep
param gstRate decimal = 0.18

resource storage 'Microsoft.Storage/storageAccounts@2023-05-01' = {
  name: 'acmeinvoicesprod'
  location: resourceGroup().location
  sku: { name: 'Standard_LRS' }
  kind: 'StorageV2'
}

output storageId string = storage.id
```

`param`, `var`, `resource`, `output` are the core blocks. `existing` references resources you did not create. Deployment is `az deployment group create`.

## 3. Token colours

| Token | Example in Bicep | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `param, resource, output` | #569CD6 blue / #C678DD purple |
| String | `'Standard_LRS'` | #CE9178 orange / #98C379 green |
| Comment | `// note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `resourceGroup()` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `Microsoft.Storage` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `gstRate` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Far more readable than raw ARM JSON; first-class Azure support and tooling.

**Weak at:** Azure-only; less mature than Terraform for multi-cloud.

## 5. Use it when

- **Use it when:** your infrastructure is entirely on Azure.
- **Avoid when:** multi-cloud or on-premise infrastructure.

## 6. Ecosystem

Tools: Azure CLI, Bicep CLI, VS Code extension, Azure DevOps.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
