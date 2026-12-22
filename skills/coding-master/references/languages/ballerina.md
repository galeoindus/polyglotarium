# Ballerina

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Statically typed; structural for records, nominal for objects; network-first (services, resource methods, workers, strands); `error` is a value, not an exception |
| Runtime or VM | JVM — `bal build` emits an uber-JAR in `target/bin/`; `bal build --graalvm` emits a native image |
| Package and build tool | `bal` CLI plus Ballerina Central; identity and versions in `Ballerina.toml`, resolved graph locked in `Dependencies.toml` |
| Test runner | `bal test` (Testerina); `@test:Config {}` functions under a module's `tests/` directory |
| Linter | `bal scan` — experimental static analyser installed with `bal tool pull scan`, configured by `Scan.toml` |
| Formatter | `bal format` |
| Debugger | `bal run --debug 5005` (JDWP), attached from the Ballerina VS Code extension or any JDWP client |
| Profiler | `bal profile` — experimental; writes a flame graph to `target/bin/ProfilerOutput.html` |
| Release cadence | Swan Lake update releases roughly twice a year (2201.14 on 9 October 2026, after 2201.13 in November 2025) plus frequent patches in each line; the language spec is versioned annually (2024R1, 2024-07-18) |
| Where it is used | Integration and iPaaS work: HTTP/REST and GraphQL services, connectors to SaaS and legacy systems, EDI and FHIR healthcare interfaces, event-driven glue, API gateways |
| Memory model | JVM-managed heap, no user-visible pointers; `readonly` marks a value deeply immutable and the compiler enforces it |
| Concurrency | Strands, cooperatively multitasked onto a thread pool; `start`/`wait`, named `worker`s, `isolated` + `lock` for shared state |
| Error model | Typed returns: fallible functions return `T\|error`, `check` propagates, `panic` is for bugs only — there is no `try`/`catch` |

## Snapshot

Ballerina is a statically typed language whose type system is structural for records and nominal for objects, with `json`, `xml`, `table` and `map<>` as first-class types and a closed/open record distinction that decides whether unknown fields are rejected or tolerated. Memory is JVM-managed: values are ordinary heap objects with no user-visible pointers, and `readonly` marks a value as deeply immutable with the compiler enforcing it.

Concurrency is built into the language rather than bolted on. Code runs on strands, strands are cooperatively multitasked onto threads, `start`/`wait` and named `worker`s create them, and the `isolated` qualifier is what lets the compiler prove a function touches no shared mutable state — a resource method it cannot prove safe is serialized rather than parallelised, so missing isolation costs throughput, not correctness.

Failure is modelled as a typed return: a fallible function returns `error?` or `T|error`, `check` propagates, and there is no `try`/`catch`. That single design decision explains most of the idioms in this file, because it makes every fallible call visible in a signature instead of in a `throws` clause or a stack unwind.

It compiles with `bal` to a JVM JAR (or a GraalVM native image) and is used mostly for integration work — HTTP/REST and GraphQL services, connectors, EDI and FHIR health integrations, and event-driven glue between systems — where the hard part is the network contract rather than the syntax.

## History and versions

Ballerina started at WSO2 as a language for integration rather than for general-purpose programming, and its design constraint is unusual: every construct for concurrency and network interaction is meant to map onto a sequence diagram, so a function's textual form and its graphical form show the same behaviour. The specification states this directly, along with the structural type system and the intent that any JSON value has a natural Ballerina representation.

Two version schemes coexist and are easy to confuse:

- **The language specification** is versioned per year as `20XYRn`: 2019R3, 2022R4, 2024R1. 2024R1 was released 2024-07-18 and is the basis for Swan Lake Update 9 and upwards. Its listed changes from 2023R1 include isolated inference for object constructor expressions, `on fail` clauses on `retry`/`transaction` and named worker declarations, and a ban on sync-send or receive actions inside a `lock` statement.
- **The distribution** is `Swan Lake` with an update number: `2201.9.x`, `2201.12.x`, `2201.13.x`. Swan Lake Update 13 (2201.13.0) was announced 11 November 2025 and added experimental natural expressions with `natural(model) { }` blocks, multi-package workspaces, OpenShift artifact generation, decoupled CLI tools, and build caching that reports unchanged projects as `UP-TO-DATE` for 24 hours. Patch releases land frequently — `2201.13.7` and `2201.14.2` both shipped in late 2025 — so pin a full `2201.x.y` in CI rather than a floating `2201`.

`bal version` prints the distribution you have; `bal dist update` moves it. Because update releases have shipped breaking changes in the standard library (Update 12 changed `crypto` post-quantum OIDs, breaking previously generated key pairs), a `Dependencies.toml` committed to the repository is the only reliable way to keep a build reproducible.

## Language tour

**Values and types.** `int` is 64-bit signed, `float` is IEEE 754 double, `decimal` is a 128-bit exact decimal, `byte` is 0–255, `string` is a sequence of Unicode code points, `()` is nil. On top of those sit `json`, `xml`, `table<>`, `map<>`, arrays, tuples, records, objects, unions, intersections, `readonly`, `anydata`, `never` and `error`.

**Structural versus nominal.** Records are structural: a value matches a record type if it has the required fields with compatible types, no declaration needed. Objects are nominal: an object satisfies an object type only through `*T` inclusion or an explicit type reference. That asymmetry is deliberate — records describe data crossing a network boundary, objects describe behaviour.

