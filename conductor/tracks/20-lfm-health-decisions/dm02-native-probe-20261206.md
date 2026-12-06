# T20.009 — actual pinned DM02 semantic compatibility probe

Refs [#113](https://github.com/edithatogo/Iatonoesis/issues/113), [rcagent #207](https://github.com/edithatogo/rcagent/issues/207) and [#125](https://github.com/edithatogo/rcagent/issues/125). Earlier static crosswalk #125 and executed schema #127 remain distinct. Actual [hosted CPU-only run 47636841283, job 146041892637](https://github.com/edithatogo/Iatonoesis/actions/runs/47636841283/job/146041892637) passed on the disposable producer branch at `5b7ef7a77b84e63138514be07e3d8ce4bd79475e`. No shared rcagent file, registry or workflow modified. Temporary workflow is excluded from this receiving PR.

The runner checked out exact public rcagent commit `01fdbfbdea95e68ad1d5358164fdc224ac25a11f`, checked HEAD and used the consumer's exact uv.lock (blob 02114a577cfe6aacfaad2bd2ff3c9c5c9726526f), uv 0.13.8 and `uv sync --locked --no-default-groups --no-install-project --extra validate`. Installed six validation packages; Python 3.15.2, jsonschema 4.26.0. It verified eight exact consumer files (including actual validator, dependencies and schema) and the prior producer fixture script. Ran under an empty environment except a temporary HOME, isolated Python mode, no persisted checkout credentials, read-only repository permissions. Runner network was audited, not OS-level blocked; repository checkout and dependency retrieval occurred, not provider inference or data/model acquisition.

[Executed script](../../../research/methods/check-dm02-native.py) blob `92faf50e2c417d8b91aa40fe703547af77ecb37b`; [actual receipt parsed from the successful job log](../../../results/benchmarks/dm02-native-contract-probe-v0.1.0.json). The native `validate_capability`, `validate_request`, `validate_result`, `strict_decode`, `idempotency_identity`, `gate_disposition`, and `runtime_route_eligible` were executed against independently specified synthetic trusted context, using the previous wire fixture. Eight valid controls accepted, 20 expected semantic negatives rejected with specific native diagnostics, 19 other policy/parse/identity/route controls passed. The latter include all six candidate states denied by the existing non-operational route-eligibility function.

Reproduce after independently obtaining the exact public consumer checkout and its locked validation environment:

```sh
cd /path/to/pinned/rcagent
uv sync --locked --no-default-groups --no-install-project --extra validate
.venv/bin/python -I -B /path/to/Iatonoesis/research/methods/check-dm02-native.py "$PWD"
```

No model or provider invocation, no clinical case, no dispatch path, no operational activation. Provider calls are zero by construction. Actual semantic rejection and deterministic gate precedence are qualified at the pinned contract revision, not a production broker zero-call/timeout/cancellation implementation, model robustness, or approval of a qualified model artifact. Shared receiving allocation and independent dispatch-level tests remain outstanding. T20.009 remains partial; no task promotion, model or clinical qualification. T11.003 source-binding controls are separately received in #129; actual adversarial/OOD model behavior remains untested.
