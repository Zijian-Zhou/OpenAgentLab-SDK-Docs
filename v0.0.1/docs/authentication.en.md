# Authentication & scopes

## API tokens

- A **system administrator** issues tokens on the platform page **Registry 管理 · API Token** (Registry
  administration, API Token) for a given user: a name, one or more scopes and an expiry date (or none).
- The token (`alk_` followed by a random string) is shown **once**, when it is issued; the platform stores only
  its hash. Tokens can be revoked at any time; their last use is recorded.
- The SDK sends it as `Authorization: Bearer alk_...` on every request.
- Issuing, revoking and every write made with a token are written to the platform's audit log.

!!! warning "Keep tokens secret"
    Read the token from `AGENTLAB_TOKEN` (or a secrets manager), never hard-code it, never commit it and never
    send it over plain HTTP to another machine. The SDK refuses the latter unless you insist, see
    [Secure transport](security.md).

## Effective permissions

**What a token may do = its scopes ∩ what its holder's current role allows.** A read-only user's token never gets
write access, and when a user's role is lowered, their existing tokens shrink with it. Beyond the scope, writes
still follow the platform pages' role rules (for example, only system administrators may change LLM entries or
mount plugins).

`lab.me()` shows the user, role, token (name, prefix, expiry) and the effective scopes; `lab.info()["scopes"]`
lists every scope the platform knows.

## Scopes

| Scope | Allows | Lowest role |
|---|---|---|
| `agents:read` / `agents:write` | View / create, configure, start, stop, delete Agents | read-only / experiment manager |
| `plugins:read` / `plugins:mount` | View / upload and mount (and unmount) custom plugins | read-only / system administrator |
| `llms:read` / `llms:write` | LLM and Embedding entries | read-only / system administrator |
| `mcp:read` / `mcp:write` | MCP server entries | read-only / experiment manager |
| `datasets:read` / `datasets:write` | Datasets: view / upload, import, delete | read-only / experiment manager |
| `baselines:read` / `baselines:write` | View Baselines / reserved (no SDK endpoint uses it yet; Baseline configuration inside an experiment uses `experiments:write`) | read-only / experiment manager |
| `topologies:read` / `topologies:write` | MAS topologies | read-only / experiment manager |
| `judgers:read` / `judgers:write` | LLM Judgers | read-only / experiment manager |
| `tasks:read` / `tasks:write` | View tasks and replay data / submit and import tasks | read-only / experiment manager |
| `experiments:read` / `experiments:write` | View / create, configure, run, reuse, import experiments | read-only / experiment manager |
| `experiments:export` | Export experiments and tasks | read-only |
| `results:read` | Run results, samples, metrics, analysis data | read-only |

`info()` and `me()` work with any valid token. The scope each SDK method needs is listed in the
[API reference](reference/index.md).

## Errors

| Situation | Exception |
|---|---|
| No token, or an invalid, expired or revoked token | `AuthenticationError` (HTTP 401) |
| The token lacks the scope, or the role does not allow the action | `PermissionDenied` (HTTP 403) |

See [Errors](errors.md).