**Open versus closed records.** `record {| string id; decimal amount; |}` is closed: it rejects unknown fields and requires every listed one. `record { string id; }` is open: it tolerates unknown fields and treats missing ones as nil. For anything coming off the wire, closed is what you want.

**Errors are values.** `error` is a type; `T|error` is a union. `check expr` returns the error from the enclosing function if `expr` is an error, otherwise unwraps the value. `checkpanic` panics instead, `trap` converts a panic into an error value, `fail` returns an error from a function returning `error?`, and `panic` is for genuine bugs.

**Isolation.** `isolated` on a function, object or variable is a promise the compiler verifies: no access to shared mutable state. Mutable module-level state must be `isolated` and touched only inside `lock { }`. `readonly` values are exempt because they cannot be mutated at all.

A service, end to end:

```ballerina
import ballerina/http;

type Order record {|
    readonly string id;
    decimal amount;
    string currency;
|};

map<Order> orders = {};

service /orders on new http:Listener(9090) {
    resource function get [string id]() returns Order|http:NotFound {
        Order? found = orders[id];
        return found ?: http:NOT_FOUND;
    }

    resource function post .(Order order) returns Order {
        orders[order.id] = order;
        return order;
    }
}
```

Three things to notice. The resource path `[string id]` binds a path segment to a typed parameter — the routing and the type conversion are the listener's job, and the signature *is* the API contract. The closed record means a client sending `{"id": "A-1", "amount": 10, "extra": 1}` gets a 400 rather than a silently dropped field. And `found ?: http:NOT_FOUND` works because `http:NotFound` is in the return type.

Failures as returns, with propagation:

```ballerina
import ballerina/file;
import ballerina/lang.value;

function loadSettings(string path) returns json|error {
    string text = check file:readText(path);
    return check value:fromJsonString(text);
}

function portOf(json settings) returns int|error {
    json p = check settings.port;
    return check p.ensureType(int);
}
```

Neither function has a `try`, and neither caller can forget that these calls fail — the union type forces a decision at the call site.

Concurrency, without a thread in sight:

```ballerina
function fetchBoth() returns [json, json]|error {
    future<json|error> a = start getJson("https://a.example.com");
    future<json|error> b = start getJson("https://b.example.com");
    json|error ra = wait a;
    json|error rb = wait b;
    return [check ra, check rb];
}
```

`start` creates a strand; `wait` collects it. A `start` whose future is never waited leaves an orphaned strand whose error nobody sees, which is why the review checklist treats it as a defect rather than a style issue.

Queries read like SQL over in-memory values:

```ballerina
Order[] large = from Order o in orders
                where o.amount > 1000d
                order by o.amount descending
                select o;
```

**Objects and classes.** A `type ... object` describes behaviour and is nominal: a class satisfies it only by declaring `*T`. Records describe data and are structural. That split is the reason a record can be built from JSON without a declaration and an object cannot.

```ballerina
type OrderStore object {
    isolated function put(Order o) returns error?;
    isolated function get(string id) returns Order|NotFound;
};

type NotFound distinct error;

class MemoryStore {
    *OrderStore;
    private final map<Order> rows = {};

    isolated function put(Order o) returns error? {
        lock {
            self.rows[o.id] = o;
        }
    }

    isolated function get(string id) returns Order|NotFound {
        Order? found;
        lock {
            found = self.rows[id];
        }
        return found ?: NotFound("no such order", id = id);
    }
}
```

Two things carry weight. `private final map<Order>` is still mutable state — `final` stops the field being reassigned, not the map being changed — so every access sits inside `lock` and the methods are `isolated`, which is what lets the compiler prove the object safe to share across strands. And `NotFound` is a `distinct error`, so a caller can `match` on it or declare `returns Order|NotFound` and be told at compile time which failures are possible, rather than receiving a bare `error` and inspecting a string.

**Services and interceptors.** A resource method's signature is the HTTP contract: the path segment types do the routing, the return union is the set of status codes, and an interceptor is where cross-cutting concerns belong.

```ballerina
import ballerina/http;

service class AuthInterceptor {
    *http:RequestInterceptor;

    resource function 'default [string... path](http:RequestContext ctx, http:Request req)
            returns http:NextService|http:Forbidden|error {
        string? token = req.getHeader("Authorization");
        if token is () {
            return http:FORBIDDEN;
        }
        return ctx.next();
    }
}

service /orders on new http:Listener(9090, interceptors = [new AuthInterceptor()]) {
    resource function get [string id]() returns Order|http:NotFound {
        Order? found = orders[id];
        return found ?: http:NOT_FOUND;
    }
}
```

Interceptor shapes changed between Swan Lake updates; the above is the 2201.x `http:RequestInterceptor` form, so check the `http` module API for the distribution you pin before copying it.

**Databases and transactions.** `sql:ParameterizedQuery` with backtick interpolation is the only safe way to build a statement: the interpolated values become bound parameters, not text.

```ballerina
import ballerina/sql;
import ballerinax/mysql;

final mysql:Client db = check new (host = "127.0.0.1", user = "app",
                                   password = dbPassword, database = "shop");

function totalFor(string customerId) returns decimal|error {
    sql:ParameterizedQuery q =
        `SELECT COALESCE(SUM(amount), 0) AS total FROM orders WHERE customer_id = ${customerId}`;
    record {| decimal total; |} row = check db->queryRow(q);
    return row.total;
}

function transfer(string from, string to, decimal amount) returns error? {
    transaction {
        check debit(from, amount);
        check credit(to, amount);
        check commit;
    }
    return;
}
```

