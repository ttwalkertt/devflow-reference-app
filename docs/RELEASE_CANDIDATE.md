# Release Candidate

Release-candidate validation is owned by the repo-local runner:

```sh
./ci/run_ci.py --profile release-candidate
```

The profile currently:

- logs tool versions
- configures and builds the C++ executable
- runs ruff format and lint checks
- runs pytest, including the Python/C++ integration tests
- runs a smoke test through the Python app
- writes release outputs to `artifacts/release/`

GitHub runs the same profile from `.github/workflows/release-candidate.yml`.
The workflow uploads both logs and release-candidate outputs as artifacts.
