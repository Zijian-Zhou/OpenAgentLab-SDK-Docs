# Errors

The platform answers errors as `{"error": {"code", "message", "details"}}`. The SDK turns them into exceptions;
all of them derive from `agentlab.AgentLabError` and are importable from `agentlab`.

## Exception classes

| Exception | HTTP status | Meaning |
|---|---|---|
| `AgentLabError` | any other / — | Base class of every SDK and platform error. Also raised for client-side problems: no URL or token, an unsafe URL, a missing CA bundle, the platform unreachable, a wait that timed out, pandas missing, a plugin without `name`. |
| `ValidationError` | 400 | The platform refused the input; `details` maps fields to messages. |
| `AuthenticationError` | 401 | No token, or it is invalid, expired or revoked. |
| `PermissionDenied` | 403 | The token lacks the scope, or its user's role does not allow the action. |
| `NotFound` | 404 | The record does not exist (or is not visible). |
| `Conflict` | 409 | The request clashes with the platform's state, e.g. an archived (`archived`) or replay-mode (`replay`) experiment, runs before the configuration check passed (`check_config`), unmounting a plugin whose Baseline has runs. |
| `IncompatiblePlatform` | — | The platform's SDK API version is not one this SDK speaks (raised by `info()`). |

Other HTTP statuses (for example 502 `replay_unavailable` from `lab.tasks.replay`) raise `AgentLabError` itself.

## Attributes

| Attribute | Meaning |
|---|---|
| `message` | The platform's message (or the SDK's) |
| `status` | HTTP status, or `None` for client-side errors |
| `code` | The platform's error code (e.g. `"not_found"`, `"replay_unavailable"`), or `None` |
| `details` | dict of extra information (`{}` when none) |

`str(exc)` is `HTTP <status> <code>: <message>` (parts omitted when absent). When an error response is not in the
platform's format, `message` is the response's `detail` field or the start of its body.

## Handling errors

```python
import agentlab

try:
    lab.experiments.create_runs("demo", baselines=["EoT"], datasets=["GSM8K"])
except agentlab.Conflict as exc:
    if exc.code == "check_config":
        print("check the configuration first:", lab.experiments.check("demo"))
    else:
        raise
except agentlab.ValidationError as exc:
    for field, problem in exc.details.items():
        print(field, problem)
except agentlab.PermissionDenied:
    print("the token lacks experiments:write")
except agentlab.AgentLabError as exc:          # anything else
    print(exc.status, exc.code, exc)
```