`check commit` is not ceremony: `commit` is a fallible call like any other, and a transaction that silently fails to commit is the defect this language exists to make visible. `transaction` rolls back when a `check` inside the block propagates, which is why the failure path needs no explicit rollback.

**Tables and streams.** `table<Order> key(id)` is an in-memory relation with a declared key, and a query works over it the same way it works over an array — `from Order o in t where o.amount > 1000d select o`. `stream<T, error?>` is the lazy counterpart for values arriving over time; query expressions compose over streams too, but a stream is consumed once, so a query over a stream is a pipeline, not a snapshot.

## Project structure

```text
myapp/
├── Ballerina.toml          # package identity (org, name, version), build options, dependency overrides
├── Dependencies.toml       # resolved dependency lock — generated, commit it
├── main.bal                # default module source; `main` function or a `service` declaration
├── Package.md              # package description, required to publish to Ballerina Central
├── modules/
│   └── orders/
│       ├── orders.bal      # a sub-module: own namespace, own entry points
│       └── tests/
│           └── orders_test.bal   # tests for that module only
├── resources/              # files readable at runtime, addressed by path
├── tests/
│   └── main_test.bal       # tests for the default module
├── Config.toml             # values for `configurable` variables — never commit secrets
├── Cloud.toml              # optional container/k8s metadata used by `bal build --cloud=...`
└── target/                 # build output: target/bin/myapp.jar — never commit
```

Beginners put sources in a `src/` directory, which Ballerina does not have: `.bal` files at the package root *are* the default module, and anything in `src/` is simply invisible to the build. The second mistake is one `tests/` folder at the root — each module needs its own, so a sub-module's tests belong in `modules/orders/tests/`, not in the package-level `tests/`. The third is hand-editing `Dependencies.toml` or committing `target/`: the lock file is generated by `bal build` and must be committed as-is, while `target/` must not be.

The two TOML files that decide behaviour at build time and at startup:

```toml
# Ballerina.toml — package identity and build switches
[package]
org = "acme"                  # the organisation you publish under, not your username
name = "myapp"
version = "0.1.0"
distribution = "2201.13.0"    # the Swan Lake release the package is built with

[build-options]
observabilityIncluded = true  # metrics and traces at runtime
```

```toml
# Config.toml — supplies values for `configurable` variables
port = 9090                   # one-part key: a variable in the root module
[myapp]                       # two-part key: a variable in the module `myapp`
baseUrl = "https://api.example.com"
```

## Toolchain

```bash
# create a package
bal new myapp                     # Ballerina.toml + main.bal
bal new -t service hello_service  # service.bal + tests/service_test.bal
bal new -t lib hello_lib          # function + tests/ + README.md (needed for Central)
cd myapp
bal add orders                    # add a module under modules/

# dependencies: import the module in code, then build resolves and locks it
bal search http                   # search Ballerina Central
bal pull ballerinax/kafka         # pull a package explicitly
# a non-Central package needs a [[dependency]] entry in Ballerina.toml first

# build and run
bal build                         # -> target/bin/myapp.jar
bal run                           # compile and run the package
bal run main.bal                  # run a single standalone file
bal run -- -Cport=9090            # configurable overrides go after --
bal build --graalvm               # native image into target/bin/
bal build --cloud=docker          # container artifacts for the target platform
bal pack                          # .bala archive for publishing
bal push --repository=local       # publish to the local repository instead of Central
bal graph                         # print the package dependency graph
bal clean

# test
bal test
bal test --test-report                       # HTML report in target/
bal test --test-report --code-coverage
bal test --code-coverage --min-coverage=80   # fail the build below 80%
bal test --code-coverage --coverage-format=xml   # JaCoCo XML for CI
bal test --tests testName --groups unit --parallel --rerun-failed

# format, lint, docs
bal format
bal format main.bal
bal tool pull scan && bal scan    # experimental static analysis; report in target/report/
bal doc

# debug and profile
bal run --debug 5005              # then attach: "Listening for transport dt_socket at address: 5005"
bal test --debug 5005
bal profile                       # flame graph -> target/bin/ProfilerOutput.html
```

Two CLI behaviours cost people an afternoon each. Arguments after `--` are not passed to your `main` as `argv` — they are parsed as Ballerina runtime options, so `-Ckey=value` overrides a `configurable` and a bare `--foo` is an error rather than an argument. And `bal build` caching in the 2201.13 line means an unchanged project prints `UP-TO-DATE` and skips compilation; if a build result looks stale, `bal clean` before concluding that the compiler is wrong.

`bal` also runs code generators as tools: `bal openapi`, `bal graphql`, `bal grpc` and `bal persist` are pulled with `bal tool pull` followed by the tool name and invoked as `bal` plus that name. From the 2201.13 line those tools update independently of the distribution, so pin the tool version in CI as well as the distribution.

## Ecosystem and libraries

Two namespaces, and the difference matters when you are deciding what to depend on. `ballerina/*` is the standard library that ships with the distribution — `http`, `graphql`, `grpc`, `websocket`, `sql`, `jdbc`, `io`, `log`, `time`, `crypto`, `random`, `os`, `file`, `mime`, `url`, `uuid`, `cache`, `task`, `constraint`, `persist`, `data.xmldata`, and the `lang.*` modules that back the language's own operations. `ballerinax/*` is the connector catalogue on Ballerina Central: Kafka, RabbitMQ, NATS, MySQL, PostgreSQL, MSSQL, Oracle, MongoDB, Redis, Salesforce, SAP, NetSuite, Stripe, Twilio, GitHub, `googleapis.*`, `aws.*`, `azure.*`, and the healthcare and EDI packages that are the reason many teams are here at all.

