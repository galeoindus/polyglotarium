# GraphQL

**एक नज़र में (हिंदी):** API की query भाषा — client जो चाहे वही field माँगे, server सिर्फ़ वही भेजे।

| | |
|---|---|
| पहला रिलीज़ | 2015 (public release); spec maintained by the GraphQL Foundation — Lee Byron, Nick Schrock, Dan Schafer — Facebook |
| Paradigm | Declarative query language with a typed schema |
| Typing | Static schema types (SDL) validated at query time |
| File extension | `.graphql, .gql` |

## 1. What it is

GraphQL is a query language and schema system for APIs: the client sends a document describing exactly the fields it needs, and the server validates and resolves it against a typed schema. It replaces many REST round trips with one request.

**Used for:** mobile and web app APIs, aggregating multiple services, strongly typed API contracts, real-time subscriptions.

## 2. Syntax at a glance

```graphql
query Billing($id: ID!) {
  customer(id: $id) {
    name
    orders(status: PAID) {
      id
      amount
    }
    totalWithGst
  }
}
```

Operations are `query`, `mutation` or `subscription`. `$variables` are typed. The schema defines types, fields and arguments; introspection makes the API self-documenting.

## 3. Token colours

| Token | Example in GraphQL | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `query, mutation, fragment` | #569CD6 blue / #C678DD purple |
| String | `"text"` | #CE9178 orange / #98C379 green |
| Comment | `# note` | #6A9955 green / #5C6370 grey |
| Number | `1` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `customer` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `ID!` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `$id` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** No over- or under-fetching; typed schema and excellent tooling.

**Weak at:** Complex caching and N+1 resolver problems; harder rate limiting; more server work.

## 5. Use it when

- **Use it when:** clients need flexible, strongly typed APIs across many data sources.
- **Avoid when:** simple CRUD APIs or heavy file transfer.

## 6. Ecosystem

Tools: Apollo, GraphQL Yoga, Hasura, Relay, GraphiQL, graphql-codegen.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