The connectors are not uniform, and treating Central as if it were crates.io or PyPI is the mistake. Before depending on one, check when it last shipped, whether it has tests in its own repository, and whether its README names the distribution it was built against. A connector pinned to an older Swan Lake update will resolve, compile, and then behave subtly differently from the `http` module it calls. When a connector looks abandoned, a typed `http:Client` plus `cloneWithType` is usually a better bet than an unmaintained abstraction: it is forty lines you own.

The generators are where the ecosystem earns its keep, and they are tools rather than libraries:

```bash
bal tool pull openapi && bal openapi -i api.yaml -o gen/ --mode client
bal tool pull graphql && bal graphql -i schema.graphql -o gen/
bal tool pull grpc    && bal grpc -i service.proto --mode service -o gen/
bal tool pull persist && bal persist init --datastore mysql
bal persist generate          # typed client from persist/model definitions
bal bindgen                   # Ballerina bindings for Java classes
```

`bal persist` deserves the attention: you declare entities in a data model, and it generates the client, the SQL schema and the migration path, which is the closest thing the ecosystem has to an ORM that does not fight the type system. `bal openapi` in service mode is the other direction — an OpenAPI document becomes a service skeleton whose resource signatures already match the contract, so the types and the specification cannot drift.

Local JARs go in `Ballerina.toml`, and this is the only place a non-Central dependency is declared:

```toml
[[platform.java17.dependency]]
path = "./libs/internal-sdk-3.2.1.jar"
groupId = "com.acme"
artifactId = "internal-sdk"
version = "3.2.1"
```

Two habits keep dependency work boring. Commit `Dependencies.toml` — the resolved graph is the build, and a floating resolution is how a broken connector release reaches production without a source change. And pin generator tool versions in CI as well as the distribution: from the 2201.13 line the tools update independently of `bal`, so a CI run six weeks later can generate different code from the same input.

## Idioms that matter

- `check` every call that can fail, and make the enclosing function `returns error?` — Ballerina has no exceptions, so the signature is the only place a caller learns it can fail.
- Close every record that comes off the wire: `record {| string id; decimal amount; |}` rejects unknown and missing fields instead of silently defaulting them to `()`.
- Mark functions `isolated` when they should run concurrently. The compiler then proves they touch no shared mutable state, and a listener will actually parallelise the resource method; unproven methods are serialized with a build warning.
- Share cross-strand data as `readonly &` types. Immutability is deep and checked, so no `lock` is needed — whereas a `final` variable holding a mutable array still counts as shared mutable state and is rejected.
- Keep `lock { }` around the smallest mutation of `isolated` state, never across a remote call: the lock is a strand mutex and holding it through I/O serialises the whole service.
- Create one `http:Client` per endpoint at module level as `final` and reuse it; each client owns a connection pool and a per-request client leaks sockets.
- Type money as `decimal`, not `float`; `decimal` is exact for currency arithmetic and is the only type that reconciles.
- Prefer `resource function get orders/[string id]` over hand-parsing the path — the listener does routing and typed binding, and the resource signature becomes the API contract.
- Convert JSON to a typed record once, at the edge, with `cloneWithType`; carrying `json` through business logic moves every type error away from its cause.
- Use `start f()` to get a `future` and `wait` to collect it; a `start` that is never waited leaves an orphaned strand whose error nobody sees.
- Use `fail` for domain errors inside functions returning `error?`, and reserve `panic`/`checkpanic` for genuine bugs — a panic kills the strand and surfaces to the caller as a 500.
- Make every environment-specific value `configurable`, with a default or a `?` to mark it mandatory; there is no legitimate hardcoded host or credential.
- Reach for `match` and query expressions before a chain of `if`/`is` checks. Both are expressions, both narrow types in their clauses, and both read like the shape of the data.

## Common tasks, with code

**Read configuration at startup.** Defaults for local work, mandatory for anything that matters:

```ballerina
configurable int port = 9090;
configurable string inventoryUrl = ?;
```

`configurable ... = ?` with no value supplied fails the process at startup with `Value not provided for required configurable variable`, which is the behaviour you want — a missing production endpoint should not silently default.

**Convert a payload once, at the boundary.** The type of the whole program follows from this one line:

```ballerina
import ballerina/http;

function createOrder(http:Request req) returns http:Created|http:BadRequest|error {
    json body = check req.getJsonPayload();
    Order order = check body.cloneWithType(Order);
    check store(order);          // function store(Order o) returns error?
    return http:CREATED;
}
```

`cloneWithType` returns `Order|error` and reports the field path that failed, which is what a client needs in the 400. Carrying `json` deeper means every later type error points at the wrong line.

**Share state between strands.** `isolated` variable, `lock` around the mutation, nothing held across I/O:

```ballerina
isolated int inFlight = 0;

function enter() returns int {
    int now;
    lock {
        inFlight += 1;
        now = inFlight;
    }
    return now;
}

function leave() {
    lock {
        inFlight -= 1;
    }
}
```

**Retry a flaky remote call** instead of hand-rolling a loop:

```ballerina
import ballerina/http;

final http:Client api = check new ("https://api.example.com", timeout = 5);

function fetch(string path) returns json|error {
    return api->get(path);
}

function fetchWithRetry(string path) returns json|error {
    int attempts = 0;
    while attempts < 3 {
        json|error result = fetch(path);
        if result is json {
            return result;
        }
        attempts += 1;
    }
    return error("giving up after 3 attempts", path = path);
}
```

The explicit `while` is deliberate here: `retry` and `transaction` statements exist and are the right tool inside a resource method, but an explicit loop makes the attempt count and the final error visible in one place.

**Test it.** Testerina, one file per module, in that module's `tests/` directory:

```ballerina
import ballerina/test;

function normalise(string s) returns string => s.trim().toLowerAscii();

@test:Config {}
function testNormalise() {
    test:assertEquals(normalise("  IN "), "in");
}

@test:Config {
    groups: ["slow"]
}
function testFailurePath() returns error? {
    json payload = {"amount": "not-a-number"};
    Order|error result = payload.cloneWithType(Order);
    test:assertTrue(result is error, "expected a type error");
}
```

`test:assertEquals` is deep for structural values, which is what you want on records. Failures in a test function that `returns error?` are reported with the error value, so `check` inside a test is safe.

**Call Java when the standard library does not have it.** Interop is explicit, not automatic:

```ballerina
import ballerina/java;

function uuid() returns handle = @java:Method {
    'class: "java.util.UUID",
    name: "randomUUID"
} external;
```

`handle` is an opaque reference to a Java object; anything beyond passing it around needs another `@java:Method` binding. This is the honest boundary of the ecosystem: a connector that is not in Central is usually written in Ballerina against `http`, not in Java.

**Log a failure with its context, not its string.** An error is a value with a message and a detail record, so log both and the identifiers that let you find the request again.

```ballerina
import ballerina/log;

function placeOrder(Order order) returns error? {
    check store(order);
    log:printInfo("order placed", orderId = order.id, amount = order.amount);
    error? e = notify(order);
    if e is error {
        log:printError("notify failed", e, orderId = order.id);
    }
}
```

`printError` takes the error as its second positional argument and prints the message and the detail record; the named arguments become structured fields, which is what a log aggregator can actually query. Logging `e.message()` alone throws away the detail record, and that record is usually the part that names the field that failed.

**Narrow a union with `match` instead of a chain of `is` checks.** The clauses narrow the type, and the compiler checks that the set is exhaustive.

```ballerina
type NotFound distinct error;

function describe(Order|NotFound result) returns string {
    match result {
        Order o => {
            return "order " + o.id;
        }
        NotFound _ => {
            return "missing";
        }
    }
}
```

**Build the artefact once, then run it.** `bal build` produces a self-contained JAR; `bal run` recompiles, which is right for development and wrong for a deploy.

```bash
bal build                       # -> target/bin/myapp.jar
java -jar target/bin/myapp.jar  # what the container actually runs
bal build --cloud=docker        # Dockerfile + image metadata in target/
```

Running the JAR directly is the check that catches a class of defect `bal run` hides: anything resolved from the source tree at run time — a relative path in `resources/`, a `Config.toml` that only exists in the working directory — fails here, in the same way it will fail in the container.

## Interop and FFI

Ballerina's foreign function interface is the JVM, and it is explicit. There is no C FFI and no automatic binding generator in the source language: a Java method becomes a Ballerina function through an annotation on an `external` declaration, and the value that crosses the boundary is a `handle`, which is an opaque reference the compiler will not let you use as anything else.

```ballerina
import ballerina/java;

function newUuid() returns string {
    handle h = randomUuid();
    return java:toString(h) ?: "";
}

function randomUuid() returns handle = @java:Method {
    'class: "java.util.UUID",
    name: "randomUUID"
} external;
```

`java:toString` and `java:fromString` convert between a `handle` holding a `java.lang.String` and a Ballerina `string`; `java:cast` and `java:getClass` exist for the cases where you need to reason about the type yourself. Overloads need `paramTypes`, and constructors and fields have their own annotations (`@java:Constructor`, `@java:FieldGet`, `@java:FieldSet`), which is the point where hand-written bindings stop being worth it and `bal bindgen` starts.

What the boundary costs, stated plainly:

1. **Nothing is type-checked across it.** `handle` is `handle`. A wrong method name is a runtime `NoSuchMethodError`, not a compile error, so the wrapper is the only place a mistake can be caught early.
2. **Java exceptions arrive as panics.** A `NullPointerException` inside the Java call does not become an `error` value; it kills the strand. Wrap every interop call in `trap` at the wrapper function and convert the panic into a typed error before it reaches business logic.
3. **Isolation does not extend across it.** The compiler cannot prove that a Java call touches no shared mutable state, so an interop call inside an `isolated` function is a promise you are making, not one it can check. Keep interop calls out of hot resource paths and out of `lock` blocks.
4. **Native images need the reflection metadata.** `bal build --graalvm` has to be told about classes reached only through interop; a connector that works on the JVM can fail at native-image build time or, worse, at first request.

The usual answer to "I need this Java library" is not interop at all. If the library has an HTTP or gRPC surface, call it with a typed client and convert the payload once with `cloneWithType`. If it must be in-process, write one thin wrapper module — Ballerina types on both sides, no `handle` in a public signature, `trap` around every call — and treat that module as the part of the codebase that needs a JVM specialist to review.

The other direction, calling Ballerina from Java, exists (`BCompiledSource`-style embedding in the runtime) but is rare enough that it should be a deliberate architecture decision rather than an accident of a build script. For anything that needs to run inside another JVM process, the supported path is a service.

## Testing and CI

`bal test` runs every module's `tests/` directory and reports per-module. The pieces worth knowing:

- `@test:Config {}` marks a test; `beforeSuite`/`afterSuite` and `beforeEach`/`afterEach` are separate annotated functions for setup.
- `@test:Config { dataProvider: "cases" }` runs one test over many inputs; the provider returns an array of arrays.
- `@test:Config { dependsOn: ["testA"] }` orders tests; `groups: ["unit"]` lets `bal test --groups unit` select a subset.
- `--parallel` runs tests concurrently, which is only safe if the tests are `isolated`.
- Mocking is a function-pointer swap, not a framework: declare the dependency as a `function` type parameter or a module-level variable of function type, and reassign it in the test.

A CI sequence that fails the build on the things that matter:

```bash
bal format                  # rewrite in place
git diff --exit-code        # CI fails if formatting changed anything
bal build                   # compile before testing, so compile errors come first
bal test --code-coverage --min-coverage=80 --test-report
bal scan                    # experimental; treat findings as review input, not gospel
git diff --exit-code Dependencies.toml   # the lock file must not change during the build
```

That last line is the one people skip. If `Dependencies.toml` changes during a build, the build resolved a different graph than the developer did, and the artefact is not reproducible. Tests that call live endpoints are the other common CI defect: they fail for reasons unrelated to the diff. Stub the listener with `http:Listener` on an ephemeral port, or inject the client as a function value.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| `http:Client` constructed inside a resource or remote function | socket and connection-pool exhaustion; `ConnectionError` after a few hundred requests | one module-level `final` client per endpoint, reused |
| Fallible call discarded with `_ =` | the failure is invisible until a later step fails with a misleading error | `check` it, or log at the call site with context |
| `check` in a resource method with no error mapping | every failure becomes HTTP 500 with an internal message | return typed errors and map them to status codes at the resource or in an interceptor |
| Open record `record {}` for an inbound payload | renamed fields silently dropped, absent fields become `()` and explode later | a closed record type instead of `record {}`, plus `cloneWithType` |
| Blocking JDBC or SDK call inside a resource | throughput collapses under load while threads sit in native I/O | async client, or move the blocking work to its own strand |
| Module-level mutable state without `lock` | build warning about non-isolated access, then serialized methods or a real race under `start` | `isolated` variable plus `lock`, or per-request state |
| `lock` held across a network call | latency spikes, strand starvation, occasional deadlock | shrink the locked region to the mutation only |
| `float` for money | rounding drift in totals and reconciliation reports | `decimal` end to end |
| `panic` used for input validation | one bad request kills the strand and returns 500 | return `error` and let the caller decide |
| `trap` around a panic, then continue | corrupted in-memory state and nonsense output later | `trap` only at a request boundary, then fail that request |
| `configurable` with no supplied value | process fails at startup with a missing-configuration error | give a default, or supply it via `Config.toml` / `BAL_CONFIG_FILES` / `-C` arguments |
| Hardcoded base URL or credential | works locally, breaks in staging; secret lands in git | `configurable string baseUrl = ?;` |
| `start` without `wait` | orphaned strands, lost errors, abandoned work at shutdown | keep the `future` and `wait` on it |
| `json` threaded through business logic | type errors surface far from the boundary that introduced them | convert once with `cloneWithType` |
| Client with no timeout | requests hang forever and hold strands | set `timeout` in the client configuration |
| Tests calling live endpoints | flaky, slow CI that fails for reasons unrelated to the diff | test against a stub listener or inject a mock function |
| `Dependencies.toml` not committed | CI resolves a different dependency graph than the developer | commit the generated lock file |

## Debugging

Attach with `bal run --debug 5005` (or `bal test --debug 5005`) and connect from the Ballerina VS Code extension using the "Ballerina Remote" configuration, which defaults to `127.0.0.1:5005`; the process prints `Listening for transport dt_socket at address: 5005` when it is waiting, and breakpoints, stepping and variable inspection then work as usual. Any JDWP client works too, which matters in a container where the extension is not available.

A Ballerina stack trace is read from the top: frames look like `at org/package:version:function(file.bal:12)`, so the first frame naming a `.bal` file is your line, and everything below it is the listener, the runtime or the JVM.

```bash
bal run --debug 5005                  # start under the debugger
bal test --debug 5005                 # debug tests
bal profile                           # flame graph of where time goes
bal graph                             # is the module you edited even in the build?
bal clean && bal build                # stale target/ causes impossible build behaviour
BAL_CONFIG_FILES=Config.toml bal run --observability-included   # metrics and traces
bal test --test-report --code-coverage --tests testName         # isolate one failing test
```

Errors are values, so `io:println(err)` prints the message but `err.detail()` prints the cause record — print both before deciding anything. For a service, run it with observability included and read the trace instead of adding prints: the span that is long is almost always the resource you were about to blame.

Three tells that identify the usual culprit: an error whose message names `ballerina/http` or `ballerina/sql` with no line in your own code means the failure is inside a client or connection you created per request; a resource that is fast alone and times out under load means a `lock` held across I/O or a blocking call sitting on a strand; and a compile error about `error?` being incompatible with the declared type means you dropped a `check` somewhere upstream.

When a test passes locally and fails in CI, check the three environment inputs before the code: `Config.toml` values (CI supplies them through `BAL_CONFIG_FILES`, so a missing file means defaults), the distribution (`bal version` on both sides), and `Dependencies.toml` (a regenerated lock file changes behaviour without changing a line of source).

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `incompatible types: expected 'string', found '(string\|ballerina/io:1.8.1:Error)'` | the call can fail and its error was never handled | `check` it, or handle the error branch explicitly |
| `incompatible types: expected 'int', found 'string'` | a payload or config value arrived as text | convert at the boundary (`check x.ensureType(int)`, `int:fromString`) |
| `invalid access of mutable storage in an 'isolated' function` | an isolated function touched non-isolated mutable state | wrap the access in `lock` and declare the variable `isolated` |
| `cannot update 'readonly' value of type '(int[] & readonly)'` | mutation of a deeply immutable value | copy first (`x.clone()`), or stop typing it `readonly` |
| `invalid access of a mutable field of an 'isolated' object outside a 'lock' statement` | an isolated object exposed mutable state without a lock | put the mutation in `lock { }`, or make the field `readonly` |
| `undefined module 'io'` | the import is missing, so the prefix does not exist — the paired `undefined function 'println'` error is a knock-on of the same cause | add `import ballerina/io;` |
| `missing semicolon token` | a syntax error earlier in the statement, often an unclosed bracket | look at the previous line, not the reported one |
| `unreachable code` (error) plus `unused variable 'x'` (warning) | statements after a `return`, or a variable nothing reads | delete the dead branch; Ballerina treats unreachable code as an error |
| `variable 'x' is not initialized` | read before assignment on some path | initialise at declaration, or use a nullable type |
| `Value not provided for required configurable variable` | a `configurable ... = ?` variable has no value at startup | supply it in `Config.toml`, `BAL_CONFIG_FILES`, or `bal run -- -Cname=value` |
| `cannot resolve module 'foo'` | the dependency is not in `Dependencies.toml` | `bal pull` it, add the `[[dependency]]` entry, then `bal build` |
| `unused module prefix 'foo'` | an import exists that nothing uses | delete the import; Ballerina treats an unused prefix as an error |
| `cyclic module imports detected` | two modules import each other | move the shared types into a third module both can import |

Two of these are errors rather than warnings by design — unreachable code and unused module prefixes — which surprises people coming from languages that treat both as lint noise. They are cheap to fix and they catch real leftovers, so do not suppress them.

## Performance

The cost in a Ballerina service is rarely arithmetic. It sits in JVM startup and class loading, in payload conversion and immutable cloning, in per-request object creation (clients, listeners, connection pools), and above all in strands blocked on I/O while other strands wait for a thread. Measure first with `bal profile` for a local flame graph, or with `--observability-included` and the resulting traces when the problem only appears under real traffic; both tell you which function is slow rather than which one looks slow.

Wins, in the order they usually pay:

1. Reuse one `http:Client`/JDBC pool per endpoint instead of constructing them per request.
2. Convert payloads once at the edge with `cloneWithType` and keep typed records afterwards.
3. Shrink `lock` regions and move blocking calls off strands.
4. Set timeouts and size connection pools to the real concurrency.
5. Avoid `clone`/`cloneReadOnly` on large payloads by keeping shared data `readonly` from the start.
6. Batch N+1 remote calls into one.
7. Only then consider `bal build --graalvm` to cut startup time and memory footprint.

A common waste of time is switching to a GraalVM native image to fix slow request handling. Native images improve startup and steady memory, not the steady-state cost of your JSON conversion or your blocking JDBC call — profile first, and expect the native build itself to take minutes.

The second waste is raising `--parallel` on tests and thread counts on the listener when the real problem is one resource method that is not `isolated` and therefore serialized. The build warning is the signal; fix the isolation, and the throughput returns without touching a JVM flag.

## Where it hurts at scale

Ballerina makes concurrency look free, and the bill arrives in four places. Knowing them in advance is the difference between a service that scales linearly and one that falls over at a few hundred requests per second.

**Strands are not threads, and blocking calls pin threads.** Strands are cooperatively scheduled onto a fixed pool. A non-blocking call yields the strand and the thread picks up other work; a blocking call — a JDBC driver doing a synchronous socket read, an SDK doing file I/O — holds its thread for the duration. With a pool of N threads and a resource method that blocks, throughput is capped at N concurrent requests no matter how many strands exist. The symptom is a service whose latency is fine at 20 rps and whose queue explodes at 200, with thread dumps showing every worker inside `socketRead`. Fixes, in order: use the async client, size the pool to the real concurrency, and only then add threads.

**Connection pools are the real concurrency limit.** Each `http:Client` owns a pool, each JDBC client owns a pool, and the useful concurrency is the smaller of the two. Sizing the listener to 200 while the database pool is 10 means 190 strands waiting on a connection; the pool's wait timeout becomes your p99. Set pool sizes deliberately, set the wait timeout shorter than the request timeout, and remember that a pool per request — the classic defect — multiplies everything by the request rate.

**Payload conversion allocates.** `cloneWithType` walks the source value and builds a new one; `cloneReadOnly` walks it again and marks every node immutable. On a 1 KB order that is noise. On a 2 MB document it is two full traversals and two full allocations per request, and the GC sees it as allocation rate, which is what drives pause frequency. Measure with `bal profile` on a realistic payload before assuming JSON handling is cheap, and convert once at the edge so the traversal count is one rather than one per layer.

**The JVM's memory story is the container's problem.** Heap sizing has to respect the container limit or the kernel kills the pod instead of the collector reclaiming; the JVM's container awareness varies by version, so set the maximum heap explicitly rather than trusting a default. A service that OOM-kills under load with a heap that never looks full is usually one whose off-heap usage — thread stacks, direct buffers, metaspace — was never counted.

Then the trade that people reach for too early: `bal build --graalvm`. A native image cuts startup from seconds to tens of milliseconds and reduces steady-state memory, which is exactly right for scale-to-zero functions and CLI tools. It does not make request handling faster, it can be slower on peak throughput, it takes minutes to build, and it needs reflection configuration for interop and for parts of the standard library. Profile the request path first; choose the native image for startup, not for speed.

The last one is organisational. Multi-module packages with a shared `types` module keep compile times and ownership sane, and the 2201.13 build cache reports unchanged modules as `UP-TO-DATE` — but a cache that is trusted blindly hides a stale `target/`, so `bal clean && bal build` is the first move when a build result makes no sense.

## Security

- **SQL injection through string concatenation.** Building a query with `+` and passing it where a `sql:ParameterizedQuery` is expected is rejected by the compiler, which is the point — but the escape hatch is an explicit `sql:ParameterizedQuery` cast. Never cast; interpolate with parameters.
- **Secrets in a committed `Config.toml`.** Configuration files travel with the repo. Keep `Config.toml` out of version control and inject values through `BAL_CONFIG_FILES`/`BAL_CONFIG_DATA` from the platform's secret store.
- **TLS verification switched off.** Copy-pasted client configs that disable certificate validation defeat the whole transport. Leave verification on and configure the trust store instead.
- **No authentication on a resource.** A `service` on an `http:Listener` is public by default; attach an auth handler and declare the scopes per resource rather than filtering inside the method body.
- **Unvalidated payloads.** Closed records stop unknown fields, but not bad values; add `ballerina/constraint` validation on the record fields so bounds are checked at the boundary.
- **PII and tokens in logs.** Logging the whole payload or the `Authorization` header is the most common leak in integration code. Log identifiers and status codes.
- **Unpinned dependencies.** Resolving a connector from Central at build time without a committed `Dependencies.toml` lets a compromised or broken release into production silently.

## Style and conventions

`bal format` decides layout, so there is nothing to argue about in whitespace. The conventions that matter are the ones the compiler and the type system reward.

**Naming.** `camelCase` for functions, methods, variables and record fields; `PascalCase` for types, records, classes, services and error types; `UPPER_SNAKE_CASE` for module-level constants; file names lowercase with underscores (`order_service.bal`). A resource method's name is not a choice — `get`, `post`, `put`, `delete`, `patch`, `head`, `options` are the HTTP verbs, and `.` means the collection root.

**One service or entry point per file**, named for what it exposes. `main.bal` at the package root is the default module; `modules/orders/orders.bal` is the orders module. If a file needs a table of contents, it is two files.

**Records at the boundary, objects inside.** Anything that crosses the wire is a closed record with `readonly` identity fields; anything with behaviour is a class behind an object type. A record with methods is a class in denial, and an object type used as a DTO cannot be built from JSON.

**Errors carry names, not status codes.** Declare a `distinct error` per failure mode and map to HTTP once, at the resource or in an interceptor. An error type called `BadRequest` couples your domain to one transport; `InvalidOrder` does not.

**Keep `check` at the top and mapping at the edge.** The pattern that reads well is a resource method that validates, calls `check` on one or two functions, and returns a typed success value; the failure mapping lives in the resource's return union or a single interceptor, never scattered through the call graph.

**Configuration sits at the top of the file that uses it.** `configurable string inventoryUrl = ?;` near the client that needs it, not in a global config module with forty fields that nothing can be traced back to.

**Comments explain the contract, not the syntax.** `#` doc comments on public functions, one line saying what fails and why; `Package.md` for the package description, which Central requires. A comment restating the signature is noise the formatter keeps.

**Tests live beside the module they test** in `tests/`, one file per unit, named `test<Behaviour>` — and every remote call gets a failure-path test, because the happy path is the case the compiler already checked.

**Two style rules the compiler enforces, so treat them as style.** Unreachable code is an error, not a warning, and an unused module prefix is an error too. Both are cheap to fix and both catch real leftovers from a refactor; suppressing them is not an option the toolchain offers.

## Review checklist

1. Every fallible call is `check`ed or handled with context; no `_ =` on a call that returns `error?`.
2. Records that model external payloads are closed (`record {| ... |}`), and conversion happens once at the boundary.
3. `http:Client`/connection pools are module-level and reused; timeouts are set.
4. Nothing blocking sits inside a resource method or a `lock` block.
5. Shared mutable state is `isolated` + `lock`, or absent; resource methods intended to run concurrently are `isolated` (and the build has no isolation warning).
6. `start` is always paired with a `wait`, and future errors are handled.
7. Money is `decimal`; timestamps are UTC and explicitly typed.
8. Every environment-specific value is `configurable`; no literal hosts, ports or credentials.
9. Error responses map to correct HTTP status codes rather than defaulting to 500.
10. Tests cover the failure path of each remote call, not just the happy path, and do not call live endpoints.
11. `bal format` leaves no diff and `Dependencies.toml` is committed and unchanged by the build.
12. `bal scan` has been run on the package, or the diff is small enough that its findings were considered.

## Primary sources and version checks

- [Ballerina language specification 2024R1](https://ballerina.io/spec/lang/2024R1/)
- [Ballerina specifications index](https://ballerina.io/learn/ballerina-specifications/)
- [Ballerina learn (guides and CLI reference)](https://ballerina.io/learn/)
- [Ballerina Central (package registry)](https://central.ballerina.io/)
- [Ballerina downloads and release notes](https://ballerina.io/downloads/)
- [Ballerina language releases (GitHub)](https://github.com/ballerina-platform/ballerina-lang/releases)
- [Ballerina specification repository](https://github.com/ballerina-platform/ballerina-spec)
